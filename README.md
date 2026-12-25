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

# 4. Generar datapackage.json, llms.txt y bundle documental ODKN v0.3/v0.4 (OKF v0.3)
uv run obscd-etl build-odkn

# 5. Validar conformidad ODKN v0.3/v0.4 (strict)
uv run obscd-etl validate-odkn --strict

# 6. Abrir visor web local de verificación lado a lado
uv run obscd-etl viewer --host 127.0.0.1 --port 8080

# 7. Levantar vista previa local del explorador web editorial (Astro 5 + Observable JS)
uv run obscd-etl dashboard --host 127.0.0.1 --port 4321
# Modo compilado (producción local) con instalación automática de dependencias Node:
uv run obscd-etl dashboard --build --install --open

# O ejecutar todo el flujo completo (crawl -> download -> extract -> build-odkn):
uv run obscd-etl run
```

## Explorador web editorial (`dashboard/`)

El repositorio incluye un explorador web estático de datos cívicos construido con **Astro 5 + Observable JS (`@observablehq/runtime`, `@observablehq/plot`, `@observablehq/inputs`) + D3 v7**, con estética editorial minimalista inspirada en `portales.mp.gob.bo`:

- **100 % offline-first:** tipografías empaquetadas localmente vía npm (`@fontsource/source-serif-4` y `@fontsource/inter`), mapa coroplético verificado de los 9 departamentos de Bolivia vendored en `dashboard/src/data/bolivia-departamentos.json`, cero CDNs externos, cero servidores de tiles y cero rastreadores.
- **Separación estricta entre interfaz pública y capa técnica ODKN:** el sitio público utiliza español editorial llano y títulos de una sola palabra, sin exponer jerga técnica ODKN ni siglas estadísticas en la UI visible. El script `dashboard/scripts/sync-data.mjs` lee `reports/tables/*.csv` en modo estrictamente de solo lectura hacia `dashboard/public/data/` (ignorado por Git) y nunca modifica `odkn/` ni `data/`.
- **Rutas públicas y búsqueda instantánea offline:**
  - `/` (`Resumen`), `/departamentos/` (`Departamentos`), `/municipios/` (`Municipios`), `/datos/` (`Datos`) y `/documentos/` (`Documentos`), además de la redirección estática `/metodologia/` → `/documentos/`.
  - Buscador global offline mediante `<dialog>` nativo (`⌘K` / `/`) sobre departamentos, municipios, delitos, conjuntos de datos, informes, observatorios comparados y bibliografía.
- **Vista previa local (`obscd-etl dashboard`):** valida `npm`/`dashboard/node_modules`, normaliza `BASE_PATH` (por defecto `/` para pruebas locales) y soporta `--host`, `--port`, `--mode dev|preview`, `--build`, `--base-path`, `--install`, `--open`, `--no-sync` y `--project-root`.
- **Verificación automatizada (Playwright en Chromium headless):**
  ```bash
  cd dashboard && npm run test:e2e
  ```
  Verifica HTTP 200 en las 6 rutas, 0 errores de consola/página/red externa, encabezados y enlaces de navegación de una sola palabra, ausencia de términos técnicos prohibidos, 0 desbordamiento horizontal en escritorio (`1440×900`) y móvil (`390×844`), e interactividad real del buscador `<dialog>`, mapa coroplético de 9 departamentos y tablas de `/datos/`.
- **Despliegue en GitHub Pages (`.github/workflows/deploy-pages.yml`):** se ejecuta en `main` ante cambios en `dashboard/**`, `reports/tables/**`, `odkn/**` o el workflow (y manualmente vía `workflow_dispatch`). Utiliza `actions/configure-pages@v5` con `SITE_URL: ${{ steps.pages.outputs.origin }}` (compatible con dominio personalizado) y `BASE_PATH: /${{ github.event.repository.name }}/` y publica la capa `odkn/` en `dashboard/dist/odkn` (conservando `.odkn/` y `.nojekyll`) para que `base_uri` resuelva en vivo en `<origin>/<repo>/odkn/`.

## Paquete de Datos ODKN v0.3/v0.4 y Grafo de Conocimiento

El paquete cumple el perfil **Open Data Knowledge Network (ODKN v0.3/v0.4)** sobre **OKF v0.3** ([`andres-chirinos/odkn`](https://github.com/andres-chirinos/odkn)):

- [`odkn/index.md`](odkn/index.md): Punto de entrada al grafo de conocimiento (`okf_version: "0.3"` + configuración `x-odkn`), acompañado de [`odkn/log.md`](odkn/log.md) (bitácora de curación) y [`odkn/.gitattributes`](odkn/.gitattributes) (normalización `eol=lf`).
- [`odkn/datasets/`](odkn/datasets/index.md): Contratos y fichas `type: Dataset` (`obscd_dossier.md`, `datapackage.yaml`, `obscd_dossier.schema.json`, `obscd_dossier.odcs.yaml`, además de los conjuntos analíticos derivados `metricas_departamentales.md` y `metricas_municipales.md`).
- [`odkn/classifications/`](odkn/classifications/index.md): 6 clasificaciones controladas `type: Classification` (`dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`) con distribuciones locales `dim_*.csv`, esquemas Frictionless `*.schema.json` y documentación `*.md`.
- [`odkn/variables/`](odkn/variables/index.md): Semántica *Contract-First DRY* `type: Variable` enlazada por `#fragment` a los contratos locales, junto con la tabla `## Schema Index` en `odkn/variables/index.md`.
- [`odkn/concepts/`](odkn/concepts/index.md): Taxonomía SKOS y grupos conceptuales del dominio (`territorio`, `delito`, `demografia`, `tiempo`, `unidades_medida`, `identificadores_y_claves`, `medidas_y_unidades`, `contexto_institucional`, `trazabilidad_excel`).
- [`odkn/metrics/`](odkn/metrics/index.md): Definiciones `type: Metric` (`denuncias_absolutas.md`, `tasas_e_indicadores.md`).
- [`odkn/computations/`](odkn/computations/index.md): Consultas reproducibles `type: Attested Computation` en DuckDB SQL (`cruce_nacional_departamental.md`, `cruce_victima_sindicado.md`, `cruce_delitos_indicadores.md`, `cruce_externo_bolivia.md`).
- [`odkn/rules/`](odkn/rules/index.md): Reglas metodológicas y de calidad `type: Rule` (anti-doble conteo, cifras preliminares `2025(p)` y alcance UNODC).
- [`odkn/references/`](odkn/references/index.md): Documentación de respaldo `type: Reference` (`metodologia_fuentes.md` e informes técnicos).
- `odkn/.odkn/`: Artefactos de Capa 2 (`access/*.access.json`), Capa 3 (`policy/*.policy.json` y política ODRL `.odrl.jsonld`), perfiles observados (`drift/`) y manifiesto de descubrimiento (`manifest.json`).
- [`datapackage.json`](datapackage.json): Contrato Frictionless Data Package en raíz con esquemas tipados, claves foráneas, tamaños y hashes `sha256` de la tabla de hechos y las 6 dimensiones.
- [`llms.txt`](llms.txt): Catálogo ligero legible por humanos, máquinas y agentes LLM.
- `data/processed/dimensiones/`: Tablas dimensionales en Parquet y CSV para esquemas estrella y cruces con estándares externos (`ISO 3166-2:BO`, `ISO 3166-1 alpha-3`, códigos INE `01–09`, `ISO 5218` y URIs Wikidata).

Además del validador integrado (`uv run obscd-etl validate-odkn --strict`), el bundle `odkn/` es compatible con la CLI oficial de [`andres-chirinos/odkn`](https://github.com/andres-chirinos/odkn):

```bash
odkn validate odkn --strict --check-crosswalk --json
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
uv run ruff check src tests
uv run ruff format --check src tests
cd dashboard && npm run test:e2e
```
