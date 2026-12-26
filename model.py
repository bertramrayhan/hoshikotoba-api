from pydantic import BaseModel, AfterValidator
from typing import Annotated


def validate_text(value: str):
    if not value.strip():
        raise ValueError("Field cannot be empty or whitespace")
    return value.strip()

def validate_optional_text(value: str | None):
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None

def validate_required_text(value: str | None):
    if value is None or not value.strip():
        raise ValueError("Field cannot be null or empty")
    return value.strip()

def validate_chapter(value: int | None):
    if value is None:
        raise ValueError("Field cannot be null")

    if value < 1 or value > 150:
        raise ValueError("Field cannot be less than 1 or more than 150")
    return value

def validate_is_target(value: bool | None):
    if value is None:
        raise ValueError("Field cannot be null")
    return value

class WordCreate(BaseModel):
    kanji: Annotated[str | None, AfterValidator(validate_optional_text)] = None
    word: Annotated[str, AfterValidator(validate_text)]
    reading: Annotated[str | None, AfterValidator(validate_optional_text)] = None
    meaning: Annotated[str, AfterValidator(validate_text)]
    chapter: Annotated[int, AfterValidator(validate_chapter)]
    is_target: bool = False
    note: Annotated[str | None, AfterValidator(validate_optional_text)] = None
    
class WordUpdate(BaseModel):
    kanji: Annotated[str | None, AfterValidator(validate_optional_text)] = None
    reading: Annotated[str | None, AfterValidator(validate_optional_text)] = None
    meaning: Annotated[str | None, AfterValidator(validate_required_text)] = None
    chapter: Annotated[int | None, AfterValidator(validate_chapter)] = None
    is_target: Annotated[bool | None, AfterValidator(validate_is_target)] = None
    note: Annotated[str | None, AfterValidator(validate_optional_text)] = None