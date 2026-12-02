import json
import logging
import re

import httpx

from .config import Settings, settings
from .models import ChatMessage, ChatResponse, ContactDraft, LEISTUNGEN
from .prompts import PREPARE_CONTACT_TOOL, build_system_prompt

logger = logging.getLogger(__name__)


class LLMUpstreamError(RuntimeError):
    """Wird ausgelöst, wenn der Mistral-Aufruf fehlschlägt."""


def _detect_leistung(text: str) -> str:
    lower = text.lower()
    if any(k in lower for k in ("3d", "visualisierung", "entwurf", "entwürf", "animation", "spazieren")):
        return "3D-Entwürfe & Visualisierung"
    if any(k in lower for k in ("statik", "tragwerk", "bauphysik", "berechnung")):
        return "Statik & Tragwerksplanung"
    if any(k in lower for k in ("energie", "kfw", "bafa", "förderung", "foerderung", "energiepass", "dämmung", "sanier")):
        return "Energieberatung & KfW-Förderung"
    if any(k in lower for k in ("bauantrag", "genehmigung", "antrag")):
        return "Bauantrag"
    if any(k in lower for k in ("bauplanung", "grundriss", "planen", "hausbau", "neubau", "anbau", "umbau")):
        return "Bauplanung"
    return "Allgemeine Beratung / Alles aus einer Hand"


def _extract_ort(text: str) -> str:
    match = re.search(
        r"\bin\s+([A-ZÄÖÜ][a-zäöüß-]+(?:\s+[A-ZÄÖÜ][a-zäöüß-]+)?)",
        text,
    )
    if match:
        candidate = match.group(1).strip()
        if candidate.lower() not in {"richtung", "etwa", "planung", "auftrag", "deutschland"}:
            return candidate
    return ""


def _mock_reply(messages: list[ChatMessage]) -> ChatResponse:
    """Regelbasierter Fallback ohne MISTRAL_API_KEY für lokale Entwicklung & Tests."""
    last_user = next((m.content for m in reversed(messages) if m.role == "user"), "")
    conversation_user_text = " ".join(m.content for m in messages if m.role == "user")
    lower = last_user.lower()

    inquiry_triggers = (
        "anfrage",
        "rückruf",
        "rueckruf",
        "termin",
        "angebot",
        "kontakt",
        "melden",
        "beraten lassen",
        "beratung wünschen",
        "ich möchte bauen",
        "wir möchten bauen",
        "wir wollen bauen",
        "ich plane",
        "wir planen",
        "ich brauche",
        "wir brauchen",
        "bauvorhaben",
    )
    wants_contact = any(t in lower for t in inquiry_triggers)

    if wants_contact:
        leistung = _detect_leistung(conversation_user_text)
        ort = _extract_ort(conversation_user_text)
        summary = last_user.strip()
        if len(summary) < 12:
            summary = f"Interesse an {leistung}."
        draft = ContactDraft(
            leistung=leistung,
            ort=ort,
            zusammenfassung=summary[:400],
        )
        return ChatResponse(
            reply=(
                "Gern bereite ich Ihre Anfrage für Jens Bakenhus vor. "
                "Prüfen Sie unten kurz die Zusammenfassung und ergänzen Sie Ihren Namen "
                "sowie Telefonnummer oder E-Mail – die Daten gehen dann direkt an IPB Bakenhus."
            ),
            contact_draft=draft,
            mode="mock",
        )

    if any(k in lower for k in ("preis", "kosten", "honorar", "wie teuer", "was kostet")):
        return ChatResponse(
            reply=(
                "Da jedes Bauvorhaben individuell ist, nennen wir hier keine pauschalen Preise. "
                "Für eine Einschätzung sprechen Sie am besten direkt mit Jens Bakenhus unter "
                "+49 44 32 / 9 88 91 – 40 oder starten hier eine kurze Kontaktanfrage."
            ),
            contact_draft=None,
            mode="mock",
        )

    if any(k in lower for k in ("3d", "visualisierung", "entwurf", "entwürf", "animation")):
        return ChatResponse(
            reply=(
                "Mit 3D-Entwürfen und Visualisierungen können Sie bereits vor Baubeginn am Bildschirm "
                "durch Ihr Haus spazieren. Formen, Farben und Materialien lassen sich so frühzeitig "
                "prüfen und anpassen. Möchten Sie dazu ein Gespräch mit Jens Bakenhus anfragen?"
            ),
            contact_draft=None,
            mode="mock",
        )

    if any(k in lower for k in ("statik", "tragwerk", "bauphysik")):
        return ChatResponse(
            reply=(
                "Jens Bakenhus ist eingetragener Tragwerksplaner und übernimmt statische Berechnungen "
                "sowie bauphysikalische Nachweise – für Bauherren, Architekten, Bauträger und Behörden. "
                "Wenn Sie ein konkretes Projekt haben, bereite ich gern direkt eine Anfrage vor."
            ),
            contact_draft=None,
            mode="mock",
        )

    if any(k in lower for k in ("energie", "kfw", "bafa", "förderung", "foerderung", "energiepass", "sanier")):
        return ChatResponse(
            reply=(
                "Als Vor-Ort-Energiesparberater und gelisteter Energieeffizienz-Experte für "
                "Förderprogramme des Bundes begleitet IPB Bakenhus Energieberatung nach BAFA/KfW "
                "sowie Energiepässe für Heizung, Dämmung und Fenster. Welche konkreten Förderungen "
                "zu Ihrem Haus passen, klärt Jens Bakenhus im persönlichen Gespräch."
            ),
            contact_draft=None,
            mode="mock",
        )

    if any(k in lower for k in ("bauantrag", "genehmigung")):
        return ChatResponse(
            reply=(
                "IPB Bakenhus übernimmt den kompletten Bauantrag für Sie – eingebunden in die gesamte "
                "Planung aus einer Hand. Beschreiben Sie mir gern kurz Ihr Vorhaben, dann bereite ich "
                "eine Anfrage für Jens Bakenhus vor."
            ),
            contact_draft=None,
            mode="mock",
        )

    if any(k in lower for k in ("bauplanung", "ablauf", "alles aus einer hand", "leistung", "angebot")):
        return ChatResponse(
            reply=(
                "Bei IPB Bakenhus bekommen Sie alles aus einer Hand mit einem festen Ansprechpartner: "
                "3D-Entwürfe & Visualisierung, Bauplanung, Statik & Tragwerksplanung, Bauantrag sowie "
                "Energieberatung & KfW-Förderung. Wofür interessieren Sie sich?"
            ),
            contact_draft=None,
            mode="mock",
        )

    if any(k in lower for k in ("wo ", "adresse", "anschrift", "standort", "telefon", "nummer", "jens", "wer ", "qualifikation")):
        return ChatResponse(
            reply=(
                "Die IPB Bakenhus GmbH sitzt im Schulweg 11 in 27801 Dötlingen/Neerstedt. "
                "Geschäftsführer Jens Bakenhus ist Bauingenieur, Beratender Ingenieur, "
                "Energiesparberater vor Ort und eingetragener Tragwerksplaner. "
                "Telefonisch erreichen Sie das Büro unter +49 44 32 / 9 88 91 – 40."
            ),
            contact_draft=None,
            mode="mock",
        )

    return ChatResponse(
        reply=(
            "Ich beantworte gern Fragen zu den Leistungen der IPB Bakenhus GmbH "
            "(3D-Entwürfe, Bauplanung, Statik, Bauantrag und Energieberatung) oder bereite direkt "
            "eine Kontaktanfrage für Jens Bakenhus vor. Worum geht es bei Ihrem Vorhaben?"
        ),
        contact_draft=None,
        mode="mock",
    )


def _parse_contact_draft(raw_args: str | dict) -> ContactDraft | None:
    try:
        data = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
        leistung = str(data.get("leistung", "")).strip()
        if leistung not in LEISTUNGEN:
            leistung = "Allgemeine Beratung / Alles aus einer Hand"
        ort = str(data.get("ort", "")).strip()
        zusammenfassung = str(data.get("zusammenfassung", "")).strip()
        if len(zusammenfassung) < 5:
            zusammenfassung = f"Anfrage zu {leistung}."
        return ContactDraft(
            leistung=leistung,
            ort=ort[:120],
            zusammenfassung=zusammenfassung[:1000],
        )
    except Exception:
        logger.warning("Konnte Tool-Argumente für contact_draft nicht parsen.", exc_info=True)
        return None


async def generate_chat_reply(
    messages: list[ChatMessage],
    cfg: Settings | None = None,
) -> ChatResponse:
    active_cfg = cfg or settings
    trimmed = messages[-active_cfg.max_history_messages :]

    if not active_cfg.has_mistral_key:
        return _mock_reply(trimmed)

    payload = {
        "model": active_cfg.mistral_model,
        "temperature": 0.2,
        "max_tokens": 500,
        "messages": [
            {"role": "system", "content": build_system_prompt()},
            *[{"role": m.role, "content": m.content} for m in trimmed],
        ],
        "tools": [PREPARE_CONTACT_TOOL],
        "tool_choice": "auto",
    }

    url = f"{active_cfg.mistral_api_base.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {active_cfg.mistral_api_key.strip()}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=active_cfg.mistral_timeout_seconds) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPError as exc:
        logger.error("Mistral-API-Fehler: %s", exc)
        raise LLMUpstreamError("Der Assistent ist momentan nicht erreichbar.") from exc

    choices = data.get("choices") or []
    if not choices:
        raise LLMUpstreamError("Leere Antwort vom Sprachmodell.")

    assistant_msg = choices[0].get("message") or {}
    text_reply = (assistant_msg.get("content") or "").strip()
    contact_draft: ContactDraft | None = None

    for tool_call in assistant_msg.get("tool_calls") or []:
        fn = tool_call.get("function") or {}
        if fn.get("name") == "prepare_contact_request":
            contact_draft = _parse_contact_draft(fn.get("arguments", "{}"))
            break

    if not text_reply and contact_draft is not None:
        text_reply = (
            "Ich habe Ihr Anliegen unten kurz zusammengefasst. Ergänzen Sie bitte noch "
            "Ihren Namen sowie Telefonnummer oder E-Mail, dann geht die Anfrage direkt an Jens Bakenhus."
        )
    elif not text_reply:
        text_reply = (
            "Entschuldigung, dazu konnte ich gerade keine Antwort erstellen. "
            "Rufen Sie uns gern direkt unter +49 44 32 / 9 88 91 – 40 an."
        )

    return ChatResponse(
        reply=text_reply,
        contact_draft=contact_draft,
        mode="mistral",
    )
