# Lead Qualification Bot

A short web form that asks a few questions, scores the lead from 0 to 100, and sends a summary to Slack or email. Leads are tiered HOT, WARM, or COLD so the sales team knows who to call first.

## What it does

1. Visitor fills in a short form: name, email, company, role, company size, budget, timeline, and a description of the need.
2. Rules score the answers (budget, timeline, decision-maker, company size, and how specific the need is).
3. The lead gets a tier: **HOT** (70+), **WARM** (40–69), or **COLD** (under 40).
4. A summary with the score and reasons goes to a Slack channel, an email inbox, or both.

The scoring rules are plain Python in `app/scoring.py`, so you can change the weights without touching the rest of the code.

## Stack

- Python, FastAPI, Pydantic
- Vanilla HTML/CSS/JS front end (no build step)
- Slack incoming webhooks and SMTP for notifications
- pytest for scoring rules and API tests

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload
# open http://127.0.0.1:8000
```

With no configuration, each submitted lead is printed to the console. To send to Slack or email, copy `.env.example` to `.env` and fill in the values you need.

## Run the tests

```bash
pytest
```

## Design notes

- **Rules before AI.** Scoring is deterministic, so the same answers always give the same score, and the reasons are visible to the sales team. An LLM could be added later for free-text need analysis, but it isn't needed to get a useful score.
- **Partial forms still work.** Unknown or missing answers score zero instead of raising an error.
- **No secrets in code.** Slack and SMTP credentials are read from environment variables.

## Possible extensions

- Save leads to a database or CRM (HubSpot, Google Sheets)
- Use an LLM to summarize the free-text need into one line for the sales team
- Add a CAPTCHA or rate limit before going public
