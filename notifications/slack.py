import logging
from typing import List
import requests
from config.settings import Settings

logger = logging.getLogger(__name__)


class SlackNotifier:
    def __init__(self):
        settings = Settings()
        self.webhook_url = settings.notifications.slack_webhook
        self.enabled = bool(self.webhook_url)

    def send(self, subject: str, body: str, channels: List[str] = None):
        if not self.enabled:
            logger.info("Slack notifications disabled")
            return
        payload = {
            "text": f"*{subject}*\n\n{body[:3000]}",
            "mrkdwn": True,
        }
        if channels:
            for channel in channels:
                payload["channel"] = channel
                try:
                    resp = requests.post(self.webhook_url, json=payload, timeout=10)
                    resp.raise_for_status()
                    logger.info(f"Slack message sent to {channel}")
                except Exception as e:
                    logger.error(f"Failed to send Slack message to {channel}: {e}")
        else:
            try:
                resp = requests.post(self.webhook_url, json=payload, timeout=10)
                resp.raise_for_status()
                logger.info("Slack message sent")
            except Exception as e:
                logger.error(f"Failed to send Slack message: {e}")
