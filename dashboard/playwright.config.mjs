import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig, chromium } from '@playwright/test';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = 4329;
const BASE_URL = `http://127.0.0.1:${PORT}`;

const FALLBACK_CHROMIUM_PATHS = [
  '/opt/ms-playwright/chromium-1255/chrome-linux64/chrome',
  '/opt/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell',
  '/usr/bin/google-chrome-stable',
];

/**
 * Resolve a pre-installed local Chromium binary without triggering downloads.
 *
 * Resolution order:
 * 1. Explicit `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` env var (if present on disk).
 * 2. Playwright's default `chromium.executablePath()` (returns `undefined` so
 *    Playwright uses its native cached binary / headless shell).
 * 3. Pre-cached container Chromium paths or system Google Chrome fallback.
 */
export function resolveChromiumExecutable() {
  const envPath = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH;
  if (envPath && fs.existsSync(envPath)) {
    return envPath;
  }

  try {
    const defaultPath = chromium.executablePath();
    if (defaultPath && fs.existsSync(defaultPath)) {
      return undefined;
    }
  } catch {
    // Fall through to explicit offline binary paths.
  }

  for (const candidate of FALLBACK_CHROMIUM_PATHS) {
    if (fs.existsSync(candidate)) {
      return candidate;
    }
  }

  return undefined;
}

const resolvedExecutablePath = resolveChromiumExecutable();
const skipBuild = process.env.PLAYWRIGHT_SKIP_BUILD === '1';

const webServerCommand = skipBuild
  ? `BASE_PATH=/ npx astro preview --host 127.0.0.1 --port ${PORT}`
  : `BASE_PATH=/ npm run build && BASE_PATH=/ npx astro preview --host 127.0.0.1 --port ${PORT}`;

export default defineConfig({
  testDir: path.join(__dirname, 'tests'),
  testMatch: '**/*.spec.mjs',
  timeout: 30_000,
  expect: {
    timeout: 10_000,
  },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list']],
  outputDir: path.join(__dirname, 'test-results'),
  use: {
    baseURL: BASE_URL,
    headless: true,
    viewport: { width: 1440, height: 900 },
    locale: 'es-BO',
    trace: 'off',
    launchOptions: resolvedExecutablePath
      ? { executablePath: resolvedExecutablePath }
      : {},
  },
  projects: [
    {
      name: 'chromium',
      use: {
        browserName: 'chromium',
      },
    },
  ],
  webServer: {
    command: webServerCommand,
    cwd: __dirname,
    url: `${BASE_URL}/`,
    timeout: 120_000,
    reuseExistingServer: !process.env.CI,
    stdout: 'pipe',
    stderr: 'pipe',
  },
});
