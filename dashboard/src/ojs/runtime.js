import { Runtime } from '@observablehq/runtime';
import { Inspector } from '@observablehq/inspector';
import { Library } from '@observablehq/stdlib';
import * as Plot from '@observablehq/plot';
import * as Inputs from '@observablehq/inputs';
import * as d3 from 'd3';
import '@observablehq/inputs/dist/index.css';

export const PALETTE = {
  // Restrained editorial civic-data tokens (portales.mp.gob.bo)
  accent: '#1D4E6E',
  accentSoft: '#EBF2F6',
  danger: '#B84A39',
  dangerSoft: '#F9ECEA',
  warn: '#C27D2C',
  warnSoft: '#FBF4EA',
  ink: '#1B2024',
  inkMuted: '#5A626A',
  inkSubtle: '#848C94',
  border: '#E4E2DC',
  borderStrong: '#CBC8BF',
  bg: '#FAFAF8',
  surface: '#FFFFFF',

  // Backwards-compatible aliases mapped to restrained editorial palette
  primary: '#1D4E6E',
  primaryDark: '#143952',
  green: '#3D6B5E',
  purple: '#6B5478',
  cyan: '#3A748A',
  dark: '#1B2024',
  slate: '#5A626A',
  muted: '#848C94',
  light: '#CBC8BF',
  grid: '#E4E2DC',
};

export const EDITORIAL_CATEGORICAL = [
  '#1D4E6E',
  '#B84A39',
  '#C27D2C',
  '#3D6B5E',
  '#5A626A',
  '#3A748A',
  '#8C5A4B',
  '#6B5478',
  '#848C94',
];

export const GOOGLE_CATEGORICAL = EDITORIAL_CATEGORICAL;

export const PLOT_STYLE = {
  background: 'transparent',
  color: '#1B2024',
  fontSize: '12px',
  fontFamily: "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif",
};

export function getBaseUrl() {
  const raw = document.body?.dataset?.base || '/';
  return raw.endsWith('/') ? raw : `${raw}/`;
}

export function resolveDataUrl(relativePath) {
  const base = getBaseUrl();
  const clean = String(relativePath || '').replace(/^\/+/, '');
  return new URL(clean, new URL(base, window.location.origin)).toString();
}

export function resolveEl(target) {
  if (!target) return null;
  if (typeof target === 'string') return document.querySelector(target);
  return target;
}

export function createOjsModule() {
  const builtins = Object.assign(new Library(), {
    Plot: () => Plot,
    Inputs: () => Inputs,
    d3: () => d3,
  });
  const runtime = new Runtime(builtins);
  const main = runtime.module();
  main.define('baseUrl', () => getBaseUrl());
  return { runtime, main, Plot, Inputs, d3 };
}

export function defineView(main, name, target, fn, deps = []) {
  const el = resolveEl(target);
  if (!el) return null;
  el.innerHTML = '';
  main.variable(Inspector.into(el)()).define(`viewof ${name}`, deps, fn);
  return main.variable().define(name, ['Generators', `viewof ${name}`], (G, view) => G.input(view));
}

export function defineChart(main, name, target, fn, deps = []) {
  const el = resolveEl(target);
  if (!el) return null;
  el.innerHTML = '';
  return main.variable(Inspector.into(el)()).define(name, deps, fn);
}

export function defineResponsiveWidth(main, target, minWidth = 300, maxWidth = 1140) {
  const el = resolveEl(target);
  const clamp = (w) => Math.max(minWidth, Math.min(maxWidth, Math.floor(w || 860)));
  return main.define('width', ['Generators'], (Generators) =>
    Generators.observe((notify) => {
      let timer = null;
      const measure = () => {
        const w = el ? el.getBoundingClientRect().width : window.innerWidth - 48;
        notify(clamp(w));
      };
      measure();
      const ro =
        typeof ResizeObserver !== 'undefined' && el
          ? new ResizeObserver(() => {
              clearTimeout(timer);
              timer = setTimeout(measure, 100);
            })
          : null;
      if (ro && el) ro.observe(el);
      const onResize = () => {
        clearTimeout(timer);
        timer = setTimeout(measure, 100);
      };
      window.addEventListener('resize', onResize);
      return () => {
        clearTimeout(timer);
        if (ro) ro.disconnect();
        window.removeEventListener('resize', onResize);
      };
    }),
  );
}

export function toNum(v) {
  if (v === null || v === undefined) return null;
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  const s = String(v).trim();
  if (!s || s === 'NA' || s === 'NaN') return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}

export function fmtInt(v) {
  const n = toNum(v);
  if (n === null) return '—';
  return Math.round(n).toLocaleString('es-BO');
}

export function fmtDec(v, digits = 1) {
  const n = toNum(v);
  if (n === null) return '—';
  return n.toLocaleString('es-BO', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function fmtPct(v, digits = 1) {
  const n = toNum(v);
  if (n === null) return '—';
  return `${fmtDec(n, digits)}%`;
}

export function fmtSignedPct(v, digits = 1) {
  const n = toNum(v);
  if (n === null) return '—';
  const sign = n > 0 ? '+' : '';
  return `${sign}${fmtDec(n, digits)}%`;
}

export function makeLinkCell(url, label = 'Abrir ↗') {
  if (!url || url === 'NA' || !/^https?:\/\//i.test(String(url))) {
    return document.createTextNode('—');
  }
  const a = document.createElement('a');
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  a.textContent = label;
  return a;
}

function resolveLookupValue(valuesByDepto, depto) {
  if (!valuesByDepto) return null;
  if (valuesByDepto instanceof Map) {
    return toNum(valuesByDepto.get(depto));
  }
  if (typeof valuesByDepto === 'object') {
    return toNum(valuesByDepto[depto]);
  }
  return null;
}

const SHORT_DEPT_LABELS = {
  'Santa Cruz': 'Santa Cruz',
  'La Paz': 'La Paz',
  Cochabamba: 'Cochabamba',
  Chuquisaca: 'Chuquisaca',
  Potosí: 'Potosí',
  Oruro: 'Oruro',
  Tarija: 'Tarija',
  Beni: 'Beni',
  Pando: 'Pando',
};

const LABEL_OFFSETS = {
  Chuquisaca: [4, 4],
  Cochabamba: [0, 2],
  Oruro: [-2, 2],
  'La Paz': [-4, 10],
  Potosí: [-4, 6],
  Tarija: [2, 2],
  Beni: [0, 4],
  Pando: [0, 2],
  'Santa Cruz': [0, 0],
};

/**
 * Render an interactive offline SVG choropleth map of Bolivia's 9 departments.
 *
 * Accepts either `(containerElOrSelector, options)` or `(null, options)`
 * so it works both imperatively and inside Observable JS `defineChart` cells.
 */
export function renderBoliviaChoropleth(container, options = {}) {
  const opts =
    container && typeof container === 'object' && !(container instanceof Element)
      ? container
      : options;
  const host = container instanceof Element || typeof container === 'string'
    ? resolveEl(container)
    : null;

  const {
    geojson,
    valuesByDepto = {},
    formatValue = (v) => fmtInt(v),
    legendLabel = 'Valor departamental',
    selectedDepto = null,
    onSelect = null,
    colorRange = ['#EBF2F6', '#1D4E6E'],
    emptyLabel = 'Sin dato',
  } = opts;

  const wrap = document.createElement('div');
  wrap.className = 'choropleth-wrap';

  if (!geojson || !Array.isArray(geojson.features) || geojson.features.length === 0) {
    wrap.textContent = 'Mapa no disponible.';
    if (host) {
      host.innerHTML = '';
      host.appendChild(wrap);
    }
    return wrap;
  }

  const stage = document.createElement('div');
  stage.className = 'choropleth-stage';

  const tooltip = document.createElement('div');
  tooltip.className = 'choropleth-tooltip';
  tooltip.hidden = true;
  tooltip.setAttribute('aria-live', 'polite');

  const values = geojson.features
    .map((f) => resolveLookupValue(valuesByDepto, f.properties?.departamento))
    .filter((v) => v !== null);

  const minVal = values.length ? d3.min(values) : 0;
  const maxVal = values.length ? d3.max(values) : 1;
  const domainMax = maxVal === minVal ? minVal + 1 : maxVal;

  const colorScale = d3
    .scaleSequential()
    .domain([minVal, domainMax])
    .interpolator(d3.interpolateRgb(colorRange[0], colorRange[1]));

  const width = 460;
  const height = 490;
  const projection = d3.geoMercator().fitExtent(
    [
      [18, 16],
      [width - 18, height - 16],
    ],
    geojson,
  );
  const pathGen = d3.geoPath(projection);

  const svg = d3
    .create('svg')
    .attr('class', 'choropleth-svg')
    .attr('viewBox', `0 0 ${width} ${height}`)
    .attr('role', 'group')
    .attr('aria-label', 'Mapa departamental de Bolivia');

  const mapGroup = svg.append('g').attr('class', 'choropleth-departments');

  function showTooltip(feature, val) {
    const depto = feature.properties?.departamento || '';
    const capital = feature.properties?.capital || '';
    const formatted = val !== null ? formatValue(val) : emptyLabel;
    tooltip.innerHTML = '';
    const titleEl = document.createElement('strong');
    titleEl.textContent = depto;
    const valEl = document.createElement('div');
    valEl.textContent = formatted;
    tooltip.append(titleEl, valEl);
    if (capital) {
      const capEl = document.createElement('div');
      capEl.style.color = '#5A626A';
      capEl.style.fontSize = '0.72rem';
      capEl.textContent = `Capital: ${capital}`;
      tooltip.appendChild(capEl);
    }
    tooltip.hidden = false;
  }

  function hideTooltip() {
    tooltip.hidden = true;
  }

  for (const feature of geojson.features) {
    const depto = feature.properties?.departamento || '';
    const slug = feature.properties?.slug || '';
    const val = resolveLookupValue(valuesByDepto, depto);
    const formatted = val !== null ? formatValue(val) : emptyLabel;
    const isSelected = Boolean(selectedDepto && selectedDepto === depto);

    const pathEl = mapGroup
      .append('path')
      .datum(feature)
      .attr('d', pathGen)
      .attr('class', isSelected ? 'dept-path is-selected' : 'dept-path')
      .attr('data-depto', depto)
      .attr('data-slug', slug)
      .attr('fill', val !== null ? colorScale(val) : '#F0EEE9')
      .attr('role', 'button')
      .attr('tabindex', '0')
      .attr('aria-label', `${depto}: ${formatted}`)
      .attr('aria-pressed', isSelected ? 'true' : 'false');

    pathEl
      .on('mouseenter', () => showTooltip(feature, val))
      .on('focus', () => showTooltip(feature, val))
      .on('mouseleave', () => hideTooltip())
      .on('blur', () => hideTooltip())
      .on('click', () => {
        if (typeof onSelect === 'function') {
          onSelect(depto, feature, val);
        }
      })
      .on('keydown', (event) => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          if (typeof onSelect === 'function') {
            onSelect(depto, feature, val);
          }
        }
      });
  }

  const labelGroup = svg.append('g').attr('class', 'choropleth-labels').attr('aria-hidden', 'true');
  for (const feature of geojson.features) {
    const depto = feature.properties?.departamento || '';
    const [cx, cy] = pathGen.centroid(feature);
    if (!Number.isFinite(cx) || !Number.isFinite(cy)) continue;
    const [dx, dy] = LABEL_OFFSETS[depto] || [0, 0];
    labelGroup
      .append('text')
      .attr('class', 'dept-label')
      .attr('x', cx + dx)
      .attr('y', cy + dy)
      .text(SHORT_DEPT_LABELS[depto] || depto);
  }

  stage.append(svg.node(), tooltip);
  wrap.appendChild(stage);

  // Legend bar
  const legend = document.createElement('div');
  legend.className = 'choropleth-legend';

  const legendTitle = document.createElement('span');
  legendTitle.textContent = legendLabel;

  const legendBar = document.createElement('span');
  legendBar.className = 'choropleth-legend-bar';

  const minLabel = document.createElement('span');
  minLabel.textContent = values.length ? formatValue(minVal) : emptyLabel;

  const grad = document.createElement('span');
  grad.className = 'choropleth-gradient';
  grad.style.background = `linear-gradient(90deg, ${colorRange[0]} 0%, ${colorRange[1]} 100%)`;

  const maxLabel = document.createElement('span');
  maxLabel.textContent = values.length ? formatValue(maxVal) : emptyLabel;

  legendBar.append(minLabel, grad, maxLabel);
  legend.append(legendTitle, legendBar);
  wrap.appendChild(legend);

  if (host) {
    host.innerHTML = '';
    host.appendChild(wrap);
  }
  return wrap;
}

function isNumericCol(col) {
  return (
    col.align === 'right' ||
    col.type === 'int' ||
    col.type === 'dec' ||
    col.type === 'pct' ||
    col.type === 'signedPct'
  );
}

function formatTableCell(col, rawVal, row) {
  if (typeof col.format === 'function') {
    return col.format(rawVal, row);
  }
  if (col.type === 'url') {
    return makeLinkCell(rawVal, 'Enlace ↗');
  }
  if (col.type === 'int') return fmtInt(rawVal);
  if (col.type === 'dec') return fmtDec(rawVal, col.digits ?? 1);
  if (col.type === 'pct') return fmtPct(rawVal, col.digits ?? 1);
  if (col.type === 'signedPct') return fmtSignedPct(rawVal, col.digits ?? 1);
  if (rawVal === null || rawVal === undefined || String(rawVal).trim() === '') return '—';
  return String(rawVal);
}

/**
 * Render a borderless, keyboard-scrollable, client-side sortable editorial table.
 *
 * Accepts either `(containerElOrSelector, options)` or `(null, options)`.
 */
export function renderEditorialTable(container, options = {}) {
  const opts =
    container && typeof container === 'object' && !(container instanceof Element)
      ? container
      : options;
  const host = container instanceof Element || typeof container === 'string'
    ? resolveEl(container)
    : null;

  const {
    rows = [],
    columns = [],
    ariaLabel = 'Tabla',
    initialSort = null,
    emptyMessage = 'Sin registros para los filtros seleccionados.',
    maxRows = null,
    highlightRow = null,
    onRowClick = null,
  } = opts;

  let sortKey = initialSort?.key || null;
  let sortDir = initialSort?.dir === 'asc' ? 'asc' : initialSort?.dir === 'desc' ? 'desc' : null;

  const wrapper = document.createElement('div');
  wrapper.className = 'editorial-table-wrap';

  const scrollRegion = document.createElement('div');
  scrollRegion.className = 'table-scroll';
  scrollRegion.setAttribute('tabindex', '0');
  scrollRegion.setAttribute('role', 'region');
  scrollRegion.setAttribute('aria-label', ariaLabel);

  const table = document.createElement('table');
  table.className = 'editorial-table';

  const thead = document.createElement('thead');
  const tbody = document.createElement('tbody');
  table.append(thead, tbody);
  scrollRegion.appendChild(table);

  const metaEl = document.createElement('div');
  metaEl.className = 'table-meta';

  wrapper.append(scrollRegion, metaEl);

  const indexedRows = rows.map((row, idx) => ({ row, idx }));

  function getSortedRows() {
    if (!sortKey || !sortDir) return indexedRows;
    const col = columns.find((c) => c.key === sortKey);
    if (!col) return indexedRows;
    const numeric = isNumericCol(col);
    const factor = sortDir === 'asc' ? 1 : -1;

    return [...indexedRows].sort((a, b) => {
      const av = a.row?.[sortKey];
      const bv = b.row?.[sortKey];

      if (numeric) {
        const an = toNum(av);
        const bn = toNum(bv);
        if (an === null && bn === null) return a.idx - b.idx;
        if (an === null) return 1;
        if (bn === null) return -1;
        if (an !== bn) return (an - bn) * factor;
        return a.idx - b.idx;
      }

      const as = av === null || av === undefined ? '' : String(av).trim();
      const bs = bv === null || bv === undefined ? '' : String(bv).trim();
      if (!as && !bs) return a.idx - b.idx;
      if (!as) return 1;
      if (!bs) return -1;
      const cmp = as.localeCompare(bs, 'es', { sensitivity: 'base', numeric: true });
      return cmp !== 0 ? cmp * factor : a.idx - b.idx;
    });
  }

  const headerCells = [];

  function buildHeader() {
    thead.innerHTML = '';
    headerCells.length = 0;
    const tr = document.createElement('tr');
    for (const col of columns) {
      const th = document.createElement('th');
      th.scope = 'col';
      const numeric = isNumericCol(col);
      if (numeric) th.classList.add('num');

      const sortable = col.sortable !== false && col.type !== 'url';

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'sort-btn';
      btn.dataset.sortKey = col.key;
      if (!sortable) {
        btn.disabled = true;
        btn.style.cursor = 'default';
      }

      const labelSpan = document.createElement('span');
      labelSpan.textContent = col.label;

      const indicator = document.createElement('span');
      indicator.className = 'sort-indicator';
      indicator.setAttribute('aria-hidden', 'true');

      btn.append(labelSpan, indicator);

      if (sortable) {
        btn.addEventListener('click', () => {
          if (sortKey === col.key) {
            sortDir = sortDir === 'asc' ? 'desc' : 'asc';
          } else {
            sortKey = col.key;
            sortDir = numeric ? 'desc' : 'asc';
          }
          render();
        });
      }

      th.appendChild(btn);
      tr.appendChild(th);
      headerCells.push({ th, indicator, col, sortable });
    }
    thead.appendChild(tr);
  }

  function updateHeaderState() {
    for (const { th, indicator, col, sortable } of headerCells) {
      const ariaSort =
        sortable && sortKey === col.key
          ? sortDir === 'asc'
            ? 'ascending'
            : 'descending'
          : 'none';
      th.setAttribute('aria-sort', ariaSort);
      indicator.textContent =
        !sortable ? '' : ariaSort === 'ascending' ? '↑' : ariaSort === 'descending' ? '↓' : '↕';
    }
  }

  function renderBody() {
    tbody.innerHTML = '';
    const sorted = getSortedRows();
    const displayed =
      typeof maxRows === 'number' && maxRows > 0 ? sorted.slice(0, maxRows) : sorted;

    if (displayed.length === 0) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = Math.max(1, columns.length);
      td.className = 'table-empty';
      td.textContent = emptyMessage;
      tr.appendChild(td);
      tbody.appendChild(tr);
      metaEl.textContent = '0 registros';
      return;
    }

    const fragment = document.createDocumentFragment();
    for (const { row } of displayed) {
      const tr = document.createElement('tr');
      if (typeof highlightRow === 'function' && highlightRow(row)) {
        tr.classList.add('is-highlighted');
      }
      if (typeof onRowClick === 'function') {
        tr.style.cursor = 'pointer';
        tr.addEventListener('click', () => onRowClick(row));
      }

      for (const col of columns) {
        const td = document.createElement('td');
        if (isNumericCol(col)) td.classList.add('num');

        const rawVal = row?.[col.key];
        if (col.type === 'signedPct') {
          const numVal = toNum(rawVal);
          if (numVal !== null && numVal > 0) td.classList.add('is-positive');
          else if (numVal !== null && numVal < 0) td.classList.add('is-negative');
        }

        const formatted = formatTableCell(col, rawVal, row);
        if (formatted instanceof Node) {
          td.appendChild(formatted);
        } else {
          td.textContent = String(formatted);
        }
        tr.appendChild(td);
      }

      fragment.appendChild(tr);
    }
    tbody.appendChild(fragment);

    metaEl.textContent =
      displayed.length < sorted.length
        ? `Mostrando ${fmtInt(displayed.length)} de ${fmtInt(sorted.length)} registros`
        : `${fmtInt(sorted.length)} ${sorted.length === 1 ? 'registro' : 'registros'}`;
  }

  function render() {
    updateHeaderState();
    renderBody();
  }

  buildHeader();
  render();

  if (host) {
    host.innerHTML = '';
    host.appendChild(wrapper);
  }
  return wrapper;
}
