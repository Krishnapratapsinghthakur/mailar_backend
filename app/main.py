from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app.schemas import EmailCreate, EmailDelete, EmailResponse
from app.crud import add_email, remove_email, get_all_emails
from app.utils import extract_text_from_pdf
from app.workflow import app_workflow


# ---------------------------------------------------------------------------
# Lifespan — create tables when the server starts
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    Base.metadata.create_all(bind=engine)
    yield


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Mailer Backend",
    description="A simple REST API to add and remove email records.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow all origins for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/emails", response_model=list[EmailResponse])
def list_emails(db: Session = Depends(get_db)):
    """Get all email records from the database."""
    return get_all_emails(db)


@app.post("/emails", response_model=EmailResponse, status_code=201)
def create_email(data: EmailCreate, db: Session = Depends(get_db)):
    """Add a new email record to the database."""
    return add_email(db, data)


@app.delete("/emails")
def delete_email(data: EmailDelete, db: Session = Depends(get_db)):
    """Remove an email record from the database."""
    remove_email(db, data.email)
    return {"detail": f"Email '{data.email}' has been removed successfully."}


@app.post("/generate-email")
async def generate_email(
    resume: UploadFile = File(...),
    job_name: str = Form(...)
):
    """
    Generate a cold email based on a resume PDF and a job name.
    """
    if resume.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # 1. Extract text from PDF
    try:
        resume_text = await extract_text_from_pdf(resume)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read PDF: {str(e)}")

    # 2. Run LangGraph workflow
    inputs = {
        "resume_text": resume_text,
        "job_name": job_name,
        "draft_email": "",
        "final_email": ""
    }
    
    try:
        result = await app_workflow.ainvoke(inputs)
        return {"email": result["final_email"]}
    except Exception as e:
        # In case of API errors (e.g. missing key), return 500
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
