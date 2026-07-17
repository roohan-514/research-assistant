import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from config.settings import Settings

logger = logging.getLogger(__name__)


class EmailNotifier:
    def __init__(self):
        settings = Settings()
        self.enabled = settings.notifications.email_enabled
        self.smtp_host = settings.notifications.smtp_host
        self.smtp_port = settings.notifications.smtp_port
        self.smtp_user = settings.notifications.smtp_user
        self.smtp_pass = settings.notifications.smtp_pass
        self.from_addr = settings.notifications.email_from

    def send(self, subject: str, body: str, recipients: List[str]):
        if not self.enabled or not recipients:
            logger.info("Email notifications disabled or no recipients")
            return
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.from_addr
        msg["To"] = ", ".join(recipients)
        msg.attach(MIMEText(body, "plain"))
        msg.attach(MIMEText(self._html_body(body), "html"))
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_pass)
                server.sendmail(self.from_addr, recipients, msg.as_string())
            logger.info(f"Email sent to {recipients}")
        except Exception as e:
            logger.error(f"Failed to send email: {e}")

    def _html_body(self, text: str) -> str:
        html = text.replace("\n", "<br>")
        return f"<html><body>{html}</body></html>"
