// Interne Links mit base-Pfad (GitHub-Pages-Vorschau läuft unter /ipb-bakenhus/)
export const pfad = (p: string) => import.meta.env.BASE_URL.replace(/\/$/, '') + p;

export const firma = {
  name: 'IPB Bakenhus GmbH',
  strasse: 'Schulweg 11',
  ort: '27801 Dötlingen/Neerstedt',
  telefon: '+49 44 32 / 9 88 91 – 40',
  telefonHref: 'tel:+4944329889140',
  fax: '+49 44 32 / 9 88 91 – 41',
  inhaber: 'Jens Bakenhus',
};

// Texte von den alten Unterseiten (gekürzt). Alte URLs leiten auf den Anker `id` um (astro.config.mjs).
// TODO Kunde: Für Bauplanung und Bauantrag gab es auf der alten Seite keinen eigenen Text.
export const leistungen = [
  {
    id: 'visualisierung',
    titel: '3D-Entwürfe & Visualisierung',
    claim: 'Sehen, wie es wird, bevor es steht',
    text: [
      'Sich ein Haus räumlich vorzustellen, ist nicht jedem gegeben. Mit aufwändigen Computerprogrammen gehen wir mit Ihnen durch Ihr Haus, bevor es überhaupt gebaut ist.',
      'Am Bildschirm sind Materialien, Formen und Farben sichtbar und austauschbar. So können Sie Änderungen vornehmen und jedes Detail genau planen. Selbst komplexe Gebäude machen wir mit einer 3D-Animation von innen und außen erlebbar.',
    ],
  },
  {
    id: 'bauplanung',
    titel: 'Bauplanung',
    claim: 'Aus Ihren Wünschen wird ein Plan, der funktioniert',
    text: [],
  },
  {
    id: 'statik',
    titel: 'Statik & Tragwerksplanung',
    claim: 'Als eingetragener Tragwerksplaner sorgen wir dafür, dass es trägt',
    text: [
      'Kein Haus ist wie das andere. Bei jedem spielt die Statik eine tragende Rolle, denn das Tragwerk muss sicher und zuverlässig sein. Deshalb gehören die statische Berechnung und die bauphysikalischen Nachweise zu unseren Arbeitsschwerpunkten.',
      'Mit Erfahrung, regelmäßigen Weiterbildungen und leistungsfähiger Software finden wir für Bauherren, Architekten, Bauträger und Behörden eine bautechnisch optimale Lösung.',
    ],
  },
  {
    id: 'bauantrag',
    titel: 'Bauantrag',
    claim: 'Den Papierkram übernehmen wir',
    text: [],
  },
  {
    id: 'energie',
    titel: 'Energieberatung & KfW-Förderung',
    claim: 'Weniger verbrauchen, Förderung mitnehmen',
    text: [
      'Energie wird teurer. Unsere Energiekonzepte senken den Verbrauch deutlich, für Mieter und Hausbesitzer gleichermaßen. Die Kosten einer Vor-Ort-Beratung (BAFA/KfW) kommen über Förderung und Einsparung schnell wieder herein.',
      'Ein Energiepass macht sichtbar, wie viel Ihr Haus verbraucht und wo die Schwachstellen liegen: Heizung, Dämmung, Fenster, das volle Programm.',
    ],
  },
];
