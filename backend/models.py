from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from backend.database import Base
from sqlalchemy.sql import func


class Student(Base):
    __tablename__ = "students"

    roll_number = Column(Integer, primary_key=True, index=True)
    reference_photo = Column(String, nullable=False)


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    event_date = Column(Date, nullable=False)


class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    file_path = Column(String, nullable=False)
    thumbnail_path = Column(String, nullable=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

class PhotoStudent(Base):
    __tablename__ = "photo_students"

    photo_id = Column(Integer, ForeignKey("photos.id"), primary_key=True)
    roll_number = Column(Integer, ForeignKey("students.roll_number"), primary_key=True)