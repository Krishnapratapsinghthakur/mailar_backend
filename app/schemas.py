from datetime import datetime
from pydantic import BaseModel, EmailStr


class EmailCreate(BaseModel):
    """Request body for adding a new email."""
    email: str
    name: str
    company_name: str


class EmailResponse(BaseModel):
    """Response model after creating an email record."""
    id: int
    email: str
    name: str
    company_name: str
    created_at: datetime

    class Config:
        from_attributes = True


class EmailDelete(BaseModel):
    """Request body for deleting an email record."""
    email: str


class EmailBulkSend(BaseModel):
    """Request body for sending a specific email to all recipients."""
    subject: str
    body: str
