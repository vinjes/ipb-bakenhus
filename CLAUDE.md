# IPB Bakenhus – Website-Relaunch

Projekt von **vinje** (Jesse & Vincent). Wir überarbeiten die Website der IPB Bakenhus GmbH.

- Aktuelle Seite: https://ipb-home.de/ (WordPress, Webdesign bisher von Wilken Digital)

## Kunde

IPB Bakenhus GmbH, Dötlingen/Neerstedt. Claim: „Hauskonzepte zum Wohlfühlen.“
Ansprechpartner: Jens Bakenhus (Geschäftsführer, Bauingenieur, Beratender Ingenieur, Energieberater, Tragwerksplaner).
Versprechen: ein fester Ansprechpartner vom Entwurf bis zur Planung.

Leistungen:
- Statik & Tragwerksplanung
- Bauantrag
- Entwürfe & 3D-Visualisierung
- Bauplanung
- Energieberatung & KfW-Förderung

Alte Seitenstruktur: Start, Leistungen (3 Unterseiten), Über uns, Kontakt, Impressum, Datenschutz.
Neue Seite (Kundenwunsch): alles auf einer Seite (Hero, Über uns, Leistungen untereinander, Formel, Kontakt). Nur Impressum und Datenschutz bleiben eigene Seiten.

## Design-Vorbild: zachmann-ing.de

Vom Kunden-Team gewählt. Übernehmen wollen wir die Haltung, nicht die Inhalte oder das Logo.

- Riesige, schlanke Groteskschrift (Zachmann: „Overused Grotesk“, Gewicht 400, Hero ca. 150px), keine Serifen.
- Viel Weißraum, ein dunkles Anthrazit für Text, genau eine kräftige Akzentfarbe (dort Rot #E20916). Für IPB: das Orange aus dem bestehenden Logo.
- Vollbild-Hero mit echtem Foto und kurzem Claim („Planen, was Bestand hat“).
- Kurze, selbstbewusste Sätze statt Leistungsprosa. Abschnitte: Haltung → Leistungen → Referenzen (Bildraster) → Über uns → Kontakt-CTA.
- Dezente Scroll-Animationen (bei `prefers-reduced-motion` aus).

Für IPB anders: Zielgruppe sind private Bauherren, also wärmer und näher. Jens Bakenhus als Person zeigen, Ablauf „alles aus einer Hand“ erklären.

## Arbeitsweise

- Sprache der Website und der Kommunikation: Deutsch.
- Inhalte (Texte, Kontaktdaten, Qualifikationen) nur von der bestehenden Seite oder vom Kunden übernehmen, nichts erfinden.
- Impressum und Datenschutz müssen erhalten bleiben.
- Akzentfarbe Orange `#E66010`. Formel q·ℓ²/8 ist Kundenwunsch (Startseite, `src/components/Formel.astro`).
- Gestaltungsregeln: `DESIGN_BRIEF.md` und `DESIGN_RUBRIC.md`. Vor dem Zeigen gegen die Rubrik prüfen.

## Technik

Astro 7, statisch, ohne UI-Framework. `npm run dev` (Port 4321), `npm run build` → `dist/`.

- `src/data/site.ts`: Firmendaten und Leistungen, nur hier pflegen.
- `src/layouts/`: `Base` (Kopf/Fuß), `Text` (Rechtliches). Abschnitte in `src/components/`.
- Bilder liegen in `src/assets/images` (von der alten Seite übernommen) und laufen über `astro:assets`.
- Alte Unterseiten leiten auf ihren Abschnitt um (`redirects` in `astro.config.mjs`, z. B. `/statik-und-tragwerksplanung/` → `/#statik`).
- SEO: `@astrojs/sitemap`, `public/robots.txt`, Open-Graph-Tags und JSON-LD (nur Startseite) in `Base.astro`. JSON-LD enthält nur Angaben, die auch auf der Seite stehen.
- `public/favicon.png` ist das Haus-Symbol aus dem Logo. `src/pages/404.astro` fängt alte WordPress-Links auf.

## Offen (Kunde)

- Amtsgericht, HRB und USt-IdNr. fürs Impressum; „Schulweg 1“ vs. „Schulweg 11“ klären.
- Datenschutzerklärung für die neue Seite neu erstellen.
- E-Mail-Adresse und ob ein Kontaktformular gewünscht ist (braucht einen Versanddienst).
- Echte Projektfotos für Referenzen.
