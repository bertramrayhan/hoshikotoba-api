import os
import secrets

import psycopg
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from psycopg.rows import dict_row
from model import WordCreate, WordUpdate

load_dotenv(".env.local")

DATABASE_URL = os.environ["DATABASE_URL"]
API_KEY = os.environ["API_KEY"]

app = FastAPI(title="Hoshikotoba API")

def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def verify_api_key(x_api_key: str = Header(default="")):
    if not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=401, detail="API key tidak valid")


@app.get("/")
def root():
    return {"name": "Hoshikotoba API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/words", dependencies=[Depends(verify_api_key)])
def list_words():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, word, reading, meaning, chapter, is_target,
                       note, created_at, updated_at
                FROM words
                ORDER BY chapter, id
                """
            )
            return cur.fetchall()

@app.get("/words/{id}", dependencies=[Depends(verify_api_key)])
def get_word(id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, word, reading, meaning, chapter, is_target,
                       note, created_at, updated_at
                FROM words
                WHERE id=%s
                """,
                (id,)
            )
            word = cur.fetchone()
    if word is None:
        raise HTTPException(status_code=404, detail="Kata tidak ditemukan")
    return word

@app.post("/words", status_code=201, dependencies=[Depends(verify_api_key)])
def create_word(payload: WordCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO words (word, reading, meaning, chapter, is_target, note)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, word, reading, meaning, chapter, is_target, note, created_at, updated_at
                """,
                (
                    payload.word,
                    payload.reading,
                    payload.meaning,
                    payload.chapter,
                    payload.is_target,
                    payload.note
                )
            )
            new_word = cur.fetchone()
        conn.commit()
    return new_word

@app.post("/words/batch", status_code=201, dependencies=[Depends(verify_api_key)])
def create_words(payload: list[WordCreate]):
    query = """
    INSERT INTO words (word, reading, meaning, chapter, is_target, note)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (word, chapter) DO NOTHING
    RETURNING id, word, reading, meaning, chapter, is_target, note, created_at, updated_at
    """

    values = [
        (
            word.word,
            word.reading,
            word.meaning,
            word.chapter,
            word.is_target,
            word.note
        )
        for word in payload
    ]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                query, values, returning = True
            )
            new_words = []
            for results in cur.results():
                new_words.extend(cur.fetchall())
        conn.commit()
    return {"new_words": new_words, "received_count": len(values), "inserted_count": len(new_words), "skipped_count": len(values) - len(new_words)}

@app.patch("/words/{id}", dependencies=[Depends(verify_api_key)])
def update_word(id: int, payload: WordUpdate):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(status_code=422, detail="Tidak ada kolom yang diubah")

    set_clause = ", ".join(f"{column} = %s" for column in data)
    values = list(data.values()) + [id]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                UPDATE words 
                SET
                    {set_clause}, updated_at = now()
                WHERE id = %s
                RETURNING id, word, reading, meaning, chapter, is_target, note, created_at, updated_at
                """,
                values
            )
            updated_word = cur.fetchone()
        conn.commit()
    if updated_word is None:
        raise HTTPException(status_code=404, detail="Kata tidak ditemukan")
    return updated_word

@app.delete("/words/{id}", dependencies=[Depends(verify_api_key)])
def delete_word(id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM words
                WHERE id=%s
                RETURNING id
                """,
                (id,)
            )
            word = cur.fetchone()
        conn.commit()
    if word is None:
        raise HTTPException(status_code=404, detail="Kata tidak ditemukan")
    return word