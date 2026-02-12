from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Email
from app.schemas import EmailCreate


def add_email(db: Session, data: EmailCreate) -> Email:
    """Insert a new email record. Raises 400 if the email already exists."""
    existing = db.query(Email).filter(Email.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists.")

    new_email = Email(
        email=data.email,
        name=data.name,
        company_name=data.company_name,
    )
    db.add(new_email)
    db.commit()
    db.refresh(new_email)
    return new_email


def remove_email(db: Session, email: str) -> None:
    """Delete an email record by address. Raises 404 if not found."""
    record = db.query(Email).filter(Email.email == email).first()
    if not record:
        raise HTTPException(status_code=404, detail="Email not found.")

    db.delete(record)
    db.commit()


def get_all_emails(db: Session) -> list[Email]:
    """Return all email records."""
    return db.query(Email).all()
