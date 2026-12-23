from getpass import getpass

from backend.database import SessionLocal
from backend.models import Admin
from backend.auth import hash_password


db = SessionLocal()

try:
    username = input("Enter admin username: ")

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if password != confirm_password:
        raise ValueError("Passwords do not match.")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    existing_admin = db.query(Admin).filter(
        Admin.username == username
    ).first()

    if existing_admin:
        raise ValueError("Username already exists.")

    admin = Admin(
        username=username,
        password_hash=hash_password(password)
    )

    db.add(admin)
    db.commit()

    print(f"Admin '{username}' created successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()