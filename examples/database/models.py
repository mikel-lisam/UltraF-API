from ultraf.models import BaseModel, Field


class NoteCreate(BaseModel):
    title: str = Field(...)
    body: str = ""

class Note(NoteCreate):
    id: int | None = None
