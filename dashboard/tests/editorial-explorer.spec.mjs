import { test, expect } from '@playwright/test';

// ============================================================================
// Constants & Requirement Contracts (ORIGINAL_REQUEST.md + PROJECT.md #1-#8)
// ============================================================================

const ALLOWED_ORIGIN_RE = /^(?:http:\/\/(?:127\.0\.0\.1|localhost):4329(?:\/|$)|data:|blob:)/i;

const MAIN_ROUTES = [
  '/',
  '/departamentos/',
  '/municipios/',
  '/datos/',
  '/documentos/',
];

const NAV_GROUPS_EXPECTED = [
  [
    { route: '/', label: 'Resumen' },
    { route: '/departamentos/', label: 'Departamentos' },
    { route: '/municipios/', label: 'Municipios' },
  ],
  [
    { route: '/datos/', label: 'Datos' },
    { route: '/documentos/', label: 'Documentos' },
  ],
];

const EXPECTED_DEPARTMENTS = [
  'Beni',
  'Chuquisaca',
  'Cochabamba',
  'La Paz',
  'Oruro',
  'Pando',
  'Potosí',
  'Santa Cruz',
  'Tarija',
];

const EXPECTED_DATASETS = [
  { slug: 'departamentos', label: 'Departamentos' },
  { slug: 'capacidad', label: 'Capacidad' },
  { slug: 'perfiles', label: 'Perfiles' },
  { slug: 'capitales', label: 'Capitales' },
  { slug: 'municipios', label: 'Municipios' },
  { slug: 'cobertura', label: 'Cobertura' },
  { slug: 'concentracion', label: 'Concentración' },
  { slug: 'observatorios', label: 'Observatorios' },
  { slug: 'bibliografia', label: 'Bibliografía' },
];

const DATASET_FILES = {
  departamentos: 'metricas_departamentales_resumen.csv',
  capacidad: 'capacidad_policial_departamental_2024.csv',
  perfiles: 'anomalias_y_perfiles_departamentales.csv',
  capitales: 'metricas_capitales_y_el_alto.csv',
  municipios: 'metricas_municipales_completas.csv',
  cobertura: 'resumen_municipios_cobertura.csv',
  concentracion: 'concentracion_espacial_municipal.csv',
  observatorios: 'matriz_observatorios_comparados.csv',
  bibliografia: 'bibliografia_academica_verificada.csv',
};

const SINGLE_WORD_RE = /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+$/;
const SNAKE_CASE_RE = /\b[A-Za-z0-9]+_[A-Za-z0-9_]+\b/g;

const FORBIDDEN_TERM_PATTERNS = [
  {
    name: 'technical identifier',
    regex: /\b(?:ODKN|OKF|ODCS|XKOS|DuckDB|SQL|RFC[- ]?4180|SHA-?256)\b/gi,
  },
  {
    name: 'statistical acronym',
    regex: /\b(?:ACS|LQ|HHI|CR1|CR3|YoY|YOY|CAGR)\b/g,
  },
  { name: 'ISO department code', regex: /\bBO-[BCHLNOPST]\b/gi },
  { name: 'Plane 0', regex: /Plane\s*0/gi },
  { name: 'Drift', regex: /\bDrift\b/gi },
  { name: 'Crosswalk', regex: /\bCrosswalk\b/gi },
  { name: 'Tier 1/2', regex: /\bTier\s*[12]\b/gi },
  { name: 'st/v1', regex: /st\/v1/gi },
  { name: 'ine-dpa', regex: /ine-dpa/gi },
  { name: '1:0 ratio jargon', regex: /\b1:0\b/g },
  { name: 'cuarentena', regex: /cuarentena/gi },
  { name: 'llms.txt', regex: /llms\.txt/gi },
  { name: 'Frictionless', regex: /Frictionless/gi },
  { name: 'Mann-Kendall', regex: /Mann[-–]Kendall/gi },
  { name: 'Theil-Sen', regex: /Theil[-–]Sen/gi },
  { name: 'sum9', regex: /\bsum9(?:_\d+)?\b/gi },
  { name: '.xlsx filename', regex: /\.xlsx\b/gi },
  { name: 'datapackage reference', regex: /\bdatapackage(?:\.json|\.yaml)?\b/gi },
  // 1-2 digits per segment catches cuadro codes (2.1.2, 2.1.3, 4.1.1.2, 9.2.1.1.1, 13.1.3.5.1)
  // without false-positiving on Spanish-formatted million numbers (e.g. 1.098.581, 11.945.231).
  { name: 'cuadro code', regex: /\b\d{1,2}\.\d{1,2}\.\d{1,2}(?:\.\d{1,2})*\b/g },
  { name: 'raw snake_case', regex: SNAKE_CASE_RE },
];

// ============================================================================
// Shared Opaque-Box Helpers (Zero Arbitrary Sleeps)
// ============================================================================

function escapeRegExp(str) {
  return String(str).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function normalizeSpanish(str) {
  return String(str ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

function attachRuntimeMonitors(page) {
  const consoleErrors = [];
  const pageErrors = [];
  const failedResponses = [];
  const externalRequests = [];

  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      consoleErrors.push(msg.text());
    }
  });

  page.on('pageerror', (err) => {
    pageErrors.push(err instanceof Error ? `${err.name}: ${err.message}` : String(err));
  });

  page.on('response', (res) => {
    const url = res.url();
    if (
      ALLOWED_ORIGIN_RE.test(url) &&
      !url.startsWith('data:') &&
      !url.startsWith('blob:') &&
      res.status() >= 400
    ) {
      failedResponses.push(`${res.status()} ${url}`);
    }
  });

  page.on('request', (req) => {
    const url = req.url();
    if (!ALLOWED_ORIGIN_RE.test(url)) {
      externalRequests.push(`${req.method()} ${url}`);
    }
  });

  return {
    consoleErrors,
    pageErrors,
    failedResponses,
    externalRequests,
    assertClean(contextLabel) {
      expect(consoleErrors, `[${contextLabel}] Unexpected console.error messages`).toEqual([]);
      expect(pageErrors, `[${contextLabel}] Unexpected uncaught pageerror exceptions`).toEqual([]);
      expect(failedResponses, `[${contextLabel}] Failed local HTTP responses (>= 400)`).toEqual([]);
      expect(externalRequests, `[${contextLabel}] Forbidden external network requests`).toEqual([]);
    },
  };
}

function findForbiddenMatches(text) {
  const hits = [];
  const source = String(text ?? '');
  for (const { name, regex } of FORBIDDEN_TERM_PATTERNS) {
    const re = new RegExp(regex.source, regex.flags);
    let m;
    while ((m = re.exec(source)) !== null) {
      const start = Math.max(0, m.index - 28);
      const end = Math.min(source.length, m.index + m[0].length + 28);
      const snippet = source.slice(start, end).replace(/\s+/g, ' ').trim();
      hits.push({ name, match: m[0], snippet });
      if (m.index === re.lastIndex) re.lastIndex += 1;
    }
  }
  return hits;
}

async function settleAnimationFrames(page) {
  await page.evaluate(
    () =>
      new Promise((resolve) => {
        requestAnimationFrame(() => requestAnimationFrame(resolve));
      }),
  );
}

function hasRedirectToDocumentos(html) {
  const source = String(html ?? '');
  const metaTags = source.match(/<meta\b[^>]*>/gi) || [];
  const hasMetaRefresh = metaTags.some(
    (tag) => /http-equiv=["']refresh["']/i.test(tag) && /documentos\//i.test(tag),
  );
  if (hasMetaRefresh) return true;

  const scriptBlocks = source.match(/<script\b[^>]*>[\s\S]*?<\/script>/gi) || [];
  return scriptBlocks.some(
    (block) => /location\.(?:replace|href)/i.test(block) && /documentos\//i.test(block),
  );
}

async function waitForRouteReady(page, route) {
  await page.waitForLoadState('load');
  await page.evaluate(() => document.fonts.ready);

  if (route === '/') {
    await expect(page.locator('svg path[data-depto]')).toHaveCount(9);
    await page.waitForFunction(() => {
      if (document.querySelector('main [aria-busy="true"]')) return false;
      if (document.querySelectorAll('main svg').length < 2) return false;
      const charts = Array.from(document.querySelectorAll('main .ojs-chart')).filter(
        (el) => el.getBoundingClientRect().width > 0,
      );
      return charts.every((el) => el.querySelector('svg, table, canvas') !== null);
    });
  } else if (route === '/departamentos/') {
    await expect(page.locator('svg path[data-depto]')).toHaveCount(9);
    await page.waitForFunction(() => {
      if (document.querySelector('main [aria-busy="true"]')) return false;
      if (
        document.querySelectorAll('main svg').length < 2 ||
        document.querySelectorAll('.table-scroll').length < 1
      ) {
        return false;
      }
      const charts = Array.from(document.querySelectorAll('main .ojs-chart')).filter(
        (el) => el.getBoundingClientRect().width > 0,
      );
      return charts.every((el) => el.querySelector('svg, table, canvas') !== null);
    });
  } else if (route === '/municipios/') {
    await page.waitForFunction(() => {
      if (document.querySelector('main [aria-busy="true"]')) return false;
      if (
        document.querySelectorAll('main table tbody tr').length < 1 ||
        document.querySelectorAll('main svg').length < 1
      ) {
        return false;
      }
      const charts = Array.from(document.querySelectorAll('main .ojs-chart')).filter(
        (el) => el.getBoundingClientRect().width > 0,
      );
      return charts.every((el) => el.querySelector('svg, table, canvas') !== null);
    });
  } else if (route === '/datos/') {
    await page.waitForFunction(
      () =>
        !document.querySelector('main [aria-busy="true"]') &&
        document.querySelectorAll('main .table-scroll table thead th').length >= 3 &&
        document.querySelectorAll('main .table-scroll table tbody tr').length >= 1,
    );
  } else if (route === '/documentos/') {
    await expect(page.locator('main')).toBeVisible();
    await page.waitForFunction(
      () =>
        document.querySelectorAll('main a[href*="reports/"]').length >= 1 &&
        document.querySelectorAll('main details').length >= 1,
    );
  } else {
    await expect(page.locator('main')).toBeVisible();
  }

  await settleAnimationFrames(page);
}

async function readChoroplethLabels(page) {
  return page.evaluate(() => {
    const out = {};
    const paths = document.querySelectorAll('svg path[data-depto]');
    for (const p of paths) {
      const name = p.getAttribute('data-depto') || '';
      out[name] = p.getAttribute('aria-label') || '';
    }
    return out;
  });
}

function countChangedMapEntries(beforeMap, afterMap) {
  let changed = 0;
  for (const key of Object.keys(beforeMap)) {
    if (beforeMap[key] !== afterMap[key]) changed += 1;
  }
  return changed;
}

/**
 * Click a Bolivia choropleth department SVG path at an interior point inside
 * the actual rendered polygon (using SVGGeometryElement.isPointInFill when
 * available) so irregular/concave polygons never mis-click a neighbor.
 */
async function clickDepartmentPath(page, depto) {
  const pathLocator = page.locator(`svg path[data-depto="${depto}"]`).first();
  await expect(pathLocator, `Department path "${depto}" must be visible`).toBeVisible();
  await pathLocator.scrollIntoViewIfNeeded();

  const interiorOffset = await pathLocator.evaluate((el) => {
    const rect = el.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    if (typeof el.isPointInFill !== 'function') return null;

    const svg = el.ownerSVGElement;
    if (!svg) return null;
    const ctm = el.getScreenCTM();
    if (!ctm) return null;
    const inv = ctm.inverse();

    const testClientPoint = (cx, cy) => {
      const pt = svg.createSVGPoint();
      pt.x = cx;
      pt.y = cy;
      const local = pt.matrixTransform(inv);
      return el.isPointInFill(local);
    };

    // First try bounding-box center.
    if (testClientPoint(rect.left + rect.width / 2, rect.top + rect.height / 2)) {
      return { x: rect.width / 2, y: rect.height / 2 };
    }

    // Otherwise scan a fine interior grid to locate an interior pixel.
    const steps = 12;
    for (let gy = 1; gy < steps; gy += 1) {
      for (let gx = 1; gx < steps; gx += 1) {
        const dx = (rect.width * gx) / steps;
        const dy = (rect.height * gy) / steps;
        if (testClientPoint(rect.left + dx, rect.top + dy)) {
          return { x: dx, y: dy };
        }
      }
    }
    return null;
  });

  if (interiorOffset) {
    await pathLocator.click({ position: interiorOffset });
  } else {
    await pathLocator.click();
  }
}

async function readDatasetTableState(page) {
  return page.evaluate(() => {
    const region = document.querySelector('main .table-scroll[role="region"], main .table-scroll');
    const ariaLabel = region ? (region.getAttribute('aria-label') || '').trim() : '';
    const headerSig = Array.from(document.querySelectorAll('main .table-scroll table thead th'))
      .map((th) => (th.innerText || th.textContent || '').trim())
      .join('|');
    let csvHref = '';
    for (const a of document.querySelectorAll('main a[href]')) {
      try {
        const u = new URL(a.getAttribute('href') || '', window.location.href);
        if (
          (u.hostname === '127.0.0.1' || u.hostname === 'localhost') &&
          /\.csv(?:$|[?#])/i.test(u.pathname)
        ) {
          csvHref = u.pathname;
          break;
        }
      } catch {
        // Ignore invalid href.
      }
    }
    return { ariaLabel, headerSig, csvHref };
  });
}

/**
 * Opaque-box dataset selector on `/datos/`.
 * Supports `[role="tab"]`, `button`, `radio`, `<select>`, or `[data-dataset]`/`[data-tabla]`.
 * Snapshots table state before switching so async CSV fetches never race against stale DOM.
 */
async function selectDataset(page, label, slug) {
  const main = page.locator('main');
  const exactRe = new RegExp(`^${escapeRegExp(label)}$`, 'i');
  const expectedFile = DATASET_FILES[slug] || '';
  const prevState = await readDatasetTableState(page);
  const stateMatchesTarget =
    (prevState.ariaLabel && normalizeSpanish(prevState.ariaLabel) === normalizeSpanish(label)) ||
    (expectedFile && prevState.csvHref.toLowerCase().endsWith(expectedFile.toLowerCase()));

  const tab = main.getByRole('tab', { name: exactRe }).first();
  if ((await tab.count()) > 0 && (await tab.isVisible())) {
    const wasAlreadyActive =
      (await tab.getAttribute('aria-selected')) === 'true' || Boolean(stateMatchesTarget);
    await tab.click();
    await waitForDatasetTableReady(page, {
      label,
      slug,
      expectedFile,
      prevState,
      wasAlreadyActive,
    });
    return;
  }

  const button = main.getByRole('button', { name: exactRe }).first();
  if ((await button.count()) > 0 && (await button.isVisible())) {
    const wasAlreadyActive =
      (await button.getAttribute('aria-pressed')) === 'true' || Boolean(stateMatchesTarget);
    await button.click();
    await waitForDatasetTableReady(page, {
      label,
      slug,
      expectedFile,
      prevState,
      wasAlreadyActive,
    });
    return;
  }

  const radio = main.getByRole('radio', { name: exactRe }).first();
  if ((await radio.count()) > 0 && (await radio.isVisible())) {
    const wasAlreadyActive = (await radio.isChecked()) || Boolean(stateMatchesTarget);
    await radio.check();
    await waitForDatasetTableReady(page, {
      label,
      slug,
      expectedFile,
      prevState,
      wasAlreadyActive,
    });
    return;
  }

  const dataAttr = main
    .locator(`[data-dataset="${slug}"], [data-tabla="${slug}"], a[href*="tabla=${slug}"]`)
    .first();
  if ((await dataAttr.count()) > 0 && (await dataAttr.isVisible())) {
    const wasAlreadyActive =
      (await dataAttr.getAttribute('aria-selected')) === 'true' ||
      (await dataAttr.getAttribute('aria-current')) === 'true' ||
      Boolean(stateMatchesTarget);
    await dataAttr.click();
    await waitForDatasetTableReady(page, {
      label,
      slug,
      expectedFile,
      prevState,
      wasAlreadyActive,
    });
    return;
  }

  // Fallback: check any visible `<select>` in `main` containing an option for this dataset.
  const selects = main.locator('select');
  const selectCount = await selects.count();
  for (let i = 0; i < selectCount; i += 1) {
    const sel = selects.nth(i);
    if (!(await sel.isVisible())) continue;
    const matchInfo = await sel.evaluate(
      (el, { targetLabel, targetSlug }) => {
        const norm = (s) =>
          String(s ?? '')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .toLowerCase()
            .trim();
        for (const opt of el.options) {
          if (
            norm(opt.value) === norm(targetSlug) ||
            norm(opt.textContent) === norm(targetLabel)
          ) {
            return { value: opt.value, alreadySelected: el.value === opt.value };
          }
        }
        return null;
      },
      { targetLabel: label, targetSlug: slug },
    );
    if (matchInfo !== null) {
      const wasAlreadyActive = matchInfo.alreadySelected || Boolean(stateMatchesTarget);
      await sel.selectOption(matchInfo.value);
      await waitForDatasetTableReady(page, {
        label,
        slug,
        expectedFile,
        prevState,
        wasAlreadyActive,
      });
      return;
    }
  }

  throw new Error(`Could not locate an interactive control to select dataset "${label}" (${slug}) on /datos/`);
}

async function waitForDatasetTableReady(
  page,
  { label = '', expectedFile = '', prevState = null, wasAlreadyActive = true } = {},
) {
  await page.waitForFunction(
    ({ targetLabelNorm, expectedFileLower, prevHeaderSig, alreadyActive }) => {
      if (document.querySelector('main [aria-busy="true"]')) return false;

      const ths = Array.from(document.querySelectorAll('main .table-scroll table thead th'));
      const trs = document.querySelectorAll('main .table-scroll table tbody tr');
      if (ths.length < 3 || trs.length < 1) return false;

      if (alreadyActive) return true;

      const norm = (s) =>
        String(s ?? '')
          .normalize('NFD')
          .replace(/[\u0300-\u036f]/g, '')
          .toLowerCase()
          .trim();

      const region = document.querySelector('main .table-scroll[role="region"], main .table-scroll');
      const regionLabelNorm = norm(region ? region.getAttribute('aria-label') : '');
      if (targetLabelNorm && regionLabelNorm === targetLabelNorm) {
        return true;
      }

      if (expectedFileLower) {
        for (const a of document.querySelectorAll('main a[href]')) {
          try {
            const u = new URL(a.getAttribute('href') || '', window.location.href);
            if (
              (u.hostname === '127.0.0.1' || u.hostname === 'localhost') &&
              u.pathname.toLowerCase().endsWith(expectedFileLower)
            ) {
              return true;
            }
          } catch {
            // Ignore malformed hrefs.
          }
        }
      }

      const currentHeaderSig = ths.map((th) => (th.innerText || th.textContent || '').trim()).join('|');
      return Boolean(prevHeaderSig) && currentHeaderSig !== prevHeaderSig;
    },
    {
      targetLabelNorm: normalizeSpanish(label),
      expectedFileLower: String(expectedFile || '').toLowerCase(),
      prevHeaderSig: prevState?.headerSig || '',
      alreadyActive: Boolean(wasAlreadyActive),
    },
  );
  await settleAnimationFrames(page);
}

/**
 * Opaque-box metric toggle helper (supports `[role="tab"]`, `button`, `radio`, `<label>`, or `<select>`).
 * Returns `true` if a control was actually toggled/changed, `false` if no control changed state.
 */
async function toggleMetric(page, targetLabel) {
  const main = page.locator('main');
  const labelRe = targetLabel instanceof RegExp ? targetLabel : new RegExp(escapeRegExp(targetLabel), 'i');

  const tab = main.getByRole('tab', { name: labelRe }).first();
  if ((await tab.count()) > 0 && (await tab.isVisible())) {
    if ((await tab.getAttribute('aria-selected')) === 'true') return false;
    await tab.click();
    return true;
  }

  const radio = main.getByRole('radio', { name: labelRe }).first();
  if ((await radio.count()) > 0 && (await radio.isVisible())) {
    if (await radio.isChecked()) return false;
    await radio.check();
    return true;
  }

  const buttons = main.locator('button:not(.sort-btn)');
  const btnCount = await buttons.count();
  for (let i = 0; i < btnCount; i += 1) {
    const btn = buttons.nth(i);
    if (!(await btn.isVisible())) continue;
    const txt = (await btn.innerText()).trim();
    if (labelRe.test(txt)) {
      if ((await btn.getAttribute('aria-pressed')) === 'true') return false;
      await btn.click();
      return true;
    }
  }

  const labels = main.locator('label');
  const lblCount = await labels.count();
  for (let i = 0; i < lblCount; i += 1) {
    const lbl = labels.nth(i);
    if (!(await lbl.isVisible())) continue;
    const txt = (await lbl.innerText()).trim();
    const input = lbl.locator('input[type="radio"], input[type="checkbox"]').first();
    if ((await input.count()) > 0 && labelRe.test(txt)) {
      if (await input.isChecked()) return false;
      await lbl.click();
      return true;
    }
  }

  const selects = main.locator('select');
  const selCount = await selects.count();
  const visibleSelects = [];
  for (let i = 0; i < selCount; i += 1) {
    const sel = selects.nth(i);
    if (await sel.isVisible()) {
      visibleSelects.push(sel);
    }
  }

  // Pass 1: prioritize metric <select> controls that offer BOTH Tasa and Denuncias/Total options,
  // preventing false matches on crime-series or regional <select> controls.
  // Pass 2: fallback to any other visible <select> with a non-current matching option.
  for (const requireMetricPair of [true, false]) {
    for (const sel of visibleSelects) {
      const optionVal = await sel.evaluate(
        (el, { pattern, flags, mustHavePair }) => {
          const re = new RegExp(pattern, flags);
          const enabledOpts = Array.from(el.options).filter((opt) => !opt.disabled);
          if (mustHavePair) {
            const hasTasa = enabledOpts.some(
              (opt) => /tasa/i.test(opt.textContent || '') || /tasa/i.test(opt.value || ''),
            );
            const hasCount = enabledOpts.some(
              (opt) =>
                /denuncias|total/i.test(opt.textContent || '') ||
                /denuncias|total/i.test(opt.value || ''),
            );
            if (!hasTasa || !hasCount) return null;
          }
          for (const opt of enabledOpts) {
            if (opt.value === el.value) continue;
            if (re.test(opt.textContent || '') || re.test(opt.value || '')) {
              return opt.value;
            }
          }
          return null;
        },
        { pattern: labelRe.source, flags: labelRe.flags, mustHavePair: requireMetricPair },
      );
      if (optionVal !== null) {
        await sel.selectOption(optionVal);
        return true;
      }
    }
  }

  return false;
}

/**
 * Find a sortable column in the visible `/datos/` table that has at least 2 distinct
 * values across the first rows, click it twice, and assert aria-sort toggles and row order changes.
 */
async function verifyTableSortTogglesAndReorders(page) {
  const table = page.locator('main .table-scroll table').first();
  await expect(table).toBeVisible();

  const sortableChoice = await table.evaluate((tbl) => {
    const ths = Array.from(tbl.querySelectorAll('thead th'));
    const rows = Array.from(tbl.querySelectorAll('tbody tr')).slice(0, 25);
    if (rows.length < 2) return null;

    for (let idx = 0; idx < ths.length; idx += 1) {
      const th = ths[idx];
      if (!th.hasAttribute('aria-sort')) continue;
      const btn = th.querySelector('button.sort-btn:not([disabled])');
      if (!btn) continue;
      const distinct = new Set(
        rows
          .map((r) => (r.cells[idx]?.textContent || '').trim())
          .filter((v) => v && v !== '—'),
      );
      if (distinct.size >= 2) {
        return {
          colIndex: idx,
          headerText: (btn.textContent || '').trim(),
        };
      }
    }
    return null;
  });

  expect(
    sortableChoice,
    'Expected at least one sortable <th aria-sort><button class="sort-btn"> column with >= 2 distinct row values',
  ).not.toBeNull();

  const th = table.locator('thead th').nth(sortableChoice.colIndex);
  const sortBtn = th.locator('button.sort-btn');

  const readTopRowSignatures = async () =>
    table.evaluate((tbl, colIdx) => {
      return Array.from(tbl.querySelectorAll('tbody tr'))
        .slice(0, 12)
        .map((r) => `${(r.cells[0]?.textContent || '').trim()}|${(r.cells[colIdx]?.textContent || '').trim()}`);
    }, sortableChoice.colIndex);

  await sortBtn.click();
  await expect(th).toHaveAttribute('aria-sort', /^(ascending|descending)$/);
  const dir1 = await th.getAttribute('aria-sort');
  const rows1 = await readTopRowSignatures();

  await sortBtn.click();
  const expectedDir2 = dir1 === 'ascending' ? 'descending' : 'ascending';
  await expect(th).toHaveAttribute('aria-sort', expectedDir2);
  const rows2 = await readTopRowSignatures();

  expect(
    rows2,
    `Clicking sort button "${sortableChoice.headerText}" twice (${dir1} -> ${expectedDir2}) must visibly reorder rows`,
  ).not.toEqual(rows1);
}

// ============================================================================
// Tier 1 — Route Availability, Offline Purity & Core Structure
// ============================================================================

test.describe('Tier 1 — Route Availability, Offline Purity & Core Structure', () => {
  test('all 5 main routes return HTTP 200 with zero console, page, local-network, or external-network errors', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);

    for (const route of MAIN_ROUTES) {
      const response = await page.goto(route, { waitUntil: 'load' });
      expect(response, `Expected response for ${route}`).not.toBeNull();
      expect(response.status(), `Expected HTTP 200 for ${route}`).toBe(200);
      await waitForRouteReady(page, route);
    }

    monitors.assertClean('Tier 1 all 5 main routes');
  });

  test('/metodologia/ serves static HTTP 200 redirect HTML and lands cleanly on /documentos/', async ({
    page,
    request,
  }) => {
    const staticRes = await request.get('/metodologia/', { maxRedirects: 0 });
    expect(staticRes.status(), 'Static /metodologia/ response must be HTTP 200').toBe(200);
    const rawHtml = await staticRes.text();
    expect(
      hasRedirectToDocumentos(rawHtml),
      '/metodologia/ static HTML must declare a meta refresh or script redirect to documentos/',
    ).toBe(true);

    const monitors = attachRuntimeMonitors(page);
    let initialMetodologiaStatus = null;
    page.on('response', (res) => {
      try {
        const u = new URL(res.url());
        if (u.pathname === '/metodologia/' && initialMetodologiaStatus === null) {
          initialMetodologiaStatus = res.status();
        }
      } catch {
        // Ignore non-HTTP URLs.
      }
    });

    await page.goto('/metodologia/', { waitUntil: 'commit' });
    await page.waitForURL(/\/documentos\/(?:#.*)?$/);
    await waitForRouteReady(page, '/documentos/');

    expect(initialMetodologiaStatus, 'Browser navigation to /metodologia/ must receive initial HTTP 200').toBe(200);
    monitors.assertClean('Tier 1 /metodologia/ redirect');
  });

  test('sticky 2-group navigation bar renders consistently with aria-current="page" and Buscar button across all 5 main routes', async ({
    page,
  }) => {
    for (const route of MAIN_ROUTES) {
      await page.goto(route, { waitUntil: 'load' });
      await waitForRouteReady(page, route);

      const header = page.locator('header').first();
      await expect(header).toBeVisible();
      const headerPosition = await header.evaluate((el) => getComputedStyle(el).position);
      expect(
        ['sticky', 'fixed'].includes(headerPosition),
        `Expected sticky header on ${route}, got position: ${headerPosition}`,
      ).toBe(true);

      const brand = header.locator('a').first();
      await expect(brand).toHaveText('Seguridad');
      const brandHref = await brand.getAttribute('href');
      expect(brandHref, `Brand href on ${route} must point to root`).toMatch(/^\/$|^\/obscd\/$/);

      const nav = header.locator('nav').first();
      await expect(nav).toBeVisible();

      const navStructure = await nav.evaluate((navEl) => {
        const links = Array.from(navEl.querySelectorAll('a')).map((a) => ({
          label: (a.textContent || '').trim(),
          pathname: new URL(a.href, window.location.origin).pathname,
          ariaCurrent: a.getAttribute('aria-current'),
        }));
        const explicitGroups = navEl.querySelectorAll('.nav-group, ul, [role="group"]');
        const hasDivider = Boolean(
          navEl.querySelector('.nav-divider, [aria-hidden="true"], hr'),
        );
        return {
          links,
          groupCount: explicitGroups.length,
          hasDivider,
        };
      });

      const flatExpected = NAV_GROUPS_EXPECTED.flat();
      expect(
        navStructure.links.map((l) => ({ route: l.pathname, label: l.label })),
        `Navigation links mismatch on ${route}`,
      ).toEqual(flatExpected);

      expect(
        navStructure.groupCount >= 2 || navStructure.hasDivider,
        `Navigation on ${route} must organize the 5 links into 2 visual groups`,
      ).toBe(true);

      const activeLinks = navStructure.links.filter((l) => l.ariaCurrent === 'page');
      expect(activeLinks, `Expected exactly one aria-current="page" link on ${route}`).toHaveLength(1);
      expect(activeLinks[0].pathname, `Active nav link on ${route} must match current route`).toBe(route);

      const searchBtn = header.getByRole('button', { name: /Buscar/i });
      await expect(searchBtn).toBeVisible();
    }
  });

  test('offline typography (Source Serif 4 & Inter) and editorial design tokens are applied with zero external font requests', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/');

    const loadedFamilies = await page.evaluate(async () => {
      await document.fonts.ready;
      return Array.from(document.fonts)
        .filter((f) => f.status === 'loaded')
        .map((f) => f.family.replace(/^['"]|['"]$/g, ''));
    });

    expect(
      loadedFamilies.some((f) => /Source Serif 4/i.test(f)),
      `Expected loaded local Source Serif 4 font, observed: ${JSON.stringify(loadedFamilies)}`,
    ).toBe(true);
    expect(
      loadedFamilies.some((f) => /^Inter\b/i.test(f)),
      `Expected loaded local Inter font, observed: ${JSON.stringify(loadedFamilies)}`,
    ).toBe(true);

    const tokens = await page.evaluate(() => {
      const bodyStyle = getComputedStyle(document.body);
      const cards = Array.from(
        document.querySelectorAll('main .card, main .editorial-card, main .kpi-strip, main .controls-bar, main article'),
      ).filter((el) => el.getBoundingClientRect().width > 0);
      const cardShadows = cards.map((el) => ({
        tag: el.tagName,
        className: el.className,
        boxShadow: getComputedStyle(el).boxShadow,
      }));
      return {
        bodyBg: bodyStyle.backgroundColor,
        bodyFontVariantNumeric: bodyStyle.fontVariantNumeric,
        cardCount: cards.length,
        cardShadows,
      };
    });

    expect(tokens.bodyBg, 'Body background must be warm paper #FAFAF8').toBe('rgb(250, 250, 248)');
    expect(
      tokens.bodyFontVariantNumeric,
      'Global body typography must enable tabular-nums',
    ).toContain('tabular-nums');
    expect(tokens.cardCount, 'Expected rendered editorial cards/surfaces on /').toBeGreaterThan(0);
    for (const card of tokens.cardShadows) {
      expect(
        card.boxShadow,
        `Editorial card <${card.tag} class="${card.className}"> must have zero drop shadows`,
      ).toBe('none');
    }

    monitors.assertClean('Tier 1 offline typography & editorial tokens');
  });

  test('Bolivia 9-department choropleth renders offline with accessible SVG paths on / and /departamentos/', async ({
    page,
  }) => {
    for (const route of ['/', '/departamentos/']) {
      await page.goto(route, { waitUntil: 'load' });
      await waitForRouteReady(page, route);

      const paths = page.locator('svg path[data-depto]');
      await expect(paths, `Expected 9 [data-depto] SVG paths on ${route}`).toHaveCount(9);

      const pathData = [];
      for (let i = 0; i < 9; i += 1) {
        const p = paths.nth(i);
        const box = await p.boundingBox();
        const attrs = await p.evaluate((el) => ({
          depto: el.getAttribute('data-depto') || '',
          role: el.getAttribute('role') || '',
          tabindex: el.getAttribute('tabindex') || '',
          ariaLabel: el.getAttribute('aria-label') || '',
        }));
        pathData.push({ ...attrs, box });
      }

      const sortedNames = pathData.map((d) => d.depto).sort((a, b) => a.localeCompare(b, 'es'));
      expect(sortedNames, `Exact 9 Bolivia departments required on ${route}`).toEqual(
        EXPECTED_DEPARTMENTS,
      );

      for (const item of pathData) {
        expect(item.box, `Bounding box missing for ${item.depto} on ${route}`).not.toBeNull();
        expect(item.box.width, `${item.depto} width must be > 5px on ${route}`).toBeGreaterThan(5);
        expect(item.box.height, `${item.depto} height must be > 5px on ${route}`).toBeGreaterThan(5);
        expect(item.role, `${item.depto} path must have role="button"`).toBe('button');
        expect(item.tabindex, `${item.depto} path must be keyboard focusable (tabindex="0")`).toBe('0');
        expect(
          item.ariaLabel.trim().length,
          `${item.depto} path must have non-empty aria-label`,
        ).toBeGreaterThan(item.depto.length);
        expect(
          item.ariaLabel,
          `${item.depto} aria-label must reference department name`,
        ).toContain(item.depto);
      }
    }
  });

  test('/datos/ exposes all 9 thematic datasets and full historical dossier GitHub raw links without auto external requests', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/datos/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/datos/');

    const mainText = await page.locator('main').innerText();
    for (const ds of EXPECTED_DATASETS) {
      const exactRe = new RegExp(`^${escapeRegExp(ds.label)}$`, 'i');
      const hasInteractiveControl =
        (await page.locator('main').getByRole('tab', { name: exactRe }).count()) > 0 ||
        (await page.locator('main').getByRole('button', { name: exactRe }).count()) > 0 ||
        (await page.locator('main').getByRole('radio', { name: exactRe }).count()) > 0 ||
        (await page.locator(`main [data-dataset="${ds.slug}"], main [data-tabla="${ds.slug}"]`).count()) > 0 ||
        (await page.locator(`main select option`, { hasText: exactRe }).count()) > 0;

      expect(
        hasInteractiveControl,
        `Dataset "${ds.label}" (${ds.slug}) must be selectable on /datos/`,
      ).toBe(true);
      expect(mainText).toContain(ds.label);
    }

    const hrefs = await page.evaluate(() =>
      Array.from(document.querySelectorAll('main a[href]')).map((a) => a.getAttribute('href') || ''),
    );

    const hasDossierCsv = hrefs.some((h) =>
      /raw\.githubusercontent\.com\/.+obscd_dossier\.csv$/i.test(h),
    );
    const hasDossierParquet = hrefs.some((h) =>
      /raw\.githubusercontent\.com\/.+obscd_dossier\.parquet$/i.test(h),
    );

    expect(hasDossierCsv, 'Expected full dossier CSV GitHub raw download link on /datos/').toBe(true);
    expect(hasDossierParquet, 'Expected full dossier Parquet GitHub raw download link on /datos/').toBe(
      true,
    );

    monitors.assertClean('Tier 1 /datos/ structure & zero auto external requests');
  });

  test('/documentos/ displays 6 reports, 38 observatories, 28 bibliography items, collapsible notes, and zero technical ODKN links', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/documentos/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/documentos/');

    const reportUrls = await page.evaluate(() => {
      const links = Array.from(document.querySelectorAll('main a[href]'))
        .map((a) => a.getAttribute('href') || '')
        .filter((h) => /\/reports\/[^/]+\.md(?:$|[?#])/i.test(h));
      return Array.from(new Set(links));
    });
    expect(reportUrls, 'Expected 6 distinct report links (reports/*.md) on /documentos/').toHaveLength(6);

    const obsSection = page.locator('#observatorios');
    await expect(obsSection, 'Expected #observatorios section on /documentos/').toBeVisible();
    const obsCount = await obsSection.evaluate((sec) => {
      const tagged = sec.querySelectorAll('[data-observatory]');
      if (tagged.length > 0) return tagged.length;
      const rows = sec.querySelectorAll('tbody tr');
      if (rows.length > 0) return rows.length;
      const dts = sec.querySelectorAll('dt');
      if (dts.length > 0) return dts.length;
      const topLis = Array.from(sec.querySelectorAll('ul li, ol li')).filter((li) => {
        const parentLi = li.parentElement?.closest('li');
        return !parentLi || !sec.contains(parentLi);
      });
      if (topLis.length > 0) return topLis.length;
      const cards = sec.querySelectorAll('article, .obs-item, .observatory-item');
      if (cards.length > 0) return cards.length;
      return sec.querySelectorAll('a[href^="http"]').length;
    });
    expect(obsCount, 'Expected exactly 38 compared observatories under #observatorios').toBe(38);

    const bibSection = page.locator('#bibliografia');
    await expect(bibSection, 'Expected #bibliografia section on /documentos/').toBeVisible();
    const bibCount = await bibSection.evaluate((sec) => {
      const tagged = sec.querySelectorAll('[data-reference]');
      if (tagged.length > 0) return tagged.length;
      const rows = sec.querySelectorAll('tbody tr');
      if (rows.length > 0) return rows.length;
      const dts = sec.querySelectorAll('dt');
      if (dts.length > 0) return dts.length;
      const topLis = Array.from(sec.querySelectorAll('ul li, ol li')).filter((li) => {
        const parentLi = li.parentElement?.closest('li');
        return !parentLi || !sec.contains(parentLi);
      });
      if (topLis.length > 0) return topLis.length;
      return sec.querySelectorAll('article, .bib-item, .reference-item').length;
    });
    expect(bibCount, 'Expected exactly 28 verified bibliography references under #bibliografia').toBe(28);

    const notesSection = page.locator('#notas');
    await expect(notesSection, 'Expected #notas section on /documentos/').toBeVisible();
    const notesDetailsCount = await notesSection.locator('details').count();
    expect(notesDetailsCount, 'Expected collapsible <details> notes under #notas').toBeGreaterThanOrEqual(
      1,
    );

    const forbiddenHrefs = await page.evaluate(() =>
      Array.from(document.querySelectorAll('a[href]'))
        .map((a) => a.getAttribute('href') || '')
        .filter((h) => /odkn|datapackage|llms\.txt|\/analysis\/|\.py(?:$|[?#])/i.test(h)),
    );
    expect(
      forbiddenHrefs,
      'Public /documentos/ page must have ZERO links to odkn, datapackage, llms.txt, analysis/, or .py scripts',
    ).toEqual([]);

    monitors.assertClean('Tier 1 /documentos/ structure');
  });
});

// ============================================================================
// Tier 2 — Strict Guardrails, Single-Word Copy, Forbidden-Term Regex & Overflow
// ============================================================================

test.describe('Tier 2 — Strict Guardrails, Single-Word Copy, Forbidden-Term Regex & Responsive Overflow', () => {
  test('every visible nav link, h1, h2, h3, and tab label is strictly one Spanish word across all 5 main routes and /metodologia/', async ({
    page,
    request,
  }) => {
    const violations = [];

    for (const route of MAIN_ROUTES) {
      await page.goto(route, { waitUntil: 'load' });
      await waitForRouteReady(page, route);

      const items = await page.evaluate(() => {
        const els = Array.from(document.querySelectorAll('nav a, h1, h2, h3, [role="tab"]'));
        return els
          .filter((el) => {
            if (el.classList.contains('sr-only') || el.closest('.sr-only')) return false;
            if (el.closest('dialog:not([open])')) return false;
            const detailsParent = el.closest('details:not([open])');
            if (detailsParent && !el.closest('summary')) return false;
            const style = getComputedStyle(el);
            if (style.display === 'none' || style.visibility === 'hidden') return false;
            const rect = el.getBoundingClientRect();
            if (rect.width <= 1 && rect.height <= 1 && style.overflow === 'hidden') return false;
            return rect.width > 0 && rect.height > 0;
          })
          .map((el) => ({
            tag: el.tagName.toLowerCase(),
            role: el.getAttribute('role') || '',
            text: (el.innerText || el.textContent || '').trim(),
          }));
      });

      expect(items.length, `Expected visible nav/headings/tabs on ${route}`).toBeGreaterThan(0);

      for (const item of items) {
        const normalizedText = item.text.normalize('NFC');
        if (!SINGLE_WORD_RE.test(normalizedText)) {
          violations.push(`${route} <${item.tag}${item.role ? ` role="${item.role}"` : ''}> => "${item.text}"`);
        }
      }
    }

    // Also inspect static /metodologia/ HTML headings prior to client redirect.
    const staticRes = await request.get('/metodologia/', { maxRedirects: 0 });
    expect(staticRes.status()).toBe(200);
    const htmlWithoutScripts = (await staticRes.text())
      .replace(/<script[\s\S]*?<\/script>/gi, '')
      .replace(/<style[\s\S]*?<\/style>/gi, '');

    const headingRe = /<(h[1-3])\b[^>]*>([\s\S]*?)<\/\1>/gi;
    const metodologiaHeadings = [];
    let match;
    while ((match = headingRe.exec(htmlWithoutScripts)) !== null) {
      const tag = match[1].toLowerCase();
      const text = match[2].replace(/<[^>]+>/g, '').trim().normalize('NFC');
      metodologiaHeadings.push({ tag, text });
      if (!SINGLE_WORD_RE.test(text)) {
        violations.push(`/metodologia/ (static HTML) <${tag}> => "${text}"`);
      }
    }
    expect(
      metodologiaHeadings.length,
      'Static /metodologia/ page must include at least one 1-word heading',
    ).toBeGreaterThan(0);

    expect(
      violations,
      'All visible nav links, h1, h2, h3, and [role="tab"] labels must be strictly ONE Spanish word',
    ).toEqual([]);
  });

  test('zero forbidden technical ODKN or statistical terms in visible document.body.innerText across all 5 main routes', async ({
    page,
  }) => {
    const allViolations = [];

    for (const route of MAIN_ROUTES) {
      await page.goto(route, { waitUntil: 'load' });
      await waitForRouteReady(page, route);

      const visibleText = await page.evaluate(() => document.body.innerText);
      expect(
        visibleText.trim().length,
        `Route ${route} rendered unexpectedly empty body text`,
      ).toBeGreaterThan(100);

      const hits = findForbiddenMatches(visibleText);
      for (const hit of hits) {
        allViolations.push(`${route} [${hit.name}] "${hit.match}" in "...${hit.snippet}..."`);
      }
    }

    expect(allViolations, 'Forbidden technical/statistical jargon detected in visible UI').toEqual([]);
  });

  test('zero forbidden technical or statistical terms across all 9 interactive datasets on /datos/', async ({
    page,
  }) => {
    await page.goto('/datos/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/datos/');

    const datasetViolations = [];

    for (const ds of EXPECTED_DATASETS) {
      await selectDataset(page, ds.label, ds.slug);

      const rowCount = await page.locator('main .table-scroll table tbody tr').count();
      expect(rowCount, `Dataset "${ds.label}" must render at least 1 row on /datos/`).toBeGreaterThan(0);

      const { visibleText, headerTexts } = await page.evaluate(() => ({
        visibleText: document.body.innerText,
        headerTexts: Array.from(document.querySelectorAll('main .table-scroll table thead th')).map(
          (th) => (th.innerText || th.textContent || '').trim(),
        ),
      }));

      for (const header of headerTexts) {
        if (new RegExp(SNAKE_CASE_RE.source).test(header)) {
          datasetViolations.push(`/datos/ [${ds.slug}] raw snake_case header "${header}"`);
        }
      }

      const hits = findForbiddenMatches(visibleText);
      for (const hit of hits) {
        datasetViolations.push(
          `/datos/ [${ds.slug}] [${hit.name}] "${hit.match}" in "...${hit.snippet}..."`,
        );
      }
    }

    expect(
      datasetViolations,
      'Forbidden technical/statistical terms detected when browsing all 9 datasets on /datos/',
    ).toEqual([]);
  });

  test('zero horizontal overflow at Desktop (1440x900) and Mobile (390x844) across all 5 main routes', async ({
    page,
  }) => {
    const viewports = [
      { label: 'Desktop 1440x900', width: 1440, height: 900 },
      { label: 'Mobile 390x844', width: 390, height: 844 },
    ];

    for (const vp of viewports) {
      await page.setViewportSize({ width: vp.width, height: vp.height });

      for (const route of MAIN_ROUTES) {
        await page.goto(route, { waitUntil: 'load' });
        await waitForRouteReady(page, route);

        const metrics = await page.evaluate(() => ({
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth,
        }));

        expect(
          metrics.scrollWidth,
          `Horizontal overflow on ${route} at ${vp.label}: scrollWidth=${metrics.scrollWidth} > clientWidth=${metrics.clientWidth}`,
        ).toBeLessThanOrEqual(metrics.clientWidth);
      }
    }
  });

  test('accessibility contracts: keyboard-scrollable table regions and native search dialog overscroll-behavior', async ({
    page,
  }) => {
    for (const route of ['/departamentos/', '/municipios/', '/datos/']) {
      await page.goto(route, { waitUntil: 'load' });
      await waitForRouteReady(page, route);

      const regions = page.locator('.table-scroll[tabindex="0"][role="region"]');
      const count = await regions.count();
      expect(
        count,
        `Route ${route} must expose at least one .table-scroll[tabindex="0"][role="region"]`,
      ).toBeGreaterThanOrEqual(1);

      const firstLabel = await regions.first().getAttribute('aria-label');
      expect(
        (firstLabel || '').trim().length,
        `Table scroll region on ${route} must carry a non-empty aria-label`,
      ).toBeGreaterThan(0);

      if (route === '/datos/') {
        await regions.first().focus();
        const isFocused = await regions.first().evaluate((el) => document.activeElement === el);
        expect(isFocused, '.table-scroll[tabindex="0"][role="region"] on /datos/ must accept keyboard focus').toBe(
          true,
        );
      }
    }

    await page.goto('/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/');

    await page.locator('header').getByRole('button', { name: /Buscar/i }).click();
    const dialog = page.locator('dialog[open]');
    await expect(dialog).toBeVisible();

    const overscroll = await dialog.evaluate((el) => {
      const s = getComputedStyle(el);
      return {
        shorthand: s.overscrollBehavior,
        y: s.overscrollBehaviorY,
      };
    });
    expect(
      overscroll.shorthand.includes('contain') || overscroll.y === 'contain',
      `Native <dialog> must enforce overscroll-behavior: contain (got ${JSON.stringify(overscroll)})`,
    ).toBe(true);

    await page.keyboard.press('Escape');
    await expect(page.locator('dialog[open]')).toHaveCount(0);
  });
});

// ============================================================================
// Tier 3 — Cross-Feature Interactivity
// ============================================================================

test.describe('Tier 3 — Cross-Feature Interactivity', () => {
  test('offline search <dialog> opens via Buscar button and / shortcut, closes on single Escape, filters live with Entre Ríos disambiguation, and navigates directly', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/');

    // 1. Open via Buscar button, close on single Escape press.
    await page.locator('header').getByRole('button', { name: /Buscar/i }).click();
    const openDialog = page.locator('dialog[open]');
    await expect(openDialog).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('dialog[open]')).toHaveCount(0);

    // 2. Open via `/` keyboard shortcut on page body, close on single Escape press.
    await page.locator('main h1').click();
    await page.keyboard.press('/');
    await expect(openDialog).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('dialog[open]')).toHaveCount(0);

    // 3. Re-open and test live offline filtering across domain entities.
    await page.locator('header').getByRole('button', { name: /Buscar/i }).click();
    await expect(openDialog).toBeVisible();
    const input = openDialog.locator('input[type="search"], input[type="text"], input').first();
    await expect(input).toBeVisible();

    // Query: "La Paz"
    await input.fill('La Paz');
    const options = openDialog.locator('[role="option"]');
    await expect.poll(async () => options.count()).toBeGreaterThan(0);
    await expect(openDialog).toContainText('La Paz');

    // Query: "Entre Ríos" — MUST return TWO distinct disambiguated results (Cochabamba & Tarija)
    await input.fill('Entre Ríos');
    await expect
      .poll(async () => {
        const texts = await options.allInnerTexts();
        return texts.filter((t) => /Entre Ríos/i.test(t)).length;
      })
      .toBeGreaterThanOrEqual(2);

    const entreRiosTexts = (await options.allInnerTexts()).filter((t) => /Entre Ríos/i.test(t));
    expect(
      entreRiosTexts.some((t) => /Cochabamba/i.test(t)),
      `Expected an "Entre Ríos" search result disambiguated with Cochabamba, got: ${JSON.stringify(entreRiosTexts)}`,
    ).toBe(true);
    expect(
      entreRiosTexts.some((t) => /Tarija/i.test(t)),
      `Expected an "Entre Ríos" search result disambiguated with Tarija, got: ${JSON.stringify(entreRiosTexts)}`,
    ).toBe(true);

    // Query: "Violencia"
    await input.fill('Violencia');
    await expect.poll(async () => options.count()).toBeGreaterThan(0);
    await expect(openDialog).toContainText(/Violencia/i);

    // Query: "Observatorios"
    await input.fill('Observatorios');
    await expect.poll(async () => options.count()).toBeGreaterThan(0);
    await expect(openDialog).toContainText(/Observatorios/i);

    // 4. Navigate to department via search result.
    await input.fill('Cochabamba');
    const deptLink = openDialog.locator('a[href*="/departamentos/"]').first();
    await expect(deptLink).toBeVisible();
    await deptLink.click();
    await page.waitForURL(/\/departamentos\/\?.*depto=/i);
    await waitForRouteReady(page, '/departamentos/');

    const deptParam = new URL(page.url()).searchParams.get('depto') || '';
    expect(normalizeSpanish(deptParam)).toBe('cochabamba');

    // 5. Open search again and navigate to dataset via `/datos/?tabla=...`.
    await page.locator('header').getByRole('button', { name: /Buscar/i }).click();
    await expect(openDialog).toBeVisible();
    const input2 = openDialog.locator('input[type="search"], input[type="text"], input').first();
    await input2.fill('Capacidad');
    const datasetLink = openDialog.locator('a[href*="/datos/"]').first();
    await expect(datasetLink).toBeVisible();
    await datasetLink.click();
    await page.waitForURL(/\/datos\/\?.*tabla=/i);
    await waitForRouteReady(page, '/datos/');

    const tablaParam = new URL(page.url()).searchParams.get('tabla') || '';
    expect(normalizeSpanish(tablaParam)).toBe('capacidad');

    monitors.assertClean('Tier 3 offline search dialog');
  });

  test('Bolivia choropleth on / toggles Denuncias <-> Tasa values and navigates to /departamentos/?depto=... on click', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/');

    const initialLabels = await readChoroplethLabels(page);
    expect(Object.keys(initialLabels)).toHaveLength(9);

    // Default-agnostic toggle check: works whether `/` defaults to Denuncias or Tasa,
    // and asserts >= 5 department aria-label changes in BOTH directions.
    const toggledToTasa = await toggleMetric(page, /tasa/i);
    let changedAfterTasa = 0;
    if (toggledToTasa) {
      try {
        await expect
          .poll(async () => countChangedMapEntries(initialLabels, await readChoroplethLabels(page)), {
            timeout: 2500,
          })
          .toBeGreaterThanOrEqual(5);
        changedAfterTasa = countChangedMapEntries(initialLabels, await readChoroplethLabels(page));
      } catch {
        changedAfterTasa = countChangedMapEntries(initialLabels, await readChoroplethLabels(page));
      }
    }

    if (changedAfterTasa >= 5) {
      const tasaLabels = await readChoroplethLabels(page);
      const toggledBack = await toggleMetric(page, /denuncias|total/i);
      expect(
        toggledBack,
        'Expected a visible metric control to switch choropleth back to Denuncias on /',
      ).toBe(true);
      await expect
        .poll(async () => countChangedMapEntries(tasaLabels, await readChoroplethLabels(page)))
        .toBeGreaterThanOrEqual(5);
    } else {
      const toggledToDenuncias = await toggleMetric(page, /denuncias|total/i);
      expect(
        toggledToDenuncias,
        'Expected a visible metric control to switch choropleth to Denuncias on /',
      ).toBe(true);
      await expect
        .poll(async () => countChangedMapEntries(initialLabels, await readChoroplethLabels(page)))
        .toBeGreaterThanOrEqual(5);

      const denunciasLabels = await readChoroplethLabels(page);
      const toggledBackToTasa = await toggleMetric(page, /tasa/i);
      expect(
        toggledBackToTasa,
        'Expected a visible metric control to switch choropleth back to Tasa on /',
      ).toBe(true);
      await expect
        .poll(async () => countChangedMapEntries(denunciasLabels, await readChoroplethLabels(page)))
        .toBeGreaterThanOrEqual(5);
    }

    // Clicking Cochabamba on the Bolivia map navigates to /departamentos/?depto=Cochabamba
    await clickDepartmentPath(page, 'Cochabamba');
    await page.waitForURL(/\/departamentos\/\?.*depto=/i);
    await waitForRouteReady(page, '/departamentos/');

    const deptoParam = new URL(page.url()).searchParams.get('depto') || '';
    expect(normalizeSpanish(deptoParam)).toBe('cochabamba');

    monitors.assertClean('Tier 3 choropleth on /');
  });

  test('Bolivia choropleth on /departamentos/ reacts to analytical controls and updates selection state on click', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/departamentos/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/departamentos/');

    const beforeLabels = await readChoroplethLabels(page);
    expect(Object.keys(beforeLabels)).toHaveLength(9);

    // Opaque-box control probe: change crime series, metric, or year and confirm map labels update.
    let mapUpdated = false;
    const main = page.locator('main');

    // Try visible <select> controls first (crime series / year / metric).
    const selects = main.locator('select');
    const selectCount = await selects.count();
    for (let i = 0; i < selectCount && !mapUpdated; i += 1) {
      const sel = selects.nth(i);
      if (!(await sel.isVisible())) continue;
      const altValue = await sel.evaluate((el) => {
        const current = el.value;
        for (const opt of el.options) {
          if (!opt.disabled && opt.value !== current) return opt.value;
        }
        return null;
      });
      if (altValue === null) continue;
      await sel.selectOption(altValue);
      try {
        await expect
          .poll(async () => countChangedMapEntries(beforeLabels, await readChoroplethLabels(page)), {
            timeout: 3000,
          })
          .toBeGreaterThanOrEqual(3);
        mapUpdated = true;
      } catch {
        // Continue trying other analytical controls.
      }
    }

    // Fallback: try metric/series radio or toggle buttons if <select> did not drive the map.
    if (!mapUpdated) {
      const toggled =
        (await toggleMetric(page, /tasa/i)) || (await toggleMetric(page, /denuncias|total/i));
      if (toggled) {
        await expect
          .poll(async () => countChangedMapEntries(beforeLabels, await readChoroplethLabels(page)))
          .toBeGreaterThanOrEqual(3);
        mapUpdated = true;
      }
    }

    expect(
      mapUpdated,
      'Changing crime/metric/year control on /departamentos/ must update choropleth [data-depto] aria-label values',
    ).toBe(true);

    // Click Santa Cruz and verify selected state + page context using web-first locators
    // that natively retry across Observable JS <svg> DOM replacements.
    await clickDepartmentPath(page, 'Santa Cruz');
    const selectedSantaCruz = page.locator(
      'svg path[data-depto="Santa Cruz"][aria-pressed="true"], svg path[data-depto="Santa Cruz"].is-selected',
    );
    await expect(
      selectedSantaCruz,
      'Clicking Santa Cruz on /departamentos/ must mark its choropleth path as selected',
    ).toHaveCount(1);
    await expect(main).toContainText('Santa Cruz');

    // Click La Paz and verify selection transfers cleanly.
    await clickDepartmentPath(page, 'La Paz');
    const selectedLaPaz = page.locator(
      'svg path[data-depto="La Paz"][aria-pressed="true"], svg path[data-depto="La Paz"].is-selected',
    );
    await expect(
      selectedLaPaz,
      'Clicking La Paz on /departamentos/ must mark its choropleth path as selected',
    ).toHaveCount(1);
    await expect(
      selectedSantaCruz,
      'Selecting La Paz must clear selected state from Santa Cruz',
    ).toHaveCount(0);
    await expect(main).toContainText('La Paz');

    monitors.assertClean('Tier 3 choropleth on /departamentos/');
  });

  test('/datos/ supports dataset switching, live filtering, column sorting with DOM reorder, and local CSV download', async ({
    page,
    request,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/datos/', { waitUntil: 'load' });
    await waitForRouteReady(page, '/datos/');

    const headersByDataset = {};
    for (const target of [
      { slug: 'departamentos', label: 'Departamentos' },
      { slug: 'capacidad', label: 'Capacidad' },
      { slug: 'capitales', label: 'Capitales' },
      { slug: 'cobertura', label: 'Cobertura' },
    ]) {
      await selectDataset(page, target.label, target.slug);
      const headers = await page.evaluate(() =>
        Array.from(document.querySelectorAll('main .table-scroll table thead th')).map((th) =>
          (th.innerText || th.textContent || '').trim(),
        ),
      );
      expect(headers.length, `Dataset "${target.label}" must have >= 3 columns`).toBeGreaterThanOrEqual(
        3,
      );
      for (const h of headers) {
        expect(
          new RegExp(SNAKE_CASE_RE.source).test(h),
          `Header "${h}" in dataset "${target.label}" must not expose raw snake_case`,
        ).toBe(false);
      }
      headersByDataset[target.slug] = headers;
    }

    expect(headersByDataset.capacidad).not.toEqual(headersByDataset.departamentos);
    expect(headersByDataset.cobertura).not.toEqual(headersByDataset.capitales);

    // Live text filtering on Cobertura (114 rows)
    const rowsLocator = page.locator('main .table-scroll table tbody tr');
    const initialRowCount = await rowsLocator.count();
    expect(initialRowCount, 'Cobertura dataset must show > 10 rows before filtering').toBeGreaterThan(
      10,
    );

    const filterInput = page
      .locator('main input[type="search"], main input[type="text"]')
      .first();
    await expect(filterInput, 'Expected a visible table search/filter input on /datos/').toBeVisible();

    await filterInput.fill('Cochabamba');
    await expect
      .poll(async () => {
        const count = await rowsLocator.count();
        return count > 0 && count < initialRowCount;
      })
      .toBe(true);
    await expect(page.locator('main .table-scroll table tbody')).toContainText('Cochabamba');

    await filterInput.fill('');
    await expect.poll(async () => rowsLocator.count()).toBe(initialRowCount);

    // Column sorting toggle & DOM row reorder
    await verifyTableSortTogglesAndReorders(page);

    // Local active-dataset CSV download link corresponds to active Cobertura dataset and returns HTTP 200
    const expectedCoberturaFile = DATASET_FILES.cobertura;
    const localCsvHrefs = await page.evaluate(() => {
      const matches = [];
      const links = Array.from(document.querySelectorAll('main a[href]'));
      for (const a of links) {
        try {
          const resolved = new URL(a.getAttribute('href') || '', window.location.href);
          if (
            (resolved.hostname === '127.0.0.1' || resolved.hostname === 'localhost') &&
            /\.csv(?:$|[?#])/i.test(resolved.pathname)
          ) {
            matches.push(resolved.toString());
          }
        } catch {
          // Ignore malformed hrefs.
        }
      }
      return matches;
    });

    const localCsvHref =
      localCsvHrefs.find((href) =>
        new URL(href).pathname.toLowerCase().endsWith(expectedCoberturaFile),
      ) ?? null;

    expect(
      localCsvHref,
      `Expected active local CSV download link for Cobertura (${expectedCoberturaFile}) on /datos/, found: ${JSON.stringify(localCsvHrefs)}`,
    ).not.toBeNull();
    const csvRes = await request.get(localCsvHref);
    expect(csvRes.status(), `Local CSV download ${localCsvHref} must return HTTP 200`).toBe(200);
    const csvBody = await csvRes.text();
    const csvLines = csvBody.trim().split(/\r?\n/);
    expect(csvLines.length, 'Downloaded CSV must contain header plus data rows').toBeGreaterThan(5);
    expect(csvLines[0], 'Downloaded CSV header must be comma-delimited').toContain(',');

    monitors.assertClean('Tier 3 /datos/ interactivity');
  });

  test('/metodologia/ redirect lands on interactive /documentos/ with expandable methodological notes', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);
    await page.goto('/metodologia/', { waitUntil: 'commit' });
    await page.waitForURL(/\/documentos\/(?:#.*)?$/);
    await waitForRouteReady(page, '/documentos/');

    const firstNote = page.locator('#notas details').first();
    await expect(firstNote).toBeVisible();
    await firstNote.locator('summary').click();
    await expect(firstNote).toHaveAttribute('open', '');

    monitors.assertClean('Tier 3 /metodologia/ -> /documentos/ interactivity');
  });
});

// ============================================================================
// Tier 4 — End-to-End Civic User Journeys
// ============================================================================

test.describe('Tier 4 — End-to-End Civic User Journeys', () => {
  test('full multi-route citizen journey across /, /departamentos/, /municipios/, /datos/, and /documentos/ with zero errors or external requests', async ({
    page,
  }) => {
    const monitors = attachRuntimeMonitors(page);

    // Step 1: Start at `/` (Resumen)
    const initialRes = await page.goto('/', { waitUntil: 'load' });
    expect(initialRes?.status()).toBe(200);
    await waitForRouteReady(page, '/');
    await expect(page.locator('main h1')).toHaveText('Resumen');

    // Step 2: Click Potosí on the Bolivia choropleth -> lands on `/departamentos/?depto=...` with Potosí selected
    await clickDepartmentPath(page, 'Potosí');
    await page.waitForURL(/\/departamentos\/\?.*depto=/i);
    await waitForRouteReady(page, '/departamentos/');

    const deptoParam = new URL(page.url()).searchParams.get('depto') || '';
    expect(normalizeSpanish(deptoParam)).toBe('potosi');

    const selectedPotosi = page.locator(
      'svg path[data-depto="Potosí"][aria-pressed="true"], svg path[data-depto="Potosí"].is-selected',
    );
    await expect(
      selectedPotosi,
      'Deep-linking to /departamentos/?depto=Potosí must mark Potosí as selected on the choropleth',
    ).toHaveCount(1);

    // Step 3: Open offline search `<dialog>` via `Control+k` -> search "Entre Ríos" -> select Tarija -> `/municipios/?municipio=...&depto=...`
    await page.locator('main h1').click();
    await page.keyboard.press('Control+k');
    const dialog = page.locator('dialog[open]');
    await expect(dialog, 'Control+k shortcut must open the native search <dialog>').toBeVisible();

    const searchInput = dialog.locator('input[type="search"], input[type="text"], input').first();
    await searchInput.fill('Entre Ríos');

    const tarijaResult = dialog
      .locator('[role="option"] a')
      .filter({ hasText: /Entre Ríos/i })
      .filter({ hasText: /Tarija/i })
      .first();
    await expect(
      tarijaResult,
      'Search for "Entre Ríos" must offer disambiguated Tarija municipality link',
    ).toBeVisible();
    await tarijaResult.click();

    await page.waitForURL(/\/municipios\/\?/i);
    await waitForRouteReady(page, '/municipios/');
    const muniUrl = new URL(page.url());
    expect(normalizeSpanish(muniUrl.searchParams.get('municipio') || '')).toBe('entre rios');
    expect(normalizeSpanish(muniUrl.searchParams.get('depto') || '')).toBe('tarija');

    // Step 4: Navigate via top nav to `/datos/` -> select `Capacidad` -> sort column and verify row order changes
    await page.locator('header nav').getByRole('link', { name: 'Datos', exact: true }).click();
    await page.waitForURL(/\/datos\/$/);
    await waitForRouteReady(page, '/datos/');

    await selectDataset(page, 'Capacidad', 'capacidad');
    await verifyTableSortTogglesAndReorders(page);

    // Step 5: Navigate via top nav to `/documentos/` -> expand a collapsible `<details>` note and confirm content is visible
    await page.locator('header nav').getByRole('link', { name: 'Documentos', exact: true }).click();
    await page.waitForURL(/\/documentos\/$/);
    await waitForRouteReady(page, '/documentos/');

    const noteDetails = page.locator('#notas details').first();
    await expect(noteDetails).toBeVisible();
    const wasInitiallyOpen = await noteDetails.evaluate((el) => el.hasAttribute('open'));
    if (wasInitiallyOpen) {
      await noteDetails.locator('summary').click();
      await expect(noteDetails).not.toHaveAttribute('open', '');
    }
    await noteDetails.locator('summary').click();
    await expect(noteDetails).toHaveAttribute('open', '');

    const noteBodyText = await noteDetails.evaluate((el) => {
      const summary = el.querySelector('summary');
      const full = (el.innerText || '').trim();
      const summaryText = summary ? (summary.innerText || '').trim() : '';
      return full.replace(summaryText, '').trim();
    });
    expect(
      noteBodyText.length,
      'Expanded methodological <details> note must reveal non-empty explanatory prose',
    ).toBeGreaterThan(20);

    // Step 6: Zero errors and zero external requests across the entire 5-route citizen journey
    monitors.assertClean('Tier 4 full multi-route citizen journey');
  });
});
