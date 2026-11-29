import {
  GOOGLE_CATEGORICAL,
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

export function mountOverviewOjs() {
  const { main } = createOjsModule();
  defineResponsiveWidth(main, '#ojs-overview-root');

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
      share_nac_2024_pct: toNum(d.share_nac_2024_pct),
      share_nac_2025p_pct: toNum(d.share_nac_2025p_pct),
      var_2019_2024_pct: toNum(d.var_2019_2024_pct),
      var_2019_2025p_pct: toNum(d.var_2019_2025p_pct),
      yoy_2024_2025p_pct: toNum(d.yoy_2024_2025p_pct),
      tasa_100k_2024: toNum(d.tasa_100k_2024),
      tasa_100k_2025p: toNum(d.tasa_100k_2025p),
    })),
  );

  main.define('unodcRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/anomalias_y_perfiles_departamentales.csv`, (d) =>
      d.bloque === 'unodc_alc'
        ? {
            ...d,
            valor: toNum(d.valor),
            valor_comparado: toNum(d.valor_comparado),
          }
        : null,
    ),
  );

  defineView(
    main,
    'windowMode',
    '#ctrl-overview-window',
    (Inputs) =>
      Inputs.radio(['2019–2025(p) (serie completa)', '2019–2024 (definitivo)'], {
        label: 'Ventana temporal',
        value: '2019–2025(p) (serie completa)',
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'deptMetric',
    '#ctrl-overview-metric',
    (Inputs) =>
      Inputs.select(
        [
          'Denuncias absolutas (último año)',
          'Tasa por 100 mil hab. (último año)',
          'Variación % acumulada vs 2019',
          'Participación nacional %',
        ],
        {
          label: 'Métrica departamental (ACS)',
          value: 'Denuncias absolutas (último año)',
        },
      ),
    ['Inputs'],
  );

  defineView(
    main,
    'unodcMetric',
    '#ctrl-overview-unodc',
    (Inputs) =>
      Inputs.select(
        [
          'Tasa homicidio intencional (por 100k hab)',
          'Tasa violencia sexual (por 100k hab)',
          'Trata de personas (número)',
        ],
        {
          label: 'Indicador regional UNODC (ALC)',
          value: 'Tasa homicidio intencional (por 100k hab)',
        },
      ),
    ['Inputs'],
  );

  defineChart(
    main,
    'nationalStatus',
    '#status-overview-national',
    (deptRows, windowMode) => {
      const acs = deptRows.find(
        (d) => d.ambito_iso === 'BO' && d.serie_id === 'alta_connotacion_social',
      );
      if (!acs) return '';
      const isFull = windowMode.startsWith('2019–2025');
      const div = document.createElement('div');
      div.className = 'ojs-status';
      if (isFull) {
        div.innerHTML = `ACS nacional: <strong>${fmtInt(acs.v2019)}</strong> (2019) → <strong>${fmtInt(acs.v2024)}</strong> (2024) → <strong>${fmtInt(acs.v2025p)}</strong> en 2025(p) armonizado (<strong>${fmtSignedPct(acs.var_2019_2025p_pct)}</strong> vs. 2019; <strong>${fmtSignedPct(acs.yoy_2024_2025p_pct)}</strong> YoY).`;
      } else {
        div.innerHTML = `ACS nacional definitivo: <strong>${fmtInt(acs.v2019)}</strong> (2019) → <strong>${fmtInt(acs.v2024)}</strong> (2024) (<strong>${fmtSignedPct(acs.var_2019_2024_pct)}</strong>; tasa ${fmtDec(acs.tasa_100k_2024)} por 100 mil hab.).`;
      }
      return div;
    },
    ['deptRows', 'windowMode'],
  );

  defineChart(
    main,
    'nationalSeriesChart',
    '#chart-overview-national',
    (Plot, deptRows, windowMode, width) => {
      const isFull = windowMode.startsWith('2019–2025');
      const years = isFull
        ? [
            { y: 2019, col: 'v2019' },
            { y: 2020, col: 'v2020' },
            { y: 2021, col: 'v2021' },
            { y: 2022, col: 'v2022' },
            { y: 2023, col: 'v2023' },
            { y: 2024, col: 'v2024' },
            { y: 2025, col: 'v2025p' },
          ]
        : [
            { y: 2019, col: 'v2019' },
            { y: 2020, col: 'v2020' },
            { y: 2021, col: 'v2021' },
            { y: 2022, col: 'v2022' },
            { y: 2023, col: 'v2023' },
            { y: 2024, col: 'v2024' },
          ];

      const natSeries = deptRows.filter(
        (d) =>
          d.ambito_iso === 'BO' &&
          d.serie_id !== 'alta_connotacion_social' &&
          d.serie_id !== 'feminicidio',
      );
      const tidy = [];
      for (const row of natSeries) {
        for (const yr of years) {
          tidy.push({
            anio: yr.y,
            serie: row.serie_nombre,
            valor: row[yr.col],
          });
        }
      }

      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 1100),
        height: 360,
        marginLeft: 62,
        marginRight: 20,
        marginTop: 26,
        color: { legend: true, range: GOOGLE_CATEGORICAL },
        x: {
          label: null,
          tickFormat: (d) => (d === 2025 ? '2025(p)' : String(d)),
          ticks: years.map((d) => d.y),
        },
        y: {
          label: 'Denuncias',
          grid: true,
        },
        marks: [
          Plot.ruleX([2020, 2024], {
            stroke: PALETTE.light,
            strokeDasharray: '4,3',
          }),
          Plot.text(
            [
              { x: 2020, text: 'COVID-19' },
              { x: 2024, text: 'INE REV 2025' },
            ],
            {
              x: 'x',
              text: 'text',
              frameAnchor: 'top',
              dy: -10,
              fill: PALETTE.slate,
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
            title: (d) => `${d.serie}\nAño ${d.anio === 2025 ? '2025(p)' : d.anio}: ${fmtInt(d.valor)} denuncias`,
          }),
        ],
      });
    },
    ['Plot', 'deptRows', 'windowMode', 'width'],
  );

  defineChart(
    main,
    'deptBarChart',
    '#chart-overview-deptbar',
    (Plot, deptRows, windowMode, deptMetric, width) => {
      const isFull = windowMode.startsWith('2019–2025');
      const rows = deptRows
        .filter((d) => d.ambito_iso !== 'BO' && d.serie_id === 'alta_connotacion_social')
        .map((d) => {
          let val = 0;
          let label = '';
          if (deptMetric === 'Denuncias absolutas (último año)') {
            val = isFull ? d.v2025p : d.v2024;
            label = fmtInt(val);
          } else if (deptMetric === 'Tasa por 100 mil hab. (último año)') {
            val = isFull ? d.tasa_100k_2025p : d.tasa_100k_2024;
            label = fmtDec(val, 1);
          } else if (deptMetric === 'Variación % acumulada vs 2019') {
            val = isFull ? d.var_2019_2025p_pct : d.var_2019_2024_pct;
            label = fmtSignedPct(val, 2);
          } else {
            val = isFull ? d.share_nac_2025p_pct : d.share_nac_2024_pct;
            label = `${fmtDec(val, 2)}%`;
          }
          return {
            departamento: d.departamento,
            iso: d.ambito_iso,
            val,
            label,
            v2024: d.v2024,
            v2025p: d.v2025p,
            tasa25: d.tasa_100k_2025p,
          };
        });

      const isVar = deptMetric === 'Variación % acumulada vs 2019';
      const posRows = rows.filter((d) => d.val >= 0);
      const negRows = rows.filter((d) => d.val < 0);
      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: 340,
        marginLeft: 95,
        marginRight: 64,
        marginBottom: 46,
        x: {
          label: `${deptMetric} · ${isFull ? '2025(p)' : '2024'}`,
          grid: true,
        },
        y: {
          label: null,
          domain: rows.slice().sort((a, b) => b.val - a.val).map((d) => d.departamento),
        },
        marks: [
          isVar ? Plot.ruleX([0], { stroke: PALETTE.light }) : null,
          Plot.barX(rows, {
            x: 'val',
            y: 'departamento',
            fill: (d) => (isVar && d.val < 0 ? PALETTE.danger : PALETTE.primary),
            rx: 4,
            tip: true,
            title: (d) =>
              `${d.departamento} (${d.iso})\n${deptMetric}: ${d.label}\nACS 2024: ${fmtInt(d.v2024)} · 2025(p): ${fmtInt(d.v2025p)}\nTasa 2025(p): ${fmtDec(d.tasa25)}/100k`,
          }),
          posRows.length
            ? Plot.text(posRows, {
                x: 'val',
                y: 'departamento',
                text: 'label',
                dx: 6,
                textAnchor: 'start',
                fontSize: 11,
                fill: PALETTE.dark,
              })
            : null,
          negRows.length
            ? Plot.text(negRows, {
                x: 'val',
                y: 'departamento',
                text: 'label',
                dx: -6,
                textAnchor: 'end',
                fontSize: 11,
                fill: PALETTE.dark,
              })
            : null,
        ].filter(Boolean),
      });
    },
    ['Plot', 'deptRows', 'windowMode', 'deptMetric', 'width'],
  );

  defineChart(
    main,
    'unodcChart',
    '#chart-overview-unodc',
    (Plot, unodcRows, unodcMetric, width) => {
      const rows = unodcRows
        .filter((d) => d.subcategoria === unodcMetric && d.valor !== null)
        .sort((a, b) => b.valor - a.valor);
      const med = rows[0]?.valor_comparado ?? null;
      const bol = rows.find((d) => d.ambito_iso === 'BOL');
      const isTrata = unodcMetric.startsWith('Trata');

      const wrap = document.createElement('div');
      const info = document.createElement('p');
      info.className = 'ojs-status';
      info.innerHTML = bol
        ? `Bolivia (azul): <strong>${fmtDec(bol.valor, isTrata ? 0 : 2)}</strong> vs. mediana ALC (línea): <strong>${fmtDec(med, isTrata ? 0 : 2)}</strong> · ${bol.unidad_o_nota}`
        : '';
      wrap.appendChild(info);

      const chart = Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: Math.max(300, rows.length * 16 + 50),
        marginLeft: 148,
        marginRight: 48,
        x: {
          label: unodcMetric,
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
            fill: (d) => (d.ambito_iso === 'BOL' ? PALETTE.primary : PALETTE.light),
            rx: 4,
            tip: true,
            title: (d) => `${d.ambito} (${d.ambito_iso})\n${unodcMetric}: ${fmtDec(d.valor, isTrata ? 0 : 2)}\n${d.unidad_o_nota}`,
          }),
          med !== null
            ? Plot.ruleX([med], {
                stroke: PALETTE.accent,
                strokeWidth: 2,
                strokeDasharray: '5,3',
              })
            : null,
          Plot.text(rows.filter((d) => d.ambito_iso === 'BOL'), {
            x: 'valor',
            y: 'ambito',
            text: (d) => `BO: ${fmtDec(d.valor, isTrata ? 0 : 2)}`,
            dx: 6,
            textAnchor: 'start',
            fontWeight: 'bold',
            fontSize: 11,
            fill: PALETTE.primaryDark,
          }),
        ].filter(Boolean),
      });
      wrap.appendChild(chart);
      return wrap;
    },
    ['Plot', 'unodcRows', 'unodcMetric', 'width'],
  );
}
