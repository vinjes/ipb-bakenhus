import statik from '../assets/images/Statik-Tragwerksplanung.png';
import bauantrag from '../assets/images/Baunantrag-stellen.png';
import visualisierung from '../assets/images/3D-Entwurf-Haus-Visualisierung.png';
import bauplanung from '../assets/images/Bauplanung-Bauplaner.png';
import energie from '../assets/images/Energieberatung-KfW-Foerderung.png';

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
    claim: 'Durch Ihr Haus spazieren, bevor es gebaut ist',
    text: [
      'Sich ein Haus räumlich vorzustellen, ist nicht jedem gegeben. Mit aufwändigen Computerprogrammen gehen wir mit Ihnen durch Ihr Haus, bevor es überhaupt gebaut ist.',
      'Am Bildschirm sind Materialien, Formen und Farben sichtbar und austauschbar. So können Sie Änderungen vornehmen und jedes Detail genau planen. Selbst komplexe Gebäude machen wir mit einer 3D-Animation von innen und außen erlebbar.',
    ],
    bild: visualisierung,
  },
  {
    id: 'bauplanung',
    titel: 'Bauplanung',
    claim: 'Vom Entwurf bis zur Planung: lebendig, funktionell und individuell',
    text: [],
    bild: bauplanung,
  },
  {
    id: 'statik',
    titel: 'Statik & Tragwerksplanung',
    claim: 'Als eingetragener Tragwerksplaner haben Sie mit uns einen Fachmann an Ihrer Seite',
    text: [
      'Kein Haus ist wie das andere. Bei jedem spielt die Statik eine tragende Rolle, denn das Tragwerk muss sicher und zuverlässig sein. Deshalb gehören die statische Berechnung und die bauphysikalischen Nachweise zu unseren Arbeitsschwerpunkten.',
      'Mit Erfahrung, regelmäßigen Weiterbildungen und leistungsfähiger Software finden wir für Bauherren, Architekten, Bauträger und Behörden eine bautechnisch optimale Lösung.',
    ],
    bild: statik,
  },
  {
    id: 'bauantrag',
    titel: 'Bauantrag',
    claim: 'Wir stellen den Bauantrag für Ihr Haus',
    text: [],
    bild: bauantrag,
  },
  {
    id: 'energie',
    titel: 'Energieberatung & KfW-Förderung',
    claim: 'Als Energieberater finden wir einen Weg, Ihren Verbrauch zu senken',
    text: [
      'Energie wird teurer. Unsere Energiekonzepte senken den Verbrauch deutlich, für Mieter und Hausbesitzer gleichermaßen. Die Kosten einer Vor-Ort-Beratung (BAFA/KfW) kommen über Förderung und Einsparung schnell wieder herein.',
      'Ein Energiepass macht sichtbar, wie viel Ihr Haus verbraucht und wo die Schwachstellen liegen: Heizung, Dämmung, Fenster, das volle Programm.',
    ],
    bild: energie,
  },
];
