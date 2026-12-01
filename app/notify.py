"""Send a lead summary to Slack (webhook) and/or email (SMTP).

Configuration is read from environment variables, so no secrets live in the code:
  SLACK_WEBHOOK_URL            Slack incoming-webhook URL (optional)
  SMTP_HOST, SMTP_PORT         SMTP server (optional, port defaults to 587)
  SMTP_USER, SMTP_PASSWORD     SMTP login (optional)
  SMTP_FROM, SMTP_TO           sender and recipient addresses (optional)

If nothing is configured, the summary is printed to the console instead.
"""

import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage


def build_summary(lead: dict, score: int, tier: str, reasons: list[str]) -> str:
    lines = [
        f"New lead: {lead.get('name', 'Unknown')} ({tier}, score {score}/100)",
        f"Email: {lead.get('email', '-')}",
        f"Company: {lead.get('company', '-')}",
        "",
        "Scoring:",
        *[f"  - {r}" for r in reasons],
        "",
        f"Need: {lead.get('need', '-')}",
    ]
    return "\n".join(lines)


def send_slack(text: str, webhook_url: str) -> None:
    data = json.dumps({"text": text}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        resp.read()


def send_email(subject: str, text: str) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.environ["SMTP_FROM"]
    msg["To"] = os.environ["SMTP_TO"]
    msg.set_content(text)
    with smtplib.SMTP(host, port, timeout=10) as smtp:
        smtp.starttls()
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        smtp.send_message(msg)


def notify(lead: dict, score: int, tier: str, reasons: list[str]) -> list[str]:
    """Send the summary through every configured channel. Returns the channels used."""
    text = build_summary(lead, score, tier, reasons)
    used = []

    webhook = os.environ.get("SLACK_WEBHOOK_URL")
    if webhook:
        send_slack(text, webhook)
        used.append("slack")

    if os.environ.get("SMTP_HOST") and os.environ.get("SMTP_TO"):
        send_email(f"[{tier}] New lead: {lead.get('name', 'Unknown')}", text)
        used.append("email")

    if not used:
        print(text)
        used.append("console")
    return used
