"""Sends the reset code by Gmail. Without Gmail settings, or for test addresses, it is only logged."""
import logging
import os
import smtplib
from email.message import EmailMessage

logger = logging.getLogger("uvicorn.error")


def send_reset_code(to: str, code: str):
    sender = os.getenv("SMTP_EMAIL")
    password = os.getenv("SMTP_APP_PASSWORD")
    if not sender or not password or to.endswith("@example.com"):
        logger.info("MOCK EMAIL to %s: your reset code is %s", to, code)
        return
    message = EmailMessage()
    message["Subject"] = "Your IntelliDesk AI reset code"
    message["From"] = sender
    message["To"] = to
    message.set_content(f"Your reset code is: {code}\nIt works once and expires in 30 minutes.")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
        server.login(sender, password)
        server.send_message(message)
