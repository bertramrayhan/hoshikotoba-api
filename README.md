# Hoshikotoba API

A small personal API for storing Japanese vocabulary for **Hoshikotoba**, a Flutter app and Android home-screen widget that surfaces words throughout the day.

Hoshikotoba means “star words”. The API keeps the vocabulary in one place so new words can be added as I study, then synced to the app.

## Tech stack

- Python 3.12
- FastAPI
- Pydantic
- PostgreSQL on Neon
- Psycopg 3
- Vercel Functions

## Features

- List and retrieve vocabulary words
- Add one word or a batch of words
- Update selected fields with `PATCH`
- Delete words
- Optional kanji form stored separately from the kana word, filled in as kanji are learned
- API-key protection for vocabulary endpoints
- Input validation and normalization
- Duplicate detection for the same word in the same chapter
- Interactive API documentation available locally and disabled in production

## Authentication

All `/words` endpoints require an API key in the `X-API-Key` header.

```http
X-API-Key: your-api-key
```

The root and health endpoints are public.

## Endpoints

| Method | Endpoint | Description | Authentication |
| --- | --- | --- | --- |
| `GET` | `/` | API name | No |
| `GET` | `/health` | Health check | No |
| `GET` | `/words` | List all words, ordered by chapter and ID | Yes |
| `GET` | `/words/{id}` | Get one word | Yes |
| `POST` | `/words` | Add one word | Yes |
| `POST` | `/words/batch` | Add multiple words | Yes |
| `PATCH` | `/words/{id}` | Update selected fields | Yes |
| `DELETE` | `/words/{id}` | Delete one word | Yes |

### Add a word

```http
POST /words
Content-Type: application/json
X-API-Key: your-api-key
```

```json
{
  "kanji": "電車",
  "word": "でんしゃ",
  "reading": null,
  "meaning": "train",
  "chapter": 6,
  "is_target": true,
  "note": null
}
```

The `kanji` field is optional. It stays `null` until the kanji form of a word has been learned, so clients can show kana first and introduce kanji gradually.

### Add words in batch

```http
POST /words/batch
Content-Type: application/json
X-API-Key: your-api-key
```

```json
[
  {
    "word": "いきます",
    "meaning": "go",
    "chapter": 6
  },
  {
    "word": "きます",
    "meaning": "come",
    "chapter": 6
  }
]
```

Words that already exist in the same chapter are skipped. The response includes the inserted words and the received, inserted, and skipped counts.

### Update a word

Only fields included in the request are changed.

```http
PATCH /words/1
Content-Type: application/json
X-API-Key: your-api-key
```

```json
{
  "kanji": "行きます",
  "is_target": true
}
```

The Japanese `word` itself cannot be changed through `PATCH`. To replace a word, delete the old record and create a new one. The `kanji` form can be added or cleared through `PATCH` as kanji are learned.

## Data model

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | integer | Generated | Unique word ID |
| `kanji` | string or null | No | Kanji form, filled in once learned |
| `word` | string | Yes | Japanese word in kana |
| `reading` | string or null | No | Optional reading |
| `meaning` | string | Yes | Meaning in Indonesian |
| `chapter` | integer | Yes | Study chapter, from 1 to 150 |
| `is_target` | boolean | No | Whether the word is currently being memorized |
| `note` | string or null | No | Optional note |
| `created_at` | timestamp | Generated | Creation time |
| `updated_at` | timestamp | Generated | Last update time |

## Validation rules

- `word` and `meaning` cannot be empty or contain only whitespace.
- Leading and trailing whitespace is removed from text fields.
- Empty optional text, including `kanji`, is stored as `null`.
- `chapter` must be between 1 and 150.
- `meaning`, `chapter`, and `is_target` cannot be set to `null` through `PATCH`.
- Fields omitted from a `PATCH` request remain unchanged.
- The same `word` cannot be inserted twice in the same `chapter`.
- Duplicate single inserts and conflicting chapter updates return `409 Conflict`.
- Duplicate words in a batch are skipped instead of failing the whole request.

## Local development

### 1. Clone the repository

```bash
git clone https://github.com/bertramrayhan/hoshikotoba-api.git
cd hoshikotoba-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env.local` file in the project root:

```env
DATABASE_URL=your-postgresql-connection-string
API_KEY=your-api-key
```

Never commit `.env.local` or real credentials to Git.

### 5. Create the database table

Run this SQL in your PostgreSQL database:

```sql
CREATE TABLE words (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kanji TEXT,
    word TEXT NOT NULL,
    reading TEXT,
    meaning TEXT NOT NULL,
    chapter INT NOT NULL,
    is_target BOOLEAN NOT NULL DEFAULT FALSE,
    note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (word, chapter)
);
```

### 6. Run the API

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

Interactive documentation is available locally at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Deployment

The API is deployed on Vercel as a Python function. Vercel detects the FastAPI application from the `app` object in `main.py`.

Set these environment variables in the Vercel project:

```env
DATABASE_URL=your-postgresql-connection-string
API_KEY=your-api-key
```

For Neon on Vercel, use the pooled PostgreSQL connection string. The API opens a database connection for each request and closes it when the request finishes.

Swagger UI, ReDoc, and the OpenAPI schema are disabled automatically when `VERCEL_ENV=production`.

## Project structure

```text
hoshikotoba-api/
├── main.py
├── model.py
├── requirements.txt
├── LICENSE
└── README.md
```

- `main.py` contains the FastAPI application, authentication, and endpoints.
- `model.py` contains the Pydantic request models and validation rules.

## License

This project is available under the [MIT License](LICENSE).
