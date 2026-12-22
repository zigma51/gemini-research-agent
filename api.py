"""FastAPI service for the Streamlit research interface."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from researcher import DEMO_QUESTION, demo_research, run_research

load_dotenv()
app = FastAPI(title="Mini Research Agent", version="1.0.0")


class ResearchRequest(BaseModel):
    question: str = Field(default=DEMO_QUESTION, max_length=400)
    demo: bool = True


@app.get("/health")
def health():
    return {"status": "ok", "live_enabled": bool(os.getenv("GEMINI_API_KEY"))}


@app.post("/research")
def create_research(request: ResearchRequest):
    if request.demo:
        return demo_research()

    if not request.question.strip():
        raise HTTPException(status_code=422, detail="Enter a research question.")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Set GEMINI_API_KEY in the backend .env file and restart the API.",
        )

    try:
        model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        return run_research(request.question.strip(), api_key, model)
    except Exception as error:
        print(f"Research failed: {type(error).__name__}")
        raise HTTPException(
            status_code=502,
            detail="Research failed. Check Gemini model access, API key, quota, and network.",
        ) from None
