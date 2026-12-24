import { defineConfig } from 'astro/config';

const rawBase = process.env.BASE_PATH || process.env.ASTRO_BASE || '/';
const normalizedBase = rawBase.endsWith('/') ? rawBase : `${rawBase}/`;
const siteUrl =
  process.env.SITE_URL || process.env.ASTRO_SITE || 'https://andres-chirinos.github.io';

export default defineConfig({
  output: 'static',
  site: siteUrl,
  base: normalizedBase,
  build: {
    format: 'directory',
  },
  vite: {
    resolve: {
      preserveSymlinks: true,
    },
  },
});
