import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Alles auf einer Seite: alte Unterseiten leiten auf ihren Abschnitt um (Links und Google-Rankings bleiben erhalten).
const redirects = {
  '/statik-und-tragwerksplanung': '/#statik',
  '/3d-entwuerfe-und-visualisierung': '/#visualisierung',
  '/energieberatung-und-foerderung': '/#energie',
  '/kontakt': '/#kontakt',
};

export default defineConfig({
  site: 'https://ipb-home.de',
  redirects,
  integrations: [
    sitemap({
      filter: (page) => !page.endsWith('/404/') && !Object.keys(redirects).some((r) => page.endsWith(`${r}/`)),
    }),
  ],
});
