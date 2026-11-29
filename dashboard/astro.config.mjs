import { defineConfig } from 'astro/config';

export default defineConfig({
  site: process.env.SITE_URL || 'https://andres-chirinos.github.io',
  base: process.env.BASE_PATH || '/obscd',
  output: 'static',
  trailingSlash: 'always',
  server: {
    allowedHosts: ['.trycloudflare.com'],
  },
});
