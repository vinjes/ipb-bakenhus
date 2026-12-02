from typing import Literal
from pydantic import BaseModel, Field, field_validator


LEISTUNGEN = (
    "3D-Entwürfe & Visualisierung",
    "Bauplanung",
    "Statik & Tragwerksplanung",
    "Bauantrag",
    "Energieberatung & KfW-Förderung",
    "Allgemeine Beratung / Alles aus einer Hand",
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=1500)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Nachricht darf nicht leer sein.")
        return cleaned


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=20)


class ContactDraft(BaseModel):
    leistung: str = Field(
        default="Allgemeine Beratung / Alles aus einer Hand",
        max_length=120,
    )
    ort: str = Field(default="", max_length=120)
    zusammenfassung: str = Field(..., min_length=5, max_length=1000)


class ChatResponse(BaseModel):
    reply: str
    contact_draft: ContactDraft | None = None
    mode: Literal["mistral", "mock"]


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    telefon: str = Field(default="", max_length=60)
    email: str = Field(default="", max_length=160)
    leistung: str = Field(
        default="Allgemeine Beratung / Alles aus einer Hand",
        max_length=120,
    )
    ort: str = Field(default="", max_length=120)
    nachricht: str = Field(..., min_length=5, max_length=2000)
    datenschutz_ok: bool = Field(...)
    # Unsichtbares Honeypot-Feld gegen einfache Bots (muss leer bleiben)
    website: str = Field(default="", max_length=200)

    @field_validator("name", "telefon", "email", "leistung", "ort", "nachricht")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("datenschutz_ok")
    @classmethod
    def must_accept_privacy(cls, value: bool) -> bool:
        if not value:
            raise ValueError(
                "Bitte bestätigen Sie den Hinweis zur Datenverarbeitung."
            )
        return value


class ContactResponse(BaseModel):
    ok: bool
    inquiry_id: str
    delivery: Literal["smtp", "log"]
    message: str


class HealthResponse(BaseModel):
    status: Literal["ok"]
    mode: Literal["mistral", "mock"]
    model: str
    smtp_configured: bool
