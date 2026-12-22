"""FastAPI service for the Streamlit research interface."""

import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from researcher import DEMO_QUESTION, demo_research_events, run_research_events

load_dotenv()
app = FastAPI(title="Mini Research Agent", version="1.0.0")
RESEARCH_ERROR = "Research failed. Check Gemini model access, API key, quota, and network."


class ResearchRequest(BaseModel):
    question: str = Field(default=DEMO_QUESTION, max_length=400)
    demo: bool = True


@app.get("/health")
def health():
    return {"status": "ok", "live_enabled": bool(os.getenv("GEMINI_API_KEY"))}


def research_events(request):
    """Validate the request before starting either research endpoint."""
    if request.demo:
        return demo_research_events()

    if not request.question.strip():
        raise HTTPException(status_code=422, detail="Enter a research question.")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Set GEMINI_API_KEY in the backend .env file and restart the API.",
        )
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    return run_research_events(request.question.strip(), api_key, model)


@app.post("/research")
def create_research(request: ResearchRequest):
    events = research_events(request)
    try:
        for event in events:
            if event["type"] == "result":
                return event["result"]
    except Exception as error:
        print(f"Research failed: {type(error).__name__}")
        raise HTTPException(status_code=502, detail=RESEARCH_ERROR) from None


@app.post("/research/stream")
def stream_research(request: ResearchRequest):
    events = research_events(request)

    def stream():
        try:
            for event in events:
                yield json.dumps(event) + "\n"
        except Exception as error:
            print(f"Research failed: {type(error).__name__}")
            yield json.dumps({"type": "error", "message": RESEARCH_ERROR}) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson")
