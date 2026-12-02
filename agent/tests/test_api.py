import json
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from app.config import settings
from app.main import app, chat_limiter, contact_limiter


@pytest.fixture(autouse=True)
def reset_state(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    chat_limiter.reset()
    contact_limiter.reset()
    monkeypatch.setattr(settings, "mistral_api_key", "")
    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "mail_to", "")
    monkeypatch.setattr(settings, "inquiry_log_path", tmp_path / "inquiries.jsonl")


client = TestClient(app)


def test_health_reports_mock_mode_without_key() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["mode"] == "mock"
    assert body["smtp_configured"] is False


def test_chat_faq_statik() -> None:
    res = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "Macht ihr Statik und Tragwerksplanung?"}]},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "mock"
    assert "Tragwerksplaner" in body["reply"]
    assert body["contact_draft"] is None


def test_chat_prepares_contact_draft_on_inquiry_intent() -> None:
    res = client.post(
        "/api/chat",
        json={
            "messages": [
                {
                    "role": "user",
                    "content": "Ich möchte ein Einfamilienhaus in Wildeshausen bauen und brauche eine Energieberatung – bitte um Rückruf.",
                }
            ]
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["contact_draft"] is not None
    assert body["contact_draft"]["leistung"] == "Energieberatung & KfW-Förderung"
    assert body["contact_draft"]["ort"] == "Wildeshausen"


def test_contact_requires_phone_or_email() -> None:
    res = client.post(
        "/api/contact",
        json={
            "name": "Max Mustermann",
            "telefon": "",
            "email": "",
            "leistung": "Bauplanung",
            "ort": "Dötlingen",
            "nachricht": "Neubau Einfamilienhaus geplant.",
            "datenschutz_ok": True,
            "website": "",
        },
    )
    assert res.status_code == 422


def test_contact_writes_local_inquiry_log() -> None:
    res = client.post(
        "/api/contact",
        json={
            "name": "Erika Musterfrau",
            "telefon": "04432 123456",
            "email": "",
            "leistung": "Statik & Tragwerksplanung",
            "ort": "Dötlingen",
            "nachricht": "Anbau an Bestandsgebäude, Statik benötigt.",
            "datenschutz_ok": True,
            "website": "",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["delivery"] == "log"
    assert body["inquiry_id"].startswith("ipb-")

    lines = settings.inquiry_log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    saved = json.loads(lines[0])
    assert saved["name"] == "Erika Musterfrau"
    assert saved["leistung"] == "Statik & Tragwerksplanung"


def test_contact_honeypot_silently_ignores_bot() -> None:
    res = client.post(
        "/api/contact",
        json={
            "name": "Bot",
            "telefon": "12345",
            "email": "",
            "leistung": "Bauplanung",
            "ort": "",
            "nachricht": "Spam message here",
            "datenschutz_ok": True,
            "website": "https://spam.example",
        },
    )
    assert res.status_code == 200
    assert res.json()["inquiry_id"] == "ignored"
    assert not settings.inquiry_log_path.exists()


def test_mistral_tool_call_path(monkeypatch: pytest.MonkeyPatch) -> None:
    import httpx

    class DummyResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {
                "choices": [
                    {
                        "message": {
                            "content": "Ich habe Ihr Anliegen für Jens Bakenhus vorbereitet.",
                            "tool_calls": [
                                {
                                    "function": {
                                        "name": "prepare_contact_request",
                                        "arguments": json.dumps(
                                            {
                                                "leistung": "Bauantrag",
                                                "ort": "Dötlingen",
                                                "zusammenfassung": "Bauantrag für Einfamilienhaus in Dötlingen.",
                                            }
                                        ),
                                    }
                                }
                            ],
                        }
                    }
                ]
            }

    async def fake_post(self, url, headers=None, json=None):
        assert url.endswith("/chat/completions")
        assert headers["Authorization"] == "Bearer test-key"
        return DummyResponse()

    monkeypatch.setattr(settings, "mistral_api_key", "test-key")
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)

    res = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "Ich brauche einen Bauantrag in Dötlingen."}]},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "mistral"
    assert body["contact_draft"]["leistung"] == "Bauantrag"
    assert body["contact_draft"]["ort"] == "Dötlingen"
