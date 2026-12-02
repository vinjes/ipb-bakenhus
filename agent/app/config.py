from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


AGENT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=AGENT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Mistral API (EU-Hosting). Wenn leer -> Mock-Fallback.
    mistral_api_key: str = ""
    mistral_model: str = "mistral-small-latest"
    mistral_api_base: str = "https://api.mistral.ai/v1"
    mistral_timeout_seconds: float = 25.0

    # CORS
    cors_origins: str = (
        "http://localhost:4321,http://127.0.0.1:4321,"
        "https://ipb-home.de,https://www.ipb-home.de"
    )

    # Limits
    rate_limit_chat_max: int = 20
    rate_limit_contact_max: int = 5
    rate_limit_window_seconds: int = 3600
    max_history_messages: int = 12

    # E-Mail (optional; ohne SMTP_HOST/MAIL_TO wird lokal protokolliert)
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_starttls: bool = True
    mail_from: str = "assistent@ipb-home.de"
    mail_to: str = ""

    # Lokale Dateien
    knowledge_path: Path = AGENT_ROOT / "knowledge.md"
    inquiry_log_path: Path = AGENT_ROOT / "data" / "inquiries.jsonl"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def has_mistral_key(self) -> bool:
        return bool(self.mistral_api_key.strip())

    @property
    def has_smtp_config(self) -> bool:
        return bool(self.smtp_host.strip() and self.mail_to.strip())


settings = Settings()
