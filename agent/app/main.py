import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .llm import LLMUpstreamError, generate_chat_reply
from .mailer import deliver_contact_request
from .models import (
    ChatRequest,
    ChatResponse,
    ContactRequest,
    ContactResponse,
    HealthResponse,
)
from .ratelimit import SlidingWindowRateLimiter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="IPB Bakenhus Agent API",
    version="0.1.0",
    description="Separater FAQ- und Kontakt-Service für ipb-home.de (Mistral EU + Mock-Fallback).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

chat_limiter = SlidingWindowRateLimiter(
    max_requests=settings.rate_limit_chat_max,
    window_seconds=settings.rate_limit_window_seconds,
)
contact_limiter = SlidingWindowRateLimiter(
    max_requests=settings.rate_limit_contact_max,
    window_seconds=settings.rate_limit_window_seconds,
)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        mode="mistral" if settings.has_mistral_key else "mock",
        model=settings.mistral_model if settings.has_mistral_key else "mock-local",
        smtp_configured=settings.has_smtp_config,
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    ip = _client_ip(request)
    if not chat_limiter.allow(ip):
        raise HTTPException(
            status_code=429,
            detail=(
                "Es wurden zu viele Anfragen in kurzer Zeit gestellt. "
                "Bitte versuchen Sie es später erneut oder rufen Sie uns unter "
                "+49 44 32 / 9 88 91 – 40 an."
            ),
        )

    try:
        return await generate_chat_reply(payload.messages)
    except LLMUpstreamError as exc:
        raise HTTPException(
            status_code=502,
            detail=(
                f"{exc} Bitte nutzen Sie direkt das Kontaktformular oder rufen Sie "
                "unter +49 44 32 / 9 88 91 – 40 an."
            ),
        ) from exc


@app.post("/api/contact", response_model=ContactResponse)
async def contact(payload: ContactRequest, request: Request) -> ContactResponse:
    # Stiller Honeypot gegen einfache Spam-Bots
    if payload.website:
        return ContactResponse(
            ok=True,
            inquiry_id="ignored",
            delivery="log",
            message="Vielen Dank. Ihre Anfrage wurde aufgenommen.",
        )

    if not payload.telefon and not payload.email:
        raise HTTPException(
            status_code=422,
            detail="Bitte geben Sie mindestens eine Telefonnummer oder eine E-Mail-Adresse an.",
        )

    ip = _client_ip(request)
    if not contact_limiter.allow(ip):
        raise HTTPException(
            status_code=429,
            detail=(
                "Es wurden bereits mehrere Anfragen über diese Verbindung gesendet. "
                "Bitte rufen Sie uns bei Rückfragen direkt unter +49 44 32 / 9 88 91 – 40 an."
            ),
        )

    try:
        inquiry_id, delivery = await deliver_contact_request(payload)
    except Exception as exc:
        logger.exception("Fehler beim Übermitteln der Kontaktanfrage.")
        raise HTTPException(
            status_code=502,
            detail=(
                "Ihre Anfrage konnte technisch gerade nicht übermittelt werden. "
                "Bitte rufen Sie uns direkt unter +49 44 32 / 9 88 91 – 40 an."
            ),
        ) from exc

    return ContactResponse(
        ok=True,
        inquiry_id=inquiry_id,
        delivery=delivery,
        message="Vielen Dank. Ihre Anfrage ist eingegangen – Jens Bakenhus meldet sich zeitnah bei Ihnen.",
    )
