from fastapi import FastAPI, Depends, HTTPException
from backend.database import engine, Base, get_db
from backend import models
from sqlalchemy.orm import Session 
from backend.schemas import AdminLogin
from backend.auth import verify_password, create_access_token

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

@app.post("/login")
def admin_login(
    credentials: AdminLogin,
    db: Session = Depends(get_db)
):
    # Find admin by username
    admin = db.query(models.Admin).filter(
        models.Admin.username == credentials.username
    ).first()

    # Check whether admin exists
    if not admin:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Verify password
    if not verify_password(
        credentials.password,
        admin.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Generate JWT token
    access_token = create_access_token({
        "sub": str(admin.id)
    })

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }