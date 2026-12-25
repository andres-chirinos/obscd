import { defineConfig } from 'astro/config';

function normalizeBasePath(raw) {
  const trimmed = String(raw ?? '').trim();
  if (!trimmed) return '/obscd/';
  if (trimmed === '/') return '/';
  const cleaned = trimmed.replace(/^\/+|\/+$/g, '');
  return cleaned ? `/${cleaned}/` : '/';
}

const base = normalizeBasePath(process.env.BASE_PATH);

export default defineConfig({
  site: process.env.SITE_URL || 'https://andres-chirinos.github.io',
  base,
  output: 'static',
  trailingSlash: 'always',
  server: {
    allowedHosts: ['.trycloudflare.com'],
  },
});
