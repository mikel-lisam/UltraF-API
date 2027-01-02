from ultraf.models import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(..., description="Display name")
    email: str = Field(..., description="Email address")
    age: int = 18

class User(UserCreate):
    id: int | None = None
