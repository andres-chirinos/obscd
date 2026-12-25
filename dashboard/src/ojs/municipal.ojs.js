import {
  CRIME_SERIES,
  DEPARTMENTS,
  getDepartmentByNameOrSlug,
  normalizeCrimeSeries,
  normalizeTextKey,
  sanitizeApartadoPrincipal,
  sanitizePlainText,
  sanitizeTipologia,
} from '../data/catalog.js';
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
  fmtPct,
  fmtSignedPct,
  renderEditorialTable,
  resolveDataUrl,
  toNum,
} from './runtime.js';

const CAP_METRICS = [
  { key: 'v2025p', label: 'Denuncias 2025 (preliminar)', kind: 'int' },
  { key: 'v2024', label: 'Denuncias 2024', kind: 'int' },
  { key: 'tasa_100k_2025p', label: 'Tasa por 100 mil hab. (2025)', kind: 'rate' },
  { key: 'tasa_100k_2024', label: 'Tasa por 100 mil hab. (2024)', kind: 'rate' },
  { key: 'var_2019_2025p_pct', label: 'Cambio 2019–2025 (%)', kind: 'signed' },
  { key: 'var_2019_2024_pct', label: 'Cambio 2019–2024 (%)', kind: 'signed' },
  { key: 'densidad_100km2_2024', label: 'Densidad por 100 km² (2024)', kind: 'dec' },
];

const TIPOLOGIA_OPTIONS = [
  { value: 'Todas', label: 'Todas las tipologías' },
  { value: 'metropolitano', label: 'Metropolitano' },
  { value: 'productivo', label: 'Productivo' },
  { value: 'fronterizo', label: 'Fronterizo' },
  { value: 'minero', label: 'Minero' },
  { value: 'intermedio_rural', label: 'Intermedio o rural' },
];

const TIPOLOGIA_COLOR_DOMAIN = [
  'Metropolitano',
  'Productivo',
  'Fronterizo',
  'Minero',
  'Intermedio o rural',
];

const TIPOLOGIA_COLOR_RANGE = [
  PALETTE.accent,
  PALETTE.green,
  PALETTE.warn,
  PALETTE.purple,
  PALETTE.inkSubtle,
];

const CAP_CITY_COLORS = [...EDITORIAL_CATEGORICAL, '#7A6A4F'];

const CONC_YEARS = [
  { value: '2025p', label: '2025 (preliminar)', display: '2025 preliminar' },
  { value: '2024', label: '2024', display: '2024' },
  { value: '2019', label: '2019', display: '2019' },
];

const CONC_METRICS = [
  { key: 'pct_capital_cr1', label: 'Peso de la capital (%)', palette: 'blue' },
  { key: 'pct_top3_nominales_cr3', label: 'Tres principales (%)', palette: 'blue' },
  { key: 'pct_resto_municipios', label: 'Resto de municipios (%)', palette: 'ochre' },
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

function createToggleControl({ id, label, checked = false }) {
  const wrap = document.createElement('div');
  const lbl = document.createElement('label');
  lbl.htmlFor = id;
  lbl.className = 'muni-toggle-label';

  const input = document.createElement('input');
  input.type = 'checkbox';
  input.id = id;
  input.checked = checked;

  const span = document.createElement('span');
  span.textContent = label;

  lbl.append(input, span);
  wrap.appendChild(lbl);

  Object.defineProperty(wrap, 'value', {
    get: () => input.checked,
    set: (v) => {
      input.checked = Boolean(v);
    },
  });

  input.addEventListener('change', () => {
    wrap.dispatchEvent(new Event('input', { bubbles: true }));
  });

  return wrap;
}

function syncMuniUrl(selected) {
  const url = new URL(window.location.href);
  if (selected && selected.municipio) {
    url.searchParams.set('municipio', selected.municipio);
    if (selected.departamento) {
      url.searchParams.set('depto', selected.departamento);
    } else {
      url.searchParams.delete('depto');
    }
  } else {
    url.searchParams.delete('municipio');
    url.searchParams.delete('depto');
  }
  window.history.replaceState(null, '', url.toString());
}

export function mountMunicipalOjs() {
  const params = new URLSearchParams(window.location.search);
  const urlMuniRaw = params.get('municipio') || '';
  const urlDeptoMeta = getDepartmentByNameOrSlug(params.get('depto'));
  const urlDeptoResolved = urlDeptoMeta ? urlDeptoMeta.departamento : '';

  const { main, d3 } = createOjsModule();
  defineResponsiveWidth(main, '#ojs-muni-root', 260, 1140);

  let initialSelectionApplied = false;
  const muniState = {
    value: urlMuniRaw
      ? {
          municipio: urlMuniRaw.trim(),
          departamento: urlDeptoResolved || '',
        }
      : null,
    listeners: new Set(),
    set(next, updateUrl = true) {
      this.value = next;
      if (updateUrl) syncMuniUrl(next);
      for (const fn of this.listeners) fn(this.value);
    },
  };

  main.define('selectedMuni', ['Generators'], (Generators) =>
    Generators.observe((notify) => {
      const listener = (val) => notify(val);
      muniState.listeners.add(listener);
      notify(muniState.value);
      return () => muniState.listeners.delete(listener);
    }),
  );

  main.define('capRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/metricas_capitales_y_el_alto.csv'), (d) => {
      const canonical = normalizeCrimeSeries(d.serie_id || d.serie_nombre);
      return {
        ...d,
        serie_label: canonical ? canonical.label : sanitizePlainText(d.serie_nombre),
        serie_short: canonical ? canonical.shortLabel : sanitizePlainText(d.serie_nombre),
        v2019: toNum(d.v2019),
        v2020: toNum(d.v2020),
        v2021: toNum(d.v2021),
        v2022: toNum(d.v2022),
        v2023: toNum(d.v2023),
        v2024: toNum(d.v2024),
        v2025p: toNum(d.v2025p),
        share_depto_2024_pct: toNum(d.share_depto_2024_pct),
        share_depto_2025p_pct: toNum(d.share_depto_2025p_pct),
        var_2019_2024_pct: toNum(d.var_2019_2024_pct),
        var_2019_2025p_pct: toNum(d.var_2019_2025p_pct),
        yoy_2024_2025p_pct: toNum(d.yoy_2024_2025p_pct),
        tasa_100k_2019: toNum(d.tasa_100k_2019),
        tasa_100k_2024: toNum(d.tasa_100k_2024),
        tasa_100k_2025p: toNum(d.tasa_100k_2025p),
        tasa_origen:
          d.tasa_100k_fuente && d.tasa_100k_fuente.startsWith('oficial')
            ? 'Tasa publicada'
            : 'Tasa estimada con población implícita',
        densidad_100km2_2024: toNum(d.densidad_100km2_2024),
      };
    }),
  );

  main.define('covRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/resumen_municipios_cobertura.csv'), (d) => ({
      ...d,
      tipologia_label: sanitizeTipologia(d.tipologia_territorial),
      apartado_principal_label: sanitizeApartadoPrincipal(d.apartado_principal_2024),
      apartados_reportados_de_9: toNum(d.apartados_reportados_de_9),
      total_exacto_acs_2019: toNum(d.total_exacto_acs_2019),
      total_exacto_acs_2024: toNum(d.total_exacto_acs_2024),
      total_exacto_acs_2025p: toNum(d.total_exacto_acs_2025p),
      suma_parcial_reportados_2019: toNum(d.suma_parcial_reportados_2019),
      suma_parcial_reportados_2024: toNum(d.suma_parcial_reportados_2024),
      suma_parcial_reportados_2025p: toNum(d.suma_parcial_reportados_2025p),
      var_2019_2024_pct: toNum(d.var_2019_2024_pct),
      var_2019_2025p_pct: toNum(d.var_2019_2025p_pct),
      yoy_2024_2025p_pct: toNum(d.yoy_2024_2025p_pct),
      propiedad_estado:
        d.flag_bo_h_propiedad_na === 'True' ? 'Sin desagregación en propiedad' : 'Completa',
    })),
  );

  main.define('muniDetailRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/metricas_municipales_completas.csv'), (d) => {
      const canonical = normalizeCrimeSeries(d.apartado_id || d.apartado);
      return {
        departamento: d.departamento,
        municipio: d.municipio,
        es_resto: d.es_resto_municipios === 'True',
        delito_label: canonical ? canonical.label : sanitizePlainText(d.apartado),
        v2019: toNum(d.v2019),
        v2024: toNum(d.v2024),
        v2025p: toNum(d.v2025p),
        propiedad_sin_dato: d.flag_bo_h_propiedad_na === 'True',
      };
    }),
  );

  main.define('concRows', ['d3'], (d3Lib) =>
    d3Lib.csv(resolveDataUrl('data/concentracion_espacial_municipal.csv'), (d) => {
      const canonical = normalizeCrimeSeries(d.apartado_id || d.apartado);
      return {
        departamento: d.departamento,
        apartado_id: d.apartado_id,
        delito_label: canonical ? canonical.label : sanitizePlainText(d.apartado),
        delito_short: canonical ? canonical.shortLabel : sanitizePlainText(d.apartado),
        anio: d.anio,
        total_depto: toNum(d.total_depto),
        n_municipios: toNum(d.n_municipios_nominales_desagregados),
        pct_capital_cr1: toNum(d.pct_capital_cr1),
        pct_capital_mas_el_alto: toNum(d.pct_capital_mas_el_alto),
        pct_top3_nominales_cr3: toNum(d.pct_top3_nominales_cr3),
        pct_resto_municipios: toNum(d.pct_resto_municipios),
        top3_municipios: sanitizePlainText(d.top3_municipios),
      };
    }),
  );

  // Resolve exact municipality record (disambiguating Entre Ríos in Cochabamba vs Tarija)
  main.define('resolvedSelectedRow', ['covRows', 'selectedMuni'], (covRows, selectedMuni) => {
    if (!selectedMuni || !selectedMuni.municipio) return null;
    const muniKey = normalizeTextKey(selectedMuni.municipio);
    const deptoKey = selectedMuni.departamento ? normalizeTextKey(selectedMuni.departamento) : '';
    const candidates = covRows.filter(
      (r) => r.es_resto_municipios !== 'True' && normalizeTextKey(r.municipio) === muniKey,
    );
    if (candidates.length === 0) return null;
    if (deptoKey) {
      const exact = candidates.find((r) => normalizeTextKey(r.departamento) === deptoKey);
      if (exact) return exact;
    }
    return candidates[0];
  });

  defineView(
    main,
    'capSerie',
    '#ctrl-muni-cap-serie',
    () => {
      const series = CRIME_SERIES.filter((s) => s.muniApartadoId);
      return createSelectControl({
        id: 'muni-cap-serie-select',
        label: 'Delito',
        options: series.map((s) => ({ value: s.muniApartadoId, label: s.label })),
        value: 'alta_connotacion_social',
      });
    },
    [],
  );

  defineView(
    main,
    'capMetric',
    '#ctrl-muni-cap-metric',
    () =>
      createSelectControl({
        id: 'muni-cap-metric-select',
        label: 'Indicador',
        options: CAP_METRICS.map((m) => ({ value: m.key, label: m.label })),
        value: 'v2025p',
      }),
    [],
  );

  defineView(
    main,
    'muniDepto',
    '#ctrl-muni-depto',
    () =>
      createSelectControl({
        id: 'muni-depto-select',
        label: 'Departamento',
        options: [
          { value: 'Todos', label: 'Todos los departamentos' },
          ...DEPARTMENTS.map((d) => ({ value: d.departamento, label: d.departamento })),
        ],
        value: urlDeptoResolved || 'Todos',
      }),
    [],
  );

  defineView(
    main,
    'muniTipologia',
    '#ctrl-muni-tipologia',
    () =>
      createSelectControl({
        id: 'muni-tipologia-select',
        label: 'Tipología',
        options: TIPOLOGIA_OPTIONS,
        value: 'Todas',
      }),
    [],
  );

  defineView(
    main,
    'muniQuery',
    '#ctrl-muni-search',
    () =>
      createTextControl({
        id: 'muni-search-input',
        label: 'Buscar municipio',
        placeholder: 'Ej. Warnes, Sacaba, Entre Ríos...',
      }),
    [],
  );

  defineView(
    main,
    'showResto',
    '#ctrl-muni-resto',
    () =>
      createToggleControl({
        id: 'muni-resto-toggle',
        label: 'Mostrar tabla del resto departamental',
        checked: false,
      }),
    [],
  );

  defineView(
    main,
    'concYear',
    '#ctrl-muni-conc-year',
    () =>
      createSelectControl({
        id: 'muni-conc-year-select',
        label: 'Año',
        options: CONC_YEARS.map((y) => ({ value: y.value, label: y.label })),
        value: '2024',
      }),
    [],
  );

  defineView(
    main,
    'concMetric',
    '#ctrl-muni-conc-metric',
    () =>
      createSelectControl({
        id: 'muni-conc-metric-select',
        label: 'Indicador territorial',
        options: CONC_METRICS.map((m) => ({ value: m.key, label: m.label })),
        value: 'pct_capital_cr1',
      }),
    [],
  );

  // Render selection banner & synchronize initial department filter for deep-linked municipality
  main
    .variable({
      fulfilled() {},
      rejected(err) {
        console.error(err);
      },
    })
    .define(
      'selectionBannerEffect',
      ['resolvedSelectedRow', 'muniDetailRows'],
      (resolvedSelectedRow, muniDetailRows) => {
      const banner = document.querySelector('#muni-selection-banner');
      if (!banner) return null;

      if (!resolvedSelectedRow) {
        banner.hidden = true;
        banner.removeAttribute('data-selected-municipio');
        banner.removeAttribute('data-selected-depto');
        banner.innerHTML = '';
        return null;
      }

      if (!initialSelectionApplied) {
        initialSelectionApplied = true;
        const deptoSelect = document.querySelector('#muni-depto-select');
        if (
          deptoSelect &&
          resolvedSelectedRow.es_capital_o_el_alto !== 'True' &&
          deptoSelect.value !== resolvedSelectedRow.departamento
        ) {
          deptoSelect.value = resolvedSelectedRow.departamento;
          deptoSelect.dispatchEvent(new Event('change', { bubbles: true }));
        }
      }

      const isCap = resolvedSelectedRow.es_capital_o_el_alto === 'True';
      const vol24 = isCap
        ? resolvedSelectedRow.total_exacto_acs_2024
        : resolvedSelectedRow.suma_parcial_reportados_2024;
      const vol25 = isCap
        ? resolvedSelectedRow.total_exacto_acs_2025p
        : resolvedSelectedRow.suma_parcial_reportados_2025p;

      const details = muniDetailRows
        .filter(
          (r) =>
            !r.es_resto &&
            normalizeTextKey(r.municipio) === normalizeTextKey(resolvedSelectedRow.municipio) &&
            normalizeTextKey(r.departamento) === normalizeTextKey(resolvedSelectedRow.departamento),
        )
        .sort((a, b) => (b.v2024 ?? -1) - (a.v2024 ?? -1));

      banner.hidden = false;
      banner.dataset.selectedMunicipio = resolvedSelectedRow.municipio;
      banner.dataset.selectedDepto = resolvedSelectedRow.departamento;
      banner.innerHTML = '';

      const top = document.createElement('div');
      top.className = 'muni-banner-top';

      const title = document.createElement('p');
      title.className = 'muni-banner-title';
      title.textContent = `${resolvedSelectedRow.municipio} · ${resolvedSelectedRow.departamento}`;

      const clearBtn = document.createElement('button');
      clearBtn.type = 'button';
      clearBtn.className = 'editorial-btn';
      clearBtn.textContent = 'Limpiar';
      clearBtn.addEventListener('click', () => {
        muniState.set(null, true);
        const deptoSelect = document.querySelector('#muni-depto-select');
        if (deptoSelect && deptoSelect.value !== 'Todos') {
          deptoSelect.value = 'Todos';
          deptoSelect.dispatchEvent(new Event('change', { bubbles: true }));
        }
      });

      top.append(title, clearBtn);
      banner.appendChild(top);

      const meta = document.createElement('div');
      meta.className = 'muni-banner-meta';

      const items = [
        `Tipología: ${resolvedSelectedRow.tipologia_label}`,
        `Grupos reportados: ${fmtInt(resolvedSelectedRow.apartados_reportados_de_9)} de 9`,
        `2024: ${fmtInt(vol24)} denuncias`,
        `2025 (preliminar): ${fmtInt(vol25)} denuncias`,
        `Delito principal: ${resolvedSelectedRow.apartado_principal_label}`,
      ];

      for (const text of items) {
        const span = document.createElement('span');
        span.textContent = text;
        meta.appendChild(span);
      }
      banner.appendChild(meta);

      if (details.length > 0) {
        const seriesLine = document.createElement('p');
        seriesLine.className = 'muni-banner-series';
        const parts = details
          .filter((d) => !d.propiedad_sin_dato)
          .slice(0, 4)
          .map((d) => `${d.delito_label} (${fmtInt(d.v2024)} en 2024; ${fmtInt(d.v2025p)} en 2025)`);
        const hasPropGap = details.some((d) => d.propiedad_sin_dato);
        let summary = parts.length ? `Desglose reportado: ${parts.join(' · ')}.` : '';
        if (hasPropGap) {
          summary = `${summary} Sin desagregación municipal publicada para delitos contra la propiedad en Chuquisaca.`.trim();
        }
        seriesLine.textContent = summary;
        if (summary) banner.appendChild(seriesLine);
      }

      return true;
    },
  );

  defineChart(
    main,
    'capBarChart',
    '#chart-muni-cap-bar',
    (Plot, capRows, capSerie, capMetric, resolvedSelectedRow, width) => {
      const meta = CAP_METRICS.find((m) => m.key === capMetric) || CAP_METRICS[0];
      const rows = capRows
        .filter((d) => d.municipio_id !== 'AGG:10_CIUDADES' && d.serie_id === capSerie)
        .map((d) => ({
          ...d,
          val: d[meta.key],
          isSel: Boolean(
            resolvedSelectedRow &&
              resolvedSelectedRow.es_capital_o_el_alto === 'True' &&
              normalizeTextKey(d.municipio) === normalizeTextKey(resolvedSelectedRow.municipio) &&
              normalizeTextKey(d.departamento) === normalizeTextKey(resolvedSelectedRow.departamento),
          ),
        }))
        .filter((d) => d.val !== null)
        .sort((a, b) => b.val - a.val);

      const isSigned = meta.kind === 'signed';
      const posRows = rows.filter((d) => d.val >= 0);
      const negRows = rows.filter((d) => d.val < 0);
      const chartW = width >= 960 ? Math.max(280, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);
      const leftMargin = chartW < 400 ? 112 : 148;

      const formatBarVal = (v) => {
        if (meta.kind === 'signed') return fmtSignedPct(v, 1);
        if (meta.kind === 'int') return fmtInt(v);
        return fmtDec(v, 1);
      };

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 340,
        marginLeft: leftMargin,
        marginRight: 58,
        marginBottom: 42,
        x: { label: meta.label, grid: true },
        y: { label: null, domain: rows.map((d) => d.municipio) },
        marks: [
          isSigned ? Plot.ruleX([0], { stroke: PALETTE.borderStrong }) : null,
          Plot.barX(rows, {
            x: 'val',
            y: 'municipio',
            fill: (d) =>
              d.isSel
                ? PALETTE.danger
                : isSigned && d.val < 0
                  ? PALETTE.warn
                  : PALETTE.accent,
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.municipio} (${d.departamento})\n${d.serie_label}\n${meta.label}: ${formatBarVal(d.val)}${meta.kind === 'rate' ? `\n${d.tasa_origen}` : ''}`,
          }),
          posRows.length
            ? Plot.text(posRows, {
                x: 'val',
                y: 'municipio',
                text: (d) => formatBarVal(d.val),
                dx: 5,
                textAnchor: 'start',
                fontSize: 10.5,
                fill: PALETTE.ink,
              })
            : null,
          negRows.length
            ? Plot.text(negRows, {
                x: 'val',
                y: 'municipio',
                text: (d) => formatBarVal(d.val),
                dx: -5,
                textAnchor: 'end',
                fontSize: 10.5,
                fill: PALETTE.ink,
              })
            : null,
        ].filter(Boolean),
      });
    },
    ['Plot', 'capRows', 'capSerie', 'capMetric', 'resolvedSelectedRow', 'width'],
  );

  defineChart(
    main,
    'capSeriesChart',
    '#chart-muni-cap-series',
    (Plot, capRows, capSerie, capMetric, width) => {
      const meta = CAP_METRICS.find((m) => m.key === capMetric) || CAP_METRICS[0];
      const isRate = meta.kind === 'rate';
      const filtered = capRows.filter(
        (d) => d.municipio_id !== 'AGG:10_CIUDADES' && d.serie_id === capSerie,
      );
      const chartW = width >= 960 ? Math.max(280, Math.floor((width - 88) / 2)) : Math.max(260, width - 44);

      if (isRate) {
        const rateYears = [
          { key: '2019', col: 'tasa_100k_2019' },
          { key: '2024', col: 'tasa_100k_2024' },
          { key: '2025*', col: 'tasa_100k_2025p' },
        ];
        const tidy = [];
        for (const row of filtered) {
          for (const yr of rateYears) {
            if (row[yr.col] !== null) {
              tidy.push({
                ciudad: row.municipio,
                anio: yr.key,
                valor: row[yr.col],
                origen: row.tasa_origen,
              });
            }
          }
        }
        const preBreak = tidy.filter((d) => d.anio === '2019' || d.anio === '2024');
        const postBreak = tidy.filter((d) => d.anio === '2024' || d.anio === '2025*');

        return Plot.plot({
          style: PLOT_STYLE,
          width: chartW,
          height: 340,
          marginLeft: 54,
          marginRight: 16,
          marginBottom: 42,
          color: { legend: true, range: CAP_CITY_COLORS },
          x: {
            type: 'point',
            label: 'Tasas 2019, 2024 y 2025 preliminar',
            domain: ['2019', '2024', '2025*'],
          },
          y: { label: 'Tasa por 100 mil hab.', grid: true, zero: true },
          marks: [
            Plot.lineY(preBreak, {
              x: 'anio',
              y: 'valor',
              stroke: 'ciudad',
              strokeWidth: 1.4,
              strokeDasharray: '4,3',
              strokeOpacity: 0.55,
            }),
            Plot.lineY(postBreak, {
              x: 'anio',
              y: 'valor',
              stroke: 'ciudad',
              strokeWidth: 2,
            }),
            Plot.dot(tidy, {
              x: 'anio',
              y: 'valor',
              fill: 'ciudad',
              r: 3.4,
              tip: true,
              title: (d) =>
                `${d.ciudad} (${d.anio === '2025*' ? '2025 preliminar' : d.anio})\nTasa: ${fmtDec(d.valor, 1)} por 100 mil hab.\n${d.origen}`,
            }),
          ],
        });
      }

      const years = [
        { y: 2019, col: 'v2019' },
        { y: 2020, col: 'v2020' },
        { y: 2021, col: 'v2021' },
        { y: 2022, col: 'v2022' },
        { y: 2023, col: 'v2023' },
        { y: 2024, col: 'v2024' },
        { y: 2025, col: 'v2025p' },
      ];
      const tidy = [];
      for (const row of filtered) {
        for (const yr of years) {
          if (row[yr.col] !== null) {
            tidy.push({
              ciudad: row.municipio,
              anio: yr.y,
              valor: row[yr.col],
            });
          }
        }
      }

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 340,
        marginLeft: 54,
        marginRight: 16,
        marginBottom: 42,
        color: { legend: true, range: CAP_CITY_COLORS },
        x: {
          label: null,
          ticks: years.map((d) => d.y),
          tickFormat: (d) => (d === 2025 ? '2025*' : String(d)),
        },
        y: { label: 'Denuncias', grid: true },
        marks: [
          Plot.lineY(tidy, {
            x: 'anio',
            y: 'valor',
            stroke: 'ciudad',
            strokeWidth: 1.9,
          }),
          Plot.dot(tidy, {
            x: 'anio',
            y: 'valor',
            fill: 'ciudad',
            r: 2.8,
            tip: true,
            title: (d) =>
              `${d.ciudad} (${d.anio === 2025 ? '2025 preliminar' : d.anio}): ${fmtInt(d.valor)} denuncias`,
          }),
        ],
      });
    },
    ['Plot', 'capRows', 'capSerie', 'capMetric', 'width'],
  );

  main.define(
    'filteredNonCap',
    ['covRows', 'muniDepto', 'muniTipologia', 'muniQuery'],
    (covRows, muniDepto, muniTipologia, muniQuery) => {
      const q = normalizeTextKey(muniQuery);
      return covRows
        .filter((d) => d.es_capital_o_el_alto === 'False' && d.es_resto_municipios === 'False')
        .filter((d) => muniDepto === 'Todos' || d.departamento === muniDepto)
        .filter((d) => muniTipologia === 'Todas' || d.tipologia_territorial === muniTipologia)
        .filter((d) => {
          if (!q) return true;
          return (
            normalizeTextKey(d.municipio).includes(q) ||
            normalizeTextKey(d.departamento).includes(q) ||
            normalizeTextKey(d.tipologia_label).includes(q) ||
            normalizeTextKey(d.apartado_principal_label).includes(q)
          );
        })
        .sort((a, b) => (b.suma_parcial_reportados_2024 ?? 0) - (a.suma_parcial_reportados_2024 ?? 0));
    },
  );

  defineChart(
    main,
    'nonCapChart',
    '#chart-muni-noncap',
    (Plot, filteredNonCap, resolvedSelectedRow, width) => {
      const top = filteredNonCap.slice(0, 20).map((d) => ({
        ...d,
        etiqueta: `${d.municipio} · ${d.departamento}`,
        isSel: Boolean(
          resolvedSelectedRow &&
            normalizeTextKey(d.municipio) === normalizeTextKey(resolvedSelectedRow.municipio) &&
            normalizeTextKey(d.departamento) === normalizeTextKey(resolvedSelectedRow.departamento),
        ),
      }));

      const statusEl = document.querySelector('#status-muni-noncap');
      if (statusEl) {
        statusEl.textContent =
          filteredNonCap.length === 0
            ? 'Sin municipios nominales para los filtros aplicados.'
            : `Mostrando los ${top.length} municipios con mayor volumen reportado de ${filteredNonCap.length} coincidencias (la fracción indica grupos reportados sobre 9).`;
      }

      if (top.length === 0) {
        const empty = document.createElement('div');
        return empty;
      }

      const chartW = Math.max(260, Math.min(width - 44, 1090));
      const leftMargin = chartW < 420 ? 132 : 196;

      const unselected = top.filter((d) => !d.isSel);
      const selected = top.filter((d) => d.isSel);
      const nonCapTitle = (d) =>
        `${d.municipio} (${d.departamento})\nTipología: ${d.tipologia_label}\nGrupos reportados: ${d.apartados_reportados_de_9} de 9\nReportado 2024: ${fmtInt(d.suma_parcial_reportados_2024)} · 2025 preliminar: ${fmtInt(d.suma_parcial_reportados_2025p)}\nDelito principal: ${d.apartado_principal_label}${d.flag_bo_h_propiedad_na === 'True' ? '\nSin desagregación municipal en propiedad (Chuquisaca)' : ''}`;

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: Math.max(230, top.length * 23 + 56),
        marginLeft: leftMargin,
        marginRight: 88,
        marginBottom: 42,
        color: {
          legend: true,
          domain: TIPOLOGIA_COLOR_DOMAIN,
          range: TIPOLOGIA_COLOR_RANGE,
        },
        x: { label: 'Suma parcial reportada (2024)', grid: true },
        y: { label: null, domain: top.map((d) => d.etiqueta) },
        marks: [
          Plot.barX(unselected, {
            x: 'suma_parcial_reportados_2024',
            y: 'etiqueta',
            fill: 'tipologia_label',
            rx: 2,
          }),
          ...(selected.length > 0
            ? [
                Plot.barX(selected, {
                  x: 'suma_parcial_reportados_2024',
                  y: 'etiqueta',
                  fill: PALETTE.danger,
                  stroke: PALETTE.ink,
                  strokeWidth: 1.4,
                  rx: 2,
                }),
              ]
            : []),
          Plot.text(top, {
            x: 'suma_parcial_reportados_2024',
            y: 'etiqueta',
            text: (d) => `${fmtInt(d.suma_parcial_reportados_2024)} (${d.apartados_reportados_de_9}/9)`,
            dx: 6,
            textAnchor: 'start',
            fontSize: 10.5,
            fontWeight: (d) => (d.isSel ? 700 : 400),
            fill: (d) => (d.isSel ? PALETTE.danger : PALETTE.ink),
          }),
          Plot.tip(
            top,
            Plot.pointerY({
              x: 'suma_parcial_reportados_2024',
              y: 'etiqueta',
              title: nonCapTitle,
            }),
          ),
        ],
      });
    },
    ['Plot', 'filteredNonCap', 'resolvedSelectedRow', 'width'],
  );

  defineChart(
    main,
    'nonCapTable',
    '#table-muni-noncap',
    (filteredNonCap, resolvedSelectedRow) =>
      renderEditorialTable(null, {
        rows: filteredNonCap,
        ariaLabel: 'Municipios',
        initialSort: { key: 'suma_parcial_reportados_2024', dir: 'desc' },
        highlightRow: (r) =>
          Boolean(
            resolvedSelectedRow &&
              normalizeTextKey(r.municipio) === normalizeTextKey(resolvedSelectedRow.municipio) &&
              normalizeTextKey(r.departamento) === normalizeTextKey(resolvedSelectedRow.departamento),
          ),
        onRowClick: (r) => {
          muniState.set({ municipio: r.municipio, departamento: r.departamento }, true);
        },
        columns: [
          { key: 'municipio', label: 'Municipio', type: 'text' },
          { key: 'departamento', label: 'Departamento', type: 'text' },
          { key: 'tipologia_label', label: 'Tipología', type: 'text' },
          { key: 'apartados_reportados_de_9', label: 'Grupos (de 9)', type: 'int' },
          { key: 'suma_parcial_reportados_2024', label: 'Reportado 2024', type: 'int' },
          { key: 'suma_parcial_reportados_2025p', label: 'Reportado 2025', type: 'int' },
          { key: 'var_2019_2024_pct', label: 'Cambio 2019–2024 (%)', type: 'signedPct', digits: 1 },
          { key: 'apartado_principal_label', label: 'Delito principal', type: 'text' },
        ],
      }),
    ['filteredNonCap', 'resolvedSelectedRow'],
  );

  defineChart(
    main,
    'restoTable',
    '#table-muni-resto',
    (covRows, showResto) => {
      const section = document.querySelector('#section-muni-resto');
      if (section) section.hidden = !showResto;
      if (!showResto) return document.createElement('div');

      const restos = covRows.filter((d) => d.es_resto_municipios === 'True');
      return renderEditorialTable(null, {
        rows: restos,
        ariaLabel: 'Resto',
        initialSort: { key: 'suma_parcial_reportados_2024', dir: 'desc' },
        columns: [
          { key: 'departamento', label: 'Departamento', type: 'text' },
          { key: 'apartados_reportados_de_9', label: 'Grupos (de 9)', type: 'int' },
          { key: 'suma_parcial_reportados_2019', label: '2019', type: 'int' },
          { key: 'suma_parcial_reportados_2024', label: '2024', type: 'int' },
          { key: 'suma_parcial_reportados_2025p', label: '2025 (preliminar)', type: 'int' },
          { key: 'var_2019_2024_pct', label: 'Cambio 2019–2024 (%)', type: 'signedPct', digits: 1 },
          { key: 'propiedad_estado', label: 'Cobertura en propiedad', type: 'text' },
        ],
      });
    },
    ['covRows', 'showResto'],
  );

  defineChart(
    main,
    'concHeatmapChart',
    '#chart-muni-conc',
    (Plot, concRows, concYear, concMetric, width) => {
      const metricMeta = CONC_METRICS.find((m) => m.key === concMetric) || CONC_METRICS[0];
      const yearMeta = CONC_YEARS.find((y) => y.value === concYear) || CONC_YEARS[1];
      const shortOrder = CRIME_SERIES.filter(
        (s) => s.slug !== 'total' && s.slug !== 'feminicidio',
      ).map((s) => s.shortLabel);

      const rows = concRows
        .filter((d) => d.anio === concYear)
        .map((d) => ({
          ...d,
          val: d[metricMeta.key],
        }));

      const chartW = Math.max(260, Math.min(width - 44, 1090));
      const interp =
        metricMeta.palette === 'ochre'
          ? d3.interpolateRgb('#FBF4EA', '#C27D2C')
          : d3.interpolateRgb('#EBF2F6', '#1D4E6E');

      return Plot.plot({
        style: PLOT_STYLE,
        width: chartW,
        height: 360,
        marginLeft: 96,
        marginRight: 16,
        marginBottom: 68,
        padding: 0.08,
        color: {
          domain: [0, 100],
          interpolate: interp,
          legend: true,
          label: `${metricMeta.label} (${yearMeta.display})`,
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
            x: 'delito_short',
            y: 'departamento',
            fill: 'val',
            rx: 2,
            tip: true,
            title: (d) =>
              `${d.departamento} · ${d.delito_label} (${yearMeta.display})\nTotal departamental: ${fmtInt(d.total_depto)}\nPeso de la capital: ${fmtPct(d.pct_capital_cr1, 1)}\nTres principales: ${fmtPct(d.pct_top3_nominales_cr3, 1)}\nResto de municipios: ${fmtPct(d.pct_resto_municipios, 1)}\nPrincipales: ${d.top3_municipios}`,
          }),
          Plot.text(rows, {
            x: 'delito_short',
            y: 'departamento',
            text: (d) => (d.val === null ? '—' : `${fmtDec(d.val, 1)}%`),
            fill: (d) => (d.val !== null && d.val >= 62 ? '#FFFFFF' : PALETTE.ink),
            fontSize: 10.5,
            fontWeight: 500,
          }),
        ],
      });
    },
    ['Plot', 'concRows', 'concYear', 'concMetric', 'width'],
  );

  defineChart(
    main,
    'concTable',
    '#table-muni-conc',
    (concRows, concYear) => {
      const rows = concRows.filter((d) => d.anio === concYear);
      return renderEditorialTable(null, {
        rows,
        ariaLabel: 'Concentración',
        initialSort: { key: 'pct_capital_cr1', dir: 'desc' },
        columns: [
          { key: 'departamento', label: 'Departamento', type: 'text' },
          { key: 'delito_label', label: 'Delito', type: 'text' },
          { key: 'total_depto', label: 'Total departamental', type: 'int' },
          { key: 'pct_capital_cr1', label: 'Peso de la capital (%)', type: 'pct', digits: 1 },
          { key: 'pct_top3_nominales_cr3', label: 'Tres principales (%)', type: 'pct', digits: 1 },
          { key: 'pct_resto_municipios', label: 'Resto (%)', type: 'pct', digits: 1 },
          { key: 'top3_municipios', label: 'Principales municipios', type: 'text' },
        ],
      });
    },
    ['concRows', 'concYear'],
  );
}
