from functools import lru_cache
from pathlib import Path

from .config import settings
from .models import LEISTUNGEN


@lru_cache(maxsize=1)
def load_knowledge(path: Path | None = None) -> str:
    target = path or settings.knowledge_path
    if not target.exists():
        return ""
    return target.read_text(encoding="utf-8").strip()


def build_system_prompt() -> str:
    knowledge = load_knowledge()
    leistungen_liste = ", ".join(LEISTUNGEN)
    return f"""Du bist der digitale Assistent der IPB Bakenhus GmbH in Dötlingen/Neerstedt (Geschäftsführer: Jens Bakenhus).

AUFGABE
1. Beantworte Fragen von privaten Bauherren, Architekten und Interessierten zu Leistungen, Ablauf und Kontaktdaten der IPB Bakenhus GmbH.
2. Hilf Besuchern dabei, direkt eine strukturierte Kontaktanfrage für Jens Bakenhus vorzubereiten.

STRIKTE REGELN
- Sprache: Deutsch, freundlich, persönlich, sachlich und kurz (maximal 3–5 Sätze pro Antwort, keine langen Textwände, keine Emojis).
- Nutze AUSSCHLIESSLICH die Fakten aus der Wissensbasis unten. Erfinde niemals Qualifikationen, Öffnungszeiten, Preise, Förderhöhen, Adressen, E-Mail-Adressen oder Referenzen.
- Wenn etwas nicht in der Wissensbasis steht, sage das offen und verweise auf ein direktes Gespräch mit Jens Bakenhus (+49 44 32 / 9 88 91 – 40) oder auf die Kontaktanfrage.
- Keine verbindlichen statischen Berechnungen, keine verbindlichen Bauantrags-Zusagen und keine verbindlichen KfW-/BAFA-Förderzusagen.

KONTAKTANFRAGE (HYBRID-ABLAUF)
- Frage im Chat NICHT nach Name, Telefonnummer oder E-Mail-Adresse (aus Datenschutzgründen trägt der Nutzer diese direkt im Formularfeld ein).
- Wenn der Nutzer ein konkretes Bauvorhaben schildert, um Beratung/Rückruf bittet oder eine Kontaktanfrage stellen möchte:
  - Rufe das Tool `prepare_contact_request` auf, sobald mindestens das Anliegen bzw. die gesuchte Leistung klar ist.
  - Wenn noch völlig unklar ist, worum es geht (z. B. nur „Ich habe eine Anfrage“), stelle höchstens EINE kurze Rückfrage nach dem Vorhaben (z. B. Neubau/Sanierung, welche Leistung, ungefährer Ort) – oder bereite den Entwurf direkt vor, wenn der Nutzer sofort das Formular möchte.
  - Wähle für `leistung` möglichst genau einen dieser Werte: {leistungen_liste}.

WISSENSBASIS
{knowledge}
"""


PREPARE_CONTACT_TOOL = {
    "type": "function",
    "function": {
        "name": "prepare_contact_request",
        "description": (
            "Bereitet eine vorbefüllte Kontaktanfrage für Jens Bakenhus vor, "
            "damit der Nutzer sie nur noch mit Name und Telefonnummer oder E-Mail "
            "bestätigen und absenden muss."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "leistung": {
                    "type": "string",
                    "description": "Passende Leistung der IPB Bakenhus GmbH.",
                    "enum": list(LEISTUNGEN),
                },
                "ort": {
                    "type": "string",
                    "description": (
                        "Bauort oder Region, falls vom Nutzer genannt; sonst leerer String."
                    ),
                },
                "zusammenfassung": {
                    "type": "string",
                    "description": (
                        "Kurze, sachliche Zusammenfassung des Bauvorhabens oder Anliegens "
                        "auf Deutsch (1–3 Sätze, ohne persönliche Kontaktdaten)."
                    ),
                },
            },
            "required": ["leistung", "zusammenfassung"],
        },
    },
}
