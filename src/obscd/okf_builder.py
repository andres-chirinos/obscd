"""OKF / ODKF v0.2 bundle, Frictionless datapackage.json, and llms.txt generator for OBSCD."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from .okf_validator import sha256_file

GENERATED_ACTOR = "process:obscd-etl"
VERIFIED_ACTOR = "process:unpivotr-invertibility"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _render_concept(frontmatter: dict[str, Any], body: str) -> str:
    yaml_text = yaml.safe_dump(
        frontmatter,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).strip()
    return f"---\n{yaml_text}\n---\n\n{body.strip()}\n"


def _md_table(
    headers: list[str], rows: list[list[Any]], alignments: list[str] | None = None
) -> str:
    aligns = alignments or [":---"] * len(headers)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ]
    for row in rows:
        escaped = [str(cell).replace("|", "\\|").replace("\n", " ") for cell in row]
        lines.append("| " + " | ".join(escaped) + " |")
    return "\n".join(lines)


def _resource_entry(
    name: str,
    rel_path: Path,
    project_root: Path,
    fmt: str,
    mediatype: str,
    fields: list[dict[str, Any]],
    foreign_keys: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    full_path = project_root / rel_path
    entry: dict[str, Any] = {
        "name": name,
        "path": rel_path.as_posix(),
        "format": fmt,
        "mediatype": mediatype,
        "bytes": full_path.stat().st_size,
        "hash": f"sha256:{sha256_file(full_path)}",
        "schema": {"fields": fields},
    }
    if foreign_keys:
        entry["schema"]["foreignKeys"] = foreign_keys
    return entry


def _fact_schema_fields() -> list[dict[str, Any]]:
    return [
        {
            "name": "valor",
            "type": "number",
            "description": "Valor numérico observado (conteo absoluto, tasa, densidad, porcentaje o superficie).",
        },
        {
            "name": "id",
            "type": "string",
            "description": "Identificador único determinista de la serie estadística.",
        },
        {
            "name": "fecha",
            "type": "date",
            "format": "%Y-%m-%d",
            "rdfType": "http://purl.org/dc/terms/date",
            "description": "Fecha canónica ISO de referencia del periodo (YYYY-01-01 para series anuales).",
        },
        {
            "name": "anio",
            "type": "integer",
            "constraints": {"minimum": 2019, "maximum": 2030},
            "description": "Año calendario de la observación.",
        },
        {
            "name": "periodo",
            "type": "string",
            "description": "Periodo textual normalizado (YYYY).",
        },
        {
            "name": "preliminar",
            "type": "boolean",
            "description": "Indica si la columna origen corresponde a cifras preliminares marcadas con (p).",
        },
        {
            "name": "cuadro",
            "type": "string",
            "description": "Código del cuadro o gráfico OBSCD; clave foránea hacia dim_cuadros.",
        },
        {
            "name": "apartado",
            "type": "string",
            "description": "Título del apartado temático principal del E-Dossier.",
        },
        {
            "name": "apartado_id",
            "type": "string",
            "description": "Slug canónico del apartado temático.",
        },
        {
            "name": "subapartado",
            "type": "string",
            "description": "Subapartado departamental cuando aplica (vacío en cuadros nacionales).",
        },
        {
            "name": "ambito",
            "type": "string",
            "description": "Ámbito geográfico textual declarado en el título del cuadro.",
        },
        {
            "name": "ambito_id",
            "type": "string",
            "description": "Identificador normalizado del ámbito geográfico.",
        },
        {
            "name": "ambito_iso",
            "type": "string",
            "concept": "https://datosbolivia.org/concept/iso-3166-2-bo",
            "description": "Código estándar ISO 3166-2:BO (BO-H..BO-N), BO o ALC.",
        },
        {
            "name": "ambito_ine_depto",
            "type": "string",
            "description": "Código departamental INE (01–09) o nacional (00).",
        },
        {
            "name": "ambito_uri",
            "type": "string",
            "format": "uri",
            "description": "URI ontológica Wikidata del ámbito geográfico.",
        },
        {
            "name": "dimension",
            "type": "string",
            "description": "Encabezado original de la dimensión de desglose en la columna A.",
        },
        {
            "name": "dimension_id",
            "type": "string",
            "description": "Dimensión analítica normalizada (unifica Municipio y Capitales en 'municipio').",
        },
        {
            "name": "sujeto_estadistico",
            "type": "string",
            "constraints": {
                "enum": [
                    "hecho_denunciado",
                    "victima",
                    "sindicado",
                    "servidor_policial",
                    "infraestructura_policial",
                ]
            },
            "description": "Sujeto medido por el cuadro (permite cruzar víctima vs sindicado).",
        },
        {
            "name": "categoria",
            "type": "string",
            "description": "Ruta jerárquica cruda extraída con unpivotr (Padre > Hijo).",
        },
        {
            "name": "categoria_padre",
            "type": "string",
            "description": "Categoría padre cruda en tablas jerárquicas.",
        },
        {
            "name": "categoria_hoja",
            "type": "string",
            "description": "Etiqueta cruda de la fila en la hoja Excel.",
        },
        {
            "name": "categoria_normalizada",
            "type": "string",
            "description": "Etiqueta jerárquica normalizada (Unicode NFC, sin notas al pie ni variantes de mayúsculas).",
        },
        {
            "name": "categoria_hoja_normalizada",
            "type": "string",
            "description": "Etiqueta hoja normalizada lista para visualización y agrupación.",
        },
        {
            "name": "categoria_concepto_id",
            "type": "string",
            "description": "Clave categórica canónica cruzable entre tablas e instituciones (ej. BO-S:SANTA_CRUZ_DE_LA_SIERRA, SEXO:F|EDAD:00_17, DELITO:FEMINICIDIO).",
        },
        {
            "name": "categoria_codigo_estandar",
            "type": "string",
            "description": "Código de estándar externo (ISO 3166-2:BO, ISO 3166-1 alpha-3, ISO 5218 M/F/U, mes 01-12, día 1-7).",
        },
        {
            "name": "categoria_concepto_uri",
            "type": "string",
            "format": "uri",
            "description": "URI semántica Wikidata o DatosBolivia del concepto categórico.",
        },
        {
            "name": "nivel",
            "type": "integer",
            "description": "Profundidad jerárquica en la columna A (0 raíz, 1 subcategoría).",
        },
        {
            "name": "es_total",
            "type": "boolean",
            "description": "Indica si la fila representa un total agregado (TOTAL, Total o NACIONAL). Filtrar FALSE al sumar.",
        },
        {
            "name": "columna_header",
            "type": "string",
            "description": "Encabezado textual original de la columna en Excel.",
        },
        {
            "name": "unidad",
            "type": "string",
            "description": "Unidad de medida declarada en el cuadro.",
        },
        {
            "name": "unidad_id",
            "type": "string",
            "description": "Identificador canónico de unidad; clave foránea hacia dim_unidades.",
        },
        {
            "name": "unidad_uri",
            "type": "string",
            "format": "uri",
            "description": "URI ontológica QUDT o DatosBolivia de la unidad de medida.",
        },
        {
            "name": "titulo",
            "type": "string",
            "description": "Título completo oficial del cuadro o gráfico.",
        },
        {
            "name": "fuente",
            "type": "string",
            "description": "Institución fuente declarada al pie (Policía Boliviana. / UNODC.).",
        },
        {
            "name": "elaboracion",
            "type": "string",
            "description": "Institución responsable de la elaboración (OBSCD.).",
        },
        {
            "name": "hoja",
            "type": "string",
            "description": "Nombre de la hoja en el libro Excel original.",
        },
        {
            "name": "archivo",
            "type": "string",
            "description": "Nombre del archivo .xlsx fuente.",
        },
        {
            "name": "excel_row",
            "type": "integer",
            "description": "Fila original base-1 en Excel (trazabilidad e invertibilidad).",
        },
        {
            "name": "excel_col",
            "type": "integer",
            "description": "Columna original base-1 en Excel (trazabilidad e invertibilidad).",
        },
    ]


def _dim_fields(dim_name: str) -> list[dict[str, Any]]:
    catalog: dict[str, list[dict[str, Any]]] = {
        "dim_cuadros": [
            {"name": "cuadro", "type": "string", "description": "Código único del cuadro OBSCD."},
            {"name": "apartado", "type": "string", "description": "Apartado temático principal."},
            {"name": "apartado_id", "type": "string", "description": "Slug del apartado."},
            {"name": "subapartado", "type": "string", "description": "Subapartado departamental."},
            {"name": "ambito", "type": "string", "description": "Ámbito geográfico textual."},
            {
                "name": "ambito_id",
                "type": "string",
                "description": "Ámbito geográfico normalizado.",
            },
            {
                "name": "ambito_iso",
                "type": "string",
                "description": "Código ISO 3166-2:BO / BO / ALC.",
            },
            {"name": "dimension", "type": "string", "description": "Dimensión cruda."},
            {"name": "dimension_id", "type": "string", "description": "Dimensión normalizada."},
            {
                "name": "sujeto_estadistico",
                "type": "string",
                "description": "Sujeto estadístico medido.",
            },
            {"name": "unidad", "type": "string", "description": "Unidad de medida textual."},
            {"name": "unidad_id", "type": "string", "description": "Identificador de unidad."},
            {"name": "titulo", "type": "string", "description": "Título del cuadro."},
            {"name": "fuente", "type": "string", "description": "Fuente estadística primaria."},
            {"name": "elaboracion", "type": "string", "description": "Responsable de elaboración."},
            {"name": "archivo", "type": "string", "description": "Archivo Excel origen."},
            {"name": "hoja", "type": "string", "description": "Hoja Excel origen."},
            {
                "name": "observaciones",
                "type": "integer",
                "description": "Número de observaciones extraídas.",
            },
            {"name": "anio_min", "type": "integer", "description": "Primer año cubierto."},
            {"name": "anio_max", "type": "integer", "description": "Último año cubierto."},
            {
                "name": "tiene_preliminar",
                "type": "boolean",
                "description": "Contiene cifras preliminares (p).",
            },
            {
                "name": "notas",
                "type": "string",
                "description": "Notas metodológicas al pie del cuadro.",
            },
            {
                "name": "url_fuente",
                "type": "string",
                "format": "uri",
                "description": "URL oficial de descarga.",
            },
        ],
        "dim_territorios": [
            {
                "name": "territorio_id",
                "type": "string",
                "description": "Clave territorial canónica cruzable.",
            },
            {
                "name": "nivel_territorial",
                "type": "string",
                "description": "Nivel: pais, departamento, municipio o region_o_depto.",
            },
            {
                "name": "nombre_canonico",
                "type": "string",
                "description": "Nombre geográfico normalizado.",
            },
            {
                "name": "codigo_estandar",
                "type": "string",
                "description": "Código ISO 3166-2:BO, ISO 3166-1 alpha-3 o INE.",
            },
            {
                "name": "departamento_iso",
                "type": "string",
                "description": "Departamento al que pertenece el municipio (ISO 3166-2:BO).",
            },
            {
                "name": "concepto_uri",
                "type": "string",
                "format": "uri",
                "description": "URI Wikidata o DatosBolivia.",
            },
        ],
        "dim_delitos": [
            {
                "name": "delito_concepto_id",
                "type": "string",
                "description": "Clave canónica del delito o grupo de delitos.",
            },
            {
                "name": "tipo_taxonomia",
                "type": "string",
                "description": "Nivel taxonómico: delito, grupo_delitos o tipo_violencia.",
            },
            {
                "name": "nombre_canonico",
                "type": "string",
                "description": "Nombre normalizado del tipo delictivo.",
            },
            {
                "name": "concepto_uri",
                "type": "string",
                "format": "uri",
                "description": "URI Wikidata o DatosBolivia.",
            },
            {
                "name": "cuadros",
                "type": "integer",
                "description": "Cantidad de cuadros donde aparece.",
            },
            {
                "name": "observaciones",
                "type": "integer",
                "description": "Cantidad total de observaciones.",
            },
            {
                "name": "variantes_crudas",
                "type": "string",
                "description": "Variantes ortográficas crudas unificadas.",
            },
        ],
        "dim_demografia": [
            {
                "name": "demografia_concepto_id",
                "type": "string",
                "description": "Clave canónica demográfica o conductual.",
            },
            {
                "name": "dimension_id",
                "type": "string",
                "description": "Dimensión origen (sexo, sexo_y_grupo_edad, temperancia, relacion_agresor).",
            },
            {
                "name": "nombre_canonico",
                "type": "string",
                "description": "Etiqueta jerárquica normalizada.",
            },
            {
                "name": "categoria_hoja",
                "type": "string",
                "description": "Etiqueta hoja normalizada.",
            },
            {
                "name": "codigo_estandar",
                "type": "string",
                "description": "Código estándar (M/F/U cuando aplica).",
            },
            {
                "name": "concepto_uri",
                "type": "string",
                "format": "uri",
                "description": "URI Wikidata o DatosBolivia.",
            },
            {
                "name": "observaciones",
                "type": "integer",
                "description": "Cantidad total de observaciones.",
            },
        ],
        "dim_tiempo": [
            {
                "name": "tiempo_concepto_id",
                "type": "string",
                "description": "Clave canónica temporal (MES:01, DIA:1_LUN|FRANJA:00_05).",
            },
            {
                "name": "tipo_tiempo",
                "type": "string",
                "description": "Granularidad: mes o dia_y_hora.",
            },
            {
                "name": "nombre_canonico",
                "type": "string",
                "description": "Etiqueta temporal normalizada.",
            },
            {
                "name": "codigo_estandar",
                "type": "string",
                "description": "Código numérico ISO de mes (01-12) o día (1-7).",
            },
            {
                "name": "concepto_uri",
                "type": "string",
                "format": "uri",
                "description": "URI del concepto temporal.",
            },
            {
                "name": "observaciones",
                "type": "integer",
                "description": "Cantidad total de observaciones.",
            },
        ],
        "dim_unidades": [
            {
                "name": "unidad_id",
                "type": "string",
                "description": "Clave canónica de la unidad de medida.",
            },
            {
                "name": "unidad",
                "type": "string",
                "description": "Texto de unidad en cuadros OBSCD.",
            },
            {
                "name": "unidad_uri",
                "type": "string",
                "format": "uri",
                "description": "URI QUDT o DatosBolivia.",
            },
            {
                "name": "cuadros",
                "type": "integer",
                "description": "Cantidad de cuadros que usan la unidad.",
            },
            {
                "name": "observaciones",
                "type": "integer",
                "description": "Cantidad de observaciones.",
            },
            {
                "name": "descripcion",
                "type": "string",
                "description": "Definición operativa de la unidad.",
            },
        ],
    }
    return catalog[dim_name]


def _write_datapackage(
    project_root: Path,
    data_dir: Path,
    df: pd.DataFrame,
) -> Path:
    processed_rel = data_dir.relative_to(project_root) / "processed"
    fact_fields = _fact_schema_fields()
    fact_fks = [
        {"fields": "cuadro", "reference": {"resource": "dim_cuadros_parquet", "fields": "cuadro"}},
        {
            "fields": "unidad_id",
            "reference": {"resource": "dim_unidades_parquet", "fields": "unidad_id"},
        },
    ]

    resources: list[dict[str, Any]] = [
        _resource_entry(
            name="obscd_dossier_parquet",
            rel_path=processed_rel / "obscd_dossier.parquet",
            project_root=project_root,
            fmt="parquet",
            mediatype="application/vnd.apache.parquet",
            fields=fact_fields,
            foreign_keys=fact_fks,
        ),
        _resource_entry(
            name="obscd_dossier_csv",
            rel_path=processed_rel / "obscd_dossier.csv",
            project_root=project_root,
            fmt="csv",
            mediatype="text/csv",
            fields=fact_fields,
            foreign_keys=fact_fks,
        ),
    ]

    for dim_name in (
        "dim_cuadros",
        "dim_territorios",
        "dim_delitos",
        "dim_demografia",
        "dim_tiempo",
        "dim_unidades",
    ):
        fields = _dim_fields(dim_name)
        resources.append(
            _resource_entry(
                name=f"{dim_name}_parquet",
                rel_path=processed_rel / "dimensiones" / f"{dim_name}.parquet",
                project_root=project_root,
                fmt="parquet",
                mediatype="application/vnd.apache.parquet",
                fields=fields,
            )
        )
        resources.append(
            _resource_entry(
                name=f"{dim_name}_csv",
                rel_path=processed_rel / "dimensiones" / f"{dim_name}.csv",
                project_root=project_root,
                fmt="csv",
                mediatype="text/csv",
                fields=fields,
            )
        )

    pkg = {
        "name": "obscd-e-dossier-seguridad-ciudadana",
        "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
        "description": (
            "Dataset estadístico oficial del Observatorio Boliviano de Seguridad Ciudadana y "
            "Lucha Contra las Drogas (OBSCD), des-pivotado con unpivotr y armonizado bajo OKF v0.2."
        ),
        "version": "1.0.0",
        "keywords": [
            "bolivia",
            "seguridad-ciudadana",
            "obscd",
            "delitos",
            "violencia-familiar",
            "feminicidio",
            "unpivotr",
            "okf",
        ],
        "license": "CC-BY-4.0",
        "spatial": {
            "country": "BO",
            "regions": ["BO-H", "BO-L", "BO-C", "BO-O", "BO-P", "BO-T", "BO-S", "BO-B", "BO-N"],
        },
        "temporal": {
            "start": f"{int(df['anio'].min())}-01-01" if not df.empty else "2019-01-01",
            "end": f"{int(df['anio'].max())}-12-31" if not df.empty else "2025-12-31",
            "frequency": "annual",
        },
        "resources": resources,
    }

    dp_path = project_root / "datapackage.json"
    dp_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dp_path


def _write_llms_txt(project_root: Path, df: pd.DataFrame, dim_counts: dict[str, int]) -> Path:
    n_obs = len(df)
    n_cuadros = int(df["cuadro"].nunique()) if not df.empty else 0
    min_y = int(df["anio"].min()) if not df.empty else 2019
    max_y = int(df["anio"].max()) if not df.empty else 2025
    text = f"""# OBSCD E-Dossier de Seguridad Ciudadana (Bolivia)
> Catálogo documental y semántico Open Knowledge Format (OKF v0.2) del E-Dossier Estadístico del Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas ({n_cuadros} cuadros, {n_obs:,} observaciones, {min_y}–{max_y}).

Este archivo expone el catálogo de conocimiento y contratos tabulares conforme al perfil ligero `llms.txt` y OKF v0.2.

## Información y Documentación del Proyecto
- [Índice del Bundle OKF](okf/index.md): Punto de entrada jerárquico con mapa del grafo de conocimiento y contratos de datos.
- [Registro de Cambios](okf/log.md): Historial cronológico de generación, armonización semántica y validación.
- [Contrato Frictionless Data Package](datapackage.json): Esquema tipado, claves foráneas, tamaños y sumas SHA-256 de todos los archivos Parquet y CSV.
- [Metodología y Notas al Pie](okf/references/metodologia_fuentes.md): Reglas anti-doble-conteo, alcance UNODC y notas de las 556 fuentes originales.

## Catálogo de Datasets y Tablas (Open Knowledge Format v0.2)
- [Dataset OBSCD E-Dossier](okf/datasets/obscd_dossier.md): Conjunto unificado de denuncias, tasas e indicadores de seguridad ciudadana en Bolivia y América Latina ({n_obs:,} filas, {min_y}–{max_y}). (Dominio: Seguridad Ciudadana. Recursos: obscd_dossier_parquet, obscd_dossier_csv)
- [Tabla de Hechos obscd_dossier](okf/tables/obscd_dossier.md): Tabla central normalizada con columnas crudas + claves canónicas cruzables (`categoria_concepto_id`, `ambito_iso`, `unidad_id`, `sujeto_estadistico`). (Dominio: Seguridad Ciudadana. Recursos: obscd_dossier_parquet)
- [Dimensión dim_cuadros](okf/tables/dim_cuadros.md): Catálogo maestro de los {dim_counts.get("dim_cuadros", 0)} cuadros/gráficos con títulos, notas al pie y URLs oficiales. (Dominio: Metadatos. Recursos: dim_cuadros_parquet)
- [Dimensión dim_territorios](okf/tables/dim_territorios.md): Maestro geográfico armonizado ({dim_counts.get("dim_territorios", 0)} territorios: países ISO 3166-1, departamentos ISO 3166-2:BO/INE y municipios). (Dominio: Territorio. Recursos: dim_territorios_parquet)
- [Dimensión dim_delitos](okf/tables/dim_delitos.md): Taxonomía normalizada de delitos, grupos penales y tipos de violencia ({dim_counts.get("dim_delitos", 0)} conceptos). (Dominio: Justicia y Criminalidad. Recursos: dim_delitos_parquet)
- [Dimensión dim_demografia](okf/tables/dim_demografia.md): Catálogo armonizado de sexo, grupos etarios, temperancia y relación víctima-agresor ({dim_counts.get("dim_demografia", 0)} conceptos). (Dominio: Demografía. Recursos: dim_demografia_parquet)
- [Dimensión dim_tiempo](okf/tables/dim_tiempo.md): Calendario de meses y franjas horarias por día de la semana ({dim_counts.get("dim_tiempo", 0)} conceptos). (Dominio: Tiempo. Recursos: dim_tiempo_parquet)
- [Dimensión dim_unidades](okf/tables/dim_unidades.md): Unidades de medida, tasas y densidades con anclajes QUDT ({dim_counts.get("dim_unidades", 0)} unidades). (Dominio: Metrología. Recursos: dim_unidades_parquet)

## Conceptos Semánticos y Guías de Cruce
- [Vocabulario Territorial](okf/concepts/dimensions/territorio.md): Mapeo ISO 3166-2:BO, códigos INE y desambiguación de municipios homónimos y capitales.
- [Vocabulario Delictivo](okf/concepts/dimensions/delito.md): Unificación de variantes tipográficas, notas y grupos penales.
- [Vocabulario Demográfico](okf/concepts/dimensions/demografia.md): Armonización de sexo, edad, temperancia y relación con el agresor.
- [Cruce Nacional vs Departamental](okf/references/joins/cruce_nacional_departamental.md): Cómo cruzar cuadros nacionales de capitales (`2.1.3`) con cuadros departamentales municipales.
- [Cruce Víctima vs Sindicado](okf/references/joins/cruce_victima_sindicado.md): Cómo cruzar características de víctimas y sindicados sin duplicar denuncias.
- [Cruce Externo (INE / Censo / Otros Catálogos)](okf/references/joins/cruce_externo_bolivia.md): Cruce mediante `ambito_iso`, `ambito_ine_depto` y `categoria_codigo_estandar`.
"""
    out = project_root / "llms.txt"
    out.write_text(text, encoding="utf-8")
    return out


def _build_leaf_concepts(
    okf_dir: Path,
    df: pd.DataFrame,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> None:
    cols_dir = okf_dir / "concepts" / "columns"
    dims_dir = okf_dir / "concepts" / "dimensions"
    cols_dir.mkdir(parents=True, exist_ok=True)
    dims_dir.mkdir(parents=True, exist_ok=True)

    def base_fm(
        title: str, desc: str, tags: list[str], skos: list[str] | None = None
    ) -> dict[str, Any]:
        fm: dict[str, Any] = {
            "type": "Concept",
            "title": title,
            "description": desc,
            "tags": tags,
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "verified": [{"by": VERIFIED_ACTOR, "at": now}],
        }
        if skos:
            fm["skos"] = skos
        return fm

    # Column concepts (leaf nodes - zero upward links)
    col_docs: dict[str, tuple[dict[str, Any], str]] = {
        "identificadores_y_claves.md": (
            base_fm(
                "Columnas de Identificación y Claves Cruzables",
                "Definición de claves primarias, foráneas y claves canónicas categóricas para cruzar cuadros OBSCD y fuentes externas.",
                ["schema", "claves", "interoperabilidad"],
            ),
            """# Columnas de Identificación y Claves Cruzables

## Descripción y Propósito

Estas columnas permiten enlazar filas del dataset unificado `obscd_dossier` con las tablas dimensionales (`dim_*`) y con otros conjuntos de datos bolivianos o internacionales sin ambigüedades ortográficas.

## Diccionario de Columnas

| Columna | Tipo | Ejemplo | Uso en Cruces |
| :--- | :--- | :--- | :--- |
| `id` | `STRING` | `2_1_1__VIOLENCIA_FAMILIAR` | Identificador único de serie temporal dentro de un cuadro (`id` + `fecha` es único). |
| `cuadro` | `STRING` | `2.1.1` | Clave foránea hacia `dim_cuadros.cuadro`. |
| `dimension_id` | `STRING` | `municipio` | Eje analítico normalizado. Unifica `Municipio` y `Municipios capitales de departamento y El Alto`. |
| `sujeto_estadistico` | `STRING` | `victima` | Distingue si la fila mide `hecho_denunciado`, `victima`, `sindicado`, `servidor_policial` o `infraestructura_policial`. |
| `categoria_concepto_id` | `STRING` | `BO-S:SANTA_CRUZ_DE_LA_SIERRA` | Clave categórica canónica cruzable entre cuadros del mismo eje temático. |
| `categoria_codigo_estandar` | `STRING` | `BO-S` / `BOL` / `F` | Código de estándar internacional (ISO 3166-2:BO, ISO 3166-1 alpha-3, ISO 5218, mes `01`–`12`, día `1`–`7`). |
| `categoria_concepto_uri` | `URI` | `http://www.wikidata.org/entity/Q750` | Anclaje semántico enlazado a Wikidata o al espacio de conceptos DatosBolivia. |
""",
        ),
        "medidas_y_unidades.md": (
            base_fm(
                "Columnas de Medidas, Unidades y Agregación",
                "Semántica de la variable cuantitativa `valor`, el indicador `es_total`, `preliminar` y las unidades normalizadas.",
                ["medidas", "unidades", "anti-doble-conteo"],
            ),
            """# Columnas de Medidas, Unidades y Agregación

> [!WARNING] Regla Anti-Doble-Conteo
> Siempre filtre `WHERE es_total = FALSE` antes de sumar `valor` con `SUM(valor)`. Los cuadros del OBSCD incluyen filas agregadas (`TOTAL`, `Total`, `NACIONAL`) junto a sus componentes.

## Diccionario de Columnas

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `valor` | `NUMBER` | Magnitud observada en la celda Excel original. |
| `unidad` | `STRING` | Unidad textual original declarada en la fila 4 del cuadro (ej. `En número`). |
| `unidad_id` | `STRING` | Clave normalizada de unidad (`numero`, `tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`, etc.). |
| `unidad_uri` | `URI` | URI QUDT o DatosBolivia de la unidad de medida. |
| `es_total` | `BOOLEAN` | `TRUE` cuando la fila representa un total agregado o subtotal nacional (`TOTAL`, `Total`, `NACIONAL`). |
| `nivel` | `INTEGER` | Nivel jerárquico de la fila: `0` raíz o padre, `1` subcategoría indentada en Excel. |
| `preliminar` | `BOOLEAN` | `TRUE` cuando la columna original lleva marcador `(p)` (ej. `2025(p)`). |

## Regla de Jerarquías con Subtotales (`nivel`)

En cuadros bivariados con filas padre numéricas (ej. `3.1.2.2`: `Hombres` en `nivel=0` y grupos de edad en `nivel=1`), filtre **un solo nivel** (`nivel = 1` o `nivel = 0`) además de `es_total = FALSE` para no sumar padres e hijos simultáneamente.
""",
        ),
        "contexto_institucional.md": (
            base_fm(
                "Columnas de Contexto Temático y Geográfico",
                "Metadatos de apartado, ámbito territorial, títulos y fuentes institucionales heredados del E-Dossier OBSCD.",
                ["contexto", "fuentes", "ambito"],
            ),
            """# Columnas de Contexto Temático y Geográfico

## Diccionario de Columnas

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `apartado` / `apartado_id` | `STRING` | Sección temática principal del E-Dossier (01 al 13) y su slug normalizado. |
| `subapartado` | `STRING` | Subsección departamental (`3.2 Estadísticas departamentales`..`11.2`). |
| `ambito` / `ambito_id` | `STRING` | Cobertura geográfica del cuadro (`BOLIVIA`, los 9 departamentos o `AMÉRICA LATINA Y EL CARIBE`). |
| `ambito_iso` | `STRING` | Código ISO 3166-2:BO (`BO-H`..`BO-N`), `BO` o `ALC`. |
| `ambito_ine_depto` | `STRING` | Código departamental del INE (`01`–`09`) o `00` para nivel nacional. |
| `ambito_uri` | `URI` | URI Wikidata del ámbito geográfico del cuadro. |
| `titulo` | `STRING` | Título completo del cuadro estadístico. |
| `fuente` | `STRING` | Fuente estadística primaria (`Policía Boliviana.` o `UNODC.`). |
| `elaboracion` | `STRING` | Institución compiladora (`OBSCD.`). |
""",
        ),
        "trazabilidad_excel.md": (
            base_fm(
                "Columnas de Trazabilidad e Invertibilidad Excel",
                "Coordenadas físicas base-1 y nombres de archivo/hoja para auditoría biyectiva mediante unpivotr.",
                ["unpivotr", "invertibilidad", "linaje"],
            ),
            """# Columnas de Trazabilidad e Invertibilidad Excel

## Propósito

Cada registro de `obscd_dossier` preserva la dirección exacta de la celda Excel de origen, permitiendo reconstruir la matriz original con `TableFlattener.invert()` y auditar cobertura del 100% mediante `verify_invertibility()`.

## Diccionario de Columnas

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `archivo` | `STRING` | Nombre del archivo `.xlsx` descargado del portal OBSCD. |
| `hoja` | `STRING` | Nombre de la pestaña de cálculo en el libro Excel. |
| `columna_header` | `STRING` | Texto literal del encabezado de columna (ej. `2025(p)`, `Cantidad`). |
| `categoria` / `categoria_padre` / `categoria_hoja` | `STRING` | Valores textuales crudos extraídos por `parse_hierarchy_tree` antes de la normalización semántica. |
| `excel_row` | `INTEGER` | Número de fila física base-1 en Excel. |
| `excel_col` | `INTEGER` | Número de columna física base-1 en Excel. |
""",
        ),
    }

    for fname, (fm, body) in col_docs.items():
        (cols_dir / fname).write_text(_render_concept(fm, body), encoding="utf-8")

    (cols_dir / "index.md").write_text(
        """# Conceptos de Columnas

* [Identificadores y Claves Cruzables](identificadores_y_claves.md) - Claves primarias, foráneas y códigos canónicos `categoria_concepto_id`.
* [Medidas, Unidades y Agregación](medidas_y_unidades.md) - Definición de `valor`, `es_total`, `nivel`, `preliminar` y unidades.
* [Contexto Temático y Geográfico](contexto_institucional.md) - Apartados, códigos `ambito_iso` / INE, títulos y fuentes.
* [Trazabilidad e Invertibilidad Excel](trazabilidad_excel.md) - Coordenadas `excel_row`/`excel_col` y campos crudos `unpivotr`.
""",
        encoding="utf-8",
    )

    # Dimension vocabulary docs (enumerating real corpus concepts & codes)
    dim_terr = dims["dim_territorios"]
    terr_depto_rows = [
        [r["territorio_id"], r["nombre_canonico"], r["codigo_estandar"], r["concepto_uri"]]
        for _, r in dim_terr[
            dim_terr["nivel_territorial"].isin(["departamento", "region_o_depto", "pais"])
        ]
        .head(50)
        .iterrows()
    ]
    terr_muni_rows = [
        [r["territorio_id"], r["nombre_canonico"], r["departamento_iso"], r["concepto_uri"]]
        for _, r in dim_terr[dim_terr["nivel_territorial"] == "municipio"].iterrows()
    ]

    (dims_dir / "territorio.md").write_text(
        _render_concept(
            base_fm(
                "Taxonomía Territorial (Ámbitos, Departamentos, Municipios y Países)",
                "Estándar territorial cruzable con ISO 3166-2:BO, códigos departamentales INE y códigos ISO 3166-1 alpha-3.",
                ["territorio", "iso-3166", "bolivia", "municipios"],
                ["http://www.wikidata.org/entity/Q750", "http://www.wikidata.org/entity/Q12585"],
            ),
            f"""# Taxonomía Territorial

## Reglas de Armonización para Cruces

1. **Unificación de Municipios y Capitales:** Las dimensiones crudas `Municipio` y `Municipios capitales de departamento y El Alto` convergen en `dimension_id = 'municipio'`. Las 9 capitales departamentales y El Alto reciben el prefijo ISO de su departamento incluso cuando el cuadro es nacional (`ambito = BOLIVIA`), permitiendo cruzar `2.1.3` con `9.2.7.1.1` mediante `categoria_concepto_id = 'BO-S:SANTA_CRUZ_DE_LA_SIERRA'`.
2. **Desambiguación de Homónimos:** `Entre Ríos` existe en Cochabamba (`BO-C:ENTRE_RIOS`) y en Tarija (`BO-T:ENTRE_RIOS`); ambos quedan separados mediante el prefijo departamental.
3. **Corrección Tipográfica y Notas:** Se limpian marcadores (`Bolivia*` -> `Bolivia`, `Peru` -> `Perú`, `Santa Lucia` -> `Santa Lucía`, `Puerto Suarez` -> `Puerto Suárez`).

## Países, Regiones y Departamentos ({len(terr_depto_rows)} entradas)

{_md_table(["territorio_id", "nombre_canonico", "codigo_estandar", "concepto_uri"], terr_depto_rows)}

## Municipios ({len(terr_muni_rows)} entradas únicas por departamento)

{_md_table(["territorio_id", "nombre_canonico", "departamento_iso", "concepto_uri"], terr_muni_rows)}
""",
        ),
        encoding="utf-8",
    )

    dim_del = dims["dim_delitos"]
    del_rows = [
        [
            r["delito_concepto_id"],
            r["tipo_taxonomia"],
            r["nombre_canonico"],
            int(r["cuadros"]),
            int(r["observaciones"]),
            r["variantes_crudas"],
        ]
        for _, r in dim_del.iterrows()
    ]
    (dims_dir / "delito.md").write_text(
        _render_concept(
            base_fm(
                "Taxonomía de Delitos, Grupos Penales y Violencia",
                "Vocabulario unificado de tipos penales y categorías delictivas del OBSCD con mapeo de variantes ortográficas.",
                ["delitos", "codigo-penal", "taxonomia"],
                ["http://www.wikidata.org/entity/Q83267"],
            ),
            f"""# Taxonomía de Delitos, Grupos Penales y Violencia

## Criterio de Normalización

Se unificaron diferencias de normalización Unicode (NFD vs NFC), mayúsculas/minúsculas (`Robo Agravado` vs `Robo agravado`, `Trata de Personas` vs `Trata de personas`) y sufijos de notas al pie (`Feminicidio(1)`, `Infanticidio(2)`, `Violencia Física(2)`).

## Catálogo Completo ({len(del_rows)} conceptos)

{_md_table(["delito_concepto_id", "tipo_taxonomia", "nombre_canonico", "cuadros", "obs", "variantes_crudas"], del_rows, [":---", ":---", ":---", "---:", "---:", ":---"])}
""",
        ),
        encoding="utf-8",
    )

    dim_demo = dims["dim_demografia"]
    demo_rows = [
        [
            r["demografia_concepto_id"],
            r["dimension_id"],
            r["nombre_canonico"],
            r["codigo_estandar"],
            int(r["observaciones"]),
        ]
        for _, r in dim_demo.iterrows()
    ]
    (dims_dir / "demografia.md").write_text(
        _render_concept(
            base_fm(
                "Taxonomía Demográfica y Conductual",
                "Vocabulario armonizado para sexo, grupos de edad, estado de temperancia y relación víctima-agresor.",
                ["demografia", "sexo", "edad", "temperancia", "victima", "sindicado"],
                ["http://www.wikidata.org/entity/Q37732"],
            ),
            f"""# Taxonomía Demográfica y Conductual

## Reglas de Armonización

- **Sexo (ISO 5218 / SDMX):** `Hombres` -> `SEXO:M` (`M`), `Mujeres` -> `SEXO:F` (`F`), `Indeterminado` -> `SEXO:U` (`U`).
- **Grupos de edad:** `Menos de 18` y `0 - 17` se unifican bajo `EDAD:00_17`.
- **Temperancia:** `Sobriedad` y `Sobrio` se unifican en `TEMP:SOBRIO`.
- **Cruce Víctima vs Sindicado:** Combine `categoria_concepto_id` con `sujeto_estadistico IN ('victima', 'sindicado')`.

## Catálogo Completo ({len(demo_rows)} conceptos)

{_md_table(["demografia_concepto_id", "dimension_id", "nombre_canonico", "codigo_estandar", "obs"], demo_rows, [":---", ":---", ":---", ":---", "---:"])}
""",
        ),
        encoding="utf-8",
    )

    dim_time = dims["dim_tiempo"]
    time_rows = [
        [
            r["tiempo_concepto_id"],
            r["tipo_tiempo"],
            r["nombre_canonico"],
            r["codigo_estandar"],
            int(r["observaciones"]),
        ]
        for _, r in dim_time.iterrows()
    ]
    (dims_dir / "tiempo.md").write_text(
        _render_concept(
            base_fm(
                "Taxonomía Temporal (Años, Meses y Franjas Horarias)",
                "Estándar temporal de series anuales, mensuales (01-12) y por día de la semana (1-7) y franja de 6 horas.",
                ["tiempo", "meses", "horarios", "estacionalidad"],
                ["http://www.wikidata.org/entity/Q186081"],
            ),
            f"""# Taxonomía Temporal

## Cobertura

- **Años (`anio`):** 2019 a 2025 (2025 marcado con `preliminar = TRUE`).
- **Meses (`MES:01`–`MES:12`):** Codificación ISO de mes `01` a `12`.
- **Día y franja horaria (`DIA:<1..7>_<DIA>|FRANJA:<HH_HH>`):** Codificación ISO de día `1` (Lunes) a `7` (Domingo) y franjas de 6 horas (`00:00 - 05:59`, `06:00 - 11:59`, `12:00 - 17:59`, `18:00 - 23:59`).

## Catálogo de Meses y Franjas ({len(time_rows)} conceptos)

{_md_table(["tiempo_concepto_id", "tipo_tiempo", "nombre_canonico", "codigo_estandar", "obs"], time_rows, [":---", ":---", ":---", ":---", "---:"])}
""",
        ),
        encoding="utf-8",
    )

    dim_u = dims["dim_unidades"]
    u_rows = [
        [
            r["unidad_id"],
            r["unidad"],
            r["unidad_uri"],
            int(r["cuadros"]),
            int(r["observaciones"]),
            r["descripcion"],
        ]
        for _, r in dim_u.iterrows()
    ]
    (dims_dir / "unidades_medida.md").write_text(
        _render_concept(
            base_fm(
                "Vocabulario de Unidades de Medida",
                "Definición operativa de conteos absolutos, tasas poblacionales, densidades territoriales y promedios diarios.",
                ["unidades", "tasas", "qudt"],
                ["http://www.wikidata.org/entity/Q47574"],
            ),
            f"""# Vocabulario de Unidades de Medida

> [!IMPORTANT] Comparabilidad
> Nunca agregue ni compare directamente filas con distinto `unidad_id`. Los cuadros de denuncias absolutas (`numero`) tienen una escala distinta de las tasas (`tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`).

## Catálogo ({len(u_rows)} unidades)

{_md_table(["unidad_id", "unidad", "unidad_uri", "cuadros", "obs", "descripcion"], u_rows, [":---", ":---", ":---", "---:", "---:", ":---"])}
""",
        ),
        encoding="utf-8",
    )

    (dims_dir / "index.md").write_text(
        """# Vocabularios y Dimensiones Semánticas

* [Taxonomía Territorial](territorio.md) - Ámbitos, departamentos ISO 3166-2:BO / INE, municipios y países ISO 3166-1.
* [Taxonomía de Delitos](delito.md) - Tipos delictivos, grupos penales y tipos de violencia unificados.
* [Taxonomía Demográfica](demografia.md) - Sexo (ISO 5218), grupos etarios, temperancia y relación con el agresor.
* [Taxonomía Temporal](tiempo.md) - Años, meses (`01`–`12`), días (`1`–`7`) y franjas horarias.
* [Vocabulario de Unidades](unidades_medida.md) - Conteos, tasas por habitantes, densidades por km² y promedios diarios.
""",
        encoding="utf-8",
    )

    (okf_dir / "concepts" / "index.md").write_text(
        """# Conceptos Semánticos OKF

* [Columnas del Dataset](columns/) - Definición de cada columna técnica, clave cruzable y coordenada de auditoría.
* [Dimensiones y Taxonomías](dimensions/) - Diccionarios completos de valores categóricos armonizados.
""",
        encoding="utf-8",
    )


def _build_references(
    okf_dir: Path,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> None:
    refs_dir = okf_dir / "references"
    joins_dir = refs_dir / "joins"
    metrics_dir = refs_dir / "metrics"
    joins_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir.mkdir(parents=True, exist_ok=True)

    # Unique notes across dim_cuadros
    dim_c = dims["dim_cuadros"]
    fuentes_counts = dim_c["fuente"].value_counts().to_dict()
    fuentes_rows = [[k, int(v)] for k, v in fuentes_counts.items()]

    all_notes: dict[str, list[str]] = {}
    for _, row in dim_c.iterrows():
        raw_notes = str(row.get("notas") or "").strip()
        if not raw_notes:
            continue
        for part in raw_notes.split("|"):
            note = part.strip()
            if not note:
                continue
            all_notes.setdefault(note, []).append(str(row["cuadro"]))
    note_rows = [
        [note, len(cuadros), ", ".join(cuadros[:5]) + ("..." if len(cuadros) > 5 else "")]
        for note, cuadros in sorted(all_notes.items(), key=lambda kv: -len(kv[1]))
    ]

    (refs_dir / "metodologia_fuentes.md").write_text(
        _render_concept(
            {
                "type": "Reference",
                "title": "Metodología, Fuentes Institucionales y Notas al Pie",
                "description": "Compilación de fuentes estadísticas (Policía Boliviana y UNODC), alcance poblacional INE REV 2025 y notas metodológicas del E-Dossier.",
                "tags": ["metodologia", "fuentes", "notas", "ine", "policia-boliviana", "unodc"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "verified": [{"by": VERIFIED_ACTOR, "at": now}],
                "sources": [
                    {
                        "id": "obscd-dossier",
                        "resource": "https://obscd.mingobierno.gob.bo/node/350",
                        "title": "E-Dossier de Seguridad Ciudadana - OBSCD",
                    }
                ],
            },
            f"""# Metodología, Fuentes Institucionales y Notas al Pie

## Distribución de Fuentes en los {len(dim_c)} Cuadros

{_md_table(["Fuente", "Cuadros"], fuentes_rows, [":---", "---:"])}

## Consideraciones Metodológicas Clave

1. **Cifras Preliminares (`preliminar = TRUE`):** La gestión 2025 lleva el sufijo `(p)` en los cuadros nacionales y departamentales.
2. **Proyecciones Poblacionales (INE REV 2025):** A partir de la gestión 2024, el cálculo de tasas poblacionales se realizó conforme a la población proyectada del INE revisión 2025.
3. **Comparativo Internacional (UNODC):** Los cuadros `1.1.1` a `1.1.5` provienen de UNODC para América Latina y el Caribe; su definición de homicidio intencional incluye asesinato, feminicidio, infanticidio y parricidio.
4. **Anti-Doble-Conteo:** Nunca sumar cuadros de distinto `sujeto_estadistico` ni incluir filas con `es_total = TRUE`.

## Notas Metodológicas Capturadas de las Hojas Excel ({len(note_rows)} notas únicas)

{_md_table(["Nota metodológica", "Cuadros", "Ejemplos"], note_rows[:40], [":---", "---:", ":---"])}
""",
        ),
        encoding="utf-8",
    )

    joins: dict[str, tuple[str, str, str]] = {
        "cruce_nacional_departamental.md": (
            "Cruce Nacional vs Departamental y Municipal",
            "Patrón SQL para cruzar denuncias en ciudades capitales (cuadros nacionales) con cuadros municipales departamentales.",
            """# Cruce Nacional vs Departamental y Municipal

## Propósito

Permite comparar los registros de capitales de departamento y El Alto (ej. cuadro `2.1.3` con `ambito = BOLIVIA`) frente al desglose municipal de un departamento específico (ej. `9.2.7.1.1` de Santa Cruz), gracias a la clave unificada [territorio](../../concepts/dimensions/territorio.md).

## Consulta SQL (DuckDB)

```sql
WITH cap AS (
  SELECT anio, categoria_concepto_id, valor AS total_alta_connotacion
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '2.1.3' AND NOT es_total
),
prop_sc AS (
  SELECT anio, categoria_concepto_id, valor AS delitos_propiedad
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '9.2.7.1.1' AND NOT es_total
)
SELECT
  t.nombre_canonico AS municipio,
  t.departamento_iso,
  cap.anio,
  cap.total_alta_connotacion,
  prop_sc.delitos_propiedad,
  ROUND(100.0 * prop_sc.delitos_propiedad / NULLIF(cap.total_alta_connotacion, 0), 2) AS pct_propiedad
FROM cap
JOIN prop_sc USING (anio, categoria_concepto_id)
JOIN 'data/processed/dimensiones/dim_territorios.parquet' t
  ON t.territorio_id = cap.categoria_concepto_id
ORDER BY cap.anio, municipio;
```
""",
        ),
        "cruce_victima_sindicado.md": (
            "Cruce Víctima vs Sindicado",
            "Patrón SQL para contrastar perfiles demográficos, etarios y de temperancia entre víctimas y sindicados usando sujeto_estadistico.",
            """# Cruce Víctima vs Sindicado

## Propósito

Contrasta la distribución por sexo, grupo de edad o temperancia de víctimas frente a sindicados en un mismo delito y ámbito territorial mediante `sujeto_estadistico` y el diccionario [demografía](../../concepts/dimensions/demografia.md).

## Consulta SQL (DuckDB)

```sql
WITH vic AS (
  SELECT ambito_iso, anio, categoria_concepto_id, categoria_normalizada, valor AS victimas
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '3.1.2.2' AND NOT es_total AND nivel = 1
),
sin AS (
  SELECT ambito_iso, anio, categoria_concepto_id, valor AS sindicados
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '3.1.2.6' AND NOT es_total AND nivel = 1
)
SELECT
  vic.anio,
  vic.categoria_normalizada AS sexo_y_edad,
  vic.victimas,
  sin.sindicados
FROM vic
JOIN sin USING (ambito_iso, anio, categoria_concepto_id)
ORDER BY vic.anio, vic.categoria_normalizada;
```
""",
        ),
        "cruce_delitos_indicadores.md": (
            "Cruce Denuncias Absolutas vs Tasas e Indicadores",
            "Patrón SQL para relacionar volúmenes absolutos de denuncias con tasas por habitantes, densidad territorial y promedios diarios.",
            """# Cruce Denuncias Absolutas vs Tasas e Indicadores

## Propósito

Combina cuadros absolutos (`unidad_id = 'numero'`) con indicadores derivados (`tasa_100_km2`, `promedio_diario_anual`, `tasa_100k_hab`) usando `ambito_iso`, `anio` y `categoria_concepto_id` definidos en [delito](../../concepts/dimensions/delito.md) y [unidades](../../concepts/dimensions/unidades_medida.md).

## Consulta SQL (DuckDB)

```sql
SELECT
  a.anio,
  a.categoria_hoja_normalizada AS grupo_delito,
  a.valor AS denuncias_absolutas,
  t.valor AS denuncias_por_100_km2
FROM 'data/processed/obscd_dossier.parquet' a
JOIN 'data/processed/obscd_dossier.parquet' t
  USING (ambito_iso, anio, categoria_concepto_id)
WHERE a.cuadro = '2.1.1'
  AND t.cuadro = '13.3.1.1'
  AND NOT a.es_total
ORDER BY a.anio, a.valor DESC;
```
""",
        ),
        "cruce_externo_bolivia.md": (
            "Cruce con Fuentes Externas de Bolivia (INE / Censo / UNODC)",
            "Guía de interoperabilidad para enlazar datos OBSCD con proyecciones del INE, Censo 2024 o catálogos externos mediante códigos estándar.",
            """# Cruce con Fuentes Externas de Bolivia

## Claves de Interoperabilidad Externa

1. **Departamentos de Bolivia:** Utilice `ambito_iso` (`BO-H`..`BO-N`) o `ambito_ine_depto` (`01`..`09`), estándar utilizado por el INE y los bundles de DatosBolivia (ver [territorio](../../concepts/dimensions/territorio.md)).
2. **Países de América Latina:** Utilice `categoria_codigo_estandar` (ISO 3166-1 alpha-3: `BOL`, `ARG`, `BRA`, `CHL`, etc.) o `categoria_concepto_uri` (Wikidata `http://www.wikidata.org/entity/Q...`).
3. **Dimensión Sexo:** Utilice `categoria_codigo_estandar` (`M`, `F`, `U`) para empatar con tabulados censales y encuestas de hogares.
""",
        ),
    }

    for fname, (title, desc, body) in joins.items():
        (joins_dir / fname).write_text(
            _render_concept(
                {
                    "type": "Reference",
                    "title": title,
                    "description": desc,
                    "tags": ["join", "sql", "cruce", "duckdb"],
                    "status": "stable",
                    "generated": {"by": GENERATED_ACTOR, "at": now},
                    "verified": [{"by": VERIFIED_ACTOR, "at": now}],
                },
                body,
            ),
            encoding="utf-8",
        )

    (joins_dir / "index.md").write_text(
        """# Guías de Cruce (Joins)

* [Cruce Nacional vs Departamental](cruce_nacional_departamental.md) - Empate de capitales (`2.1.3`) con municipios departamentales.
* [Cruce Víctima vs Sindicado](cruce_victima_sindicado.md) - Contraste demográfico usando `sujeto_estadistico`.
* [Cruce Denuncias vs Indicadores](cruce_delitos_indicadores.md) - Relación entre conteos absolutos y tasas.
* [Cruce con Fuentes Externas](cruce_externo_bolivia.md) - Enlace mediante códigos ISO 3166-2:BO, ISO 3166-1 alpha-3 e INE.
""",
        encoding="utf-8",
    )

    (metrics_dir / "denuncias_absolutas.md").write_text(
        _render_concept(
            {
                "type": "Metric",
                "title": "Denuncias Registradas (Conteo Absoluto)",
                "description": "Conteo anual de denuncias recibidas por la Policía Boliviana según tipología, territorio o perfil demográfico.",
                "tags": ["metrica", "denuncias", "conteo"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "verified": [{"by": VERIFIED_ACTOR, "at": now}],
            },
            """# Denuncias Registradas (Conteo Absoluto)

## Definición Operativa

Mide el número absoluto de denuncias registradas (`unidad_id = 'numero'`) por la Policía Boliviana o compiladas por UNODC, acorde a [unidades de medida](../../concepts/dimensions/unidades_medida.md).

$$\\text{Denuncias}(t, g, c) = \\sum_{i \\in (t, g, c)} \\text{valor}_i \\quad \\text{con } \\texttt{es\\_total} = \\text{FALSE}$$

## Regla de Agregación

- Filtre siempre `unidad_id = 'numero'` y `es_total = FALSE`.
- En tablas con filas padre numéricas (`nivel = 0` y `nivel = 1`), seleccione un único `nivel` para evitar duplicación.
""",
        ),
        encoding="utf-8",
    )

    (metrics_dir / "tasas_e_indicadores.md").write_text(
        _render_concept(
            {
                "type": "Metric",
                "title": "Tasas, Densidades y Promedios Diarios",
                "description": "Indicadores normalizados por población (100k o 1k hab.), superficie (100 o 1000 km²) y tiempo (365 días).",
                "tags": ["metrica", "tasas", "densidad", "indicadores"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "verified": [{"by": VERIFIED_ACTOR, "at": now}],
            },
            """# Tasas, Densidades y Promedios Diarios

## Fórmulas de Referencia (Apartado 13 e Internacional)

- **Tasa por 100.000 habitantes (`tasa_100k_hab`):**
  $$\\text{Tasa}_{100\\text{k}} = \\frac{\\text{Denuncias}}{\\text{Población proyectada INE}} \\times 100\\,000$$
- **Densidad territorial (`tasa_100_km2`, `tasa_1000_km2`):**
  $$\\text{Densidad}_k = \\frac{\\text{Denuncias}}{\\text{Superficie (km}^2\\text{)}} \\times k$$
- **Promedio diario (`promedio_diario_anual`):**
  $$\\text{Denuncias por día} = \\frac{\\text{Denuncias anuales}}{365}$$

Consulte las definiciones completas en [unidades de medida](../../concepts/dimensions/unidades_medida.md).
""",
        ),
        encoding="utf-8",
    )

    (metrics_dir / "index.md").write_text(
        """# Métricas e Indicadores

* [Denuncias Registradas (Conteo Absoluto)](denuncias_absolutas.md) - Fórmula y reglas de agregación sin doble conteo.
* [Tasas, Densidades y Promedios Diarios](tasas_e_indicadores.md) - Definición matemática de tasas poblacionales y territoriales.
""",
        encoding="utf-8",
    )

    (refs_dir / "index.md").write_text(
        """# Referencias Metodológicas, Cruces y Métricas

* [Metodología, Fuentes y Notas al Pie](metodologia_fuentes.md) - Síntesis de fuentes institucionales y notas metodológicas.
* [Guías de Cruce (Joins)](joins/) - Consultas SQL reproducibles entre cuadros y fuentes externas.
* [Métricas e Indicadores](metrics/) - Fórmulas de conteo, tasas y densidades.
""",
        encoding="utf-8",
    )


def _build_tables_and_dataset(
    project_root: Path,
    okf_dir: Path,
    df: pd.DataFrame,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> None:
    tables_dir = okf_dir / "tables"
    datasets_dir = okf_dir / "datasets"
    tables_dir.mkdir(parents=True, exist_ok=True)
    datasets_dir.mkdir(parents=True, exist_ok=True)

    # Tables (link downward to concepts/ and references/joins/ only)
    fact_schema_rows = [
        [f"`{f['name']}`", f"`{f['type'].upper()}`", f["description"]]
        for f in _fact_schema_fields()
    ]
    (tables_dir / "obscd_dossier.md").write_text(
        _render_concept(
            {
                "type": "Table",
                "title": "Tabla de Hechos obscd_dossier",
                "description": f"Tabla central en formato tidy con {len(df):,} observaciones normalizadas y trazabilidad de celda Excel.",
                "resource": "../../data/processed/obscd_dossier.parquet",
                "tags": ["hechos", "parquet", "csv", "unpivotr"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "verified": [{"by": VERIFIED_ACTOR, "at": now}],
            },
            f"""# Tabla de Hechos `obscd_dossier`

> [!INFO] Distribución Física
> Disponible en `data/processed/obscd_dossier.parquet` y `data/processed/obscd_dossier.csv` ({len(df):,} filas × {len(df.columns)} columnas).

## Esquema Completo

{_md_table(["Columna", "Tipo", "Descripción"], fact_schema_rows)}

## Conceptos Semánticos Relacionados

* [Identificadores y Claves Cruzables](../concepts/columns/identificadores_y_claves.md)
* [Medidas, Unidades y Agregación](../concepts/columns/medidas_y_unidades.md)
* [Contexto Temático y Geográfico](../concepts/columns/contexto_institucional.md)
* [Trazabilidad e Invertibilidad Excel](../concepts/columns/trazabilidad_excel.md)
""",
        ),
        encoding="utf-8",
    )

    dim_concept_links = {
        "dim_cuadros": "../concepts/columns/contexto_institucional.md",
        "dim_territorios": "../concepts/dimensions/territorio.md",
        "dim_delitos": "../concepts/dimensions/delito.md",
        "dim_demografia": "../concepts/dimensions/demografia.md",
        "dim_tiempo": "../concepts/dimensions/tiempo.md",
        "dim_unidades": "../concepts/dimensions/unidades_medida.md",
    }

    for dim_name, dim_df in dims.items():
        fields_rows = [
            [f"`{f['name']}`", f"`{f['type'].upper()}`", f["description"]]
            for f in _dim_fields(dim_name)
        ]
        (tables_dir / f"{dim_name}.md").write_text(
            _render_concept(
                {
                    "type": "Table",
                    "title": f"Tabla Dimensional {dim_name}",
                    "description": f"Catálogo maestro normalizado {dim_name} ({len(dim_df):,} registros únicos).",
                    "resource": f"../../data/processed/dimensiones/{dim_name}.parquet",
                    "tags": ["dimension", "esquema-estrella", dim_name],
                    "status": "stable",
                    "generated": {"by": GENERATED_ACTOR, "at": now},
                    "verified": [{"by": VERIFIED_ACTOR, "at": now}],
                },
                f"""# Tabla Dimensional `{dim_name}`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/{dim_name}.parquet` y `.csv` ({len(dim_df):,} filas).

## Esquema

{_md_table(["Columna", "Tipo", "Descripción"], fields_rows)}

## Vocabulario Asociado

* [Consultar taxonomía detallada]({dim_concept_links[dim_name]})
""",
            ),
            encoding="utf-8",
        )

    (tables_dir / "index.md").write_text(
        """# Tablas del Paquete de Datos

* [obscd_dossier](obscd_dossier.md) - Tabla de hechos principal (observaciones des-pivotadas y enriquecidas).
* [dim_cuadros](dim_cuadros.md) - Catálogo de los 556 cuadros con títulos, fuentes y notas al pie.
* [dim_territorios](dim_territorios.md) - Maestro geográfico (países, departamentos ISO/INE y municipios).
* [dim_delitos](dim_delitos.md) - Catálogo unificado de delitos, grupos penales y tipos de violencia.
* [dim_demografia](dim_demografia.md) - Catálogo de sexo, edad, temperancia y relación víctima-agresor.
* [dim_tiempo](dim_tiempo.md) - Catálogo de meses y franjas horarias por día de la semana.
* [dim_unidades](dim_unidades.md) - Unidades de medida y definiciones operativas.
""",
        encoding="utf-8",
    )

    extractor_path = project_root / "src" / "obscd" / "extractor.py"
    semantics_path = project_root / "src" / "obscd" / "semantics.py"
    transformations = []
    if extractor_path.is_file():
        transformations.append(
            {
                "tool": "../../src/obscd/extractor.py",
                "type": "python_script",
                "hash": f"sha256:{sha256_file(extractor_path)}",
            }
        )
    if semantics_path.is_file():
        transformations.append(
            {
                "tool": "../../src/obscd/semantics.py",
                "type": "python_script",
                "hash": f"sha256:{sha256_file(semantics_path)}",
            }
        )

    dataset_fm: dict[str, Any] = {
        "type": "dataset",
        "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
        "description": (
            "Dataset estadístico integral del Ministerio de Gobierno / OBSCD extraído mediante "
            "unpivotr con verificación biyectiva y armonización semántica OKF v0.2."
        ),
        "resource": "https://obscd.mingobierno.gob.bo/node/350",
        "tags": ["bolivia", "seguridad-ciudadana", "obscd", "delitos", "violencia", "okf"],
        "status": "stable",
        "policy": "allow_all",
        "skos": [
            "http://www.wikidata.org/entity/Q750",
            "http://www.wikidata.org/entity/Q83267",
            "https://schema.org/GovernmentData",
        ],
        "dimensions": [
            "apartado_id",
            "ambito_iso",
            "dimension_id",
            "sujeto_estadistico",
            "categoria_concepto_id",
            "unidad_id",
            "anio",
        ],
        "contracts": [
            {"type": "datapackage", "path": "../../datapackage.json"},
        ],
        "freshness": {"cadence": "P1Y"},
        "generated": {"by": GENERATED_ACTOR, "at": now},
        "verified": [{"by": VERIFIED_ACTOR, "at": now}],
        "sources": [
            {
                "id": "obscd-node-350",
                "resource": "https://obscd.mingobierno.gob.bo/node/350",
                "title": "E-Dossier de Seguridad Ciudadana - OBSCD",
            }
        ],
        "lineage": {
            "source": [{"url": "https://obscd.mingobierno.gob.bo/node/350"}],
            "transformations": transformations,
            "version": "1.0.0",
            "updated_at": now,
        },
    }

    dataset_body = f"""# E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)

## Description & Domain Context

Este conjunto de datos consolida los {len(dims["dim_cuadros"])} cuadros estadísticos oficiales publicados por el **Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)**[^obscd-node-350] en formato tabular normalizado (*tidy data*), abarcando delitos de alta connotación social, violencia familiar, delitos contra la vida, libertad sexual, trata y tráfico, propiedad, armas de fuego, avasallamientos, comparativo internacional e indicadores poblacionales y territoriales.

## Methodology, Scope & Biases

- **Extracción biyectiva (`unpivotr`):** Las {len(dims["dim_cuadros"])} hojas Excel originales fueron des-pivotadas preservando coordenadas exactas (`excel_row`, `excel_col`) y auditadas con `verify_invertibility()` (100% de cobertura sobre celdas no triviales).
- **Reglas de agregación:** Filtre `es_total = FALSE` antes de sumar, respete un único `nivel` en cuadros jerárquicos bivariados y no mezcle distintas unidades (`unidad_id`). Consulte [Metodología y Fuentes](../references/metodologia_fuentes.md).

## Operational Interaction & Example Queries

```python
import pandas as pd

df = pd.read_parquet("data/processed/obscd_dossier.parquet")
dim_terr = pd.read_parquet("data/processed/dimensiones/dim_territorios.parquet")

# Ejemplo: evolución de delitos por grupo en Bolivia sin doble conteo
resumen = df[(df["cuadro"] == "2.1.1") & (~df["es_total"])].pivot(
    index="categoria_hoja_normalizada", columns="anio", values="valor"
)
print(resumen)
```

## Data Dictionary & Semantic Anchors

- [Tabla de Hechos obscd_dossier](../tables/obscd_dossier.md)
- [Tablas Dimensionales (Esquema Estrella)](../tables/index.md)
- [Guías de Cruce (Joins)](../references/joins/index.md)
- [Métricas e Indicadores](../references/metrics/index.md)

[^obscd-node-350]: E-Dossier de Seguridad Ciudadana - OBSCD
"""

    (datasets_dir / "obscd_dossier.md").write_text(
        _render_concept(dataset_fm, dataset_body),
        encoding="utf-8",
    )
    (datasets_dir / "index.md").write_text(
        """# Datasets

* [E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)](obscd_dossier.md) - Dataset consolidado, verificable y cruzable bajo OKF v0.2.
""",
        encoding="utf-8",
    )


def build_okf_bundle(project_root: Path, data_dir: Path | None = None) -> dict[str, Any]:
    """Generate datapackage.json, llms.txt, and OKF v0.2 knowledge bundle from processed data."""
    root = Path(project_root)
    d_dir = Path(data_dir) if data_dir is not None else (root / "data")
    processed_dir = d_dir / "processed"
    parquet_path = processed_dir / "obscd_dossier.parquet"
    if not parquet_path.exists():
        raise FileNotFoundError(
            f"No se encontró {parquet_path}. Ejecute 'obscd-etl extract' primero."
        )

    df = pd.read_parquet(parquet_path)
    dim_dir = processed_dir / "dimensiones"
    dims: dict[str, pd.DataFrame] = {}
    for name in (
        "dim_cuadros",
        "dim_territorios",
        "dim_delitos",
        "dim_demografia",
        "dim_tiempo",
        "dim_unidades",
    ):
        p = dim_dir / f"{name}.parquet"
        if not p.exists():
            raise FileNotFoundError(f"Falta tabla dimensional {p}. Re-ejecute 'obscd-etl extract'.")
        dims[name] = pd.read_parquet(p)

    now = _now_iso()
    today = _today_iso()

    dp_path = _write_datapackage(root, d_dir, df)
    dim_counts = {k: len(v) for k, v in dims.items()}
    llms_path = _write_llms_txt(root, df, dim_counts)

    okf_dir = root / "okf"
    okf_dir.mkdir(parents=True, exist_ok=True)
    _build_leaf_concepts(okf_dir, df, dims, now)
    _build_references(okf_dir, dims, now)
    _build_tables_and_dataset(root, okf_dir, df, dims, now)

    (okf_dir / "index.md").write_text(
        f"""---
okf_version: "0.2"
---

# OBSCD E-Dossier — Paquete de Conocimiento OKF v0.2

Paquete autoexplicativo de datos abiertos sobre seguridad ciudadana en Bolivia ({len(dims["dim_cuadros"])} cuadros, {len(df):,} observaciones, {int(df["anio"].min())}–{int(df["anio"].max())}).

```mermaid
flowchart TD
  D["datasets/obscd_dossier.md"] --> T["tables/obscd_dossier.md + dim_*.md"]
  D --> R["references/joins & metrics & metodologia"]
  T --> C["concepts/columns/*.md"]
  T --> V["concepts/dimensions/*.md"]
  R --> V
```

## Datasets

* [E-Dossier de Seguridad Ciudadana (OBSCD)](datasets/obscd_dossier.md) - Dataset consolidado, contrato Frictionless y linaje criptográfico.

## Tablas (Esquema Estrella)

* [Tablas del Paquete](tables/) - `obscd_dossier`, `dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`.

## Conceptos y Taxonomías Cruzables

* [Conceptos del Paquete](concepts/) - Diccionarios completos de columnas y valores categóricos armonizados.

## Referencias Metodológicas y Cruces

* [Referencias y Guías SQL](references/) - Fuentes, notas al pie, fórmulas y recetas de cruce interno y externo.

## Registro de Cambios

* [Historial de Actualizaciones](log.md) - Bitácora cronológica del paquete OKF.
""",
        encoding="utf-8",
    )

    (okf_dir / "log.md").write_text(
        f"""# Directory Update Log

## {today}
* **Creation**: Generated OKF v0.2 bundle for OBSCD E-Dossier ({len(dims["dim_cuadros"])} tables, {len(df):,} observations) with semantic keys, star-schema dimensions, [datapackage.json](../datapackage.json), and [llms.txt](../llms.txt).
* **Normalization**: Harmonized 13 raw dimensions, unified municipal/capital keys (`BO-X:<MUNICIPIO>`), ISO 3166-2:BO/INE territory codes, ISO 3166-1 alpha-3 countries, and crime/demographic taxonomies.
""",
        encoding="utf-8",
    )

    return {
        "datapackage": str(dp_path),
        "llms_txt": str(llms_path),
        "okf_dir": str(okf_dir),
        "observations": len(df),
        "dimensions": dim_counts,
    }
