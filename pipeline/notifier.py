import os
import smtplib
from email.message import EmailMessage


def send_approval_email(package: dict, video_path: str, uploaded_id: str | None = None) -> None:
    smtp_host = os.environ.get("SMTP_HOST")
    smtp_port_raw = os.environ.get("SMTP_PORT", "587")
    smtp_user = os.environ.get("SMTP_USER")
    smtp_pass = os.environ.get("SMTP_PASS")
    notify_to = os.environ.get("NOTIFY_EMAIL")

    if not all([smtp_host, smtp_user, smtp_pass, notify_to]):
        print("Email env vars not configured; skipping email.")
        return

    try:
        smtp_port = int(smtp_port_raw)
    except ValueError:
        smtp_port = 587

    msg = EmailMessage()
    msg["Subject"] = f"[YT Pipeline] {package.get('title', 'New Short')}"
    msg["From"] = smtp_user
    msg["To"] = notify_to

    status_line = (
        f"Uploaded Video ID: {uploaded_id} ([https://youtube.com/shorts/](https://youtube.com/shorts/){uploaded_id})"
        if uploaded_id
        else "Not uploaded (AUTO_UPLOAD is false)"
    )

    scenes_text = "\n".join(
        f"- [{i}] {s.get('caption', '')}: {s.get('narration', '')}"
        for i, s in enumerate(package.get("scenes", []), start=1)
    )

    msg.set_content(
        f"Status: {status_line}\n"
        f"Title: {package.get('title', '')}\n"
        f"Hook: {package.get('hook', '')}\n"
        f"Angle: {package.get('selected_angle', '')}\n"
        f"Tags: {', '.join(package.get('tags', []))}\n"
        f"Local Video Path: {video_path}\n\n"
        f"Scenes:\n{scenes_text}\n\n"
        f"Description:\n{package.get('description', '')}\n"
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
