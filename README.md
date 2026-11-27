# OBSCD E-Dossier ETL (`obscd`)

Pipeline ETL en Python para descargar, des-pivotar y normalizar las hojas de cálculo del **E-Dossier de Seguridad Ciudadana** del Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas ([obscd.mingobierno.gob.bo/node/350](https://obscd.mingobierno.gob.bo/node/350)), utilizando [`unpivotr`](https://github.com/andres-chirinos/unpivotr-clone) (`TableFlattener`, `Grid`, `parse_hierarchy_tree` y `verify_invertibility`).

## Instalación

```bash
uv sync --extra dev
```

## Uso (`obscd-etl`)

```bash
# 1. Descubrir apartados, subapartados y archivos Excel
uv run obscd-etl crawl

# 2. Descargar las hojas de cálculo en data/raw/<apartado>/
uv run obscd-etl download

# 3. Extraer, normalizar y verificar invertibilidad con unpivotr
uv run obscd-etl extract

# 4. Abrir visor web local de verificación lado a lado
uv run obscd-etl viewer --host 127.0.0.1 --port 8080

# O ejecutar todo el flujo completo:
uv run obscd-etl run
```

También puede ejecutarse como módulo: `uv run python -m obscd --help`.

## Resultados verificados (E-Dossier OBSCD)

- **Archivos descubiertos y descargados:** 556 `.xlsx` (13 apartados principales + 9 subapartados departamentales, 0 errores).
- **Hojas procesadas e invertibles:** 556 / 556 (`failed_sheets_count: 0`, verificación matemática `verify_invertibility` con tolerancia `1e-4`).
- **Observaciones extraídas:** 56,434 filas normalizadas (años 2019–2025, 0 valores nulos en metadatos clave).

## Salidas generadas (`data/`)

- `data/catalog.json` y `data/catalog.csv`: catálogo completo de archivos del E-Dossier.
- `data/download_manifest.json`: manifiesto de descarga con tamaño y SHA-256.
- `data/raw/<apartado>/`: hojas `.xlsx` originales organizadas por apartado.
- `data/processed/obscd_dossier.parquet` y `data/processed/obscd_dossier.csv`: dataset consolidado en formato tidy.
- `data/processed/por_apartado/*.csv`: subconjuntos tidy por apartado temático.
- `data/processed/audit_report.json`: reporte de auditoría e invertibilidad por hoja.

## Esquema del dataset tidy (`obscd_dossier`)

| Columna | Descripción |
| :--- | :--- |
| `valor` | Valor numérico observado |
| `id` | Identificador único de serie (`cuadro__ruta_jerarquica` / dimensión) |
| `fecha` | Fecha ISO (`YYYY-01-01` para series anuales) |
| `cuadro` | Código del cuadro o gráfico (ej. `2.1.1`, `13.4.1.1`) |
| `apartado` | Apartado temático principal |
| `subapartado` | Subapartado departamental (cuando aplica) |
| `ambito` | Ámbito geográfico extraído del título (ej. `BOLIVIA`, `LA PAZ`) |
| `dimension` | Encabezado de la dimensión principal en columna A |
| `categoria` | Ruta jerárquica completa (`Padre > Hijo`) |
| `categoria_padre` | Categoría padre (si existe indentación jerárquica) |
| `categoria_hoja` | Etiqueta específica de la fila |
| `nivel` | Nivel jerárquico (`0` raíz, `1` subcategoría) |
| `es_total` | Indicador booleano para filas `TOTAL` / `Total` / `NACIONAL` |
| `anio` | Año numérico (`2019`–`2025`) |
| `preliminar` | Indicador booleano para columnas preliminares `(p)` |
| `columna_header` | Texto original del encabezado de columna |
| `unidad` | Unidad de medida (ej. `En número`, `Por 100 mil habitantes`) |
| `titulo` | Título completo del cuadro |
| `fuente` | Fuente declarada al pie |
| `elaboracion` | Entidad de elaboración declarada al pie |
| `hoja` | Nombre de la hoja Excel |
| `archivo` | Nombre del archivo `.xlsx` |
| `excel_row`, `excel_col` | Coordenadas originales base-1 para trazabilidad e inversión |

## Pruebas y calidad

```bash
uv run pytest -v
uv run ruff check .
uv run ruff format --check .
```
