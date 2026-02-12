import os
from typing import TypedDict, Annotated

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

# Load env variables (expected: GOOGLE_API_KEY)
load_dotenv()


class GraphState(TypedDict):
    """Simple state for the email generation workflow."""
    resume_text: str
    job_name: str
    draft_email: str
    final_email: str


def draft_node(state: GraphState):
    """Task 1: Draft an initial cold email based on resume and job."""
    # Initialize Gemini model
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)
    
    resume_text = state["resume_text"]
    job_name = state["job_name"]

    prompt = f"""
    You are an expert career coach and cold email specialist.
    Analysis the following resume and write a compelling cold email for the job position: "{job_name}".
    
    RESUME TEXT:
    {resume_text}
    
    The email must:
    1. Be professional yet engaging.
    2. Highlight relevant skills from the resume that match the job title.
    3. Keep it concise (under 200 words).
    4. Have a subject line.
    5. IMPORTANT: Use the following placeholders exactly as written where appropriate:
       - {{{{NAME}}}} for the recipient's name
       - {{{{JOB_POSITION}}}} for the job position
       - {{{{COMPANY_NAME}}}} for the company name
    
    Output ONLY the email body (including Subject line).
    """

    response = llm.invoke(prompt)
    return {"draft_email": response.content}


def refine_node(state: GraphState):
    """Task 2: Refine the email to make it perfect."""
    # Initialize Gemini model
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)

    draft = state["draft_email"]
    job_name = state["job_name"]

    prompt = f"""
    Critique and refine the following draft email for a "{job_name}" position.
    
    DRAFT EMAIL:
    {draft}
    
    Improve it by:
    1. Making the opening hook stronger.
    2. Ensuring the tone is confident but polite.
    3. Removing any fluff.
    4. CRITICAL: Ensure the placeholders {{{{NAME}}}}, {{{{JOB_POSITION}}}}, and {{{{COMPANY_NAME}}}} are PRESERVED exactly as is. Do not replace them with fictional data.
    
    Output ONLY the final polished email.
    """

    response = llm.invoke(prompt)
    return {"final_email": response.content}


# Build the graph
workflow = StateGraph(GraphState)

# Add nodes
workflow.add_node("draft", draft_node)
workflow.add_node("refine", refine_node)

# Set entry point
workflow.set_entry_point("draft")

# Add edges: Draft -> Refine -> END
workflow.add_edge("draft", "refine")
workflow.add_edge("refine", END)

# Compile
app_workflow = workflow.compile()
