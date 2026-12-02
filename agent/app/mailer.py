import asyncio
from datetime import datetime, timezone
from email.message import EmailMessage
import json
import logging
import smtplib
from typing import Literal
from uuid import uuid4

from .config import Settings, settings
from .models import ContactRequest

logger = logging.getLogger(__name__)


def _send_smtp_sync(inquiry_id: str, payload: ContactRequest, cfg: Settings) -> None:
    msg = EmailMessage()
    msg["Subject"] = f"[IPB Website] Neue Anfrage: {payload.leistung}"
    msg["From"] = cfg.mail_from
    msg["To"] = cfg.mail_to
    if payload.email:
        msg["Reply-To"] = payload.email

    lines = [
        "Neue Kontaktanfrage über den Website-Assistenten",
        f"Anfrage-ID: {inquiry_id}",
        f"Zeitpunkt (UTC): {datetime.now(timezone.utc).isoformat()}",
        "",
        f"Name:      {payload.name}",
        f"Telefon:   {payload.telefon or '–'}",
        f"E-Mail:    {payload.email or '–'}",
        f"Leistung:  {payload.leistung}",
        f"Bauort:    {payload.ort or '–'}",
        "",
        "Nachricht / Zusammenfassung:",
        payload.nachricht,
    ]
    msg.set_content("\n".join(lines), subtype="plain", charset="utf-8")

    with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=15) as server:
        if cfg.smtp_starttls:
            server.starttls()
        if cfg.smtp_user:
            server.login(cfg.smtp_user, cfg.smtp_password)
        server.send_message(msg)


def _write_local_log(inquiry_id: str, payload: ContactRequest, cfg: Settings) -> None:
    log_path = cfg.inquiry_log_path
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "inquiry_id": inquiry_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "name": payload.name,
        "telefon": payload.telefon,
        "email": payload.email,
        "leistung": payload.leistung,
        "ort": payload.ort,
        "nachricht": payload.nachricht,
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


async def deliver_contact_request(
    payload: ContactRequest,
    cfg: Settings | None = None,
) -> tuple[str, Literal["smtp", "log"]]:
    active_cfg = cfg or settings
    inquiry_id = f"ipb-{uuid4().hex[:10]}"

    if active_cfg.has_smtp_config:
        await asyncio.to_thread(_send_smtp_sync, inquiry_id, payload, active_cfg)
        logger.info("Kontaktanfrage %s per SMTP versendet.", inquiry_id)
        return inquiry_id, "smtp"

    await asyncio.to_thread(_write_local_log, inquiry_id, payload, active_cfg)
    logger.info(
        "Kontaktanfrage %s lokal protokolliert (%s).",
        inquiry_id,
        active_cfg.inquiry_log_path,
    )
    return inquiry_id, "log"
