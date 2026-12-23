from fastapi import FastAPI, Depends
from backend.database import engine, Base, get_db
from backend import models
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Moltimedia",
    description="College Photography Management and Distribution Platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to Moltimedia API!"}

@app.get("/test-db")
def test_database(db: Session = Depends(get_db)):
    return {"message": "Database connection successful!"}

@app.get("/students")
def get_students(db: Session = Depends(get_db)):
    students = db.query(models.Student).all()
    return students

@app.get("/health")
def health_check():
    return {"status": "healthy"}