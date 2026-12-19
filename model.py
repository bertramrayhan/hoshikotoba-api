from pydantic import BaseModel


class WordCreate(BaseModel):
    word: str
    reading: str | None = None
    meaning: str
    chapter: int
    is_target: bool = False
    note: str | None = None
    
class WordUpdate(BaseModel):
    word: str | None = None
    reading: str | None = None
    meaning: str | None = None
    chapter: int | None = None
    is_target: bool | None = None
    note: str | None = None