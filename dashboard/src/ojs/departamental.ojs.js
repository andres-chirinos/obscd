import boliviaGeo from '../data/bolivia-departamentos.json';
import {
  CRIME_SERIES,
  DEPARTMENTS,
  getDepartmentByNameOrSlug,
  normalizeCrimeSeries,
  normalizeTextKey,
  sanitizeAnomaliaCategoria,
  sanitizeTendencia,
} from '../data/catalog.js';
import {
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
  renderEditorialTable,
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
  { key: 'denuncias', label: 'Denuncias' },
  { key: 'tasa', label: 'Tasa por 100 mil habitantes' },
];

const MONTHS = [
  'Enero',
  'Febrero',
  'Marzo',
  'Abril',
  'Mayo',
  'Junio',
  'Julio',
  'Agosto',
  'Septiembre',
  'Octubre',
  'Noviembre',
  'Diciembre',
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

function createTextControl({ id, label, placeholder, value = '' }) {
  const wrap = document.createElement('div');
  wrap.className = 'control-group';

  const lbl = document.createElement('label');
  lbl.htmlFor = id;
  lbl.textContent = label;

  const input = document.createElement('input');
  input.type = 'search';
  input.id = id;
  input.className = 'editorial-input';
  input.placeholder = placeholder;
  input.value = value;

  Object.defineProperty(wrap, 'value', {
    get: () => input.value,
    set: (v) => {
      input.value = String(v ?? '');
    },
  });

  input.addEventListener('input', () => {
    wrap.dispatchEvent(new Event('input', { bubbles: true }));
  });

  wrap.append(lbl, input);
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

function formatPeriodoTooltip(periodo) {
  return periodo === '2025 (preliminar)' ? '2025 preliminar' : periodo;
}

function syncUrlState(depto, serieId) {
  const url = new URL(window.location.href);
  if (depto) {
    url.searchParams.set('depto', depto);
  } else {
    url.searchParams.delete('depto');
  }
  const serieMeta = normalizeCrimeSeries(serieId);
  if (serieMeta && serieMeta.slug && serieMeta.slug !== 'total') {
    url.searchParams.set('serie', serieMeta.slug);
  } else {
    url.searchParams.delete('serie');
  }
  window.history.replaceState(null, '', url.toString());
}

export function mountDepartamentalOjs() {
  const params = new URLSearchParams(window.location.search);
  const initialDepto = getDepartmentByNameOrSlug(params.get('depto'))?.departamento || null;
  const parsedSerie = normalizeCrimeSeries(params.get('serie'));
  const initialSerieId = parsedSerie?.deptSerieId || 'alta_connotacion_social';

  const { main, d3 } = createOjsModule();
  defineResponsiveWidth(main, '#ojs-dept-root', 260, 1140);

  let currentSerieId = initialSerieId;
  const deptoState = {
    value: initialDepto,
    listeners: new Set(),
    set(next) {
      const resolved = next ? getDepartmentByNameOrSlug(next)?.departamento || next : null;
      if (resolved === this.value) return;
      this.value = resolved;
      syncUrlState(this.value, currentSerieId);
      for (const fn of this.listeners) fn(this.value);
    },
  };

  main.define('selectedDepto', ['Generators'], (Generators) =>
    Generators.observe((notify) => {
      const listener = (val) => notify(val);
      deptoState.listeners.add(listener);
      notify(deptoState.value);
      return () => deptoState.listeners.delete(listener);
    }),
  );

  main.define('deptRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/metricas_departamentales_resumen.csv'), (d) => {
      const canonical = normalizeCrimeSeries(d.serie_id || d.serie_nombre);
      return {
        ...d,
        serie_label: canonical ? canonical.label : d.serie_nombre,
        serie_short: canonical ? canonical.shortLabel : d.serie_nombre,
        tendencia_label: sanitizeTendencia(d.tendencia_mk),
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
        lq_2024: toNum(d.lq_2024),
        lq_2025p: toNum(d.lq_2025p),
        tasa_100k_2019: toNum(d.tasa_100k_2019),
        tasa_100k_2024: toNum(d.tasa_100k_2024),
        tasa_100k_2025p: toNum(d.tasa_100k_2025p),
      };
    }),
  );

  main.define('policeRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/capacidad_policial_departamental_2024.csv'), (d) => ({
      ...d,
      pob_implicita_2019: toNum(d.pob_implicita_2019),
      pob_implicita_2020: toNum(d.pob_implicita_2020),
      pob_implicita_2021: toNum(d.pob_implicita_2021),
      pob_implicita_2022: toNum(d.pob_implicita_2022),
      pob_implicita_2023: toNum(d.pob_implicita_2023),
      pob_implicita_2024: toNum(d.pob_implicita_2024),
      pob_implicita_2025p: toNum(d.pob_implicita_2025p),
      denuncias_acs_2024: toNum(d.denuncias_acs_2024),
      tasa_acs_100k_2024: toNum(d.tasa_acs_100k_2024),
      servidores_policiales_1000_hab_2024: toNum(d.servidores_policiales_1000_hab_2024),
      servidores_1000_hab_recalc_ine25: toNum(d.servidores_1000_hab_recalc_ine25),
      delta_pob_implicita_23_24_pct: toNum(d.delta_pob_implicita_23_24_pct),
      efectivos_policiales_2024: toNum(d.efectivos_policiales_2024),
      infraestructuras_policiales_2024: toNum(d.infraestructuras_policiales_2024),
      denuncias_acs_por_policia_2024: toNum(d.denuncias_acs_por_policia_2024),
      denuncias_acs_por_infraestructura_2024: toNum(d.denuncias_acs_por_infraestructura_2024),
    })),
  );

  main.define('policeByDepto', ['policeRows'], (policeRows) =>
    new Map(policeRows.map((r) => [r.departamento, r])),
  );

  main.define('anomRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/anomalias_y_perfiles_departamentales.csv'), (d) =>
      d.bloque === 'vida_2025_mes' || d.bloque === 'vida_2025_delito'
        ? {
            bloque: d.bloque,
            ambito: d.ambito,
            isNacional: d.ambito_iso === 'BO',
            categoria: sanitizeAnomaliaCategoria(d.subcategoria),
            periodo: d.anio_o_periodo === '2025p' ? '2025 (preliminar)' : d.anio_o_periodo,
            valor: toNum(d.valor),
          }
        : null,
    ),
  );

  defineView(
    main,
    'selectedSerie',
    '#ctrl-dept-serie',
    () => {
      const ctrl = createSelectControl({
        id: 'dept-serie-select',
        label: 'Delito',
        options: CRIME_SERIES.map((s) => ({ value: s.deptSerieId, label: s.label })),
        value: initialSerieId,
      });
      ctrl.addEventListener('input', () => {
        currentSerieId = ctrl.value;
        syncUrlState(deptoState.value, currentSerieId);
      });
      return ctrl;
    },
    [],
  );

  defineView(
    main,
    'selectedMetric',
    '#ctrl-dept-metric',
    () =>
      createSelectControl({
        id: 'dept-metric-select',
        label: 'Indicador',
        options: METRICS.map((m) => ({ value: m.key, label: m.label })),
        value: 'denuncias',
      }),
    [],
  );

  defineView(
    main,
    'selectedYearStr',
    '#ctrl-dept-year',
    () =>
      createSelectControl({
        id: 'dept-year-select',
        label: 'Año',
        options: YEARS.map((y) => ({ value: y.year, label: y.label })),
        value: 2025,
      }),
    [],
  );

  main.define('selectedYear', ['selectedYearStr'], (s) => Number(s) || 2025);

  defineView(
    main,
    'specYear',
    '#ctrl-dept-spec-year',
    () =>
      createSelectControl({
        id: 'dept-spec-year-select',
        label: 'Año de referencia',
        options: [
          { value: '2025', label: '2025 (preliminar)' },
          { value: '2024', label: '2024' },
        ],
        value: '2025',
      }),
    [],
  );

  defineView(
    main,
    'tableQuery',
    '#ctrl-dept-search',
    () =>
      createTextControl({
        id: 'dept-table-search',
        label: 'Buscar en tabla',
        placeholder: 'Departamento, delito o tendencia...',
      }),
    [],
  );

  defineChart(
    main,
    'selectedDeptoIndicator',
    '#ctrl-dept-selected',
    (selectedDepto) => {
      const wrap = document.createElement('div');
      wrap.style.display = 'flex';
      wrap.style.alignItems = 'center';
      wrap.style.gap = '8px';
      wrap.style.flexWrap = 'wrap';

      const badge = document.createElement('span');
      badge.className = selectedDepto ? 'editorial-badge is-accent' : 'editorial-badge';
      badge.textContent = selectedDepto ? `Seleccionado: ${selectedDepto}` : 'Ámbito: Todo el país';
      wrap.appendChild(badge);

      if (selectedDepto) {
        const clearBtn = document.createElement('button');
        clearBtn.type = 'button';
        clearBtn.className = 'editorial-btn';
        clearBtn.textContent = 'Todos';
        clearBtn.addEventListener('click', () => deptoState.set(null));
        wrap.appendChild(clearBtn);
      }

      return wrap;
    },
    ['selectedDepto'],
  );

  defineChart(
    main,
    'deptMapChart',
    '#chart-dept-map',
    (deptRows, policeByDepto, selectedSerie, selectedMetric, selectedYear, selectedDepto) => {
      const isRate = selectedMetric === 'tasa';
      const yrLabel = selectedYear === 2025 ? '2025 preliminar' : String(selectedYear);
      const serieMeta = normalizeCrimeSeries(selectedSerie);

      const rows = deptRows.filter(
        (d) => d.ambito_iso !== 'BO' && d.serie_id === selectedSerie,
      );
      const valuesByDepto = new Map();
      for (const r of rows) {
        valuesByDepto.set(
          r.departamento,
          getDeptMetricValue(r, selectedMetric, selectedYear, policeByDepto),
        );
      }

      const noteEl = document.querySelector('#note-dept-map');
      if (noteEl) {
        if (selectedDepto) {
          const val = valuesByDepto.get(selectedDepto);
          const formatted = isRate
            ? `${fmtDec(val, 1)} por 100 mil hab.`
            : `${fmtInt(val)} denuncias`;
          noteEl.textContent = `${selectedDepto} · ${serieMeta?.label || ''}: ${formatted} (${yrLabel}).`;
        } else {
          noteEl.textContent = `${serieMeta?.label || ''} (${yrLabel}). Haga clic en un departamento para enfocar los gráficos.`;
        }
      }

      return renderBoliviaChoropleth(null, {
        geojson: boliviaGeo,
        valuesByDepto,
        selectedDepto,
        formatValue: (v) => (isRate ? `${fmtDec(v, 1)} / 100 mil hab.` : fmtInt(v)),
        legendLabel: isRate ? `Tasa por 100 mil hab. (${yrLabel})` : `Denuncias (${yrLabel})`,
        colorRange: ['#EBF2F6', '#1D4E6E'],
        onSelect: (depto) => {
          deptoState.set(deptoState.value === depto ? null : depto);
        },
      });
    },
    ['deptRows', 'policeByDepto', 'selectedSerie', 'selectedMetric', 'selectedYear', 'selectedDepto'],
  );

  defineChart(
    main,
    'deptFacetChart',
    '#chart-dept-facets',
    (Plot, deptRows, policeByDepto, selectedSerie, selectedMetric, selectedDepto, width) => {
      const isRate = selectedMetric === 'tasa';
      const orderedYears = YEARS.slice().reverse();

      const depts = deptRows
        .filter((d) => d.ambito_iso !== 'BO' && d.serie_id === selectedSerie)
        .sort((a, b) => {
          const av = getDeptMetricValue(a, selectedMetric, 2025, policeByDepto) ?? -1;
          const bv = getDeptMetricValue(b, selectedMetric, 2025, policeByDepto) ?? -1;
          return bv - av;
        });

      const tidy = [];
      const labels = [];

      depts.forEach((row, idx) => {
        const col = idx % 3;
        const rIdx = Math.floor(idx / 3);
        const isSel = Boolean(selectedDepto && row.departamento === selectedDepto);
        labels.push({
          col,
          row: rIdx,
          departamento: row.departamento,
          isSel,
          label: `${row.departamento} (${fmtSignedPct(row.var_2019_2025p_pct, 1)})`,
        });

        for (const yr of orderedYears) {
          const val = getDeptMetricValue(row, selectedMetric, yr.year, policeByDepto);
          tidy.push({
            departamento: row.departamento,
            col,
            row: rIdx,
            anio: yr.year,
            valor: val,
            raw: row[yr.col],
            isSel,
            dimmed: Boolean(selectedDepto && !isSel),
          });
        }
      });

      const chartW = width >= 960 ? Math.max(360, Math.floor((width * 7) / 12) - 52) : Math.max(260, width - 44);

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 440,
        marginLeft: 54,
        marginRight: 16,
        marginTop: 20,
        marginBottom: 38,
        fx: { axis: null },
        fy: { axis: null },
        x: {
          label: null,
          ticks: [2019, 2021, 2023, 2025],
          tickFormat: (d) => (d === 2025 ? '25*' : String(d).slice(2)),
        },
        y: {
          label: isRate ? 'Tasa por 100 mil hab.' : 'Denuncias',
          grid: true,
        },
        marks: [
          Plot.frame({ stroke: PALETTE.border }),
          Plot.lineY(tidy, {
            x: 'anio',
            y: 'valor',
            fx: 'col',
            fy: 'row',
            stroke: (d) => (d.isSel ? PALETTE.danger : PALETTE.accent),
            strokeWidth: (d) => (d.isSel ? 2.6 : 1.8),
            strokeOpacity: (d) => (d.dimmed ? 0.32 : 1),
          }),
          Plot.dot(tidy, {
            x: 'anio',
            y: 'valor',
            fx: 'col',
            fy: 'row',
            fill: (d) =>
              d.anio === 2025
                ? PALETTE.warn
                : d.isSel
                  ? PALETTE.danger
                  : PALETTE.accent,
            fillOpacity: (d) => (d.dimmed ? 0.32 : 1),
            r: (d) => (d.isSel ? 3.5 : 2.6),
            tip: true,
            title: (d) =>
              `${d.departamento} (${d.anio === 2025 ? '2025 preliminar' : d.anio})\n${
                isRate
                  ? `Tasa: ${fmtDec(d.valor, 1)} por 100 mil hab.\nDenuncias: ${fmtInt(d.raw)}`
                  : `Denuncias: ${fmtInt(d.valor)}`
              }`,
          }),
          Plot.text(labels, {
            fx: 'col',
            fy: 'row',
            text: 'label',
            frameAnchor: 'top-left',
            dx: 6,
            dy: 8,
            fontSize: 10.5,
            fontWeight: (d) => (d.isSel ? 700 : 600),
            fill: (d) => (d.isSel ? PALETTE.danger : PALETTE.ink),
          }),
        ],
      });
    },
    ['Plot', 'deptRows', 'policeByDepto', 'selectedSerie', 'selectedMetric', 'selectedDepto', 'width'],
  );

  defineChart(
    main,
    'specHeatmapChart',
    '#chart-dept-spec',
    (Plot, deptRows, specYear, selectedDepto, width) => {
      const is25 = specYear === '2025';
      const orderedSeries = CRIME_SERIES.filter((s) => s.slug !== 'total');
      const shortOrder = orderedSeries.map((s) => s.shortLabel);

      const rows = deptRows
        .filter((d) => d.ambito_iso !== 'BO' && d.serie_id !== 'alta_connotacion_social')
        .map((d) => {
          const val = is25 ? d.lq_2025p : d.lq_2024;
          const levelText =
            val === null
              ? 'Sin dato'
              : val > 1.05
                ? 'Sobre el promedio nacional'
                : val < 0.95
                  ? 'Bajo el promedio nacional'
                  : 'Cercano al promedio nacional';
          return {
            departamento: d.departamento,
            serieShort: d.serie_short,
            serieFull: d.serie_label,
            indice: val,
            levelText,
            isSel: Boolean(selectedDepto && d.departamento === selectedDepto),
          };
        });

      const chartW = Math.max(260, Math.min(width - 44, 1090));
      const divergingInterp = d3.interpolateRgbBasis(['#1D4E6E', '#F4F3EF', '#B84A39']);

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 360,
        marginLeft: 96,
        marginRight: 16,
        marginBottom: 68,
        padding: 0.08,
        color: {
          type: 'diverging',
          pivot: 1,
          domain: [0, 3],
          clamp: true,
          interpolate: divergingInterp,
          legend: true,
          label: 'Índice relativo (1,0 = promedio nacional)',
        },
        x: {
          label: null,
          domain: shortOrder,
          tickRotate: -25,
        },
        y: {
          label: null,
          domain: DEPARTMENTS.map((d) => d.departamento),
        },
        marks: [
          Plot.cell(rows, {
            x: 'serieShort',
            y: 'departamento',
            fill: 'indice',
            stroke: (d) => (d.isSel ? PALETTE.ink : '#FFFFFF'),
            strokeWidth: (d) => (d.isSel ? 1.8 : 0.6),
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.departamento} · ${d.serieFull}\nÍndice relativo (${is25 ? '2025 preliminar' : '2024'}): ${fmtDec(d.indice, 2)}\n${d.levelText}`,
          }),
          Plot.text(rows, {
            x: 'serieShort',
            y: 'departamento',
            text: (d) => (d.indice === null ? '—' : fmtDec(d.indice, 2)),
            fill: (d) =>
              d.indice !== null && (d.indice >= 2.1 || d.indice <= 0.35) ? '#FFFFFF' : PALETTE.ink,
            fontSize: 10.5,
            fontWeight: (d) => (d.isSel ? 700 : 500),
          }),
        ],
      });
    },
    ['Plot', 'deptRows', 'specYear', 'selectedDepto', 'width'],
  );

  defineChart(
    main,
    'vidaMonthlyChart',
    '#chart-dept-vida-mes',
    (Plot, anomRows, selectedDepto, width) => {
      const subEl = document.querySelector('#sub-dept-vida');
      if (subEl) {
        subEl.textContent = selectedDepto
          ? `Comportamiento mensual y por subtipo penal en ${selectedDepto} (delitos contra la vida).`
          : 'Comportamiento mensual y por subtipo penal a nivel nacional (delitos contra la vida).';
      }

      const rows = anomRows
        .filter(
          (d) =>
            d.bloque === 'vida_2025_mes' &&
            (selectedDepto ? d.ambito === selectedDepto : d.isNacional),
        )
        .map((d) => ({
          mes: d.categoria,
          mesIdx: MONTHS.indexOf(d.categoria),
          periodo: d.periodo,
          valor: d.valor,
        }))
        .filter((d) => d.mesIdx >= 0)
        .sort((a, b) => a.mesIdx - b.mesIdx);

      const chartW = width >= 960 ? Math.max(280, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 290,
        marginLeft: 44,
        marginRight: 14,
        marginBottom: 52,
        color: {
          legend: true,
          domain: ['2023', '2024', '2025 (preliminar)'],
          range: [PALETTE.borderStrong, PALETTE.accent, PALETTE.danger],
        },
        x: {
          label: null,
          domain: MONTHS,
          tickRotate: -32,
        },
        y: {
          label: 'Denuncias mensuales',
          grid: true,
        },
        marks: [
          Plot.lineY(rows, {
            x: 'mes',
            y: 'valor',
            stroke: 'periodo',
            strokeWidth: 2,
          }),
          Plot.dot(rows, {
            x: 'mes',
            y: 'valor',
            fill: 'periodo',
            r: 2.8,
            tip: true,
            title: (d) =>
              `${d.mes} (${formatPeriodoTooltip(d.periodo)}): ${fmtInt(d.valor)} denuncias`,
          }),
        ],
      });
    },
    ['Plot', 'anomRows', 'selectedDepto', 'width'],
  );

  defineChart(
    main,
    'vidaSubtypeChart',
    '#chart-dept-vida-delito',
    (Plot, anomRows, selectedDepto, width) => {
      const rows = anomRows
        .filter(
          (d) =>
            d.bloque === 'vida_2025_delito' &&
            (selectedDepto ? d.ambito === selectedDepto : d.isNacional) &&
            d.categoria !== 'Total' &&
            (d.periodo === '2024' || d.periodo === '2025 (preliminar)'),
        )
        .map((d) => ({
          delito: d.categoria,
          periodo: d.periodo,
          valor: d.valor ?? 0,
        }));

      const chartW = width >= 960 ? Math.max(280, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 290,
        marginLeft: 96,
        marginRight: 44,
        marginBottom: 42,
        color: {
          legend: true,
          domain: ['2024', '2025 (preliminar)'],
          range: [PALETTE.accent, PALETTE.danger],
        },
        x: { label: 'Denuncias por subtipo', grid: true },
        y: { label: null },
        fy: { label: null },
        marks: [
          Plot.barX(rows, {
            x: 'valor',
            y: 'periodo',
            fy: 'delito',
            fill: 'periodo',
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.delito} (${formatPeriodoTooltip(d.periodo)}): ${fmtInt(d.valor)} denuncias`,
          }),
          Plot.text(rows, {
            x: 'valor',
            y: 'periodo',
            fy: 'delito',
            text: (d) => fmtInt(d.valor),
            dx: 5,
            textAnchor: 'start',
            fontSize: 10.5,
            fill: PALETTE.ink,
          }),
        ],
      });
    },
    ['Plot', 'anomRows', 'selectedDepto', 'width'],
  );

  defineChart(
    main,
    'policeScatterChart',
    '#chart-dept-police',
    (Plot, policeRows, selectedDepto, width) => {
      const rows = policeRows
        .filter((d) => d.ambito_iso !== 'BO')
        .map((d) => ({
          ...d,
          isSel: Boolean(selectedDepto && d.departamento === selectedDepto),
          dimmed: Boolean(selectedDepto && d.departamento !== selectedDepto),
        }));

      const chartW = width >= 960 ? Math.max(280, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 310,
        marginLeft: 54,
        marginRight: 22,
        marginBottom: 42,
        color: {
          interpolate: d3.interpolateRgb('#EBF2F6', '#B84A39'),
          legend: true,
          label: 'Denuncias por policía (2024)',
        },
        r: { range: [5, 20] },
        x: {
          label: 'Policías por mil habitantes',
          grid: true,
        },
        y: {
          label: 'Tasa por 100 mil habitantes',
          grid: true,
        },
        marks: [
          Plot.dot(rows, {
            x: 'servidores_1000_hab_recalc_ine25',
            y: 'tasa_acs_100k_2024',
            r: 'denuncias_acs_2024',
            fill: 'denuncias_acs_por_policia_2024',
            fillOpacity: (d) => (d.dimmed ? 0.35 : 0.92),
            stroke: (d) => (d.isSel ? PALETTE.ink : '#FFFFFF'),
            strokeWidth: (d) => (d.isSel ? 2.4 : 1.2),
            tip: true,
            title: (d) =>
              `${d.departamento}\nEfectivos policiales: ${fmtInt(d.efectivos_policiales_2024)}\nUnidades policiales: ${fmtInt(d.infraestructuras_policiales_2024)}\nPolicías por mil hab.: ${fmtDec(d.servidores_1000_hab_recalc_ine25, 2)}\nDenuncias por policía: ${fmtDec(d.denuncias_acs_por_policia_2024, 2)}\nTasa por 100 mil hab.: ${fmtDec(d.tasa_acs_100k_2024, 1)}`,
          }),
          Plot.text(rows, {
            x: 'servidores_1000_hab_recalc_ine25',
            y: 'tasa_acs_100k_2024',
            text: 'departamento',
            dy: -12,
            fontSize: 10.5,
            fontWeight: (d) => (d.isSel ? 700 : 500),
            fill: (d) => (d.isSel ? PALETTE.danger : PALETTE.ink),
            fillOpacity: (d) => (d.dimmed ? 0.45 : 1),
          }),
        ],
      });
    },
    ['Plot', 'policeRows', 'selectedDepto', 'width'],
  );

  defineChart(
    main,
    'popBreakChart',
    '#chart-dept-popbreak',
    (Plot, policeRows, selectedDepto, width) => {
      const rows = policeRows
        .filter((d) => d.ambito_iso !== 'BO')
        .sort((a, b) => a.delta_pob_implicita_23_24_pct - b.delta_pob_implicita_23_24_pct)
        .map((d) => ({
          ...d,
          isSel: Boolean(selectedDepto && d.departamento === selectedDepto),
          dimmed: Boolean(selectedDepto && d.departamento !== selectedDepto),
        }));

      const posRows = rows.filter((d) => d.delta_pob_implicita_23_24_pct >= 0);
      const negRows = rows.filter((d) => d.delta_pob_implicita_23_24_pct < 0);
      const chartW = width >= 960 ? Math.max(280, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 310,
        marginLeft: 92,
        marginRight: 58,
        marginBottom: 42,
        x: {
          label: 'Ajuste poblacional 2023–2024 (%)',
          grid: true,
        },
        y: {
          label: null,
          domain: rows.map((d) => d.departamento),
        },
        marks: [
          Plot.ruleX([0], { stroke: PALETTE.borderStrong }),
          Plot.barX(rows, {
            x: 'delta_pob_implicita_23_24_pct',
            y: 'departamento',
            fill: (d) =>
              d.isSel
                ? PALETTE.danger
                : d.delta_pob_implicita_23_24_pct < 0
                  ? PALETTE.warn
                  : PALETTE.accent,
            fillOpacity: (d) => (d.dimmed ? 0.35 : 1),
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.departamento}: ${fmtSignedPct(d.delta_pob_implicita_23_24_pct, 1)}\nPoblación 2023: ${fmtInt(d.pob_implicita_2023)}\nPoblación 2024: ${fmtInt(d.pob_implicita_2024)}`,
          }),
          posRows.length
            ? Plot.text(posRows, {
                x: 'delta_pob_implicita_23_24_pct',
                y: 'departamento',
                text: (d) => fmtSignedPct(d.delta_pob_implicita_23_24_pct, 1),
                dx: 5,
                textAnchor: 'start',
                fontSize: 10.5,
                fill: PALETTE.ink,
              })
            : null,
          negRows.length
            ? Plot.text(negRows, {
                x: 'delta_pob_implicita_23_24_pct',
                y: 'departamento',
                text: (d) => fmtSignedPct(d.delta_pob_implicita_23_24_pct, 1),
                dx: -5,
                textAnchor: 'end',
                fontSize: 10.5,
                fill: PALETTE.ink,
              })
            : null,
        ].filter(Boolean),
      });
    },
    ['Plot', 'policeRows', 'selectedDepto', 'width'],
  );

  defineChart(
    main,
    'deptTable',
    '#table-dept-summary',
    (deptRows, tableQuery, selectedDepto) => {
      const q = normalizeTextKey(tableQuery);
      const filtered = deptRows.filter((r) => {
        if (!q) return true;
        return (
          normalizeTextKey(r.departamento).includes(q) ||
          normalizeTextKey(r.serie_label).includes(q) ||
          normalizeTextKey(r.tendencia_label).includes(q)
        );
      });

      const statusEl = document.querySelector('#status-dept-table');
      if (statusEl) {
        statusEl.textContent = selectedDepto
          ? `Resaltando filas de ${selectedDepto}. Haga clic en un departamento para enfocarlo.`
          : 'Haga clic en los encabezados para ordenar o en una fila para enfocar el departamento.';
      }

      return renderEditorialTable(null, {
        rows: filtered,
        ariaLabel: 'Departamentos',
        initialSort: { key: 'v2025p', dir: 'desc' },
        highlightRow: (r) => Boolean(selectedDepto && r.departamento === selectedDepto),
        onRowClick: (r) => {
          if (r.ambito_iso !== 'BO') {
            deptoState.set(deptoState.value === r.departamento ? null : r.departamento);
          }
        },
        columns: [
          { key: 'departamento', label: 'Departamento', type: 'text' },
          { key: 'serie_label', label: 'Delito', type: 'text' },
          { key: 'v2019', label: '2019', type: 'int' },
          { key: 'v2024', label: '2024', type: 'int' },
          { key: 'v2025p', label: '2025 (preliminar)', type: 'int' },
          { key: 'tasa_100k_2025p', label: 'Tasa por 100 mil hab. (2025)', type: 'dec', digits: 1 },
          { key: 'var_2019_2025p_pct', label: 'Cambio 2019–2025 (%)', type: 'signedPct', digits: 1 },
          { key: 'yoy_2024_2025p_pct', label: 'Cambio anual (%)', type: 'signedPct', digits: 1 },
          { key: 'tendencia_label', label: 'Tendencia', type: 'text' },
        ],
      });
    },
    ['deptRows', 'tableQuery', 'selectedDepto'],
  );
}
