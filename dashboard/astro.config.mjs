import { defineConfig } from 'astro/config';

function normalizeBase(raw) {
  const trimmed = String(raw || '/').trim();
  if (!trimmed || trimmed === '/') return '/';
  const withLead = trimmed.startsWith('/') ? trimmed : `/${trimmed}`;
  return withLead.endsWith('/') ? withLead : `${withLead}/`;
}

const base = normalizeBase(process.env.ASTRO_BASE);
const site = process.env.ASTRO_SITE?.trim() || 'https://andres-chirinos.github.io';

export default defineConfig({
  output: 'static',
  site,
  base,
  build: {
    format: 'directory',
  },
  vite: {
    resolve: {
      preserveSymlinks: true,
    },
  },
});
