from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from backend.database import engine, Base, get_db
from backend import models
from sqlalchemy.orm import Session 
from backend.schemas import AdminLogin, StudentCreate, EventCreate
from backend.auth import verify_password, create_access_token
import os
import uuid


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

@app.post("/events")
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db)
):
    # Check whether an event with this name already exists
    existing_event = db.query(models.Event).filter(
        models.Event.name == event.name
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=400,
            detail="Event with this name already exists"
        )

    # Create a new event
    db_event = models.Event(
        name=event.name,
        description=event.description,
        event_date=event.event_date
    )

    # Add event to database session
    db.add(db_event)

    # Save changes
    db.commit()

    # Refresh the object to get generated values
    db.refresh(db_event)

    return db_event

@app.post("/students")
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):
    # Check whether student already exists
    existing_student = db.query(models.Student).filter(
        models.Student.roll_number == student.roll_number
    ).first()

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Student already registered"
        )

    # Create student object
    db_student = models.Student(
        roll_number=student.roll_number,
        reference_photo=student.reference_photo
    )

    # Save student to database
    db.add(db_student)
    db.commit()
    db.refresh(db_student)

    return db_student

@app.post("/photos/upload")
def upload_photo(
    event_id: int = Form(...),
    photo: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Check whether the event exists
    event = db.query(models.Event).filter(
        models.Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    # Check file extension
    allowed_extensions = {".jpg", ".jpeg", ".png"}

    file_extension = os.path.splitext(photo.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are allowed"
        )

    # Generate a unique filename
    filename = f"{uuid.uuid4()}{file_extension}"

    ## Create a folder using the event name
    event_folder = event.name.replace(" ", "_")

    upload_dir = os.path.join(
        "uploads",
        "events",
        event_folder
    )
    os.makedirs(upload_dir, exist_ok=True)


    # Save image
    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as image_file:
        image_file.write(photo.file.read())

    # Create database record
    db_photo = models.Photo(
        event_id=event_id,
        file_path=file_path
    )

    db.add(db_photo)
    db.commit()
    db.refresh(db_photo)

    return {
        "message": "Photo uploaded successfully",
        "photo_id": db_photo.id,
        "event_id": db_photo.event_id,
        "file_path": db_photo.file_path
    }