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
  toNum,
} from './runtime.js';

const SHORT_SERIE = {
  '03_violencia_familiar': '03 Viol. Fam.',
  '04_delitos_contra_la_vida': '04 Vida',
  '05_delitos_contra_la_libertad_sexual': '05 Lib. Sexual',
  '06_trata_y_trafico_de_personas': '06 Trata',
  '07_delitos_contra_la_libertad': '07 Libertad',
  '08_delitos_contra_las_personas': '08 Personas',
  '09_delitos_contra_la_propiedad': '09 Propiedad',
  '10_delitos_de_armas_de_fuego': '10 Armas',
  '11_avasallamientos': '11 Avasall.',
  feminicidio: 'Feminicidio',
};

const MONTH_ORDER = [
  '01_Enero',
  '02_Febrero',
  '03_Marzo',
  '04_Abril',
  '05_Mayo',
  '06_Junio',
  '07_Julio',
  '08_Agosto',
  '09_Septiembre',
  '10_Octubre',
  '11_Noviembre',
  '12_Diciembre',
];

export function mountDepartamentalOjs() {
  const { main } = createOjsModule();
  defineResponsiveWidth(main, '#ojs-dept-root');

  main.define('deptRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/metricas_departamentales_resumen.csv`, (d) => ({
      ...d,
      v2019: toNum(d.v2019),
      v2020: toNum(d.v2020),
      v2021: toNum(d.v2021),
      v2022: toNum(d.v2022),
      v2023: toNum(d.v2023),
      v2024: toNum(d.v2024),
      v2025p: toNum(d.v2025p),
      acumulado_2019_2025p: toNum(d.acumulado_2019_2025p),
      share_nac_2025p_pct: toNum(d.share_nac_2025p_pct),
      var_2019_2024_pct: toNum(d.var_2019_2024_pct),
      var_2019_2025p_pct: toNum(d.var_2019_2025p_pct),
      yoy_2024_2025p_pct: toNum(d.yoy_2024_2025p_pct),
      theil_sen_anual: toNum(d.theil_sen_anual),
      mann_kendall_tau: toNum(d.mann_kendall_tau),
      mann_kendall_p: toNum(d.mann_kendall_p),
      lq_2024: toNum(d.lq_2024),
      lq_2025p: toNum(d.lq_2025p),
      tasa_100k_2024: toNum(d.tasa_100k_2024),
      tasa_100k_2025p: toNum(d.tasa_100k_2025p),
    })),
  );

  main.define('policeRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/capacidad_policial_departamental_2024.csv`, (d) => ({
      ...d,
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

  main.define('anomRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/anomalias_y_perfiles_departamentales.csv`, (d) => ({
      ...d,
      valor: toNum(d.valor),
      valor_comparado: toNum(d.valor_comparado),
      delta_abs: toNum(d.delta_abs),
      delta_pct: toNum(d.delta_pct),
    })),
  );

  defineView(
    main,
    'selectedSerie',
    '#ctrl-dept-serie',
    (Inputs, deptRows) => {
      const map = new Map();
      for (const r of deptRows) map.set(r.serie_id, r.serie_nombre);
      return Inputs.select(Array.from(map.keys()), {
        label: 'Serie delictiva',
        value: 'alta_connotacion_social',
        format: (id) => map.get(id) || id,
      });
    },
    ['Inputs', 'deptRows'],
  );

  defineView(
    main,
    'scaleMode',
    '#ctrl-dept-scale',
    (Inputs) =>
      Inputs.radio(['Denuncias absolutas', 'Índice (2019 = 100)'], {
        label: 'Escala',
        value: 'Denuncias absolutas',
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'lqYear',
    '#ctrl-dept-lq-year',
    (Inputs) =>
      Inputs.radio(['2025(p) (preliminar)', '2024 (definitivo)'], {
        label: 'Año LQ',
        value: '2025(p) (preliminar)',
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'vidaScope',
    '#ctrl-dept-vida-scope',
    (Inputs, deptRows) => {
      const scopes = new Map([['BO', 'Bolivia (Nacional)']]);
      for (const r of deptRows) {
        if (r.ambito_iso !== 'BO') scopes.set(r.ambito_iso, r.departamento);
      }
      return Inputs.select(Array.from(scopes.keys()), {
        label: 'Ámbito',
        value: 'BO',
        format: (k) => scopes.get(k) || k,
      });
    },
    ['Inputs', 'deptRows'],
  );

  defineView(
    main,
    'deptSearch',
    '#ctrl-dept-search',
    (Inputs, deptRows) =>
      Inputs.search(deptRows, {
        label: 'Filtrar tabla',
        placeholder: 'Ej. La Paz, Oruro, Trata, Creciente...',
      }),
    ['Inputs', 'deptRows'],
  );

  defineChart(
    main,
    'deptFacetChart',
    '#chart-dept-facets',
    (Plot, deptRows, selectedSerie, scaleMode, width) => {
      const depts = deptRows
        .filter((d) => d.ambito_iso !== 'BO' && d.serie_id === selectedSerie)
        .sort((a, b) => (b.v2025p ?? 0) - (a.v2025p ?? 0));

      const years = [
        { y: 2019, col: 'v2019' },
        { y: 2020, col: 'v2020' },
        { y: 2021, col: 'v2021' },
        { y: 2022, col: 'v2022' },
        { y: 2023, col: 'v2023' },
        { y: 2024, col: 'v2024' },
        { y: 2025, col: 'v2025p' },
      ];

      const isIdx = scaleMode.startsWith('Índice');
      const tidy = [];
      const labels = [];

      depts.forEach((row, idx) => {
        const col = idx % 3;
        const rIdx = Math.floor(idx / 3);
        const base = row.v2019 && row.v2019 > 0 ? row.v2019 : null;
        const sig = row.mann_kendall_p !== null && row.mann_kendall_p < 0.05 ? ' *' : '';
        labels.push({
          col,
          row: rIdx,
          label: `${row.departamento}${sig} (${fmtSignedPct(row.var_2019_2025p_pct, 1)})`,
        });
        for (const yr of years) {
          const raw = row[yr.col];
          const val = isIdx ? (base !== null && raw !== null ? (raw / base) * 100 : null) : raw;
          tidy.push({
            departamento: row.departamento,
            col,
            row: rIdx,
            anio: yr.y,
            valor: val,
            raw,
            mk_p: row.mann_kendall_p,
          });
        }
      });

      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 1120),
        height: 450,
        marginLeft: 56,
        marginRight: 20,
        marginTop: 22,
        fx: { axis: null },
        fy: { axis: null },
        x: {
          label: 'Año (* = Mann-Kendall p < 0.05)',
          ticks: [2019, 2021, 2023, 2025],
          tickFormat: (d) => (d === 2025 ? '25p' : `'${String(d).slice(2)}`),
        },
        y: {
          label: isIdx ? 'Índice (2019 = 100)' : 'Denuncias',
          grid: true,
        },
        marks: [
          Plot.frame({ stroke: PALETTE.grid }),
          isIdx ? Plot.ruleY([100], { stroke: PALETTE.light, strokeDasharray: '3,3' }) : null,
          Plot.lineY(tidy, {
            x: 'anio',
            y: 'valor',
            fx: 'col',
            fy: 'row',
            stroke: PALETTE.primary,
            strokeWidth: 2,
          }),
          Plot.dot(tidy, {
            x: 'anio',
            y: 'valor',
            fx: 'col',
            fy: 'row',
            fill: (d) => (d.anio === 2025 ? PALETTE.accent : PALETTE.primary),
            r: 3,
            tip: true,
            title: (d) =>
              `${d.departamento} (${d.anio === 2025 ? '2025p' : d.anio})\nDenuncias: ${fmtInt(d.raw)}${isIdx ? `\nÍndice 2019=100: ${fmtDec(d.valor, 1)}` : ''}\nMK p = ${fmtDec(d.mk_p, 4)}`,
          }),
          Plot.text(labels, {
            fx: 'col',
            fy: 'row',
            text: 'label',
            frameAnchor: 'top-left',
            dx: 8,
            dy: 8,
            fontSize: 11,
            fontWeight: 600,
            fill: PALETTE.dark,
          }),
        ].filter(Boolean),
      });
    },
    ['Plot', 'deptRows', 'selectedSerie', 'scaleMode', 'width'],
  );

  defineChart(
    main,
    'lqHeatmapChart',
    '#chart-dept-lq',
    (Plot, deptRows, lqYear, width) => {
      const is25 = lqYear.startsWith('2025');
      const rows = deptRows
        .filter((d) => d.ambito_iso !== 'BO' && d.serie_id !== 'alta_connotacion_social')
        .map((d) => ({
          departamento: d.departamento,
          serie: SHORT_SERIE[d.serie_id] || d.serie_nombre,
          serieFull: d.serie_nombre,
          lq: is25 ? d.lq_2025p : d.lq_2024,
        }));

      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 1120),
        height: 360,
        marginLeft: 100,
        marginBottom: 56,
        padding: 0.08,
        color: {
          type: 'diverging',
          scheme: 'RdBu',
          reverse: true,
          pivot: 1,
          domain: [0, 3.2],
          clamp: true,
          legend: true,
          label: 'LQ (1.0 = promedio nacional)',
        },
        x: { label: null, tickRotate: -20 },
        y: { label: null },
        marks: [
          Plot.cell(rows, {
            x: 'serie',
            y: 'departamento',
            fill: 'lq',
            rx: 4,
            tip: true,
            title: (d) => `${d.departamento} · ${d.serieFull}\nLQ ${is25 ? '2025(p)' : '2024'}: ${fmtDec(d.lq, 3)}`,
          }),
          Plot.text(rows, {
            x: 'serie',
            y: 'departamento',
            text: (d) => (d.lq === null ? 'NA' : d.lq.toFixed(2)),
            fill: (d) => (d.lq !== null && (d.lq >= 2.2 || d.lq <= 0.25) ? '#ffffff' : PALETTE.dark),
            fontSize: 11,
            fontWeight: 500,
          }),
        ],
      });
    },
    ['Plot', 'deptRows', 'lqYear', 'width'],
  );

  defineChart(
    main,
    'vidaMonthlyChart',
    '#chart-dept-vida-mes',
    (Plot, anomRows, vidaScope, width) => {
      const rows = anomRows
        .filter((d) => d.bloque === 'vida_2025_mes' && d.ambito_iso === vidaScope)
        .map((d) => ({
          mes: d.subcategoria.replace(/^\d+_/, ''),
          mesIdx: MONTH_ORDER.indexOf(d.subcategoria),
          anio: d.anio_o_periodo,
          valor: d.valor,
        }))
        .sort((a, b) => a.mesIdx - b.mesIdx);

      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: 300,
        marginLeft: 48,
        marginBottom: 46,
        color: {
          legend: true,
          domain: ['2023', '2024', '2025p'],
          range: [PALETTE.light, PALETTE.primary, PALETTE.danger],
        },
        x: {
          label: null,
          domain: MONTH_ORDER.map((m) => m.replace(/^\d+_/, '')),
          tickRotate: -30,
        },
        y: { label: 'Denuncias mensuales', grid: true },
        marks: [
          Plot.lineY(rows, {
            x: 'mes',
            y: 'valor',
            stroke: 'anio',
            strokeWidth: 2.2,
          }),
          Plot.dot(rows, {
            x: 'mes',
            y: 'valor',
            fill: 'anio',
            r: 3,
            tip: true,
            title: (d) => `${d.mes} (${d.anio}): ${fmtInt(d.valor)} denuncias`,
          }),
        ],
      });
    },
    ['Plot', 'anomRows', 'vidaScope', 'width'],
  );

  defineChart(
    main,
    'vidaSubtypeChart',
    '#chart-dept-vida-delito',
    (Plot, anomRows, vidaScope, width) => {
      const rows = anomRows
        .filter(
          (d) =>
            d.bloque === 'vida_2025_delito' &&
            d.ambito_iso === vidaScope &&
            d.subcategoria !== 'Total' &&
            (d.anio_o_periodo === '2024' || d.anio_o_periodo === '2025p'),
        )
        .map((d) => ({
          delito: d.subcategoria,
          anio: d.anio_o_periodo,
          valor: d.valor ?? 0,
        }));

      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: 300,
        marginLeft: 100,
        color: {
          legend: true,
          domain: ['2024', '2025p'],
          range: [PALETTE.primary, PALETTE.danger],
        },
        x: { label: 'Denuncias por subtipo penal', grid: true },
        y: { label: null },
        fy: { label: null },
        marks: [
          Plot.barX(rows, {
            x: 'valor',
            y: 'anio',
            fy: 'delito',
            fill: 'anio',
            rx: 3,
            tip: true,
            title: (d) => `${d.delito} (${d.anio}): ${fmtInt(d.valor)}`,
          }),
          Plot.text(rows, {
            x: 'valor',
            y: 'anio',
            fy: 'delito',
            text: (d) => fmtInt(d.valor),
            dx: 5,
            textAnchor: 'start',
            fontSize: 10.5,
          }),
        ],
      });
    },
    ['Plot', 'anomRows', 'vidaScope', 'width'],
  );

  defineChart(
    main,
    'policeScatterChart',
    '#chart-dept-police',
    (Plot, policeRows, width) => {
      const rows = policeRows.filter((d) => d.ambito_iso !== 'BO');
      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: 320,
        marginLeft: 56,
        marginRight: 24,
        color: {
          scheme: 'YlOrRd',
          legend: true,
          label: 'Denuncias ACS por policía (2024)',
        },
        r: { range: [5, 22] },
        x: {
          label: 'Policías / 1,000 hab. (INE REV 2025)',
          grid: true,
        },
        y: {
          label: 'Tasa ACS / 100 mil hab.',
          grid: true,
        },
        marks: [
          Plot.dot(rows, {
            x: 'servidores_1000_hab_recalc_ine25',
            y: 'tasa_acs_100k_2024',
            r: 'denuncias_acs_2024',
            fill: 'denuncias_acs_por_policia_2024',
            stroke: '#ffffff',
            strokeWidth: 1.4,
            tip: true,
            title: (d) =>
              `${d.departamento}\nEfectivos: ${fmtInt(d.efectivos_policiales_2024)} · Infra: ${fmtInt(d.infraestructuras_policiales_2024)}\nPolicías/1k (Censo24): ${fmtDec(d.servidores_policiales_1000_hab_2024)} → (INE25): ${fmtDec(d.servidores_1000_hab_recalc_ine25)}\nDenuncias/policía: ${fmtDec(d.denuncias_acs_por_policia_2024)} · Tasa ACS: ${fmtDec(d.tasa_acs_100k_2024)}`,
          }),
          Plot.text(rows, {
            x: 'servidores_1000_hab_recalc_ine25',
            y: 'tasa_acs_100k_2024',
            text: 'departamento',
            dy: -12,
            fontSize: 11,
            fontWeight: 500,
            fill: PALETTE.dark,
          }),
        ],
      });
    },
    ['Plot', 'policeRows', 'width'],
  );

  defineChart(
    main,
    'popBreakChart',
    '#chart-dept-popbreak',
    (Plot, policeRows, width) => {
      const rows = policeRows
        .filter((d) => d.ambito_iso !== 'BO')
        .sort((a, b) => a.delta_pob_implicita_23_24_pct - b.delta_pob_implicita_23_24_pct);

      const posRows = rows.filter((d) => d.delta_pob_implicita_23_24_pct >= 0);
      const negRows = rows.filter((d) => d.delta_pob_implicita_23_24_pct < 0);
      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: 320,
        marginLeft: 95,
        marginRight: 64,
        marginBottom: 46,
        x: {
          label: 'Salto población implícita 2023 → 2024 (%)',
          grid: true,
        },
        y: {
          label: null,
          domain: rows.map((d) => d.departamento),
        },
        marks: [
          Plot.ruleX([0], { stroke: PALETTE.light }),
          Plot.barX(rows, {
            x: 'delta_pob_implicita_23_24_pct',
            y: 'departamento',
            fill: (d) => (d.delta_pob_implicita_23_24_pct < 0 ? PALETTE.accent : PALETTE.primary),
            rx: 4,
            tip: true,
            title: (d) =>
              `${d.departamento}: ${fmtSignedPct(d.delta_pob_implicita_23_24_pct, 2)}\nPob. 2023: ${d.pob_implicita_2023} → 2024: ${d.pob_implicita_2024}`,
          }),
          posRows.length
            ? Plot.text(posRows, {
                x: 'delta_pob_implicita_23_24_pct',
                y: 'departamento',
                text: (d) => fmtSignedPct(d.delta_pob_implicita_23_24_pct, 2),
                dx: 6,
                textAnchor: 'start',
                fontSize: 11,
                fill: PALETTE.dark,
              })
            : null,
          negRows.length
            ? Plot.text(negRows, {
                x: 'delta_pob_implicita_23_24_pct',
                y: 'departamento',
                text: (d) => fmtSignedPct(d.delta_pob_implicita_23_24_pct, 2),
                dx: -6,
                textAnchor: 'end',
                fontSize: 11,
                fill: PALETTE.dark,
              })
            : null,
        ].filter(Boolean),
      });
    },
    ['Plot', 'policeRows', 'width'],
  );

  defineChart(
    main,
    'deptTable',
    '#table-dept-summary',
    (Inputs, deptSearch) =>
      Inputs.table(deptSearch, {
        columns: [
          'departamento',
          'serie_nombre',
          'v2019',
          'v2024',
          'v2025p',
          'var_2019_2024_pct',
          'var_2019_2025p_pct',
          'lq_2025p',
          'tasa_100k_2025p',
          'mann_kendall_p',
        ],
        header: {
          departamento: 'Departamento',
          serie_nombre: 'Serie',
          v2019: '2019',
          v2024: '2024',
          v2025p: '2025(p)',
          var_2019_2024_pct: 'Var 19–24',
          var_2019_2025p_pct: 'Var 19–25p',
          lq_2025p: 'LQ 25p',
          tasa_100k_2025p: 'Tasa 25p',
          mann_kendall_p: 'MK p',
        },
        format: {
          v2019: (v) => fmtInt(v),
          v2024: (v) => fmtInt(v),
          v2025p: (v) => fmtInt(v),
          var_2019_2024_pct: (v) => fmtSignedPct(v, 2),
          var_2019_2025p_pct: (v) => fmtSignedPct(v, 2),
          lq_2025p: (v) => fmtDec(v, 2),
          tasa_100k_2025p: (v) => fmtDec(v, 2),
          mann_kendall_p: (v) => fmtDec(v, 4),
        },
        rows: 12,
      }),
    ['Inputs', 'deptSearch'],
  );
}
