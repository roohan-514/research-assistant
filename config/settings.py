import os
import yaml
from typing import Dict, List, Optional
from pydantic_settings import BaseSettings


class NotificationSettings(BaseSettings):
    email_enabled: bool = False
    email_from: str = "research@assistant.ai"
    email_recipients: List[str] = []
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    slack_webhook: str = ""
    discord_webhook: str = ""


class Settings(BaseSettings):
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    scholar_api_key: str = os.getenv("SCHOLAR_API_KEY", "")
    topics_file: str = "config/topics.yaml"
    notifications: NotificationSettings = NotificationSettings()
    vector_db_path: str = "./chroma_db"
    sqlite_db_path: str = "./research.db"
    reports_output_dir: str = "./reports"
    log_level: str = "INFO"

    @property
    def topics(self) -> List[Dict]:
        if not os.path.exists(self.topics_file):
            return []
        with open(self.topics_file, "r") as f:
            data = yaml.safe_load(f)
        return data.get("topics", [])

    class Config:
        env_file = ".env"
        extra = "ignore"
