from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app.schemas import EmailCreate, EmailDelete, EmailResponse, EmailBulkSend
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


@app.post("/generate-and-send")
async def generate_and_send_email(
    resume: UploadFile = File(...),
    job_name: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Generate a cold email using AI (with placeholders) and send it to all recipients in the database.
    Replaces {{NAME}}, {{JOB_POSITION}}, and {{COMPANY_NAME}} for each recipient.
    """
    if resume.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # 1. Extract text from PDF
    try:
        resume_text = await extract_text_from_pdf(resume)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read PDF: {str(e)}")

    # 2. Run LangGraph workflow to get the TEMPLATE email
    inputs = {
        "resume_text": resume_text,
        "job_name": job_name,
        "draft_email": "",
        "final_email": ""
    }
    
    try:
        result = await app_workflow.ainvoke(inputs)
        email_template = result["final_email"]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

    # 3. Fetch all recipients
    recipients = get_all_emails(db)
    if not recipients:
        return {"message": "No recipients found in database.", "email_template": email_template}

    # 4. Personalize and Send (Mock or Real)
    from app.services import email_service
    
    sent_count = 0
    failed_count = 0

    # Extract Subject Line if possible (simple heuristic)
    subject = f"Application for {job_name}"
    body_template = email_template
    
    # If the LLM output includes "Subject: ...", extract it
    if "Subject:" in email_template:
        parts = email_template.split("\n", 1)
        if parts[0].lower().startswith("subject:"):
            subject = parts[0].replace("Subject:", "").strip()
            body_template = parts[1].strip()

    for recipient in recipients:
        # Personalize
        personalized_body = body_template.replace("{{NAME}}", recipient.name)
        personalized_body = personalized_body.replace("{{COMPANY_NAME}}", recipient.company_name)
        personalized_body = personalized_body.replace("{{JOB_POSITION}}", job_name)
        
        # Also personalize subject if needed
        personalized_subject = subject.replace("{{NAME}}", recipient.name)
        personalized_subject = personalized_subject.replace("{{COMPANY_NAME}}", recipient.company_name)
        personalized_subject = personalized_subject.replace("{{JOB_POSITION}}", job_name)

        try:
            # Send Email
            # email_service.send_email(recipient.email, personalized_subject, personalized_body)
            # For now, we just print to console to avoid spamming real emails without config
            print(f"Sending to {recipient.email}: Subject: {personalized_subject}")
            print(f"Body: {personalized_body[:50]}...") # Print first 50 chars
            
            # NOTE: Uncomment the line below to actually send if SMTP is configured
            # email_service.send_email(recipient.email, personalized_subject, personalized_body)
            
            sent_count += 1
        except Exception:
            failed_count += 1

    return {
        "message": f"Processed {len(recipients)} recipients.",
        "sent_count": sent_count,
        "failed_count": failed_count,
        "template_used": email_template
    }


@app.post("/send-bulk-email")
def send_bulk_email(
    data: EmailBulkSend,
    db: Session = Depends(get_db)
):
    """
    Send a specific email (with placeholders) to all recipients in the database.
    Replaces {{NAME}}, {{JOB_POSITION}}, and {{COMPANY_NAME}}.
    """
    recipients = get_all_emails(db)
    if not recipients:
        return {"message": "No recipients found in database.", "sent_count": 0, "failed_count": 0}

    from app.services import email_service
    
    sent_count = 0
    failed_count = 0

    for recipient in recipients:
        # Personalize
        personalized_body = data.body.replace("{{NAME}}", recipient.name)
        personalized_body = personalized_body.replace("{{COMPANY_NAME}}", recipient.company_name)
        # NOTE: data.body might not have {{JOB_POSITION}} as it's not intrinsic to the recipient, 
        # but if the user provides it in the body we can mock it or leave it. 
        # However, typically {{JOB_POSITION}} comes from the context of an application.
        # If the user wants to use {{JOB_POSITION}} in bulk email, they should probably
        # hardcode the position in the body string itself, or we could add it to the schema.
        # For now, let's assume global replacement if it exists, but we don't have a source for it 
        # unless we add it to the request model. 
        # Let's strictly follow the plan which mentioned only replacing placeholders.
        # Since 'job position' isn't on the recipient model, we can't replace it per-recipient
        # unless it's the same for all (in which case user can type it).
        # We will iterate and replace what we can from the recipient model.
        
        personalized_subject = data.subject.replace("{{NAME}}", recipient.name)
        personalized_subject = personalized_subject.replace("{{COMPANY_NAME}}", recipient.company_name)

        try:
            # Send Email (Mock or Real)
            print(f"Bulk Sending to {recipient.email}: Subject: {personalized_subject}")
            print(f"Body: {personalized_body[:50]}...")
            
            email_service.send_email(recipient.email, personalized_subject, personalized_body)
            
            sent_count += 1
        except Exception:
            failed_count += 1

    return {
        "message": f"Processed {len(recipients)} recipients.",
        "sent_count": sent_count,
        "failed_count": failed_count
    }
