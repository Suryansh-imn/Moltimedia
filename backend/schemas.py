from pydantic import BaseModel
from datetime import date

class EventCreate(BaseModel):
    name: str
    description: str | None = None
    event_date: date


class AdminLogin(BaseModel):
    username: str
    password: str

class StudentCreate(BaseModel):
    roll_number: int
    reference_photo: str