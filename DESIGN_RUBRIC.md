# Prüfregeln IPB Bakenhus

## Basis
- keine Standard-Farbverläufe, kein Glas-Look
- kein zentrierter Allerwelts-Hero
- keine Emojis als Icons
- kein übermäßiger Weißraum
- einheitliches Abstandsraster (8px-Schritte, `--space`)
- kein Text überlappt einen anderen
- keine kaputten Zeilenumbrüche
- Logo stößt nirgends an

## Projekt
- Akzentfarbe nur `#E66010` (`--accent`); kleiner orangefarbener Text in `--accent-ink` `#B0480A` (Kontrast ≥ 4.5:1)
- Text auf Orange immer Anthrazit `--ink` (5.5:1), nie Weiß
- Orange nur für: Hauptbutton, Fortschrittsbalken, Momentenlinie und Lastpfad, Fokusring. Labels und Linien neutral
- Überschriften und Buttons ohne Schlusspunkt (Ausnahme: Claim „Hauskonzepte zum Wohlfühlen.“)
- Einziger Farbverlauf: Orange von links über dem Hero-Bild (wie alte Seite, schwächer), darüber dunkle Abdunklung unten
- Keine Parallax; Bewegung nur Einblenden, Fortschritt und die Formel-Szene
- Schrift: Hanken Grotesk (selbst gehostet), Überschriften Gewicht 400
- Pflicht auf jeder Seite: Telefon klickbar, Link zu Impressum und Datenschutz
- Formel q·ℓ²/8 sichtbar auf der Startseite und am Fortschrittsbalken
- Kein horizontales Scrollen bei 375px
- Animationen respektieren `prefers-reduced-motion`
