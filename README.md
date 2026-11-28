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

# 3. Extraer, normalizar, enriquecer y generar dimensiones estrella con unpivotr
uv run obscd-etl extract

# 4. Generar datapackage.json, llms.txt y bundle documental OKF v0.2
uv run obscd-etl build-okf

# 5. Validar conformidad OKF v0.2 (strict)
uv run obscd-etl validate-okf --strict

# 6. Abrir visor web local de verificación lado a lado
uv run obscd-etl viewer --host 127.0.0.1 --port 8080

# O ejecutar todo el flujo completo (crawl -> download -> extract -> build-okf):
uv run obscd-etl run
```

## Paquete de Datos OKF v0.2 y Tablas Cruzables

El paquete cumple la especificación **Open Knowledge Format (OKF / ODKF v0.2)** (`datosbolivia/open-knowledge-format`):

- [`okf/index.md`](okf/index.md): Punto de entrada al grafo de conocimiento (datasets, tablas, columnas, taxonomías cruzables, cruces SQL y metodología).
- [`datapackage.json`](datapackage.json): Contrato Frictionless Data Package con esquemas tipados, claves foráneas, tamaños y hashes `sha256` de la tabla de hechos y las 6 dimensiones (`dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`).
- [`llms.txt`](llms.txt): Catálogo ligero legible por humanos, máquinas y agentes LLM.
- `data/processed/dimensiones/`: Tablas dimensionales en Parquet y CSV para esquemas estrella y cruces con estándares externos (`ISO 3166-2:BO`, `ISO 3166-1 alpha-3`, códigos INE `01–09`, `ISO 5218` y URIs Wikidata).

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
