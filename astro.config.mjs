import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Vorschau auf GitHub Pages läuft im Unterordner: BASE_PATH und SITE_URL setzt der Workflow, ohne sie gilt ipb-home.de.
const base = process.env.BASE_PATH || '/';
const root = base.replace(/\/$/, '');

// Alles auf einer Seite: alte Unterseiten leiten auf ihren Abschnitt um (Links und Google-Rankings bleiben erhalten).
const redirects = {
  '/statik-und-tragwerksplanung': `${root}/#statik`,
  '/3d-entwuerfe-und-visualisierung': `${root}/#visualisierung`,
  '/energieberatung-und-foerderung': `${root}/#energie`,
  '/kontakt': `${root}/#kontakt`,
};

export default defineConfig({
  site: process.env.SITE_URL || 'https://ipb-home.de',
  base,
  redirects,
  integrations: [
    sitemap({
      filter: (page) => !page.endsWith('/404/') && !Object.keys(redirects).some((r) => page.endsWith(`${r}/`)),
    }),
  ],
});
