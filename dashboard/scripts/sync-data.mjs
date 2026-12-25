import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  CRIME_SERIES,
  DATASETS,
  DEPARTMENTS,
  DOSSIER,
  REPORTS,
  normalizeTextKey,
  sanitizeBibTitle,
  sanitizePlainText,
  sanitizeTipologia,
} from '../src/data/catalog.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const sourceDir = path.resolve(__dirname, '../../reports/tables');
const targetDir = path.resolve(__dirname, '../public/data');

function parseCsv(content) {
  const text = content.charCodeAt(0) === 0xfeff ? content.slice(1) : content;
  const rows = [];
  let row = [];
  let field = '';
  let inQuotes = false;

  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inQuotes) {
      if (ch === '"') {
        if (text[i + 1] === '"') {
          field += '"';
          i++;
        } else {
          inQuotes = false;
        }
      } else {
        field += ch;
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ',') {
      row.push(field);
      field = '';
    } else if (ch === '\r' || ch === '\n') {
      if (ch === '\r' && text[i + 1] === '\n') i++;
      row.push(field);
      field = '';
      if (row.length > 1 || row[0] !== '') {
        rows.push(row);
      }
      row = [];
    } else {
      field += ch;
    }
  }

  if (field !== '' || row.length > 0) {
    row.push(field);
    if (row.length > 1 || row[0] !== '') {
      rows.push(row);
    }
  }

  if (rows.length === 0) return [];
  const headers = rows[0].map((h) => h.trim());
  return rows.slice(1).map((cols) => {
    const record = {};
    for (let j = 0; j < headers.length; j++) {
      record[headers[j]] = cols[j] ?? '';
    }
    return record;
  });
}

function readCsvTable(filename) {
  const fullPath = path.join(sourceDir, filename);
  const raw = fs.readFileSync(fullPath, 'utf8');
  return parseCsv(raw);
}

function buildSearchIndex() {
  const entries = [];

  // 1. 9 Departments
  for (const d of DEPARTMENTS) {
    entries.push({
      id: `depto:${d.slug}`,
      kind: 'Departamento',
      label: d.departamento,
      detail: `Capital: ${d.capital}`,
      href: `/departamentos/?depto=${encodeURIComponent(d.departamento)}`,
      keywords: normalizeTextKey(`${d.departamento} ${d.capital} departamento bolivia`),
    });
  }

  // 2. 105 Named Municipalities (10 capitals + El Alto + 95 nominal, excluding Resto de municipios)
  const coberturaRows = readCsvTable('resumen_municipios_cobertura.csv');
  const namedMunicipalities = coberturaRows.filter(
    (r) => String(r.es_resto_municipios).trim().toLowerCase() !== 'true',
  );
  for (const r of namedMunicipalities) {
    const municipio = String(r.municipio || '').trim();
    const departamento = String(r.departamento || '').trim();
    const tipologia = sanitizeTipologia(r.tipologia_territorial);
    const isCapital = String(r.es_capital_o_el_alto).trim().toLowerCase() === 'true';
    const detail = isCapital
      ? `${departamento} · Ciudad principal`
      : `${departamento} · ${tipologia}`;
    const slug = `${normalizeTextKey(departamento).replace(/[^a-z0-9]+/g, '-')}-${normalizeTextKey(municipio).replace(/[^a-z0-9]+/g, '-')}`;
    entries.push({
      id: `muni:${slug}`,
      kind: 'Municipio',
      label: municipio,
      detail,
      href: `/municipios/?municipio=${encodeURIComponent(municipio)}&depto=${encodeURIComponent(departamento)}`,
      keywords: normalizeTextKey(`${municipio} ${departamento} ${tipologia} municipio`),
    });
  }

  // 3. 11 Crime series
  for (const s of CRIME_SERIES) {
    entries.push({
      id: `delito:${s.slug}`,
      kind: 'Delito',
      label: s.label,
      detail: 'Serie departamental y evolución anual (2019–2025)',
      href: `/departamentos/?serie=${encodeURIComponent(s.slug)}`,
      keywords: normalizeTextKey(`${s.label} ${s.shortLabel} delito denuncia serie`),
    });
  }

  // 4. 9 Thematic datasets + 1 Complete historical dossier = 10 Conjuntos
  for (const ds of DATASETS) {
    entries.push({
      id: `conjunto:${ds.slug}`,
      kind: 'Conjunto',
      label: ds.title,
      detail: ds.subtitle,
      href: `/datos/?tabla=${encodeURIComponent(ds.slug)}`,
      keywords: normalizeTextKey(`${ds.title} ${ds.subtitle} datos tabla csv descarga`),
    });
  }
  entries.push({
    id: 'conjunto:dossier',
    kind: 'Conjunto',
    label: DOSSIER.label,
    detail: '56.434 registros armonizados en 556 cuadros oficiales (2019–2025)',
    href: '/datos/#dossier',
    keywords: normalizeTextKey(
      `${DOSSIER.label} ${DOSSIER.description} dossier completo parquet csv descarga`,
    ),
  });

  // 5. 6 Reports
  for (const rep of REPORTS) {
    entries.push({
      id: `informe:${rep.id}`,
      kind: 'Informe',
      label: rep.title,
      detail: rep.description,
      href: '/documentos/#informes',
      keywords: normalizeTextKey(`${rep.title} ${rep.description} ${rep.keywords} informe documento`),
    });
  }

  // 6. 38 Compared Observatories (omitting brecha_o_leccion_para_obscd)
  const obsRows = readCsvTable('matriz_observatorios_comparados.csv');
  obsRows.forEach((r, idx) => {
    const label = sanitizePlainText(r.sistema_o_estudio);
    const pais = sanitizePlainText(r.pais_o_organismo);
    const institucion = sanitizePlainText(r.institucion);
    const region = sanitizePlainText(r.region);
    entries.push({
      id: `obs:${idx + 1}`,
      kind: 'Observatorio',
      label,
      detail: `${pais} · ${institucion}`,
      href: '/documentos/#observatorios',
      keywords: normalizeTextKey(`${label} ${pais} ${institucion} ${region} observatorio`),
    });
  });

  // 7. 28 Academic references (sanitized title & detail)
  const bibRows = readCsvTable('bibliografia_academica_verificada.csv');
  bibRows.forEach((r, idx) => {
    const title = sanitizeBibTitle(r.titulo, r.id_ref);
    const autores = sanitizePlainText(r.autores);
    const anio = sanitizePlainText(r.anio);
    const eje = sanitizePlainText(r.eje_tematico);
    entries.push({
      id: `bib:${idx + 1}`,
      kind: 'Bibliografía',
      label: title,
      detail: `${autores} (${anio}) · ${eje}`,
      href: '/documentos/#bibliografia',
      keywords: normalizeTextKey(
        `${title} ${autores} ${anio} ${eje} ${sanitizePlainText(r.revista_o_editorial)} bibliografía`,
      ),
    });
  });

  return entries;
}

if (!fs.existsSync(sourceDir)) {
  throw new Error(`No existe el directorio fuente de tablas CSV: ${sourceDir}`);
}

fs.mkdirSync(targetDir, { recursive: true });

const files = fs
  .readdirSync(sourceDir)
  .filter((name) => name.endsWith('.csv'))
  .sort();

if (files.length === 0) {
  throw new Error(`No se encontraron archivos CSV en: ${sourceDir}`);
}

const manifest = {
  generated_at: new Date().toISOString(),
  source_dir: 'reports/tables',
  files: [],
};

for (const file of files) {
  const srcPath = path.join(sourceDir, file);
  const dstPath = path.join(targetDir, file);
  const buf = fs.readFileSync(srcPath);
  fs.writeFileSync(dstPath, buf);
  const text = buf.toString('utf8');
  const sha256 = crypto.createHash('sha256').update(buf).digest('hex');
  const rows = parseCsv(text).length;
  manifest.files.push({
    file,
    rows,
    bytes: buf.length,
    sha256,
  });
}

fs.writeFileSync(
  path.join(targetDir, 'manifest.json'),
  `${JSON.stringify(manifest, null, 2)}\n`,
  'utf8',
);

const searchIndex = buildSearchIndex();
fs.writeFileSync(
  path.join(targetDir, 'search-index.json'),
  `${JSON.stringify(searchIndex, null, 2)}\n`,
  'utf8',
);

console.log(
  `[sync-data] Sincronizados ${manifest.files.length} archivos CSV hacia public/data/ (${manifest.files.reduce((acc, f) => acc + f.rows, 0)} filas totales) + search-index.json (${searchIndex.length} entradas).`,
);
