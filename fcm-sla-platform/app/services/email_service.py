import smtplib
from email.message import EmailMessage

from app.core.config import get_settings


class EmailService:
    def send(self, recipients: list[str], subject: str, body: str) -> tuple[str, str | None]:
        settings = get_settings()
        if not recipients:
            return "NO_RECIPIENTS", "No active email recipients are configured"
        if not settings.smtp_host or not settings.smtp_from_email:
            return "NOT_CONFIGURED", "SMTP_HOST and SMTP_FROM_EMAIL must be configured"
        message = EmailMessage()
        message["From"] = settings.smtp_from_email
        message["To"] = ", ".join(recipients)
        message["Subject"] = subject
        message.set_content(body)
        try:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as server:
                if settings.smtp_use_tls:
                    server.starttls()
                if settings.smtp_username and settings.smtp_password:
                    server.login(settings.smtp_username, settings.smtp_password)
                server.send_message(message)
            return "SENT", None
        except Exception as exc:
            return "FAILED", str(exc)
