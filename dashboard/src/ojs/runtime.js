import { Runtime } from '@observablehq/runtime';
import { Inspector } from '@observablehq/inspector';
import { Library } from '@observablehq/stdlib';
import * as Plot from '@observablehq/plot';
import * as Inputs from '@observablehq/inputs';
import * as d3 from 'd3';
import '@observablehq/inputs/dist/index.css';

export const PALETTE = {
  primary: '#1a73e8',
  primaryDark: '#174ea6',
  green: '#1e8e3e',
  accent: '#f9ab00',
  danger: '#d93025',
  purple: '#9334e6',
  cyan: '#00acc1',
  dark: '#202124',
  slate: '#5f6368',
  muted: '#9aa0a6',
  light: '#dadce0',
  grid: '#e8eaed',
};

export const GOOGLE_CATEGORICAL = [
  '#1a73e8',
  '#1e8e3e',
  '#f9ab00',
  '#d93025',
  '#9334e6',
  '#00acc1',
  '#e8710a',
  '#5f6368',
  '#80868b',
];

export const PLOT_STYLE = {
  background: 'transparent',
  color: '#3c4043',
  fontSize: '12px',
  fontFamily: "'Google Sans', 'Roboto', system-ui, -apple-system, 'Segoe UI', sans-serif",
};

export function getBaseUrl() {
  const raw = document.body?.dataset?.base || '/';
  return raw.endsWith('/') ? raw : `${raw}/`;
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

export function defineResponsiveWidth(main, target, minWidth = 320, maxWidth = 1140) {
  const el = resolveEl(target);
  const clamp = (w) => Math.max(minWidth, Math.min(maxWidth, Math.floor(w || 860)));
  return main.define('width', ['Generators'], (Generators) =>
    Generators.observe((notify) => {
      let timer = null;
      const measure = () => {
        const w = el ? el.getBoundingClientRect().width : window.innerWidth - 64;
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
  const s = String(v).trim();
  if (!s || s === 'NA' || s === 'NaN') return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}

export function fmtInt(v) {
  if (v === null || v === undefined || !Number.isFinite(v)) return 'NA';
  return Math.round(v).toLocaleString('en-US');
}

export function fmtDec(v, digits = 2) {
  if (v === null || v === undefined || !Number.isFinite(v)) return 'NA';
  return v.toLocaleString('en-US', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function fmtSignedPct(v, digits = 2) {
  if (v === null || v === undefined || !Number.isFinite(v)) return 'NA';
  const sign = v > 0 ? '+' : '';
  return `${sign}${v.toFixed(digits)}%`;
}

export function makeLinkCell(url, label = 'Abrir ↗') {
  if (!url || url === 'NA') return document.createTextNode('—');
  const a = document.createElement('a');
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  a.textContent = label;
  return a;
}
