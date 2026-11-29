import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const sourceDir = path.resolve(__dirname, '../../reports/tables');
const targetDir = path.resolve(__dirname, '../public/data');

function countCsvRecords(content) {
  let rows = 0;
  let inQuotes = false;
  let hasContentInRow = false;
  for (let i = 0; i < content.length; i++) {
    const ch = content[i];
    if (ch === '"') {
      if (inQuotes && content[i + 1] === '"') {
        i++;
      } else {
        inQuotes = !inQuotes;
      }
      hasContentInRow = true;
    } else if ((ch === '\n' || ch === '\r') && !inQuotes) {
      if (ch === '\r' && content[i + 1] === '\n') i++;
      if (hasContentInRow) {
        rows++;
        hasContentInRow = false;
      }
    } else {
      hasContentInRow = true;
    }
  }
  if (hasContentInRow) rows++;
  return Math.max(0, rows - 1);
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
  const rows = countCsvRecords(text);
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

console.log(
  `[sync-data] Sincronizados ${manifest.files.length} archivos CSV hacia public/data/ (${manifest.files.reduce((acc, f) => acc + f.rows, 0)} filas totales).`,
);
