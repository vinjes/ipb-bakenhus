# IPB Bakenhus – Separater AI-Agent (FastAPI)

Eigenständiger Backend-Service für FAQ-Antworten und direkte Kontaktanfragen auf `ipb-home.de`.
Die statische Astro-Website bleibt unverändert statisch und spricht diesen Service über `PUBLIC_AGENT_API_URL` an.

## Funktionsweise

- **FAQ-Antworten (`POST /api/chat`):** Nutzt die Mistral API (EU-Hosting, z. B. `mistral-small-latest`) mit dem kuratierten Wissen aus `knowledge.md` und strikten Regeln gegen erfundene Angaben. Ohne `MISTRAL_API_KEY` läuft automatisch ein lokaler Mock-Fallback.
- **Kontaktanfrage (`POST /api/contact`, Hybrid-DSGVO-Ablauf):**
  1. Im Gespräch sammelt der Agent nur das fachliche Vorhaben (Leistung, Bauort, Zusammenfassung) und ruft das Tool `prepare_contact_request` auf.
  2. Das Frontend blendet eine vorbefüllte Anfragekarte ein. Name, Telefonnummer oder E-Mail gehen direkt an `/api/contact` und **nicht** an das Sprachmodell.
  3. `/api/contact` prüft Rate-Limit, Honeypot und Pflichtfelder und versendet per SMTP (oder schreibt ohne SMTP-Konfiguration lokal nach `data/inquiries.jsonl`).

## Lokal starten

```bash
cd agent
cp .env.example .env
# Optional: MISTRAL_API_KEY und SMTP-Daten in .env eintragen

uv run --extra dev uvicorn app.main:app --reload --port 8000
```

Health-Check: `http://127.0.0.1:8000/health`

## Tests ausführen

```bash
cd agent
uv run --extra dev pytest
```

## Produktivbetrieb (Beispiel)

1. Container bauen und auf eigener Subdomain (z. B. `https://api.ipb-home.de`) betreiben:
   ```bash
   docker build -t ipb-agent ./agent
   docker run -p 8000:8000 --env-file ./agent/.env ipb-agent
   ```
2. Beim Astro-Build die URL des Agent-Systems mitgeben:
   ```bash
   PUBLIC_AGENT_API_URL=https://api.ipb-home.de npm run build
   ```
