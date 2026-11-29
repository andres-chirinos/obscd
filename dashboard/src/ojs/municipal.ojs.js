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

const CAP_METRICS = {
  v2024: 'Denuncias 2024 (definitivo)',
  v2025p: 'Denuncias 2025(p)',
  tasa_100k_2024: 'Tasa por 100 mil hab. (2024)',
  tasa_100k_2025p: 'Tasa por 100 mil hab. (2025p)',
  densidad_100km2_2024: 'Densidad por 100 km² (2024)',
  var_2019_2024_pct: 'Variación % 2019→2024',
  var_2019_2025p_pct: 'Variación % 2019→2025(p)',
  delta_pob_implicita_23_24_pct: 'Quiebre población implícita 23→24 (%)',
};

const HHI_METRICS = {
  pct_capital_cr1: '% Capital (CR1)',
  pct_resto_municipios: '% Resto de municipios',
  hhi_incluyendo_resto_cota_inf: 'HHI cota inferior (base 10,000)',
};

const SHORT_APARTADO = {
  '03_delitos_en_violencia_familiar': '03 Viol. Fam.',
  '04_delitos_contra_la_vida': '04 Vida',
  '05_delitos_contra_la_libertad_sexual': '05 Lib. Sexual',
  '06_delitos_de_trata_y_trafico_de_personas': '06 Trata',
  '07_delitos_contra_la_libertad': '07 Libertad',
  '08_delitos_contra_las_personas': '08 Personas',
  '09_delitos_contra_la_propiedad': '09 Propiedad',
  '10_delitos_de_armas_de_fuego': '10 Armas',
  '11_avasallamientos': '11 Avasall.',
};

export function mountMunicipalOjs() {
  const { main } = createOjsModule();
  defineResponsiveWidth(main, '#ojs-muni-root');

  main.define('capRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/metricas_capitales_y_el_alto.csv`, (d) => ({
      ...d,
      v2019: toNum(d.v2019),
      v2020: toNum(d.v2020),
      v2021: toNum(d.v2021),
      v2022: toNum(d.v2022),
      v2023: toNum(d.v2023),
      v2024: toNum(d.v2024),
      v2025p: toNum(d.v2025p),
      share_depto_2025p_pct: toNum(d.share_depto_2025p_pct),
      share_nac_2025p_pct: toNum(d.share_nac_2025p_pct),
      var_2019_2024_pct: toNum(d.var_2019_2024_pct),
      var_2019_2025p_pct: toNum(d.var_2019_2025p_pct),
      yoy_2024_2025p_pct: toNum(d.yoy_2024_2025p_pct),
      theil_sen_anual: toNum(d.theil_sen_anual),
      mann_kendall_p: toNum(d.mann_kendall_p),
      lq_vs_10ciudades_2025p: toNum(d.lq_vs_10ciudades_2025p),
      tasa_100k_2019: toNum(d.tasa_100k_2019),
      tasa_100k_2024: toNum(d.tasa_100k_2024),
      tasa_100k_2025p: toNum(d.tasa_100k_2025p),
      tasa_tipo:
        d.tasa_100k_fuente && d.tasa_100k_fuente.startsWith('oficial')
          ? 'Oficial (OBSCD)'
          : 'Derivada (pob. implícita)',
      densidad_100km2_2024: toNum(d.densidad_100km2_2024),
      delta_pob_implicita_23_24_pct: toNum(d.delta_pob_implicita_23_24_pct),
    })),
  );

  main.define('covRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/resumen_municipios_cobertura.csv`, (d) => ({
      ...d,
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
    })),
  );

  main.define('hhiRows', ['d3', 'baseUrl'], (d3, baseUrl) =>
    d3.csv(`${baseUrl}data/concentracion_espacial_municipal.csv`, (d) => ({
      ...d,
      n_municipios_nominales_desagregados: toNum(d.n_municipios_nominales_desagregados),
      total_depto: toNum(d.total_depto),
      pct_capital_cr1: toNum(d.pct_capital_cr1),
      pct_capital_mas_el_alto: toNum(d.pct_capital_mas_el_alto),
      pct_top3_nominales_cr3: toNum(d.pct_top3_nominales_cr3),
      pct_resto_municipios: toNum(d.pct_resto_municipios),
      hhi_nominales_base10000: toNum(d.hhi_nominales_base10000),
      hhi_incluyendo_resto_cota_inf: toNum(d.hhi_incluyendo_resto_cota_inf),
      hhi_incluyendo_resto_cota_sup: toNum(d.hhi_incluyendo_resto_cota_sup),
    })),
  );

  defineView(
    main,
    'capSerie',
    '#ctrl-muni-cap-serie',
    (Inputs, capRows) => {
      const map = new Map();
      for (const r of capRows) map.set(r.serie_id, r.serie_nombre);
      return Inputs.select(Array.from(map.keys()), {
        label: 'Serie delictiva',
        value: 'alta_connotacion_social',
        format: (id) => map.get(id) || id,
      });
    },
    ['Inputs', 'capRows'],
  );

  defineView(
    main,
    'capMetric',
    '#ctrl-muni-cap-metric',
    (Inputs) =>
      Inputs.select(Object.keys(CAP_METRICS), {
        label: 'Métrica',
        value: 'v2025p',
        format: (k) => CAP_METRICS[k],
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'muniDepto',
    '#ctrl-muni-depto',
    (Inputs, covRows) => {
      const deptos = Array.from(new Set(covRows.map((d) => d.departamento))).sort();
      return Inputs.select(['Todos', ...deptos], {
        label: 'Departamento',
        value: 'Todos',
      });
    },
    ['Inputs', 'covRows'],
  );

  defineView(
    main,
    'muniTipologia',
    '#ctrl-muni-tipologia',
    (Inputs) =>
      Inputs.select(
        ['Todas', 'metropolitano', 'fronterizo', 'productivo', 'minero', 'intermedio_rural'],
        {
          label: 'Tipología territorial',
          value: 'Todas',
        },
      ),
    ['Inputs'],
  );

  defineView(
    main,
    'muniQuery',
    '#ctrl-muni-search',
    (Inputs) =>
      Inputs.text({
        label: 'Buscar municipio',
        placeholder: 'Ej. Warnes, Sacaba, Yacuiba...',
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'showResto',
    '#ctrl-muni-resto',
    (Inputs) =>
      Inputs.toggle({
        label: 'Ver tabla separada de los 9 agregados "Resto de municipios"',
        value: false,
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'hhiYear',
    '#ctrl-muni-hhi-year',
    (Inputs) =>
      Inputs.radio(['2019', '2024', '2025p'], {
        label: 'Año',
        value: '2024',
      }),
    ['Inputs'],
  );

  defineView(
    main,
    'hhiMetric',
    '#ctrl-muni-hhi-metric',
    (Inputs) =>
      Inputs.select(Object.keys(HHI_METRICS), {
        label: 'Indicador espacial',
        value: 'pct_capital_cr1',
        format: (k) => HHI_METRICS[k],
      }),
    ['Inputs'],
  );

  defineChart(
    main,
    'capBarChart',
    '#chart-muni-cap-bar',
    (Plot, capRows, capSerie, capMetric, width) => {
      const rows = capRows
        .filter((d) => d.municipio_id !== 'AGG:10_CIUDADES' && d.serie_id === capSerie)
        .map((d) => ({
          ...d,
          val: d[capMetric],
        }))
        .filter((d) => d.val !== null)
        .sort((a, b) => b.val - a.val);

      const isSigned = capMetric.includes('var_') || capMetric.includes('delta_pob');
      const isRate = capMetric.startsWith('tasa_100k');
      const posRows = rows.filter((d) => d.val >= 0);
      const negRows = rows.filter((d) => d.val < 0);

      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 540),
        height: 350,
        marginLeft: 145,
        marginRight: 64,
        marginBottom: 46,
        color: isRate
          ? {
              legend: true,
              domain: ['Oficial (OBSCD)', 'Derivada (pob. implícita)'],
              range: [PALETTE.primary, PALETTE.accent],
              unknown: PALETTE.primary,
            }
          : undefined,
        x: { label: CAP_METRICS[capMetric], grid: true },
        y: { label: null, domain: rows.map((d) => d.municipio) },
        marks: [
          isSigned ? Plot.ruleX([0], { stroke: PALETTE.light }) : null,
          Plot.barX(rows, {
            x: 'val',
            y: 'municipio',
            fill: isRate
              ? 'tasa_tipo'
              : (d) => (isSigned && d.val < 0 ? PALETTE.danger : PALETTE.primary),
            rx: 4,
            tip: true,
            title: (d) =>
              `${d.municipio} (${d.departamento})\n${CAP_METRICS[capMetric]}: ${isSigned ? fmtSignedPct(d.val, 2) : fmtDec(d.val, capMetric.startsWith('v20') ? 0 : 2)}\nFuente tasa: ${d.tasa_100k_fuente}\nQuiebre pob. 23→24: ${fmtSignedPct(d.delta_pob_implicita_23_24_pct, 2)}\nMK p (19–25p): ${fmtDec(d.mann_kendall_p, 4)}`,
          }),
          posRows.length
            ? Plot.text(posRows, {
                x: 'val',
                y: 'municipio',
                text: (d) =>
                  isSigned
                    ? fmtSignedPct(d.val, 1)
                    : capMetric.startsWith('v20')
                      ? fmtInt(d.val)
                      : fmtDec(d.val, 1),
                dx: 6,
                textAnchor: 'start',
                fontSize: 11,
                fill: PALETTE.dark,
              })
            : null,
          negRows.length
            ? Plot.text(negRows, {
                x: 'val',
                y: 'municipio',
                text: (d) =>
                  isSigned
                    ? fmtSignedPct(d.val, 1)
                    : capMetric.startsWith('v20')
                      ? fmtInt(d.val)
                      : fmtDec(d.val, 1),
                dx: -6,
                textAnchor: 'end',
                fontSize: 11,
                fill: PALETTE.dark,
              })
            : null,
        ].filter(Boolean),
      });
    },
    ['Plot', 'capRows', 'capSerie', 'capMetric', 'width'],
  );

  defineChart(
    main,
    'capSeriesChart',
    '#chart-muni-cap-series',
    (Plot, capRows, capSerie, capMetric, width) => {
      const isRate = capMetric.startsWith('tasa_100k');
      const filtered = capRows.filter(
        (d) => d.municipio_id !== 'AGG:10_CIUDADES' && d.serie_id === capSerie,
      );

      if (isRate) {
        const rateYears = [
          { key: '2019', col: 'tasa_100k_2019' },
          { key: '2024', col: 'tasa_100k_2024' },
          { key: '2025p', col: 'tasa_100k_2025p' },
        ];
        const tidy = [];
        for (const row of filtered) {
          for (const yr of rateYears) {
            const val = row[yr.col];
            if (val !== null) {
              tidy.push({
                ciudad: row.municipio,
                anio: yr.key,
                valor: val,
                fuente: row.tasa_tipo,
              });
            }
          }
        }
        const preBreak = tidy.filter((d) => d.anio === '2019' || d.anio === '2024');
        const postBreak = tidy.filter((d) => d.anio === '2024' || d.anio === '2025p');
        return Plot.plot({
          style: PLOT_STYLE,
          width: Math.min(width, 540),
          height: 350,
          marginLeft: 56,
          marginBottom: 46,
          color: { legend: true },
          x: {
            type: 'point',
            label: 'Tasas 2019 y 2024–2025p (quiebre pob. INE REV 2025 en 2024)',
            domain: ['2019', '2024', '2025p'],
          },
          y: { label: 'Tasa por 100 mil hab.', grid: true, zero: true },
          marks: [
            Plot.lineY(preBreak, {
              x: 'anio',
              y: 'valor',
              stroke: 'ciudad',
              strokeWidth: 1.5,
              strokeDasharray: '4 3',
              strokeOpacity: 0.6,
            }),
            Plot.lineY(postBreak, {
              x: 'anio',
              y: 'valor',
              stroke: 'ciudad',
              strokeWidth: 2.2,
            }),
            Plot.dot(tidy, {
              x: 'anio',
              y: 'valor',
              fill: 'ciudad',
              r: 4,
              tip: true,
              title: (d) =>
                `${d.ciudad} (${d.anio}): ${fmtDec(d.valor, 1)} / 100k hab.\nFuente: ${d.fuente}`,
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
        width: Math.min(width, 540),
        height: 350,
        marginLeft: 56,
        marginBottom: 42,
        color: { legend: true },
        x: {
          label: null,
          ticks: years.map((d) => d.y),
          tickFormat: (d) => (d === 2025 ? '25p' : String(d)),
        },
        y: { label: 'Denuncias absolutas', grid: true },
        marks: [
          Plot.lineY(tidy, {
            x: 'anio',
            y: 'valor',
            stroke: 'ciudad',
            strokeWidth: 2,
          }),
          Plot.dot(tidy, {
            x: 'anio',
            y: 'valor',
            fill: 'ciudad',
            r: 3,
            tip: true,
            title: (d) => `${d.ciudad} (${d.anio === 2025 ? '2025p' : d.anio}): ${fmtInt(d.valor)}`,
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
      const q = (muniQuery || '').trim().toLowerCase();
      return covRows
        .filter((d) => d.es_capital_o_el_alto === 'False' && d.es_resto_municipios === 'False')
        .filter((d) => muniDepto === 'Todos' || d.departamento === muniDepto)
        .filter((d) => muniTipologia === 'Todas' || d.tipologia_territorial === muniTipologia)
        .filter(
          (d) =>
            !q ||
            d.municipio.toLowerCase().includes(q) ||
            d.departamento.toLowerCase().includes(q) ||
            d.apartado_principal_2024.toLowerCase().includes(q),
        )
        .sort((a, b) => (b.suma_parcial_reportados_2024 ?? 0) - (a.suma_parcial_reportados_2024 ?? 0));
    },
  );

  defineChart(
    main,
    'nonCapChart',
    '#chart-muni-noncap',
    (Plot, filteredNonCap, width) => {
      const top = filteredNonCap.slice(0, 20);
      const wrap = document.createElement('div');
      const status = document.createElement('div');
      status.className = 'ojs-status';
      status.innerHTML = `Mostrando <strong>${top.length}</strong> de <strong>${filteredNonCap.length}</strong> municipios nominales no capitales (etiqueta = <code>apartados/9</code>; excluye <em>Resto de municipios</em>).`;
      wrap.appendChild(status);

      if (top.length === 0) return wrap;

      const chart = Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 1120),
        height: Math.max(240, top.length * 22 + 55),
        marginLeft: 185,
        marginRight: 88,
        color: {
          legend: true,
          domain: ['metropolitano', 'productivo', 'fronterizo', 'minero', 'intermedio_rural'],
          range: [PALETTE.primary, PALETTE.green, PALETTE.accent, PALETTE.purple, PALETTE.slate],
        },
        x: { label: 'Suma parcial de apartados desagregados (2024)', grid: true },
        y: {
          label: null,
          domain: top.map((d) => `${d.municipio} (${d.departamento_iso})`),
        },
        marks: [
          Plot.barX(top, {
            x: 'suma_parcial_reportados_2024',
            y: (d) => `${d.municipio} (${d.departamento_iso})`,
            fill: 'tipologia_territorial',
            rx: 4,
            tip: true,
            title: (d) =>
              `${d.municipio} (${d.departamento}) · ${d.tipologia_territorial}\nApartados desagregados: ${d.apartados_reportados_de_9}/9\nSuma parcial 2024: ${fmtInt(d.suma_parcial_reportados_2024)} · 2025(p): ${fmtInt(d.suma_parcial_reportados_2025p)}\nVar 19–24: ${fmtSignedPct(d.var_2019_2024_pct, 2)}\nPrincipal 2024: ${d.apartado_principal_2024}${d.flag_bo_h_propiedad_na === 'True' ? '\n⚠ BO-H Propiedad = NA (no publicado)' : ''}`,
          }),
          Plot.text(top, {
            x: 'suma_parcial_reportados_2024',
            y: (d) => `${d.municipio} (${d.departamento_iso})`,
            text: (d) => `${fmtInt(d.suma_parcial_reportados_2024)} (${d.apartados_reportados_de_9}/9)`,
            dx: 6,
            textAnchor: 'start',
            fontSize: 11,
          }),
        ],
      });
      wrap.appendChild(chart);
      return wrap;
    },
    ['Plot', 'filteredNonCap', 'width'],
  );

  defineChart(
    main,
    'nonCapTable',
    '#table-muni-noncap',
    (Inputs, filteredNonCap) =>
      Inputs.table(filteredNonCap, {
        columns: [
          'departamento',
          'municipio',
          'tipologia_territorial',
          'apartados_reportados_de_9',
          'suma_parcial_reportados_2024',
          'suma_parcial_reportados_2025p',
          'var_2019_2024_pct',
          'apartado_principal_2024',
        ],
        header: {
          departamento: 'Depto',
          municipio: 'Municipio',
          tipologia_territorial: 'Tipología',
          apartados_reportados_de_9: 'Ap./9',
          suma_parcial_reportados_2024: 'Parcial 24',
          suma_parcial_reportados_2025p: 'Parcial 25p',
          var_2019_2024_pct: 'Var 19–24',
          apartado_principal_2024: 'Principal 2024',
        },
        format: {
          suma_parcial_reportados_2024: (v) => fmtInt(v),
          suma_parcial_reportados_2025p: (v) => fmtInt(v),
          var_2019_2024_pct: (v) => fmtSignedPct(v, 2),
        },
        rows: 10,
      }),
    ['Inputs', 'filteredNonCap'],
  );

  defineChart(
    main,
    'restoTable',
    '#table-muni-resto',
    (Inputs, covRows, showResto) => {
      if (!showResto) return '';
      const restos = covRows.filter((d) => d.es_resto_municipios === 'True');
      return Inputs.table(restos, {
        columns: [
          'departamento',
          'municipio',
          'apartados_reportados_de_9',
          'suma_parcial_reportados_2019',
          'suma_parcial_reportados_2024',
          'suma_parcial_reportados_2025p',
          'var_2019_2024_pct',
          'flag_bo_h_propiedad_na',
        ],
        header: {
          departamento: 'Depto',
          municipio: 'Agregado residual',
          apartados_reportados_de_9: 'Ap./9',
          suma_parcial_reportados_2019: 'Residual 19',
          suma_parcial_reportados_2024: 'Residual 24',
          suma_parcial_reportados_2025p: 'Residual 25p',
          var_2019_2024_pct: 'Var 19–24',
          flag_bo_h_propiedad_na: 'BO-H Prop NA',
        },
        format: {
          suma_parcial_reportados_2019: (v) => fmtInt(v),
          suma_parcial_reportados_2024: (v) => fmtInt(v),
          suma_parcial_reportados_2025p: (v) => fmtInt(v),
          var_2019_2024_pct: (v) => fmtSignedPct(v, 2),
        },
      });
    },
    ['Inputs', 'covRows', 'showResto'],
  );

  defineChart(
    main,
    'hhiHeatmapChart',
    '#chart-muni-hhi',
    (Plot, hhiRows, hhiYear, hhiMetric, width) => {
      const rows = hhiRows
        .filter((d) => d.anio === hhiYear)
        .map((d) => ({
          ...d,
          apShort: SHORT_APARTADO[d.apartado_id] || d.apartado,
          val: d[hhiMetric],
        }));

      const isHhi = hhiMetric === 'hhi_incluyendo_resto_cota_inf';
      return Plot.plot({
        style: PLOT_STYLE,
        width: Math.min(width, 1120),
        height: 360,
        marginLeft: 100,
        marginBottom: 56,
        padding: 0.08,
        color: {
          scheme: isHhi ? 'Blues' : hhiMetric === 'pct_resto_municipios' ? 'Oranges' : 'BuGn',
          domain: isHhi ? [0, 10000] : [0, 100],
          legend: true,
          label: `${HHI_METRICS[hhiMetric]} (${hhiYear})`,
        },
        x: { label: null, tickRotate: -20 },
        y: { label: null },
        marks: [
          Plot.cell(rows, {
            x: 'apShort',
            y: 'departamento',
            fill: 'val',
            rx: 4,
            tip: true,
            title: (d) =>
              `${d.departamento} · ${d.apartado} (${d.anio})\nTotal depto: ${fmtInt(d.total_depto)}\nCR1 (Capital): ${fmtDec(d.pct_capital_cr1, 1)}% · CR3: ${fmtDec(d.pct_top3_nominales_cr3, 1)}%\n% Resto municipios: ${fmtDec(d.pct_resto_municipios, 1)}%\nHHI cota inf.: ${fmtDec(d.hhi_incluyendo_resto_cota_inf, 1)}\nTop 3: ${d.top3_municipios}`,
          }),
          Plot.text(rows, {
            x: 'apShort',
            y: 'departamento',
            text: (d) => (d.val === null ? 'NA' : isHhi ? Math.round(d.val).toString() : `${d.val.toFixed(1)}%`),
            fill: (d) =>
              d.val === null
                ? PALETTE.slate
                : (isHhi && d.val >= 5800) || (!isHhi && d.val >= 60)
                  ? '#ffffff'
                  : PALETTE.dark,
            fontSize: 10.5,
            fontWeight: 500,
          }),
        ],
      });
    },
    ['Plot', 'hhiRows', 'hhiYear', 'hhiMetric', 'width'],
  );
}
