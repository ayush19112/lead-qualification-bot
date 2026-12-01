"""Lead-qualification form bot: a short form, a lead score, and a summary sent to Slack or email."""

import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.notify import notify
from app.scoring import score_lead

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = FastAPI(title="Lead Qualification Bot")


class LeadForm(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=254)
    company: str = Field(default="", max_length=100)
    role: str = Field(default="")
    company_size: str = Field(default="")
    budget: str = Field(default="")
    timeline: str = Field(default="")
    need: str = Field(default="", max_length=1000)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/submit")
def submit(form: LeadForm):
    if not EMAIL_RE.match(form.email):
        raise HTTPException(status_code=422, detail="Please enter a valid email address.")

    answers = form.model_dump()
    result = score_lead(answers)
    channels = notify(answers, result.score, result.tier, result.reasons)

    return {
        "score": result.score,
        "tier": result.tier,
        "message": "Thanks! We'll be in touch soon." if result.tier != "COLD"
        else "Thanks for reaching out. We'll send you some resources.",
        "notified_via": channels,
    }
