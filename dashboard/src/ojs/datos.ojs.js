import * as d3 from 'd3';
import {
  DATASETS,
  getDatasetBySlug,
  normalizeTextKey,
  sanitizeCellValue,
} from '../data/catalog.js';
import {
  fmtInt,
  getBaseUrl,
  makeLinkCell,
  renderEditorialTable,
  resolveDataUrl,
  toNum,
} from './runtime.js';

const NUMERIC_TYPES = new Set(['int', 'dec', 'pct', 'signedPct']);

function buildDisplayColumns(dataset) {
  return dataset.columns.map((col) => {
    if (col.type === 'url') {
      const linkLabel = dataset.slug === 'observatorios' ? 'Sitio web ↗' : 'Enlace ↗';
      return {
        ...col,
        sortable: false,
        format: (val) => {
          if (val && /^https?:\/\//i.test(String(val))) {
            return makeLinkCell(val, linkLabel);
          }
          if (dataset.slug === 'bibliografia') {
            return 'Edición impresa';
          }
          return '—';
        },
      };
    }

    if (dataset.slug === 'bibliografia' && col.key === 'anio') {
      return {
        ...col,
        format: (val) => {
          const n = toNum(val);
          return n !== null ? String(Math.round(n)) : 'Sin fecha';
        },
      };
    }

    return { ...col };
  });
}

function sanitizePublication(text) {
  return String(text || '')
    .replace(/\s*\([^)]*DOI[^)]*\)/gi, '')
    .replace(/\s*\([^)]*HTTP\s*\d+[^)]*\)/gi, '')
    .replace(/\bDOI\s*:?\s*10\.\d{4,9}\/\S+/gi, '')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

function sanitizeDatasetRows(dataset, rawRows) {
  return rawRows.map((rawRow) => {
    const cleanRow = {};
    const searchParts = [];

    for (const col of dataset.columns) {
      const rawVal = rawRow?.[col.key];

      if (NUMERIC_TYPES.has(col.type)) {
        const numVal = toNum(rawVal);
        cleanRow[col.key] = numVal;
        if (numVal !== null) {
          searchParts.push(String(numVal));
        } else if (dataset.slug === 'bibliografia' && col.key === 'anio') {
          searchParts.push('sin fecha');
        }
      } else if (col.type === 'url') {
        const cleanUrl = sanitizeCellValue(dataset.slug, col.key, rawVal, rawRow);
        cleanRow[col.key] = cleanUrl;
        if (!cleanUrl && dataset.slug === 'bibliografia') {
          searchParts.push('edicion impresa');
        }
      } else {
        let cleanText = sanitizeCellValue(dataset.slug, col.key, rawVal, rawRow);
        if (dataset.slug === 'bibliografia' && col.key === 'revista_o_editorial') {
          cleanText = sanitizePublication(cleanText) || '—';
        }
        cleanRow[col.key] = cleanText;
        if (cleanText) {
          searchParts.push(cleanText);
        }
      }
    }

    Object.defineProperty(cleanRow, '__searchText', {
      value: normalizeTextKey(searchParts.join(' ')),
      enumerable: false,
    });

    return cleanRow;
  });
}

function filterRows(rows, query) {
  const norm = normalizeTextKey(query);
  if (!norm) return rows;
  const tokens = norm.split(/\s+/).filter(Boolean);
  if (tokens.length === 0) return rows;
  return rows.filter((row) => {
    const hay = row.__searchText || '';
    return tokens.every((tok) => hay.includes(tok));
  });
}

function syncUrlState(slug, query) {
  try {
    const url = new URL(window.location.href);
    url.searchParams.set('tabla', slug);
    const trimmed = String(query || '').trim();
    if (trimmed) {
      url.searchParams.set('q', trimmed);
    } else {
      url.searchParams.delete('q');
    }
    url.hash = '';
    window.history.replaceState(null, '', `${url.pathname}${url.search}`);
  } catch {
    // Ignore history API restrictions in unusual environments.
  }
}

export function mountDatosOjs() {
  const root = document.getElementById('datos-explorer-root');
  if (!root || root.dataset.mounted === 'true') return;
  root.dataset.mounted = 'true';

  const tablist = document.getElementById('datos-tablist');
  const tabButtons = Array.from(root.querySelectorAll('[role="tab"][data-dataset-slug]'));
  const descEl = document.getElementById('datos-dataset-desc');
  const filterInput = document.getElementById('datos-filter-input');
  const clearBtn = document.getElementById('datos-clear-btn');
  const countBadge = document.getElementById('datos-count-badge');
  const downloadBtn = document.getElementById('datos-download-btn');
  const tabpanel = document.getElementById('datos-tabpanel');
  const statusEl = document.getElementById('datos-table-status');
  const tableMount = document.getElementById('datos-table-mount');

  if (!tablist || tabButtons.length === 0 || !tableMount) return;

  const validSlugs = new Set(DATASETS.map((d) => d.slug));
  const cache = new Map();
  let requestSeq = 0;

  const initialParams = new URLSearchParams(window.location.search);
  const requestedSlug = (initialParams.get('tabla') || '').trim().toLowerCase();
  let activeSlug = validSlugs.has(requestedSlug) ? requestedSlug : DATASETS[0].slug;
  let searchQuery = initialParams.get('q') || '';

  if (filterInput) {
    filterInput.value = searchQuery;
  }

  function updateClearVisibility() {
    if (!clearBtn) return;
    clearBtn.hidden = String(searchQuery || '').trim().length === 0;
  }

  function updateChrome(dataset) {
    for (const btn of tabButtons) {
      const isSelected = btn.dataset.datasetSlug === dataset.slug;
      btn.setAttribute('aria-selected', isSelected ? 'true' : 'false');
      btn.setAttribute('tabindex', isSelected ? '0' : '-1');
      btn.classList.toggle('is-active', isSelected);
    }

    if (tabpanel) {
      tabpanel.setAttribute('aria-labelledby', `tab-${dataset.slug}`);
    }

    if (descEl) {
      descEl.textContent = dataset.subtitle;
    }

    if (downloadBtn) {
      const base = getBaseUrl();
      downloadBtn.href = `${base}data/${dataset.file}`;
      downloadBtn.setAttribute('download', dataset.file);
    }

    updateClearVisibility();
  }

  function setStatus(message, isError = false) {
    if (!statusEl) return;
    if (!message) {
      statusEl.hidden = true;
      statusEl.textContent = '';
      statusEl.classList.remove('is-error');
      return;
    }
    statusEl.hidden = false;
    statusEl.textContent = message;
    statusEl.classList.toggle('is-error', isError);
  }

  function updateCount(visibleCount, totalCount) {
    if (!countBadge) return;
    countBadge.textContent = `${fmtInt(visibleCount)} de ${fmtInt(totalCount)} registros`;
  }

  async function loadDataset(dataset) {
    if (cache.has(dataset.slug)) {
      return cache.get(dataset.slug);
    }
    const url = resolveDataUrl(`data/${dataset.file}`);
    const rawRows = await d3.csv(url);
    const sanitized = sanitizeDatasetRows(dataset, rawRows);
    cache.set(dataset.slug, sanitized);
    return sanitized;
  }

  function renderCurrentTable(dataset, allRows) {
    const filtered = filterRows(allRows, searchQuery);
    updateCount(filtered.length, allRows.length);
    setStatus('');

    const columns = buildDisplayColumns(dataset);
    renderEditorialTable(tableMount, {
      rows: filtered,
      columns,
      ariaLabel: dataset.title,
      initialSort: dataset.defaultSort || null,
      emptyMessage: 'Sin registros que coincidan con el filtro ingresado.',
    });
  }

  async function activateDataset(slug, { updateUrl = false, resetFilter = false } = {}) {
    const dataset = getDatasetBySlug(slug);
    activeSlug = dataset.slug;

    if (resetFilter) {
      searchQuery = '';
      if (filterInput) filterInput.value = '';
    }

    updateChrome(dataset);

    if (updateUrl) {
      syncUrlState(dataset.slug, searchQuery);
    }

    const seq = ++requestSeq;
    const isCached = cache.has(dataset.slug);

    if (!isCached) {
      if (tabpanel) tabpanel.setAttribute('aria-busy', 'true');
      if (countBadge) countBadge.textContent = 'Cargando…';
      setStatus('Cargando registros de la tabla…');
    }

    try {
      const rows = await loadDataset(dataset);
      if (seq !== requestSeq) return;
      if (tabpanel) tabpanel.removeAttribute('aria-busy');
      renderCurrentTable(dataset, rows);
    } catch {
      if (seq !== requestSeq) return;
      if (tabpanel) tabpanel.removeAttribute('aria-busy');
      if (countBadge) countBadge.textContent = '0 de 0 registros';
      tableMount.innerHTML = '';
      setStatus('No fue posible cargar los registros de este conjunto de datos.', true);
    }
  }

  tabButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const slug = btn.dataset.datasetSlug;
      if (!slug || slug === activeSlug) return;
      activateDataset(slug, { updateUrl: true, resetFilter: true });
    });
  });

  tablist.addEventListener('keydown', (event) => {
    const currentIdx = tabButtons.findIndex((b) => b === document.activeElement);
    if (currentIdx === -1) return;

    let nextIdx = -1;
    if (event.key === 'ArrowRight') {
      nextIdx = (currentIdx + 1) % tabButtons.length;
    } else if (event.key === 'ArrowLeft') {
      nextIdx = (currentIdx - 1 + tabButtons.length) % tabButtons.length;
    } else if (event.key === 'Home') {
      nextIdx = 0;
    } else if (event.key === 'End') {
      nextIdx = tabButtons.length - 1;
    }

    if (nextIdx >= 0) {
      event.preventDefault();
      const targetBtn = tabButtons[nextIdx];
      targetBtn.focus();
      const slug = targetBtn.dataset.datasetSlug;
      if (slug && slug !== activeSlug) {
        activateDataset(slug, { updateUrl: true, resetFilter: true });
      }
    }
  });

  if (filterInput) {
    filterInput.addEventListener('input', () => {
      searchQuery = filterInput.value;
      updateClearVisibility();
      syncUrlState(activeSlug, searchQuery);
      const dataset = getDatasetBySlug(activeSlug);
      const cachedRows = cache.get(dataset.slug);
      if (cachedRows) {
        renderCurrentTable(dataset, cachedRows);
      }
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      searchQuery = '';
      if (filterInput) {
        filterInput.value = '';
        filterInput.focus();
      }
      updateClearVisibility();
      syncUrlState(activeSlug, '');
      const dataset = getDatasetBySlug(activeSlug);
      const cachedRows = cache.get(dataset.slug);
      if (cachedRows) {
        renderCurrentTable(dataset, cachedRows);
      }
    });
  }

  activateDataset(activeSlug, { updateUrl: false, resetFilter: false });
}
