/**
 * Canonical data catalog, friendly Spanish labels, column whitelists,
 * and plain-Spanish cell sanitizers for the OBSCD editorial explorer.
 *
 * Pure ESM: safe to import from both Node scripts (sync-data.mjs)
 * and browser/Astro modules.
 */

export const DEPARTMENTS = [
  { departamento: 'Beni', capital: 'Trinidad', slug: 'beni' },
  { departamento: 'Chuquisaca', capital: 'Sucre', slug: 'chuquisaca' },
  { departamento: 'Cochabamba', capital: 'Cochabamba', slug: 'cochabamba' },
  { departamento: 'La Paz', capital: 'La Paz', slug: 'la-paz' },
  { departamento: 'Oruro', capital: 'Oruro', slug: 'oruro' },
  { departamento: 'Pando', capital: 'Cobija', slug: 'pando' },
  { departamento: 'Potosí', capital: 'Potosí', slug: 'potosi' },
  { departamento: 'Santa Cruz', capital: 'Santa Cruz de la Sierra', slug: 'santa-cruz' },
  { departamento: 'Tarija', capital: 'Tarija', slug: 'tarija' },
];

export const CRIME_SERIES = [
  {
    slug: 'total',
    deptSerieId: 'alta_connotacion_social',
    muniApartadoId: 'alta_connotacion_social',
    label: 'Total delitos principales',
    shortLabel: 'Total',
    aliases: [
      'total',
      'alta_connotacion_social',
      'Alta Connotación Social',
      '02 Alta Connotación Social (reconciliada sum9 en 2025p)',
    ],
  },
  {
    slug: 'violencia-familiar',
    deptSerieId: '03_violencia_familiar',
    muniApartadoId: '03_delitos_en_violencia_familiar',
    label: 'Violencia familiar',
    shortLabel: 'Violencia familiar',
    aliases: [
      'violencia-familiar',
      '03_violencia_familiar',
      '03_delitos_en_violencia_familiar',
      'Violencia Familiar',
      '03 Violencia Familiar',
      '03 Delitos en Violencia Familiar',
    ],
  },
  {
    slug: 'vida',
    deptSerieId: '04_delitos_contra_la_vida',
    muniApartadoId: '04_delitos_contra_la_vida',
    label: 'Delitos contra la vida',
    shortLabel: 'Vida',
    aliases: [
      'vida',
      '04_delitos_contra_la_vida',
      'Delitos contra la vida',
      '04 Delitos contra la vida',
    ],
  },
  {
    slug: 'libertad-sexual',
    deptSerieId: '05_delitos_contra_la_libertad_sexual',
    muniApartadoId: '05_delitos_contra_la_libertad_sexual',
    label: 'Delitos contra la libertad sexual',
    shortLabel: 'Libertad sexual',
    aliases: [
      'libertad-sexual',
      '05_delitos_contra_la_libertad_sexual',
      'Delitos contra la libertad sexual',
      '05 Delitos contra la libertad sexual',
    ],
  },
  {
    slug: 'trata-y-trafico',
    deptSerieId: '06_trata_y_trafico_de_personas',
    muniApartadoId: '06_delitos_de_trata_y_trafico_de_personas',
    label: 'Trata y tráfico de personas',
    shortLabel: 'Trata y tráfico',
    aliases: [
      'trata-y-trafico',
      '06_trata_y_trafico_de_personas',
      '06_delitos_de_trata_y_trafico_de_personas',
      'Trata de personas, delitos conexos y tráfico de personas',
      '06 Delitos de trata y tráfico de personas',
      '06 Trata y tráfico de personas',
    ],
  },
  {
    slug: 'libertad',
    deptSerieId: '07_delitos_contra_la_libertad',
    muniApartadoId: '07_delitos_contra_la_libertad',
    label: 'Delitos contra la libertad',
    shortLabel: 'Libertad',
    aliases: [
      'libertad',
      '07_delitos_contra_la_libertad',
      'Delitos contra la libertad',
      '07 Delitos contra la libertad',
    ],
  },
  {
    slug: 'personas',
    deptSerieId: '08_delitos_contra_las_personas',
    muniApartadoId: '08_delitos_contra_las_personas',
    label: 'Delitos contra las personas',
    shortLabel: 'Personas',
    aliases: [
      'personas',
      '08_delitos_contra_las_personas',
      'Delitos contra las personas',
      '08 Delitos contra las personas',
    ],
  },
  {
    slug: 'propiedad',
    deptSerieId: '09_delitos_contra_la_propiedad',
    muniApartadoId: '09_delitos_contra_la_propiedad',
    label: 'Delitos contra la propiedad',
    shortLabel: 'Propiedad',
    aliases: [
      'propiedad',
      '09_delitos_contra_la_propiedad',
      'Delitos contra la propiedad',
      '09 Delitos contra la propiedad',
    ],
  },
  {
    slug: 'armas-de-fuego',
    deptSerieId: '10_delitos_de_armas_de_fuego',
    muniApartadoId: '10_delitos_de_armas_de_fuego',
    label: 'Delitos con armas de fuego',
    shortLabel: 'Armas de fuego',
    aliases: [
      'armas-de-fuego',
      '10_delitos_de_armas_de_fuego',
      'Delitos de armas de fuego',
      '10 Delitos de armas de fuego',
    ],
  },
  {
    slug: 'avasallamientos',
    deptSerieId: '11_avasallamientos',
    muniApartadoId: '11_avasallamientos',
    label: 'Avasallamientos',
    shortLabel: 'Avasallamientos',
    aliases: [
      'avasallamientos',
      '11_avasallamientos',
      'Delito de avasallamiento',
      '11 Avasallamientos',
      '11 Delito de avasallamiento',
    ],
  },
  {
    slug: 'feminicidio',
    deptSerieId: 'feminicidio',
    muniApartadoId: null,
    label: 'Feminicidio',
    shortLabel: 'Feminicidio',
    aliases: ['feminicidio', 'Feminicidio'],
  },
];

export function normalizeTextKey(value) {
  return String(value ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

const CRIME_LOOKUP = new Map();
for (const item of CRIME_SERIES) {
  const keys = [
    item.slug,
    item.deptSerieId,
    item.muniApartadoId,
    item.label,
    item.shortLabel,
    ...item.aliases,
  ].filter(Boolean);
  for (const key of keys) {
    CRIME_LOOKUP.set(normalizeTextKey(key), item);
  }
}

export function normalizeCrimeSeries(idOrName) {
  if (!idOrName) return null;
  const raw = String(idOrName).trim();
  const direct = CRIME_LOOKUP.get(normalizeTextKey(raw));
  if (direct) {
    return {
      slug: direct.slug,
      deptSerieId: direct.deptSerieId,
      muniApartadoId: direct.muniApartadoId,
      label: direct.label,
      shortLabel: direct.shortLabel,
    };
  }
  const stripped = raw.replace(/^\d{2}[\s_]+/, '').trim();
  const byStripped = CRIME_LOOKUP.get(normalizeTextKey(stripped));
  if (byStripped) {
    return {
      slug: byStripped.slug,
      deptSerieId: byStripped.deptSerieId,
      muniApartadoId: byStripped.muniApartadoId,
      label: byStripped.label,
      shortLabel: byStripped.shortLabel,
    };
  }
  const cleanLabel = sanitizePlainText(stripped || raw);
  return {
    slug: normalizeTextKey(cleanLabel).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''),
    deptSerieId: null,
    muniApartadoId: null,
    label: cleanLabel,
    shortLabel: cleanLabel,
  };
}

export function getDepartmentByNameOrSlug(value) {
  if (!value) return null;
  const needle = normalizeTextKey(value);
  return (
    DEPARTMENTS.find(
      (d) => normalizeTextKey(d.departamento) === needle || normalizeTextKey(d.slug) === needle,
    ) || null
  );
}

const TIPOLOGIA_MAP = {
  capital_departamental: 'Capital departamental',
  metropolitano: 'Metropolitano',
  fronterizo: 'Fronterizo',
  productivo: 'Productivo',
  minero: 'Minero',
  intermedio_rural: 'Intermedio o rural',
  resto_de_municipios: 'Resto del departamento',
};

export function sanitizeTipologia(raw) {
  if (raw === null || raw === undefined) return '—';
  const key = String(raw).trim().toLowerCase();
  if (!key) return '—';
  return TIPOLOGIA_MAP[key] || sanitizePlainText(raw);
}

const TENDENCIA_MAP = {
  creciente_significativa: 'En alza sostenida',
  creciente_no_significativa: 'Levemente al alza',
  decreciente_significativa: 'En baja sostenida',
  decreciente_no_significativa: 'Levemente a la baja',
  sin_tendencia: 'Sin tendencia definida',
};

export function sanitizeTendencia(raw) {
  if (raw === null || raw === undefined) return '—';
  const key = String(raw).trim().toLowerCase();
  if (!key) return '—';
  return TENDENCIA_MAP[key] || sanitizePlainText(raw);
}

const MONTH_PREFIX_RE = /^(0[1-9]|1[0-2])_([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)$/;

export function sanitizeAnomaliaCategoria(raw) {
  if (raw === null || raw === undefined) return '—';
  const s = String(raw).trim();
  if (!s) return '—';

  const monthMatch = s.match(MONTH_PREFIX_RE);
  if (monthMatch) return monthMatch[2];

  if (/revisado|sum9|5\.1\.1\.1/i.test(s)) {
    return 'Serie 2025 preliminar armonizada frente a publicación previa';
  }

  let out = s
    .replace(/\bCelda día×hora pico ACS\b/gi, 'Horario y día pico')
    .replace(/\bDía pico ACS\b/gi, 'Día pico')
    .replace(/\bFranja horaria pico ACS\b/gi, 'Franja horaria pico')
    .replace(/\bMes pico ACS\b/gi, 'Mes pico')
    .replace(/\(por 100k hab\)/gi, '(por 100 mil hab.)')
    .replace(/\bACS\b/g, 'delitos principales');

  return sanitizePlainText(out);
}

export function sanitizeAnomaliaPeriodo(raw) {
  if (raw === null || raw === undefined) return '—';
  const s = String(raw).trim();
  if (!s) return '—';
  if (s === '2025p_vs_2024') return '2025 frente a 2024';
  if (s === '2025p') return '2025 (preliminar)';
  return sanitizePlainText(s);
}

export function sanitizeApartadoPrincipal(raw) {
  if (raw === null || raw === undefined) return '—';
  const s = String(raw).trim();
  if (!s || /^NA\b/i.test(s)) return 'Sin registros en 2024';
  const normalized = normalizeCrimeSeries(s);
  return normalized ? normalized.label : sanitizePlainText(s);
}

const BIB_TITLE_OVERRIDES = {
  'REF-19': 'Prueba no paramétrica de tendencia modificada para series autocorrelacionadas',
};

export function sanitizeBibTitle(raw, idRef = '') {
  const ref = String(idRef || '').trim().toUpperCase();
  if (ref && BIB_TITLE_OVERRIDES[ref]) {
    return BIB_TITLE_OVERRIDES[ref];
  }
  const s = String(raw ?? '').trim();
  if (!s) return '—';
  if (/Mann-Kendall/i.test(s)) {
    return BIB_TITLE_OVERRIDES['REF-19'];
  }
  return sanitizePlainText(s);
}

export function sanitizePlainText(raw) {
  if (raw === null || raw === undefined) return '—';
  let s = String(raw).trim();
  if (!s) return '—';

  s = s
    .replace(/\bMann-Kendall\b/gi, 'tendencia no paramétrica')
    .replace(/\bTheil-Sen\b/gi, 'pendiente robusta')
    .replace(/\bACS\b/g, 'delitos principales')
    .replace(/\bLQ\b/g, 'especialización relativa')
    .replace(/\bHHI\b/g, 'índice de concentración')
    .replace(/\bCR1\b/g, 'peso de la capital')
    .replace(/\bCR3\b/g, 'peso de los tres principales')
    .replace(/\bYoY\b/g, 'variación anual')
    .replace(/\bCAGR\b/g, 'crecimiento anual compuesto')
    .replace(/\bsum9\b/gi, 'suma armonizada')
    .replace(/\bBO-[BCHLNOPST]\b/g, 'departamento')
    .replace(/[A-Za-z0-9._-]+\.xlsx\b/gi, 'archivo fuente')
    .replace(/\b\d+\.\d+\.\d+(?:\.\d+)*\b/g, '')
    .replace(/\b[a-z]+_[a-z0-9_]+\b/g, (token) => token.replace(/_/g, ' '))
    .replace(/\s{2,}/g, ' ')
    .trim();

  return s || '—';
}

export const DATASETS = [
  {
    slug: 'departamentos',
    title: 'Departamentos',
    subtitle: 'Series anuales, tasas y variación por departamento y tipo de delito (2019–2025).',
    file: 'metricas_departamentales_resumen.csv',
    defaultSort: { key: 'v2024', dir: 'desc' },
    columns: [
      { key: 'departamento', label: 'Departamento', type: 'text' },
      { key: 'serie_nombre', label: 'Delito', type: 'text' },
      { key: 'v2019', label: '2019', type: 'int' },
      { key: 'v2024', label: '2024', type: 'int' },
      { key: 'v2025p', label: '2025 (preliminar)', type: 'int' },
      { key: 'acumulado_2019_2025p', label: 'Acumulado 2019–2025', type: 'int' },
      { key: 'tasa_100k_2024', label: 'Tasa por 100 mil hab. (2024)', type: 'dec' },
      { key: 'tasa_100k_2025p', label: 'Tasa por 100 mil hab. (2025)', type: 'dec' },
      { key: 'yoy_2024_2025p_pct', label: 'Cambio anual 2024–2025 (%)', type: 'signedPct' },
      { key: 'tendencia_mk', label: 'Tendencia', type: 'text' },
    ],
  },
  {
    slug: 'capacidad',
    title: 'Capacidad',
    subtitle: 'Efectivos, infraestructuras policiales y carga de denuncias por departamento (2024).',
    file: 'capacidad_policial_departamental_2024.csv',
    defaultSort: { key: 'efectivos_policiales_2024', dir: 'desc' },
    columns: [
      { key: 'departamento', label: 'Departamento', type: 'text' },
      { key: 'superficie_km2', label: 'Superficie (km²)', type: 'int' },
      { key: 'denuncias_acs_2024', label: 'Denuncias (2024)', type: 'int' },
      { key: 'tasa_acs_100k_2024', label: 'Tasa por 100 mil hab. (2024)', type: 'dec' },
      { key: 'efectivos_policiales_2024', label: 'Efectivos policiales', type: 'int' },
      { key: 'infraestructuras_policiales_2024', label: 'Unidades policiales', type: 'int' },
      { key: 'servidores_policiales_1000_hab_2024', label: 'Policías por mil hab.', type: 'dec' },
      { key: 'denuncias_acs_por_policia_2024', label: 'Denuncias por policía', type: 'dec' },
      { key: 'hab_por_infraestructura_2024', label: 'Habitantes por unidad', type: 'int' },
    ],
  },
  {
    slug: 'perfiles',
    title: 'Perfiles',
    subtitle: 'Desglose mensual, perfil de víctimas, horarios pico y contexto regional.',
    file: 'anomalias_y_perfiles_departamentales.csv',
    defaultSort: { key: 'valor', dir: 'desc' },
    columns: [
      { key: 'ambito', label: 'Territorio', type: 'text' },
      { key: 'subcategoria', label: 'Categoría', type: 'text' },
      { key: 'anio_o_periodo', label: 'Periodo', type: 'text' },
      { key: 'valor', label: 'Valor', type: 'dec' },
      { key: 'valor_comparado', label: 'Referencia', type: 'dec' },
      { key: 'delta_abs', label: 'Diferencia', type: 'dec' },
      { key: 'delta_pct', label: 'Variación (%)', type: 'signedPct' },
    ],
  },
  {
    slug: 'capitales',
    title: 'Capitales',
    subtitle: 'Denuncias, tasas y densidad en las nueve capitales departamentales y El Alto.',
    file: 'metricas_capitales_y_el_alto.csv',
    defaultSort: { key: 'v2024', dir: 'desc' },
    columns: [
      { key: 'municipio', label: 'Ciudad', type: 'text' },
      { key: 'departamento', label: 'Departamento', type: 'text' },
      { key: 'serie_nombre', label: 'Delito', type: 'text' },
      { key: 'v2019', label: '2019', type: 'int' },
      { key: 'v2024', label: '2024', type: 'int' },
      { key: 'v2025p', label: '2025 (preliminar)', type: 'int' },
      { key: 'tasa_100k_2024', label: 'Tasa por 100 mil hab. (2024)', type: 'dec' },
      { key: 'tasa_100k_2025p', label: 'Tasa por 100 mil hab. (2025)', type: 'dec' },
      { key: 'share_depto_2024_pct', label: 'Peso departamental 2024 (%)', type: 'pct' },
      { key: 'yoy_2024_2025p_pct', label: 'Cambio anual 2024–2025 (%)', type: 'signedPct' },
    ],
  },
  {
    slug: 'municipios',
    title: 'Municipios',
    subtitle: 'Series anuales por municipio y grupo de delito en los nueve departamentos.',
    file: 'metricas_municipales_completas.csv',
    defaultSort: { key: 'v2024', dir: 'desc' },
    columns: [
      { key: 'departamento', label: 'Departamento', type: 'text' },
      { key: 'municipio', label: 'Municipio', type: 'text' },
      { key: 'apartado', label: 'Delito', type: 'text' },
      { key: 'v2019', label: '2019', type: 'int' },
      { key: 'v2024', label: '2024', type: 'int' },
      { key: 'v2025p', label: '2025 (preliminar)', type: 'int' },
      { key: 'acumulado_2019_2025p', label: 'Acumulado 2019–2025', type: 'int' },
      { key: 'share_depto_2024_pct', label: 'Peso departamental 2024 (%)', type: 'pct' },
      { key: 'yoy_2024_2025p_pct', label: 'Cambio anual 2024–2025 (%)', type: 'signedPct' },
    ],
  },
  {
    slug: 'cobertura',
    title: 'Cobertura',
    subtitle: 'Alcance territorial, tipología y volumen reportado por municipio.',
    file: 'resumen_municipios_cobertura.csv',
    defaultSort: { key: 'suma_parcial_reportados_2024', dir: 'desc' },
    columns: [
      { key: 'municipio', label: 'Municipio', type: 'text' },
      { key: 'departamento', label: 'Departamento', type: 'text' },
      { key: 'tipologia_territorial', label: 'Tipología', type: 'text' },
      { key: 'apartados_reportados_de_9', label: 'Grupos reportados (de 9)', type: 'int' },
      { key: 'total_exacto_acs_2024', label: 'Total denunciado (2024)', type: 'int' },
      { key: 'suma_parcial_reportados_2024', label: 'Suma parcial reportada (2024)', type: 'int' },
      { key: 'suma_parcial_reportados_2025p', label: 'Suma parcial reportada (2025)', type: 'int' },
      { key: 'apartado_principal_2024', label: 'Delito principal (2024)', type: 'text' },
      { key: 'yoy_2024_2025p_pct', label: 'Cambio anual 2024–2025 (%)', type: 'signedPct' },
    ],
  },
  {
    slug: 'concentracion',
    title: 'Concentración',
    subtitle: 'Peso de las capitales, tres principales municipios y resto departamental.',
    file: 'concentracion_espacial_municipal.csv',
    defaultSort: { key: 'pct_capital_cr1', dir: 'desc' },
    columns: [
      { key: 'departamento', label: 'Departamento', type: 'text' },
      { key: 'apartado', label: 'Delito', type: 'text' },
      { key: 'anio', label: 'Año', type: 'text' },
      { key: 'total_depto', label: 'Total departamental', type: 'int' },
      { key: 'n_municipios_nominales_desagregados', label: 'Municipios desagregados', type: 'int' },
      { key: 'pct_capital_cr1', label: 'Peso de la capital (%)', type: 'pct' },
      { key: 'pct_top3_nominales_cr3', label: 'Peso tres principales (%)', type: 'pct' },
      { key: 'pct_resto_municipios', label: 'Peso resto de municipios (%)', type: 'pct' },
      { key: 'top3_municipios', label: 'Tres principales municipios', type: 'text' },
    ],
  },
  {
    slug: 'observatorios',
    title: 'Observatorios',
    subtitle: 'Catálogo comparado de treinta y ocho sistemas estadísticos de seguridad.',
    file: 'matriz_observatorios_comparados.csv',
    defaultSort: { key: 'region', dir: 'asc' },
    columns: [
      { key: 'region', label: 'Región', type: 'text' },
      { key: 'pais_o_organismo', label: 'País u organismo', type: 'text' },
      { key: 'sistema_o_estudio', label: 'Sistema o estudio', type: 'text' },
      { key: 'institucion', label: 'Institución', type: 'text' },
      { key: 'nivel_geografico_minimo', label: 'Desagregación', type: 'text' },
      { key: 'periodicidad', label: 'Periodicidad', type: 'text' },
      { key: 'url_verificada', label: 'Enlace', type: 'url' },
    ],
  },
  {
    slug: 'bibliografia',
    title: 'Bibliografía',
    subtitle: 'Veintiocho referencias académicas verificadas sobre seguridad y análisis territorial.',
    file: 'bibliografia_academica_verificada.csv',
    defaultSort: { key: 'anio', dir: 'desc' },
    columns: [
      { key: 'autores', label: 'Autores', type: 'text' },
      { key: 'anio', label: 'Año', type: 'int' },
      { key: 'titulo', label: 'Título', type: 'text' },
      { key: 'revista_o_editorial', label: 'Publicación', type: 'text' },
      { key: 'eje_tematico', label: 'Tema', type: 'text' },
      { key: 'alcance_geografico', label: 'Alcance', type: 'text' },
      { key: 'doi_o_url', label: 'Enlace', type: 'url' },
    ],
  },
];

export function getDatasetBySlug(slug) {
  return DATASETS.find((d) => d.slug === slug) || DATASETS[0];
}

export function sanitizeCellValue(datasetSlug, colKey, rawValue, row = null) {
  if (rawValue === null || rawValue === undefined) return '';
  const str = String(rawValue).trim();
  if (!str || str === 'NA' || str === 'NaN') return '';

  if (colKey === 'url_verificada' || colKey === 'doi_o_url') {
    return /^https?:\/\//i.test(str) ? str : '';
  }

  if (colKey === 'serie_nombre' || colKey === 'apartado') {
    const normalized = normalizeCrimeSeries(str);
    return normalized ? normalized.label : sanitizePlainText(str);
  }

  if (colKey === 'tipologia_territorial') {
    return sanitizeTipologia(str);
  }

  if (colKey === 'tendencia_mk') {
    return sanitizeTendencia(str);
  }

  if (colKey === 'apartado_principal_2024') {
    return sanitizeApartadoPrincipal(str);
  }

  if (datasetSlug === 'perfiles') {
    if (colKey === 'subcategoria') return sanitizeAnomaliaCategoria(str);
    if (colKey === 'anio_o_periodo') return sanitizeAnomaliaPeriodo(str);
  }

  if (datasetSlug === 'concentracion' && colKey === 'anio') {
    return str === '2025p' ? '2025 (preliminar)' : str;
  }

  if (datasetSlug === 'bibliografia' && colKey === 'titulo') {
    return sanitizeBibTitle(str, row?.id_ref);
  }

  if (datasetSlug === 'capitales' && colKey === 'municipio') {
    if (/Total 10 Ciudades/i.test(str)) return 'Total diez ciudades';
  }

  return sanitizePlainText(str);
}

export const DOSSIER = {
  title: 'Dossier',
  label: 'Dossier histórico completo (2019–2025)',
  description:
    'Serie consolidada de 56.434 registros armonizados a partir de 556 cuadros oficiales de denuncias entre 2019 y 2025.',
  records: 56434,
  tablesCount: 556,
  period: '2019–2025',
  formats: [
    {
      format: 'Parquet',
      size: '428 KB',
      url: 'https://raw.githubusercontent.com/andres-chirinos/obscd/main/data/processed/obscd_dossier.parquet',
    },
    {
      format: 'CSV',
      size: '39,8 MB',
      url: 'https://raw.githubusercontent.com/andres-chirinos/obscd/main/data/processed/obscd_dossier.csv',
    },
  ],
};

const REPO_REPORTS_BASE = 'https://github.com/andres-chirinos/obscd/blob/main/reports/';

export const REPORTS = [
  {
    id: 'informe-integrado',
    title: 'Informe integrado de seguridad ciudadana (2019–2025)',
    description:
      'Síntesis general de tendencias departamentales, distribución municipal, capacidad policial y comparación internacional.',
    url: `${REPO_REPORTS_BASE}INFORME_INTEGRADO_OBSCD.md`,
    keywords: 'informe integrado síntesis nacional panorama bolivia seguridad ciudadana',
  },
  {
    id: 'metricas-departamentales',
    title: 'Análisis de evolución y perfiles departamentales',
    description:
      'Evolución anual por tipo de delito, tasas por cien mil habitantes, estacionalidad y dotación policial por departamento.',
    url: `${REPO_REPORTS_BASE}01_metricas_departamentales.md`,
    keywords: 'departamental evolución tasas capacidad policial perfiles víctimas',
  },
  {
    id: 'metricas-municipales',
    title: 'Distribución municipal y concentración territorial',
    description:
      'Panorama de las nueve capitales, El Alto y noventa y cinco municipios nominales con análisis de concentración espacial.',
    url: `${REPO_REPORTS_BASE}02_metricas_municipales.md`,
    keywords: 'municipal capitales el alto municipios concentración territorial cobertura',
  },
  {
    id: 'observatorios-comparados',
    title: 'Revisión comparada de observatorios y sistemas estadísticos',
    description:
      'Contraste de treinta y ocho sistemas de información sobre seguridad en América Latina, Bolivia y organismos multilaterales.',
    url: `${REPO_REPORTS_BASE}03_estudios_y_observatorios_comparados.md`,
    keywords: 'observatorios comparados sistemas estadísticos américa latina organismos',
  },
  {
    id: 'revision-bibliografica',
    title: 'Revisión bibliográfica académica y agenda metodológica',
    description:
      'Balance de veintiocho investigaciones verificadas sobre concentración territorial, cifra negra, series cortas y disuasión.',
    url: `${REPO_REPORTS_BASE}04_revision_bibliografica_academica.md`,
    keywords: 'bibliografía académica literatura científica metodología cifra negra',
  },
  {
    id: 'auditoria-calidad',
    title: 'Evaluación de calidad y consistencia de las series',
    description:
      'Revisión independiente de cobertura, consistencia numérica y reconciliación de los registros históricos publicados.',
    url: `${REPO_REPORTS_BASE}05_auditoria_calidad.md`,
    keywords: 'auditoría calidad consistencia validación series históricas',
  },
];
