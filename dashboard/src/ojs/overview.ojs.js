import boliviaGeo from '../data/bolivia-departamentos.json';
import { normalizeCrimeSeries } from '../data/catalog.js';
import {
  EDITORIAL_CATEGORICAL,
  PALETTE,
  PLOT_STYLE,
  createOjsModule,
  defineChart,
  defineResponsiveWidth,
  defineView,
  fmtDec,
  fmtInt,
  fmtSignedPct,
  renderBoliviaChoropleth,
  resolveDataUrl,
  toNum,
} from './runtime.js';

const YEARS = [
  { year: 2025, label: '2025 (preliminar)', shortLabel: '2025*', col: 'v2025p', popCol: 'pob_implicita_2025p' },
  { year: 2024, label: '2024', shortLabel: '2024', col: 'v2024', popCol: 'pob_implicita_2024' },
  { year: 2023, label: '2023', shortLabel: '2023', col: 'v2023', popCol: 'pob_implicita_2023' },
  { year: 2022, label: '2022', shortLabel: '2022', col: 'v2022', popCol: 'pob_implicita_2022' },
  { year: 2021, label: '2021', shortLabel: '2021', col: 'v2021', popCol: 'pob_implicita_2021' },
  { year: 2020, label: '2020', shortLabel: '2020', col: 'v2020', popCol: 'pob_implicita_2020' },
  { year: 2019, label: '2019', shortLabel: '2019', col: 'v2019', popCol: 'pob_implicita_2019' },
];

const METRICS = [
  { key: 'denuncias', label: 'Denuncias', unit: 'denuncias' },
  { key: 'tasa', label: 'Tasa por 100 mil habitantes', unit: 'por 100 mil hab.' },
];

const REGIONAL_INDICATORS = [
  {
    key: 'Tasa homicidio intencional (por 100k hab)',
    label: 'Tasa de homicidio intencional (por 100 mil hab.)',
    axisLabel: 'Tasa por 100 mil habitantes',
    decimals: 2,
  },
  {
    key: 'Tasa violencia sexual (por 100k hab)',
    label: 'Tasa de violencia sexual (por 100 mil hab.)',
    axisLabel: 'Tasa por 100 mil habitantes',
    decimals: 1,
  },
  {
    key: 'Trata de personas (número)',
    label: 'Trata de personas (casos registrados)',
    axisLabel: 'Casos registrados',
    decimals: 0,
  },
];

function createSelectControl({ id, label, options, value }) {
  const wrap = document.createElement('div');
  wrap.className = 'control-group';

  const lbl = document.createElement('label');
  lbl.htmlFor = id;
  lbl.textContent = label;

  const select = document.createElement('select');
  select.id = id;
  select.className = 'editorial-select';

  for (const opt of options) {
    const o = document.createElement('option');
    o.value = String(opt.value);
    o.textContent = opt.label;
    if (String(opt.value) === String(value)) o.selected = true;
    select.appendChild(o);
  }

  Object.defineProperty(wrap, 'value', {
    get: () => select.value,
    set: (v) => {
      select.value = String(v);
    },
  });

  select.addEventListener('change', () => {
    wrap.dispatchEvent(new Event('input', { bubbles: true }));
  });

  wrap.append(lbl, select);
  return wrap;
}

function getDeptMetricValue(row, metricKey, yearNum, policeByDepto) {
  const yr = YEARS.find((y) => y.year === yearNum) || YEARS[0];
  const count = row[yr.col];
  if (metricKey === 'denuncias') return count;

  if (yearNum === 2019 && row.tasa_100k_2019 !== null) return row.tasa_100k_2019;
  if (yearNum === 2024 && row.tasa_100k_2024 !== null) return row.tasa_100k_2024;
  if (yearNum === 2025 && row.tasa_100k_2025p !== null) return row.tasa_100k_2025p;

  const pol = policeByDepto.get(row.departamento);
  const pop = pol ? pol[yr.popCol] : null;
  if (count !== null && pop && pop > 0) {
    return (count / pop) * 100000;
  }
  return null;
}

export function mountOverviewOjs() {
  const { main } = createOjsModule();
  defineResponsiveWidth(main, '#ojs-overview-root', 260, 1140);

  main.define('deptRows', ['d3'], (d3) =>
    d3.csv(resolveDataUrl('data/metricas_departamentales_resumen.csv'), (d) => ({
      ...d,
      v2019: toNum(d.v2019),
      v2020: toNum(d.v2020),
      v2021: toNum(d.v2021),
      v2022: toNum(d.v2022),
      v2023: toNum(d.v2023),
      v2024: toNum(d.v2024),
      v2025p: toNum(d.v2025p),
      acumulado_2019_2025p: toNum(d.acumulado_2019_2025p),
      share_nac_2024_pct: toNum(d.share_nac_2024_pct),
      share_nac_2025p_pct: toNum(d.share_nac_2025p_pct),
      var_2019_2024_pct: toNum(d.var_2019_2024_pct),
      var_2019_2025p_pct: toNum(d.var_2019_2025p_pct),
      yoy_2024_2025p_pct: toNum(d.yoy_2024_2025p_pct),
      tasa_100k_2019: toNum(d.tasa_100k_2019),
      tasa_100k_2024: toNum(d.tasa_100k_2024),
      tasa_100k_2025p: toNum(d.tasa_100k_2025p),
    })),
  );

  main.define('policeByDepto', ['d3'], async (d3) => {
    const rows = await d3.csv(resolveDataUrl('data/capacidad_policial_departamental_2024.csv'), (d) => ({
      departamento: d.departamento,
      pob_implicita_2019: toNum(d.pob_implicita_2019),
      pob_implicita_2020: toNum(d.pob_implicita_2020),
      pob_implicita_2021: toNum(d.pob_implicita_2021),
      pob_implicita_2022: toNum(d.pob_implicita_2022),
      pob_implicita_2023: toNum(d.pob_implicita_2023),
      pob_implicita_2024: toNum(d.pob_implicita_2024),
      pob_implicita_2025p: toNum(d.pob_implicita_2025p),
    }));
    return new Map(rows.map((r) => [r.departamento, r]));
  });

  main.define('regionalRows', ['d3'], (d3) =>
    d3.csv(resolveDataUrl('data/anomalias_y_perfiles_departamentales.csv'), (d) =>
      d.bloque === 'unodc_alc'
        ? {
            ambito: d.ambito,
            isBolivia: d.ambito_iso === 'BOL',
            subcategoria: d.subcategoria,
            valor: toNum(d.valor),
            mediana: toNum(d.valor_comparado),
          }
        : null,
    ),
  );

  defineView(
    main,
    'selectedMetric',
    '#ctrl-overview-metric',
    () =>
      createSelectControl({
        id: 'overview-metric-select',
        label: 'Indicador',
        options: METRICS.map((m) => ({ value: m.key, label: m.label })),
        value: 'denuncias',
      }),
    [],
  );

  defineView(
    main,
    'selectedYearStr',
    '#ctrl-overview-year',
    () =>
      createSelectControl({
        id: 'overview-year-select',
        label: 'Año',
        options: YEARS.map((y) => ({ value: y.year, label: y.label })),
        value: 2025,
      }),
    [],
  );

  defineView(
    main,
    'regionalKey',
    '#ctrl-overview-regional',
    () =>
      createSelectControl({
        id: 'overview-regional-select',
        label: 'Indicador regional',
        options: REGIONAL_INDICATORS.map((r) => ({ value: r.key, label: r.label })),
        value: REGIONAL_INDICATORS[0].key,
      }),
    [],
  );

  main.define('selectedYear', ['selectedYearStr'], (s) => Number(s) || 2025);

  main.define(
    'deptYearSummary',
    ['deptRows', 'policeByDepto', 'selectedMetric', 'selectedYear'],
    (deptRows, policeByDepto, selectedMetric, selectedYear) => {
      const nat = deptRows.find(
        (d) => d.ambito_iso === 'BO' && d.serie_id === 'alta_connotacion_social',
      );
      const depts = deptRows
        .filter((d) => d.ambito_iso !== 'BO' && d.serie_id === 'alta_connotacion_social')
        .map((d) => {
          const val = getDeptMetricValue(d, selectedMetric, selectedYear, policeByDepto);
          const yrMeta = YEARS.find((y) => y.year === selectedYear) || YEARS[0];
          return {
            departamento: d.departamento,
            val,
            denuncias: d[yrMeta.col],
            tasa: getDeptMetricValue(d, 'tasa', selectedYear, policeByDepto),
          };
        })
        .sort((a, b) => (b.val ?? -Infinity) - (a.val ?? -Infinity));

      const natVal = nat ? getDeptMetricValue(nat, selectedMetric, selectedYear, policeByDepto) : null;
      return { nat, natVal, depts };
    },
  );

  defineChart(
    main,
    'selectionSummary',
    '#status-overview-selection',
    (deptYearSummary, selectedMetric, selectedYear) => {
      const yrLabel = selectedYear === 2025 ? '2025 (preliminar)' : String(selectedYear);
      const valText =
        selectedMetric === 'tasa'
          ? `${fmtDec(deptYearSummary.natVal, 1)} por 100 mil hab.`
          : `${fmtInt(deptYearSummary.natVal)} denuncias.`;
      const span = document.createElement('span');
      span.textContent = `Total nacional en ${yrLabel}: ${valText}`;
      return span;
    },
    ['deptYearSummary', 'selectedMetric', 'selectedYear'],
  );

  defineChart(
    main,
    'boliviaMap',
    '#chart-overview-map',
    (deptYearSummary, selectedMetric, selectedYear, baseUrl) => {
      const valuesByDepto = new Map(
        deptYearSummary.depts.map((d) => [d.departamento, d.val]),
      );
      const isRate = selectedMetric === 'tasa';
      const yrLabel = selectedYear === 2025 ? '2025 preliminar' : String(selectedYear);

      const noteEl = document.querySelector('#note-overview-map');
      if (noteEl) {
        const leader = deptYearSummary.depts[0];
        noteEl.textContent = leader
          ? `Mayor registro en ${yrLabel}: ${leader.departamento} (${isRate ? `${fmtDec(leader.val, 1)} por 100 mil hab.` : `${fmtInt(leader.val)} denuncias`}).`
          : '';
      }

      return renderBoliviaChoropleth(null, {
        geojson: boliviaGeo,
        valuesByDepto,
        formatValue: (v) => (isRate ? `${fmtDec(v, 1)} / 100 mil hab.` : fmtInt(v)),
        legendLabel: isRate ? `Tasa por 100 mil hab. (${yrLabel})` : `Denuncias (${yrLabel})`,
        colorRange: ['#EBF2F6', '#1D4E6E'],
        onSelect: (depto) => {
          window.location.assign(`${baseUrl}departamentos/?depto=${encodeURIComponent(depto)}`);
        },
      });
    },
    ['deptYearSummary', 'selectedMetric', 'selectedYear', 'baseUrl'],
  );

  defineChart(
    main,
    'deptBarChart',
    '#chart-overview-deptbar',
    (Plot, deptYearSummary, selectedMetric, selectedYear, width, baseUrl) => {
      const isRate = selectedMetric === 'tasa';
      const rows = deptYearSummary.depts.filter((d) => d.val !== null);
      const yrLabel = selectedYear === 2025 ? '2025 preliminar' : String(selectedYear);
      const chartW = width >= 960 ? Math.max(300, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);

      const noteEl = document.querySelector('#note-overview-deptbar');
      if (noteEl) {
        noteEl.textContent = `Haga clic en el mapa para abrir el análisis completo por departamento.`;
      }

      const plot = Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 360,
        marginLeft: 92,
        marginRight: 64,
        marginTop: 12,
        marginBottom: 42,
        x: {
          label: isRate ? `Tasa por 100 mil habitantes (${yrLabel})` : `Denuncias (${yrLabel})`,
          grid: true,
        },
        y: {
          label: null,
          domain: rows.map((d) => d.departamento),
        },
        marks: [
          Plot.barX(rows, {
            x: 'val',
            y: 'departamento',
            fill: PALETTE.accent,
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.departamento} (${yrLabel})\nDenuncias: ${fmtInt(d.denuncias)}\nTasa por 100 mil hab.: ${fmtDec(d.tasa, 1)}`,
          }),
          Plot.text(rows, {
            x: 'val',
            y: 'departamento',
            text: (d) => (isRate ? fmtDec(d.val, 1) : fmtInt(d.val)),
            dx: 6,
            textAnchor: 'start',
            fontSize: 11,
            fill: PALETTE.ink,
          }),
        ],
      });

      const bars = plot.querySelectorAll('rect');
      bars.forEach((bar, idx) => {
        const row = rows[idx];
        if (!row) return;
        bar.style.cursor = 'pointer';
        bar.addEventListener('click', () => {
          window.location.assign(`${baseUrl}departamentos/?depto=${encodeURIComponent(row.departamento)}`);
        });
      });

      return plot;
    },
    ['Plot', 'deptYearSummary', 'selectedMetric', 'selectedYear', 'width', 'baseUrl'],
  );

  defineChart(
    main,
    'nationalStatus',
    '#status-overview-national',
    (deptRows) => {
      const total = deptRows.find(
        (d) => d.ambito_iso === 'BO' && d.serie_id === 'alta_connotacion_social',
      );
      const span = document.createElement('span');
      if (!total) return span;
      span.textContent = `Total nacional: ${fmtInt(total.v2019)} denuncias en 2019, ${fmtInt(total.v2024)} en 2024 y ${fmtInt(total.v2025p)} en 2025 preliminar (${fmtSignedPct(total.var_2019_2025p_pct, 1)} frente a 2019; ${fmtSignedPct(total.yoy_2024_2025p_pct, 1)} frente a 2024).`;
      return span;
    },
    ['deptRows'],
  );

  defineChart(
    main,
    'nationalSeriesChart',
    '#chart-overview-national',
    (Plot, deptRows, width) => {
      const orderedYears = YEARS.slice().reverse();
      const natSeries = deptRows.filter(
        (d) =>
          d.ambito_iso === 'BO' &&
          d.serie_id !== 'alta_connotacion_social' &&
          d.serie_id !== 'feminicidio',
      );

      const tidy = [];
      for (const row of natSeries) {
        const canonical = normalizeCrimeSeries(row.serie_id || row.serie_nombre);
        const label = canonical ? canonical.shortLabel : row.serie_nombre;
        for (const yr of orderedYears) {
          tidy.push({
            anio: yr.year,
            serie: label,
            serieFull: canonical ? canonical.label : row.serie_nombre,
            valor: row[yr.col],
          });
        }
      }

      const chartW = Math.max(260, Math.min(width - 44, 1090));

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 340,
        marginLeft: 58,
        marginRight: 18,
        marginTop: 28,
        marginBottom: 38,
        color: { legend: true, range: EDITORIAL_CATEGORICAL },
        x: {
          label: null,
          ticks: orderedYears.map((y) => y.year),
          tickFormat: (d) => (d === 2025 ? '2025*' : String(d)),
        },
        y: {
          label: 'Denuncias',
          grid: true,
        },
        marks: [
          Plot.ruleX([2020, 2024], {
            stroke: PALETTE.borderStrong,
            strokeDasharray: '4,3',
          }),
          Plot.text(
            [
              { x: 2020, text: 'Pandemia' },
              { x: 2024, text: 'Ajuste demográfico' },
            ],
            {
              x: 'x',
              text: 'text',
              frameAnchor: 'top',
              dy: -10,
              fill: PALETTE.inkMuted,
              fontSize: 11,
            },
          ),
          Plot.lineY(tidy, {
            x: 'anio',
            y: 'valor',
            stroke: 'serie',
            strokeWidth: 2,
          }),
          Plot.dot(tidy, {
            x: 'anio',
            y: 'valor',
            fill: 'serie',
            r: 3,
            tip: true,
            title: (d) =>
              `${d.serieFull}\nAño ${d.anio === 2025 ? '2025 (preliminar)' : d.anio}: ${fmtInt(d.valor)} denuncias`,
          }),
        ],
      });
    },
    ['Plot', 'deptRows', 'width'],
  );

  defineChart(
    main,
    'regionalChart',
    '#chart-overview-regional',
    (Plot, regionalRows, regionalKey, width) => {
      const meta = REGIONAL_INDICATORS.find((r) => r.key === regionalKey) || REGIONAL_INDICATORS[0];
      const rows = regionalRows
        .filter((d) => d.subcategoria === meta.key && d.valor !== null)
        .sort((a, b) => b.valor - a.valor);

      const med = rows[0]?.mediana ?? null;
      const bolIdx = rows.findIndex((d) => d.isBolivia);
      const bol = bolIdx >= 0 ? rows[bolIdx] : null;

      const statusEl = document.querySelector('#status-overview-regional');
      if (statusEl) {
        statusEl.textContent = bol
          ? `Bolivia: ${fmtDec(bol.valor, meta.decimals)} · Mediana regional: ${fmtDec(med, meta.decimals)} · Posición ${bolIdx + 1} de ${rows.length} países comparados.`
          : '';
      }

      const chartW = Math.max(260, Math.min(width - 44, 1090));
      const leftMargin = chartW < 420 ? 124 : 168;

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: Math.max(260, rows.length * 24 + 54),
        marginLeft: leftMargin,
        marginRight: 68,
        marginTop: 12,
        marginBottom: 42,
        x: {
          label: meta.axisLabel,
          grid: true,
        },
        y: {
          label: null,
          domain: rows.map((d) => d.ambito),
        },
        marks: [
          Plot.barX(rows, {
            x: 'valor',
            y: 'ambito',
            fill: (d) => (d.isBolivia ? PALETTE.accent : PALETTE.borderStrong),
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.ambito}\n${meta.label}: ${fmtDec(d.valor, meta.decimals)}`,
          }),
          med !== null
            ? Plot.ruleX([med], {
                stroke: PALETTE.danger,
                strokeWidth: 1.8,
                strokeDasharray: '5,3',
              })
            : null,
          Plot.text(rows, {
            x: 'valor',
            y: 'ambito',
            text: (d) => fmtDec(d.valor, meta.decimals),
            dx: 6,
            textAnchor: 'start',
            fontWeight: (d) => (d.isBolivia ? '700' : '400'),
            fontSize: 11,
            fill: (d) => (d.isBolivia ? PALETTE.accent : PALETTE.inkMuted),
          }),
        ].filter(Boolean),
      });
    },
    ['Plot', 'regionalRows', 'regionalKey', 'width'],
  );
}
