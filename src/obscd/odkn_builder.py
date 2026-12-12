"""ODKN v0.3/v0.4 (over OKF v0.3) bundle, Frictionless datapackage.json, and llms.txt generator for OBSCD."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

ODKN_DIR_NAME = "odkn"
OKF_VERSION = "0.3"
ODKN_SCHEMA_VERSION = "0.3"
GENERATED_ACTOR = "obscd-etl/0.4"
BASE_URI = "https://andres-chirinos.github.io/obscd/odkn/"
REPO_URL = "https://github.com/andres-chirinos/obscd"
REPO_RAW_BASE = "https://raw.githubusercontent.com/andres-chirinos/obscd/main"
REPO_BLOB_BASE = "https://github.com/andres-chirinos/obscd/blob/main"
OBSCD_PORTAL_URL = "https://obscd.mingobierno.gob.bo/node/350"

BOLIVIA_BBOX = [-69.64, -22.90, -57.45, -9.67]

DIM_NAMES = (
    "dim_cuadros",
    "dim_territorios",
    "dim_delitos",
    "dim_demografia",
    "dim_tiempo",
    "dim_unidades",
)

RELATION_INDEX_PREDICATES = ("dct:conformsTo", "skos:exactMatch", "skos:closeMatch")

_HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")


def sha256_bytes(data: bytes) -> str:
    """Return lowercase hexadecimal SHA-256 digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """Return lowercase hexadecimal SHA-256 digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _strip_ipi(text: str) -> str:
    """Remove invisible Unicode tags, BiDi overrides, zero-width chars, and HTML comments."""
    cleaned = _HTML_COMMENT_RE.sub("", text)
    out: list[str] = []
    for ch in cleaned:
        cp = ord(ch)
        if 0xE0000 <= cp <= 0xE007F:
            continue
        if (0x202A <= cp <= 0x202E) or (0x2066 <= cp <= 0x2069):
            continue
        if cp in (0x200B, 0x200C, 0x200D, 0xFEFF):
            continue
        out.append(ch)
    return "".join(out)


def _write_lf(path: Path, text: str) -> Path:
    """Write UTF-8 text normalized strictly to LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(normalized)
    return path


def _copy_csv_lf(src: Path, dst: Path) -> Path:
    """Copy a CSV file with UTF-8 BOM stripped and LF line endings normalized."""
    raw = src.read_text(encoding="utf-8-sig")
    return _write_lf(dst, _strip_ipi(raw))


def _write_json(path: Path, payload: Any) -> Path:
    """Write formatted JSON with LF line endings."""
    return _write_lf(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def _write_yaml(path: Path, payload: Any) -> Path:
    """Write YAML 1.2-compatible mapping with LF line endings."""
    text = yaml.safe_dump(
        payload,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=120,
    )
    return _write_lf(path, text)


def _render_frontmatter_doc(frontmatter: dict[str, Any], body: str) -> str:
    yaml_text = yaml.safe_dump(
        frontmatter,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=120,
    ).strip()
    clean_body = _strip_ipi(body).strip()
    return f"---\n{yaml_text}\n---\n\n{clean_body}\n"


def _sanitize_md_cell(value: Any) -> str:
    text = _strip_ipi(str(value))
    text = text.replace("\r", " ").replace("\n", " ").replace("|", "\\|")
    return text.strip()


def _sanitize_schema_cell(text: str) -> str:
    """Match odkn.domain.schema_markdown.sanitize_cell byte-for-byte."""
    s = _strip_ipi(text).replace("\r", " ").replace("\n", " ")
    s = s.replace("`", "'").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|")
    s = s.strip()
    while s.startswith("#"):
        s = s.lstrip("#").strip()
    return s


def _md_table(
    headers: list[str],
    rows: list[list[Any]],
    alignments: list[str] | None = None,
) -> str:
    aligns = alignments or [":---"] * len(headers)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ]
    for row in rows:
        escaped = [_sanitize_md_cell(cell) for cell in row]
        lines.append("| " + " | ".join(escaped) + " |")
    return "\n".join(lines)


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


def _dept_metrics_fields() -> list[dict[str, Any]]:
    return [
        {
            "name": "ambito_iso",
            "type": "string",
            "description": "Código territorial ISO 3166-2:BO (BO-H..BO-N) o nacional (BO).",
        },
        {
            "name": "departamento",
            "type": "string",
            "description": "Nombre del departamento o nivel nacional.",
        },
        {
            "name": "serie_id",
            "type": "string",
            "description": "Identificador canónico de la serie delictiva (ACS, apartados 03–11, feminicidio).",
        },
        {
            "name": "serie_nombre",
            "type": "string",
            "description": "Nombre legible de la serie delictiva.",
        },
        {
            "name": "v2019",
            "type": "integer",
            "description": "Denuncias registradas en la gestión 2019.",
        },
        {
            "name": "v2020",
            "type": "integer",
            "description": "Denuncias registradas en la gestión 2020.",
        },
        {
            "name": "v2021",
            "type": "integer",
            "description": "Denuncias registradas en la gestión 2021.",
        },
        {
            "name": "v2022",
            "type": "integer",
            "description": "Denuncias registradas en la gestión 2022.",
        },
        {
            "name": "v2023",
            "type": "integer",
            "description": "Denuncias registradas en la gestión 2023.",
        },
        {
            "name": "v2024",
            "type": "integer",
            "description": "Denuncias registradas en la gestión 2024.",
        },
        {
            "name": "v2025p",
            "type": "integer",
            "description": "Denuncias preliminares registradas en la gestión 2025(p).",
        },
        {
            "name": "acumulado_2019_2025p",
            "type": "integer",
            "description": "Suma acumulada de denuncias 2019–2025(p).",
        },
        {
            "name": "share_nac_2019_pct",
            "type": "number",
            "description": "Participación porcentual en el total nacional en 2019.",
        },
        {
            "name": "share_nac_2024_pct",
            "type": "number",
            "description": "Participación porcentual en el total nacional en 2024.",
        },
        {
            "name": "share_nac_2025p_pct",
            "type": "number",
            "description": "Participación porcentual en el total nacional en 2025(p).",
        },
        {
            "name": "delta_share_2019_2025p_pp",
            "type": "number",
            "description": "Cambio en puntos porcentuales de la participación nacional entre 2019 y 2025(p).",
        },
        {
            "name": "var_2019_2024_pct",
            "type": "number",
            "description": "Variación porcentual acumulada 2019–2024.",
        },
        {
            "name": "var_2019_2025p_pct",
            "type": "number",
            "description": "Variación porcentual acumulada 2019–2025(p).",
        },
        {
            "name": "yoy_2024_2025p_pct",
            "type": "number",
            "description": "Variación interanual porcentual 2024–2025(p).",
        },
        {
            "name": "rebote_2020_2025p_pct",
            "type": "number",
            "description": "Variación porcentual post-pandemia entre 2020 y 2025(p).",
        },
        {
            "name": "cagr_2019_2024_pct",
            "type": "number",
            "description": "Tasa de crecimiento anual compuesta (CAGR) 2019–2024 en porcentaje.",
        },
        {
            "name": "cagr_2019_2025p_pct",
            "type": "number",
            "description": "Tasa de crecimiento anual compuesta (CAGR) 2019–2025(p) en porcentaje.",
        },
        {
            "name": "theil_sen_anual",
            "type": "number",
            "description": "Pendiente robusta no paramétrica de Theil-Sen (denuncias/año).",
        },
        {
            "name": "mann_kendall_tau",
            "type": "number",
            "description": "Estadístico tau de Mann-Kendall para tendencia monótona.",
        },
        {
            "name": "mann_kendall_p",
            "type": "number",
            "description": "Valor p bilateral de la prueba de tendencia de Mann-Kendall.",
        },
        {
            "name": "tendencia_mk",
            "type": "string",
            "description": "Clasificación cualitativa de tendencia Mann-Kendall.",
        },
        {
            "name": "lq_2024",
            "type": "number",
            "description": "Cociente de localización (Location Quotient) delictivo departamental en 2024.",
        },
        {
            "name": "lq_2025p",
            "type": "number",
            "description": "Cociente de localización (Location Quotient) delictivo departamental en 2025(p).",
        },
        {
            "name": "tasa_100k_2019",
            "type": "number",
            "description": "Tasa de denuncias por 100.000 habitantes en 2019.",
        },
        {
            "name": "tasa_100k_2024",
            "type": "number",
            "description": "Tasa de denuncias por 100.000 habitantes en 2024.",
        },
        {
            "name": "tasa_100k_2025p",
            "type": "number",
            "description": "Tasa de denuncias por 100.000 habitantes en 2025(p).",
        },
        {
            "name": "tasa_100k_fuente",
            "type": "string",
            "description": "Origen de la tasa poblacional (oficial o derivada).",
        },
        {
            "name": "prom_diario_2024",
            "type": "number",
            "description": "Promedio diario de denuncias en 2024.",
        },
        {
            "name": "prom_diario_2025p",
            "type": "number",
            "description": "Promedio diario de denuncias en 2025(p).",
        },
        {
            "name": "densidad_territorial_2024",
            "type": "number",
            "description": "Densidad territorial de denuncias en 2024.",
        },
        {
            "name": "densidad_territorial_2025p",
            "type": "number",
            "description": "Densidad territorial de denuncias en 2025(p).",
        },
        {
            "name": "densidad_unidad",
            "type": "string",
            "description": "Unidad de densidad territorial (tasa_100_km2 o tasa_1000_km2).",
        },
    ]


def _muni_metrics_fields() -> list[dict[str, Any]]:
    return [
        {
            "name": "departamento_iso",
            "type": "string",
            "description": "Código ISO 3166-2:BO del departamento.",
        },
        {"name": "departamento", "type": "string", "description": "Nombre del departamento."},
        {
            "name": "municipio_id",
            "type": "string",
            "description": "Clave municipal canónica (BO-X:<MUNICIPIO>).",
        },
        {
            "name": "municipio",
            "type": "string",
            "description": "Nombre normalizado del municipio o categoría residual.",
        },
        {
            "name": "es_capital_o_el_alto",
            "type": "boolean",
            "description": "Indica si el municipio es una de las 9 capitales departamentales o El Alto.",
        },
        {
            "name": "es_resto_municipios",
            "type": "boolean",
            "description": "Indica si la fila corresponde a la categoría agregada Resto de municipios.",
        },
        {
            "name": "apartado_id",
            "type": "string",
            "description": "Slug del apartado temático analizado.",
        },
        {"name": "apartado", "type": "string", "description": "Título del apartado temático."},
        {
            "name": "fuente_cuadro",
            "type": "string",
            "description": "Código del cuadro OBSCD municipal de origen.",
        },
        {
            "name": "flag_bo_h_propiedad_na",
            "type": "boolean",
            "description": "Bandera metodológica para la disponibilidad de delitos contra la propiedad en Chuquisaca (BO-H).",
        },
        {"name": "v2019", "type": "integer", "description": "Denuncias registradas en 2019."},
        {"name": "v2020", "type": "integer", "description": "Denuncias registradas en 2020."},
        {"name": "v2021", "type": "integer", "description": "Denuncias registradas en 2021."},
        {"name": "v2022", "type": "integer", "description": "Denuncias registradas en 2022."},
        {"name": "v2023", "type": "integer", "description": "Denuncias registradas en 2023."},
        {"name": "v2024", "type": "integer", "description": "Denuncias registradas en 2024."},
        {
            "name": "v2025p",
            "type": "integer",
            "description": "Denuncias preliminares registradas en 2025(p).",
        },
        {
            "name": "acumulado_2019_2025p",
            "type": "integer",
            "description": "Suma acumulada de denuncias 2019–2025(p).",
        },
        {
            "name": "share_depto_2019_pct",
            "type": "number",
            "description": "Participación porcentual en el total departamental en 2019.",
        },
        {
            "name": "share_depto_2024_pct",
            "type": "number",
            "description": "Participación porcentual en el total departamental en 2024.",
        },
        {
            "name": "share_depto_2025p_pct",
            "type": "number",
            "description": "Participación porcentual en el total departamental en 2025(p).",
        },
        {
            "name": "var_2019_2024_pct",
            "type": "number",
            "description": "Variación porcentual acumulada 2019–2024.",
        },
        {
            "name": "var_2019_2025p_pct",
            "type": "number",
            "description": "Variación porcentual acumulada 2019–2025(p).",
        },
        {
            "name": "yoy_2024_2025p_pct",
            "type": "number",
            "description": "Variación interanual porcentual 2024–2025(p).",
        },
        {
            "name": "rebote_2020_2025p_pct",
            "type": "number",
            "description": "Variación porcentual post-pandemia 2020–2025(p).",
        },
        {
            "name": "cagr_2019_2024_pct",
            "type": "number",
            "description": "Tasa de crecimiento anual compuesta (CAGR) 2019–2024 en porcentaje.",
        },
        {
            "name": "cagr_2019_2025p_pct",
            "type": "number",
            "description": "Tasa de crecimiento anual compuesta (CAGR) 2019–2025(p) en porcentaje.",
        },
        {
            "name": "theil_sen_anual",
            "type": "number",
            "description": "Pendiente robusta no paramétrica de Theil-Sen (denuncias/año).",
        },
        {
            "name": "mann_kendall_tau",
            "type": "number",
            "description": "Estadístico tau de Mann-Kendall para tendencia monótona.",
        },
        {
            "name": "mann_kendall_p",
            "type": "number",
            "description": "Valor p bilateral de la prueba de Mann-Kendall.",
        },
    ]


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


def _write_root_datapackage(project_root: Path, data_dir: Path, df: pd.DataFrame) -> Path:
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

    for dim_name in DIM_NAMES:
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
            "Lucha Contra las Drogas (OBSCD), des-pivotado con unpivotr y armonizado bajo ODKN v0.3/v0.4 (OKF v0.3)."
        ),
        "version": "1.1.0",
        "keywords": [
            "bolivia",
            "seguridad-ciudadana",
            "obscd",
            "delitos",
            "violencia-familiar",
            "feminicidio",
            "unpivotr",
            "odkn",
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
    return _write_json(dp_path, pkg)


def _write_llms_txt(
    project_root: Path,
    df: pd.DataFrame,
    dim_counts: dict[str, int],
    derived_datasets: list[str],
) -> Path:
    n_obs = len(df)
    n_cuadros = int(df["cuadro"].nunique()) if not df.empty else 0
    min_y = int(df["anio"].min()) if not df.empty else 2019
    max_y = int(df["anio"].max()) if not df.empty else 2025

    derived_lines: list[str] = []
    if "metricas_departamentales" in derived_datasets:
        derived_lines.append(
            "- [Métricas Departamentales Resumen](odkn/datasets/metricas_departamentales.md): Indicadores departamentales y nacionales derivados (110 series, tasas por 100k hab., CAGR, Theil-Sen, Mann-Kendall y cociente de localización)."
        )
    if "metricas_municipales" in derived_datasets:
        derived_lines.append(
            "- [Métricas Municipales Completas](odkn/datasets/metricas_municipales.md): Series municipales 2019–2025(p), participación departamental y pruebas de tendencia no paramétricas."
        )
    derived_block = ("\n" + "\n".join(derived_lines)) if derived_lines else ""

    text = f"""# OBSCD E-Dossier de Seguridad Ciudadana (Bolivia)
> Catálogo documental y semántico Open Data Knowledge Network (ODKN v0.3/v0.4 sobre OKF v0.3) del E-Dossier Estadístico del Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas ({n_cuadros} cuadros, {n_obs:,} observaciones, {min_y}–{max_y}).

Este archivo expone el punto de entrada `llms.txt` hacia el bundle estructurado `odkn/` y el contrato tabular `datapackage.json`.

## Punto de Entrada ODKN y Contratos
- [Índice del Bundle ODKN](odkn/index.md): Configuración raíz `okf_version: "0.3"` + `x-odkn` (`base_uri`, `prefixes`, `type_map`, `tlp_ceiling: TLP:CLEAR`) y mapa completo del grafo de conocimiento.
- [Registro de Curación](odkn/log.md): Historial cronológico de la migración ODKN v0.3/v0.4, métricas subnacionales y extracción biyectiva inicial.
- [Manifiesto de Descubrimiento ODKN](odkn/.odkn/manifest.json): Índice verificable con descriptores de acceso (Capa 2) y políticas de gobernanza (Capa 3) + política ODRL JSON-LD.
- [Contrato Frictionless Data Package (raíz)](datapackage.json): Esquema tipado, claves foráneas, tamaños y sumas SHA-256 de los 14 archivos Parquet y CSV en `data/processed/`.

## Datasets (`odkn/datasets/`)
- [Índice de Datasets](odkn/datasets/index.md): Contratos Frictionless v2.0 (`datapackage.yaml`, `*.schema.json`) y ODCS v3.2.0 (`obscd_dossier.odcs.yaml`).
- [E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)](odkn/datasets/obscd_dossier.md): Tabla central consolidada de denuncias, tasas e indicadores ({n_obs:,} observaciones, {min_y}–{max_y}) con distribuciones Parquet/CSV y linaje criptográfico.{derived_block}

## Clasificaciones y Dimensiones Controladas (`odkn/classifications/`)
- [Índice de Clasificaciones](odkn/classifications/index.md): 6 tablas dimensionales CSV normalizadas con contratos Table Schema v2.0.
- [dim_cuadros](odkn/classifications/dim_cuadros.md): Catálogo maestro de los {dim_counts.get("dim_cuadros", 0)} cuadros/gráficos OBSCD con títulos, fuentes y notas al pie.
- [dim_territorios](odkn/classifications/dim_territorios.md): Maestro geográfico armonizado ({dim_counts.get("dim_territorios", 0)} territorios: países ISO 3166-1, departamentos ISO 3166-2:BO/INE y municipios).
- [dim_delitos](odkn/classifications/dim_delitos.md): Taxonomía normalizada de delitos, grupos penales y tipos de violencia ({dim_counts.get("dim_delitos", 0)} conceptos).
- [dim_demografia](odkn/classifications/dim_demografia.md): Catálogo de sexo (ISO 5218), grupos etarios, temperancia y relación víctima-agresor ({dim_counts.get("dim_demografia", 0)} conceptos).
- [dim_tiempo](odkn/classifications/dim_tiempo.md): Calendario de meses y franjas horarias por día de la semana ({dim_counts.get("dim_tiempo", 0)} conceptos).
- [dim_unidades](odkn/classifications/dim_unidades.md): Unidades de medida, tasas y densidades con anclajes QUDT ({dim_counts.get("dim_unidades", 0)} unidades).

## Variables Contract-First, Conceptos, Métricas, Cómputos y Reglas
- [Índice de Variables y Schema Index](odkn/variables/index.md): 11 variables enlazadas al contrato físico (`#obscd_dossier/<campo>`) y tabla GFM `## Schema Index`.
- [Conceptos Semánticos SKOS](odkn/concepts/index.md): 10 conceptos de dominio, taxonomías territoriales/delictivas/demográficas/temporales y semántica de columnas.
- [Métricas e Indicadores](odkn/metrics/index.md): Fórmulas operativas de `denuncias_absolutas` y `tasas_e_indicadores`.
- [Cómputos Atestiguables (DuckDB SQL)](odkn/computations/index.md): 4 consultas reproducibles (`cruce_nacional_departamental`, `cruce_victima_sindicado`, `cruce_delitos_indicadores`, `cruce_externo_bolivia`).
- [Reglas Normativas](odkn/rules/index.md): Reglas `no_doble_conteo`, `datos_preliminares_2025` y `alcance_fuentes_unodc`.
- [Referencias Metodológicas e Informes](odkn/references/index.md): Notas al pie de las 556 fuentes Excel, informes analíticos y bibliografía verificada.
"""
    return _write_lf(project_root / "llms.txt", text)


def _lineage_script_entry(
    project_root: Path,
    rel_script: str,
    *,
    engine: str,
    job: str,
    title: str,
) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "relation": "prov:wasGeneratedBy",
        "ref": f"{REPO_RAW_BASE}/{rel_script}",
        "engine": engine,
        "job": job,
        "repository": REPO_URL,
        "title": title,
    }
    local_file = project_root / rel_script
    if local_file.is_file():
        entry["sha256"] = sha256_file(local_file)
    return entry


def _odcs_property(field: dict[str, Any]) -> dict[str, Any]:
    ftype = str(field["type"])
    phys_map = {
        "string": "VARCHAR",
        "integer": "BIGINT",
        "number": "DOUBLE",
        "boolean": "BOOLEAN",
        "date": "DATE",
    }
    prop: dict[str, Any] = {
        "name": field["name"],
        "logicalType": ftype,
        "physicalType": phys_map.get(ftype, "VARCHAR"),
        "required": field["name"]
        in {
            "id",
            "cuadro",
            "anio",
            "fecha",
            "es_total",
            "preliminar",
            "nivel",
            "excel_row",
            "excel_col",
        },
        "description": field["description"],
    }
    if field.get("format"):
        prop["logicalTypeOptions"] = {"format": field["format"]}
    return prop


def _build_datasets(
    project_root: Path,
    data_dir: Path,
    reports_dir: Path,
    odkn_dir: Path,
    df: pd.DataFrame,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> tuple[list[str], dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    """Generate odkn/datasets/* contracts, schemas, docs, and return access/policy metadata."""
    datasets_dir = odkn_dir / "datasets"
    datasets_dir.mkdir(parents=True, exist_ok=True)
    processed_dir = data_dir / "processed"

    fact_fields = _fact_schema_fields()
    fact_schema = {
        "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
        "fields": fact_fields,
        "foreignKeys": [
            {"fields": "cuadro", "reference": {"resource": "dim_cuadros", "fields": "cuadro"}},
            {
                "fields": "unidad_id",
                "reference": {"resource": "dim_unidades", "fields": "unidad_id"},
            },
        ],
    }
    fact_schema_path = _write_json(datasets_dir / "obscd_dossier.schema.json", fact_schema)

    odcs_doc = {
        "apiVersion": "v3.2.0",
        "kind": "DataContract",
        "id": "obscd-dossier-v1",
        "name": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
        "version": "1.1.0",
        "status": "active",
        "domain": "seguridad-ciudadana",
        "dataProduct": "obscd-e-dossier",
        "schema": [
            {
                "name": "obscd_dossier",
                "physicalType": "parquet",
                "description": (
                    "Tabla de hechos normalizada con denuncias, tasas, densidades e indicadores "
                    "del E-Dossier OBSCD (2019–2025p) y trazabilidad biyectiva de celdas Excel."
                ),
                "properties": [_odcs_property(f) for f in fact_fields],
            }
        ],
        "slaProperties": [
            {
                "property": "freshness",
                "value": "P1Y",
                "unit": "ISO8601",
            }
        ],
    }
    fact_odcs_path = _write_yaml(datasets_dir / "obscd_dossier.odcs.yaml", odcs_doc)

    dp_resources: list[dict[str, Any]] = [
        {
            "name": "obscd_dossier",
            "path": f"{REPO_RAW_BASE}/data/processed/obscd_dossier.parquet",
            "format": "parquet",
            "mediatype": "application/vnd.apache.parquet",
            "schema": "obscd_dossier.schema.json",
        }
    ]

    derived_datasets: list[str] = []
    resource_fields_map: dict[str, list[dict[str, Any]]] = {"obscd_dossier": fact_fields}
    dataset_sidecar_specs: dict[str, dict[str, Any]] = {}

    dept_src = reports_dir / "metricas_departamentales_resumen.csv"
    muni_src = reports_dir / "metricas_municipales_completas.csv"

    dept_csv_path: Path | None = None
    dept_schema_path: Path | None = None
    dept_rows_count = 0
    if dept_src.is_file():
        dept_csv_path = _copy_csv_lf(
            dept_src, datasets_dir / "metricas_departamentales_resumen.csv"
        )
        dept_rows_count = len(pd.read_csv(dept_csv_path))
        dept_fields = _dept_metrics_fields()
        dept_schema_path = _write_json(
            datasets_dir / "metricas_departamentales_resumen.schema.json",
            {
                "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
                "fields": dept_fields,
                "primaryKey": ["ambito_iso", "serie_id"],
            },
        )
        dp_resources.append(
            {
                "name": "metricas_departamentales_resumen",
                "path": "metricas_departamentales_resumen.csv",
                "format": "csv",
                "mediatype": "text/csv",
                "schema": "metricas_departamentales_resumen.schema.json",
            }
        )
        resource_fields_map["metricas_departamentales_resumen"] = dept_fields
        derived_datasets.append("metricas_departamentales")

    muni_csv_path: Path | None = None
    muni_schema_path: Path | None = None
    muni_rows_count = 0
    if muni_src.is_file():
        muni_csv_path = _copy_csv_lf(muni_src, datasets_dir / "metricas_municipales_completas.csv")
        muni_rows_count = len(pd.read_csv(muni_csv_path))
        muni_fields = _muni_metrics_fields()
        muni_schema_path = _write_json(
            datasets_dir / "metricas_municipales_completas.schema.json",
            {
                "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
                "fields": muni_fields,
                "primaryKey": ["departamento_iso", "municipio_id", "apartado_id"],
            },
        )
        dp_resources.append(
            {
                "name": "metricas_municipales_completas",
                "path": "metricas_municipales_completas.csv",
                "format": "csv",
                "mediatype": "text/csv",
                "schema": "metricas_municipales_completas.schema.json",
            }
        )
        resource_fields_map["metricas_municipales_completas"] = muni_fields
        derived_datasets.append("metricas_municipales")

    dp_yaml = {
        "name": "obscd-e-dossier-datasets",
        "title": "Datasets del E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
        "version": "1.1.0",
        "licenses": [{"name": "CC-BY-4.0"}],
        "resources": dp_resources,
    }
    dp_yaml_path = _write_yaml(datasets_dir / "datapackage.yaml", dp_yaml)
    dp_yaml_sha = sha256_file(dp_yaml_path)

    min_y = int(df["anio"].min()) if not df.empty else 2019
    max_y = int(df["anio"].max()) if not df.empty else 2025
    n_cuadros = len(dims["dim_cuadros"])

    parquet_local = processed_dir / "obscd_dossier.parquet"
    csv_local = processed_dir / "obscd_dossier.csv"
    parquet_ref = f"{REPO_RAW_BASE}/data/processed/obscd_dossier.parquet"
    csv_ref = f"{REPO_RAW_BASE}/data/processed/obscd_dossier.csv"

    distributions: list[dict[str, Any]] = [
        {
            "ref": parquet_ref,
            "sha256": sha256_file(parquet_local),
            "byte_size": parquet_local.stat().st_size,
            "media_type": "application/vnd.apache.parquet",
            "format": "parquet",
            "title": "Tabla de hechos consolidada obscd_dossier (Parquet)",
        }
    ]
    access_resources: list[dict[str, Any]] = [
        {
            "id": "obscd-dossier-parquet-l0",
            "access_kind": "tabular-descriptor",
            "distribution_ref": parquet_ref,
            "contract_ref": "datasets/obscd_dossier.odcs.yaml",
            "connector_id": "duckdb-tabular",
            "max_bytes_hint": max(parquet_local.stat().st_size * 2, 2_097_152),
        }
    ]
    if csv_local.is_file():
        distributions.append(
            {
                "ref": csv_ref,
                "sha256": sha256_file(csv_local),
                "byte_size": csv_local.stat().st_size,
                "media_type": "text/csv",
                "format": "csv",
                "title": "Tabla de hechos consolidada obscd_dossier (CSV)",
            }
        )
        access_resources.append(
            {
                "id": "obscd-dossier-csv-l0",
                "access_kind": "tabular-descriptor",
                "distribution_ref": csv_ref,
                "contract_ref": "datasets/obscd_dossier.schema.json",
                "connector_id": "duckdb-tabular",
                "max_bytes_hint": max(csv_local.stat().st_size * 2, 52_428_800),
            }
        )

    dataset_sidecar_specs["datasets/obscd_dossier"] = {
        "resources": access_resources,
        "include_odrl": True,
        "odrl_target": parquet_ref,
    }

    obscd_fm: dict[str, Any] = {
        "type": "Dataset",
        "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
        "description": (
            f"Conjunto estadístico integral del Ministerio de Gobierno / OBSCD ({n_cuadros} cuadros, "
            f"{len(df):,} observaciones, {min_y}–{max_y}) des-pivotado con unpivotr y armonizado bajo ODKN v0.3/v0.4."
        ),
        "resource": OBSCD_PORTAL_URL,
        "tags": ["seguridad-ciudadana", "bolivia", "obscd", "delitos", "violencia", "TLP:CLEAR"],
        "status": "stable",
        "generated": {"by": GENERATED_ACTOR, "at": now},
        "sources": [
            {
                "id": "obscd-node-350",
                "resource": OBSCD_PORTAL_URL,
                "title": "E-Dossier de Seguridad Ciudadana — OBSCD",
            },
            {
                "id": "contrato-dp",
                "resource": "/datasets/datapackage.yaml",
                "title": "Paquete Frictionless v2.0 de datasets OBSCD",
            },
            {
                "id": "contrato-odcs",
                "resource": "/datasets/obscd_dossier.odcs.yaml",
                "title": "Contrato ODCS v3.2.0 de obscd_dossier",
            },
        ],
        "x-odkn": {
            "labels": {
                "pref_label": {
                    "es": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                    "en": "Bolivia Citizen Security E-Dossier (OBSCD)",
                },
                "alt_label": {
                    "es": [
                        "OBSCD E-Dossier",
                        "Estadísticas de Seguridad Ciudadana de Bolivia",
                        "Denuncias Policía Boliviana 2019–2025",
                    ],
                    "en": ["OBSCD Bolivia Crime Statistics"],
                },
            },
            "coverage": {
                "temporal": {
                    "start": f"{min_y}-01-01",
                    "end": f"{max_y}-12-31",
                    "accrual_periodicity": "P1Y",
                },
                "spatial_bbox": BOLIVIA_BBOX,
            },
            "metadata": [
                {
                    "path": "/datasets/datapackage.yaml",
                    "sha256": dp_yaml_sha,
                    "standard": "datapackage/2.0",
                    "format": "yaml",
                    "license": "CC-BY-4.0",
                    "publisher": {
                        "name": "Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)",
                        "ref": OBSCD_PORTAL_URL,
                    },
                }
            ],
            "contracts": [
                {
                    "path": "/datasets/obscd_dossier.schema.json",
                    "sha256": sha256_file(fact_schema_path),
                    "standard": "tableschema/2.0",
                    "format": "json",
                    "title": "Table Schema v2.0 de obscd_dossier (39 campos)",
                },
                {
                    "path": "/datasets/obscd_dossier.odcs.yaml",
                    "sha256": sha256_file(fact_odcs_path),
                    "standard": "odcs/3.2.0",
                    "format": "yaml",
                    "title": "Data Contract ODCS v3.2.0 de obscd_dossier",
                },
            ],
            "distributions": distributions,
            "lineage": [
                {
                    "relation": "prov:wasDerivedFrom",
                    "ref": OBSCD_PORTAL_URL,
                    "title": "Portal oficial OBSCD — Libros Excel del E-Dossier",
                },
                _lineage_script_entry(
                    project_root,
                    "src/obscd/extractor.py",
                    engine="python/unpivotr",
                    job="obscd-etl extract",
                    title="Extractor biyectivo unpivotr (src/obscd/extractor.py)",
                ),
                _lineage_script_entry(
                    project_root,
                    "src/obscd/semantics.py",
                    engine="python/pandas",
                    job="obscd-etl semantics",
                    title="Normalizador semántico y generador de dimensiones (src/obscd/semantics.py)",
                ),
            ],
            "relations": [
                {"predicate": "dct:spatial", "ref": "wd:Q750"},
                {"predicate": "dcat:theme", "ref": "wd:Q83267"},
                {"predicate": "skos:relatedMatch", "ref": "schema:GovernmentData"},
                {"predicate": "skos:related", "path": "/concepts/seguridad_ciudadana.md"},
            ],
        },
    }

    obscd_body = f"""# E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)

## Descripción y Alcance

Este conjunto de datos consolida los **{n_cuadros} cuadros estadísticos oficiales** publicados por el **Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)**[^obscd-node-350] en una tabla de hechos normalizada (*tidy data*) de **{len(df):,} observaciones × 39 columnas** ({min_y}–{max_y}). Cubre 13 apartados temáticos: comparativo internacional (UNODC), delitos de alta connotación social, violencia familiar, delitos contra la vida, libertad sexual, trata y tráfico, propiedad, armas de fuego, avasallamientos, infraestructura/personal policial e indicadores poblacionales y territoriales.

## Contratos Físicos y Arquitectura Contract-First

El esquema físico completo (39 campos, tipos, restricciones y claves foráneas) reside en los contratos locales [datapackage.yaml](datapackage.yaml)[^contrato-dp], [obscd_dossier.schema.json](obscd_dossier.schema.json) y [obscd_dossier.odcs.yaml](obscd_dossier.odcs.yaml)[^contrato-odcs]. La semántica detallada por columna se mantiene sin duplicación en [Variables y Schema Index](../variables/index.md) y en las 6 clasificaciones controladas de [Clasificaciones](../classifications/index.md).

## Metodología, Linaje y Reglas de Uso

- **Extracción biyectiva (`unpivotr`):** Las {n_cuadros} hojas Excel originales fueron des-pivotadas preservando las coordenadas base-1 (`excel_row`, `excel_col`) y auditadas con `verify_invertibility()` (100% de cobertura sobre celdas no triviales). Véase [Trazabilidad Excel](../concepts/trazabilidad_excel.md).
- **Regla anti-doble-conteo:** Filtre siempre `es_total = FALSE`, seleccione un único `nivel` en tablas jerárquicas bivariadas y no mezcle distintos `sujeto_estadistico` ni `unidad_id`. Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).
- **Cifras preliminares y proyecciones INE:** La gestión 2025 lleva `preliminar = TRUE` y las tasas a partir de 2024 emplean proyecciones INE REV 2025. Véase [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Alcance Fuentes UNODC](../rules/alcance_fuentes_unodc.md).

## Ejemplo de Consulta (DuckDB / Python)

```python
import pandas as pd

df = pd.read_parquet("data/processed/obscd_dossier.parquet")
resumen = df[(df["cuadro"] == "2.1.1") & (~df["es_total"])].pivot(
    index="categoria_hoja_normalizada", columns="anio", values="valor"
)
print(resumen)
```

## Recursos Relacionados en el Grafo ODKN

- [Clasificaciones Controladas (dim_*)](../classifications/index.md)
- [Variables y Schema Index](../variables/index.md)
- [Conceptos Semánticos](../concepts/index.md)
- [Métricas e Indicadores](../metrics/index.md)
- [Cómputos Atestiguables (DuckDB SQL)](../computations/index.md)
- [Metodología, Fuentes y Notas al Pie](../references/metodologia_fuentes.md)

[^obscd-node-350]: Portal oficial del E-Dossier de Seguridad Ciudadana — OBSCD.
[^contrato-dp]: Descriptor Frictionless Data Package v2.0 local (`datasets/datapackage.yaml`).
[^contrato-odcs]: Contrato de datos ODCS v3.2.0 (`datasets/obscd_dossier.odcs.yaml`).
"""
    _write_lf(datasets_dir / "obscd_dossier.md", _render_frontmatter_doc(obscd_fm, obscd_body))

    if dept_csv_path is not None and dept_schema_path is not None:
        dept_sha = sha256_file(dept_csv_path)
        dept_schema_sha = sha256_file(dept_schema_path)
        dept_fm: dict[str, Any] = {
            "type": "Dataset",
            "title": "Métricas Departamentales Resumen de Seguridad Ciudadana (2019–2025p)",
            "description": (
                f"Tabla analítica derivada ({dept_rows_count} series × 37 columnas) con tasas por 100k hab., "
                "variaciones, CAGR, tendencias Theil-Sen/Mann-Kendall y cociente de localización para Bolivia y sus 9 departamentos."
            ),
            "resource": "/datasets/metricas_departamentales_resumen.csv",
            "tags": [
                "seguridad-ciudadana",
                "bolivia",
                "departamentos",
                "indicadores",
                "tendencias",
                "TLP:CLEAR",
            ],
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "sources": [
                {
                    "id": "src-dossier",
                    "resource": "/datasets/obscd_dossier.md",
                    "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                },
                {
                    "id": "src-dp",
                    "resource": "/datasets/datapackage.yaml",
                    "title": "Paquete Frictionless v2.0 de datasets OBSCD",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Métricas Departamentales Resumen OBSCD (2019–2025p)",
                        "en": "OBSCD Departmental Summary Metrics (2019–2025p)",
                    },
                    "alt_label": {
                        "es": [
                            "Panel Departamental OBSCD",
                            "Tendencias Departamentales de Seguridad Ciudadana",
                        ]
                    },
                },
                "coverage": {
                    "temporal": {
                        "start": f"{min_y}-01-01",
                        "end": f"{max_y}-12-31",
                        "accrual_periodicity": "P1Y",
                    },
                    "spatial_bbox": BOLIVIA_BBOX,
                },
                "metadata": [
                    {
                        "path": "/datasets/datapackage.yaml",
                        "sha256": dp_yaml_sha,
                        "standard": "datapackage/2.0",
                        "format": "yaml",
                    }
                ],
                "contracts": [
                    {
                        "path": "/datasets/metricas_departamentales_resumen.schema.json",
                        "sha256": dept_schema_sha,
                        "standard": "tableschema/2.0",
                        "format": "json",
                    }
                ],
                "distributions": [
                    {
                        "path": "/datasets/metricas_departamentales_resumen.csv",
                        "sha256": dept_sha,
                        "byte_size": dept_csv_path.stat().st_size,
                        "media_type": "text/csv",
                        "format": "csv",
                        "title": "Métricas departamentales resumen (CSV)",
                    }
                ],
                "lineage": [
                    {
                        "relation": "prov:wasDerivedFrom",
                        "path": "/datasets/obscd_dossier.md",
                        "title": "Tabla de hechos consolidada obscd_dossier",
                    },
                    _lineage_script_entry(
                        project_root,
                        "analysis/compute_dept_metrics.py",
                        engine="python/stdlib",
                        job="compute_dept_metrics",
                        title="Cálculo reproducible de métricas departamentales",
                    ),
                ],
                "relations": [
                    {"predicate": "dct:spatial", "ref": "wd:Q750"},
                    {"predicate": "dcat:theme", "ref": "wd:Q83267"},
                    {"predicate": "skos:related", "path": "/classifications/dim_territorios.md"},
                    {"predicate": "skos:related", "path": "/metrics/tasas_e_indicadores.md"},
                ],
            },
        }
        dept_body = f"""# Métricas Departamentales Resumen de Seguridad Ciudadana (2019–2025p)

## Descripción Analítica

Dataset analítico derivado de [E-Dossier OBSCD](obscd_dossier.md)[^src-dossier] con **{dept_rows_count} filas × 37 columnas** que sintetiza 11 series delictivas (Alta Connotación Social, apartados 03–11 y Feminicidio) para el agregado nacional (`BO`) y los 9 departamentos de Bolivia (`BO-B` a `BO-T`).

Incluye volúmenes anuales `2019–2025(p)`, participaciones nacionales, tasas por 100.000 habitantes, promedios diarios, densidades territoriales, variaciones acumuladas e interanuales, tasa de crecimiento anual compuesta (CAGR), pendiente robusta de Theil-Sen, prueba de tendencia de Mann-Kendall y cociente de localización (LQ).

## Contrato y Gobernanza

- **Contrato físico:** [metricas_departamentales_resumen.schema.json](metricas_departamentales_resumen.schema.json) y [datapackage.yaml](datapackage.yaml)[^src-dp].
- **Reglas aplicables:** [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Regla de No Doble Conteo](../rules/no_doble_conteo.md).
- **Informe asociado:** [Informes y Estudios Comparados](../references/informes_y_estudios.md).

[^src-dossier]: Dataset base `obscd_dossier` del E-Dossier OBSCD.
[^src-dp]: Paquete Frictionless v2.0 local (`datasets/datapackage.yaml`).
"""
        _write_lf(
            datasets_dir / "metricas_departamentales.md",
            _render_frontmatter_doc(dept_fm, dept_body),
        )
        dataset_sidecar_specs["datasets/metricas_departamentales"] = {
            "resources": [
                {
                    "id": "metricas-dept-csv-l0",
                    "access_kind": "tabular-descriptor",
                    "distribution_ref": "datasets/metricas_departamentales_resumen.csv",
                    "contract_ref": "datasets/metricas_departamentales_resumen.schema.json",
                    "connector_id": "duckdb-tabular",
                    "max_bytes_hint": max(dept_csv_path.stat().st_size * 4, 1_048_576),
                }
            ],
            "include_odrl": False,
        }

    if muni_csv_path is not None and muni_schema_path is not None:
        muni_sha = sha256_file(muni_csv_path)
        muni_schema_sha = sha256_file(muni_schema_path)
        muni_fm: dict[str, Any] = {
            "type": "Dataset",
            "title": "Métricas Municipales Completas de Seguridad Ciudadana (2019–2025p)",
            "description": (
                f"Tabla analítica municipal derivada ({muni_rows_count} series × 30 columnas) con denuncias 2019–2025(p), "
                "participación departamental, variaciones, CAGR y tendencias Theil-Sen/Mann-Kendall."
            ),
            "resource": "/datasets/metricas_municipales_completas.csv",
            "tags": [
                "seguridad-ciudadana",
                "bolivia",
                "municipios",
                "concentracion-espacial",
                "indicadores",
                "TLP:CLEAR",
            ],
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "sources": [
                {
                    "id": "src-dossier",
                    "resource": "/datasets/obscd_dossier.md",
                    "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                },
                {
                    "id": "src-dp",
                    "resource": "/datasets/datapackage.yaml",
                    "title": "Paquete Frictionless v2.0 de datasets OBSCD",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Métricas Municipales Completas OBSCD (2019–2025p)",
                        "en": "OBSCD Complete Municipal Metrics (2019–2025p)",
                    },
                    "alt_label": {
                        "es": ["Panel Municipal OBSCD", "Concentración Espacial Municipal Bolivia"]
                    },
                },
                "coverage": {
                    "temporal": {
                        "start": f"{min_y}-01-01",
                        "end": f"{max_y}-12-31",
                        "accrual_periodicity": "P1Y",
                    },
                    "spatial_bbox": BOLIVIA_BBOX,
                },
                "metadata": [
                    {
                        "path": "/datasets/datapackage.yaml",
                        "sha256": dp_yaml_sha,
                        "standard": "datapackage/2.0",
                        "format": "yaml",
                    }
                ],
                "contracts": [
                    {
                        "path": "/datasets/metricas_municipales_completas.schema.json",
                        "sha256": muni_schema_sha,
                        "standard": "tableschema/2.0",
                        "format": "json",
                    }
                ],
                "distributions": [
                    {
                        "path": "/datasets/metricas_municipales_completas.csv",
                        "sha256": muni_sha,
                        "byte_size": muni_csv_path.stat().st_size,
                        "media_type": "text/csv",
                        "format": "csv",
                        "title": "Métricas municipales completas (CSV)",
                    }
                ],
                "lineage": [
                    {
                        "relation": "prov:wasDerivedFrom",
                        "path": "/datasets/obscd_dossier.md",
                        "title": "Tabla de hechos consolidada obscd_dossier",
                    },
                    _lineage_script_entry(
                        project_root,
                        "analysis/compute_muni_metrics.py",
                        engine="python/stdlib",
                        job="compute_muni_metrics",
                        title="Cálculo reproducible de métricas municipales",
                    ),
                ],
                "relations": [
                    {"predicate": "dct:spatial", "ref": "wd:Q750"},
                    {"predicate": "dcat:theme", "ref": "wd:Q83267"},
                    {"predicate": "skos:related", "path": "/classifications/dim_territorios.md"},
                    {"predicate": "skos:related", "path": "/concepts/territorio.md"},
                ],
            },
        }
        muni_body = f"""# Métricas Municipales Completas de Seguridad Ciudadana (2019–2025p)

## Descripción Analítica

Dataset analítico municipal derivado de [E-Dossier OBSCD](obscd_dossier.md)[^src-dossier] con **{muni_rows_count} filas × 30 columnas** armonizadas mediante claves canónicas `BO-X:<MUNICIPIO>` para distinguir municipios homónimos (p. ej. `BO-C:ENTRE_RIOS` vs `BO-T:ENTRE_RIOS`) y diferenciar capitales departamentales y El Alto frente a la categoría agregada *Resto de municipios*.

## Contrato y Gobernanza

- **Contrato físico:** [metricas_municipales_completas.schema.json](metricas_municipales_completas.schema.json) y [datapackage.yaml](datapackage.yaml)[^src-dp].
- **Reglas aplicables:** [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Taxonomía Territorial](../concepts/territorio.md).
- **Informe asociado:** [Informes y Estudios Comparados](../references/informes_y_estudios.md).

[^src-dossier]: Dataset base `obscd_dossier` del E-Dossier OBSCD.
[^src-dp]: Paquete Frictionless v2.0 local (`datasets/datapackage.yaml`).
"""
        _write_lf(
            datasets_dir / "metricas_municipales.md",
            _render_frontmatter_doc(muni_fm, muni_body),
        )
        dataset_sidecar_specs["datasets/metricas_municipales"] = {
            "resources": [
                {
                    "id": "metricas-muni-csv-l0",
                    "access_kind": "tabular-descriptor",
                    "distribution_ref": "datasets/metricas_municipales_completas.csv",
                    "contract_ref": "datasets/metricas_municipales_completas.schema.json",
                    "connector_id": "duckdb-tabular",
                    "max_bytes_hint": max(muni_csv_path.stat().st_size * 4, 1_048_576),
                }
            ],
            "include_odrl": False,
        }

    idx_lines = [
        "# Datasets",
        "",
        "* [E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)](obscd_dossier.md) - Tabla de hechos consolidada (39 columnas), contrato ODCS v3.2.0, Table Schema v2.0 y linaje criptográfico.",
    ]
    if "metricas_departamentales" in derived_datasets:
        idx_lines.append(
            "* [Métricas Departamentales Resumen](metricas_departamentales.md) - Panel departamental y nacional 2019–2025(p) con tasas, CAGR, Theil-Sen, Mann-Kendall y cociente de localización."
        )
    if "metricas_municipales" in derived_datasets:
        idx_lines.append(
            "* [Métricas Municipales Completas](metricas_municipales.md) - Series municipales 2019–2025(p) con desambiguación `BO-X:<MUNICIPIO>` y pruebas de tendencia."
        )
    _write_lf(datasets_dir / "index.md", "\n".join(idx_lines) + "\n")

    return derived_datasets, resource_fields_map, dataset_sidecar_specs


def _build_classifications(
    project_root: Path,
    data_dir: Path,
    odkn_dir: Path,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    """Generate odkn/classifications/* (6 controlled dimensions + contracts + docs)."""
    cls_dir = odkn_dir / "classifications"
    cls_dir.mkdir(parents=True, exist_ok=True)
    dim_src_dir = data_dir / "processed" / "dimensiones"

    cls_meta: dict[str, dict[str, Any]] = {
        "dim_cuadros": {
            "title": "Clasificador Maestro de Cuadros Estadísticos OBSCD (dim_cuadros)",
            "pref_es": "Catálogo Maestro de Cuadros OBSCD",
            "pref_en": "OBSCD Statistical Tables Catalog",
            "alt_es": ["dim_cuadros", "Catálogo de Cuadros E-Dossier"],
            "pk": "cuadro",
            "concept_link": "../concepts/contexto_institucional.md",
            "concept_path": "/concepts/contexto_institucional.md",
            "variable_links": [("../variables/cuadro.md", "`cuadro`")],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/contexto_institucional.md"},
                {"predicate": "dcat:theme", "ref": "wd:Q83267"},
            ],
            "summary": (
                "Catálogo maestro de todos los cuadros y gráficos del E-Dossier OBSCD con metadatos "
                "de apartado, ámbito geográfico, dimensión, sujeto estadístico, unidad, fuente, notas al pie y URL oficial."
            ),
        },
        "dim_territorios": {
            "title": "Clasificador Territorial Armonizado (dim_territorios)",
            "pref_es": "Clasificador Territorial OBSCD",
            "pref_en": "OBSCD Harmonized Territory Classification",
            "alt_es": ["dim_territorios", "Maestro Geográfico Bolivia ISO/INE"],
            "pk": "territorio_id",
            "concept_link": "../concepts/territorio.md",
            "concept_path": "/concepts/territorio.md",
            "variable_links": [
                ("../variables/ambito_id.md", "`ambito_id`"),
                ("../variables/categoria_concepto_id.md", "`categoria_concepto_id`"),
            ],
            "relations": [
                {"predicate": "dct:spatial", "ref": "wd:Q750"},
                {"predicate": "skos:closeMatch", "ref": "wd:Q12585"},
                {"predicate": "skos:related", "path": "/concepts/territorio.md"},
            ],
            "summary": (
                "Lista de códigos geográficos que unifica países de América Latina y el Caribe (ISO 3166-1 alpha-3), "
                "los 9 departamentos de Bolivia (ISO 3166-2:BO y códigos INE 01–09) y municipios desambiguados "
                "mediante el prefijo departamental `BO-X:<MUNICIPIO>`."
            ),
        },
        "dim_delitos": {
            "title": "Clasificador de Delitos, Grupos Penales y Violencia (dim_delitos)",
            "pref_es": "Clasificador de Delitos y Violencia OBSCD",
            "pref_en": "OBSCD Crime and Violence Classification",
            "alt_es": ["dim_delitos", "Taxonomía Delictiva OBSCD"],
            "pk": "delito_concepto_id",
            "concept_link": "../concepts/delito.md",
            "concept_path": "/concepts/delito.md",
            "variable_links": [
                ("../variables/categoria_concepto_id.md", "`categoria_concepto_id`")
            ],
            "relations": [
                {"predicate": "dcat:theme", "ref": "wd:Q83267"},
                {"predicate": "skos:related", "path": "/concepts/delito.md"},
            ],
            "summary": (
                "Vocabulario controlado de tipos penales, grupos de delitos de alta connotación social y "
                "tipos de violencia que unifica variantes ortográficas, normalización Unicode NFC y notas al pie."
            ),
        },
        "dim_demografia": {
            "title": "Clasificador Demográfico y Conductual (dim_demografia)",
            "pref_es": "Clasificador Demográfico y Conductual OBSCD",
            "pref_en": "OBSCD Demographic and Behavioral Classification",
            "alt_es": ["dim_demografia", "Catálogo de Sexo, Edad y Temperancia"],
            "pk": "demografia_concepto_id",
            "concept_link": "../concepts/demografia.md",
            "concept_path": "/concepts/demografia.md",
            "variable_links": [
                ("../variables/categoria_concepto_id.md", "`categoria_concepto_id`"),
                ("../variables/sujeto_estadistico.md", "`sujeto_estadistico`"),
            ],
            "relations": [
                {"predicate": "skos:closeMatch", "ref": "wd:Q37732"},
                {"predicate": "skos:related", "path": "/concepts/demografia.md"},
            ],
            "summary": (
                "Lista controlada de categorías de sexo (ISO 5218 M/F/U), grupos de edad, estado de temperancia "
                "y relación víctima-agresor para cruces demográficos entre víctimas y sindicados."
            ),
        },
        "dim_tiempo": {
            "title": "Clasificador Temporal de Meses y Franjas Horarias (dim_tiempo)",
            "pref_es": "Clasificador Temporal OBSCD",
            "pref_en": "OBSCD Temporal Classification",
            "alt_es": ["dim_tiempo", "Calendario y Franjas Horarias OBSCD"],
            "pk": "tiempo_concepto_id",
            "concept_link": "../concepts/tiempo.md",
            "concept_path": "/concepts/tiempo.md",
            "variable_links": [
                ("../variables/anio.md", "`anio`"),
                ("../variables/categoria_concepto_id.md", "`categoria_concepto_id`"),
            ],
            "relations": [
                {"predicate": "skos:closeMatch", "ref": "wd:Q186081"},
                {"predicate": "skos:related", "path": "/concepts/tiempo.md"},
            ],
            "summary": (
                "Catálogo temporal normalizado de meses calendario (`MES:01`–`MES:12`) y combinaciones de "
                "día ISO de la semana (`1`–`7`) por franjas horarias de 6 horas (`FRANJA:00_05`..`FRANJA:18_23`)."
            ),
        },
        "dim_unidades": {
            "title": "Clasificador de Unidades de Medida (dim_unidades)",
            "pref_es": "Clasificador de Unidades de Medida OBSCD",
            "pref_en": "OBSCD Units of Measure Classification",
            "alt_es": ["dim_unidades", "Unidades QUDT OBSCD"],
            "pk": "unidad_id",
            "concept_link": "../concepts/unidades_medida.md",
            "concept_path": "/concepts/unidades_medida.md",
            "variable_links": [("../variables/unidad_id.md", "`unidad_id`")],
            "relations": [
                {"predicate": "skos:closeMatch", "ref": "wd:Q47574"},
                {"predicate": "skos:relatedMatch", "ref": "qudt:NUM"},
                {"predicate": "skos:related", "path": "/concepts/unidades_medida.md"},
            ],
            "summary": (
                "Vocabulario metrológico controlado de conteos absolutos, tasas poblacionales (100k y 1k hab.), "
                "densidades territoriales (100 y 1000 km²), porcentajes, superficie y promedios diarios con URIs QUDT."
            ),
        },
    }

    dp_resources: list[dict[str, Any]] = []
    resource_fields_map: dict[str, list[dict[str, Any]]] = {}
    csv_paths: dict[str, Path] = {}
    schema_paths: dict[str, Path] = {}

    for dim_name in DIM_NAMES:
        src_csv = dim_src_dir / f"{dim_name}.csv"
        dst_csv = cls_dir / f"{dim_name}.csv"
        if src_csv.is_file():
            _copy_csv_lf(src_csv, dst_csv)
        else:
            csv_text = dims[dim_name].to_csv(index=False, lineterminator="\n")
            _write_lf(dst_csv, _strip_ipi(csv_text))
        csv_paths[dim_name] = dst_csv

        fields = _dim_fields(dim_name)
        resource_fields_map[dim_name] = fields
        schema_doc = {
            "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
            "fields": fields,
            "primaryKey": cls_meta[dim_name]["pk"],
        }
        schema_paths[dim_name] = _write_json(cls_dir / f"{dim_name}.schema.json", schema_doc)
        dp_resources.append(
            {
                "name": dim_name,
                "path": f"{dim_name}.csv",
                "format": "csv",
                "mediatype": "text/csv",
                "schema": f"{dim_name}.schema.json",
            }
        )

    cls_dp_path = _write_yaml(
        cls_dir / "datapackage.yaml",
        {
            "name": "obscd-classifications",
            "title": "Clasificaciones y Dimensiones Controladas OBSCD",
            "version": "1.1.0",
            "licenses": [{"name": "CC-BY-4.0"}],
            "resources": dp_resources,
        },
    )
    cls_dp_sha = sha256_file(cls_dp_path)
    sidecar_specs: dict[str, dict[str, Any]] = {}

    for dim_name in DIM_NAMES:
        meta = cls_meta[dim_name]
        dim_df = dims[dim_name]
        csv_p = csv_paths[dim_name]
        sch_p = schema_paths[dim_name]

        fm: dict[str, Any] = {
            "type": "Classification",
            "title": meta["title"],
            "description": f"Clasificador controlado {dim_name} ({len(dim_df):,} registros únicos) con contrato Table Schema v2.0 para cruces semánticos del E-Dossier OBSCD.",
            "resource": f"/classifications/{dim_name}.csv",
            "tags": ["clasificacion", "dimension", "bolivia", "obscd", dim_name, "TLP:CLEAR"],
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "sources": [
                {
                    "id": "src-cls-dp",
                    "resource": "/classifications/datapackage.yaml",
                    "title": "Paquete Frictionless v2.0 de clasificaciones OBSCD",
                },
                {
                    "id": "src-cls-schema",
                    "resource": f"/classifications/{dim_name}.schema.json",
                    "title": f"Table Schema v2.0 de {dim_name}",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {"es": meta["pref_es"], "en": meta["pref_en"]},
                    "alt_label": {"es": meta["alt_es"]},
                },
                "metadata": [
                    {
                        "path": "/classifications/datapackage.yaml",
                        "sha256": cls_dp_sha,
                        "standard": "datapackage/2.0",
                        "format": "yaml",
                    }
                ],
                "contracts": [
                    {
                        "path": f"/classifications/{dim_name}.schema.json",
                        "sha256": sha256_file(sch_p),
                        "standard": "tableschema/2.0",
                        "format": "json",
                    }
                ],
                "distributions": [
                    {
                        "path": f"/classifications/{dim_name}.csv",
                        "sha256": sha256_file(csv_p),
                        "byte_size": csv_p.stat().st_size,
                        "media_type": "text/csv",
                        "format": "csv",
                        "title": f"Lista de códigos {dim_name} (CSV)",
                    }
                ],
                "lineage": [
                    _lineage_script_entry(
                        project_root,
                        "src/obscd/semantics.py",
                        engine="python/pandas",
                        job="obscd-etl semantics",
                        title="Normalizador semántico y constructor dimensional (src/obscd/semantics.py)",
                    )
                ],
                "relations": meta["relations"],
            },
        }

        var_bullets = "\n".join(f"- [{label}]({href})" for href, label in meta["variable_links"])
        body = f"""# {meta["title"]}

## Propósito y Alcance

{meta["summary"]}

- **Registros actuales:** {len(dim_df):,} entradas únicas.
- **Clave primaria:** `{meta["pk"]}`.
- **Distribución local (UTF-8 LF):** [{dim_name}.csv]({dim_name}.csv).
- **Contrato físico:** [{dim_name}.schema.json]({dim_name}.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica]({meta["concept_link"]})
- **Variables del dataset enlazadas:**
{var_bullets}

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `{dim_name}`.
"""
        _write_lf(cls_dir / f"{dim_name}.md", _render_frontmatter_doc(fm, body))

        sidecar_specs[f"classifications/{dim_name}"] = {
            "resources": [
                {
                    "id": f"{dim_name.replace('_', '-')}-csv-l0",
                    "access_kind": "tabular-descriptor",
                    "distribution_ref": f"classifications/{dim_name}.csv",
                    "contract_ref": f"classifications/{dim_name}.schema.json",
                    "connector_id": "duckdb-tabular",
                    "max_bytes_hint": max(csv_p.stat().st_size * 4, 2_097_152),
                }
            ],
            "include_odrl": False,
        }

    _write_lf(
        cls_dir / "index.md",
        f"""# Clasificaciones y Dimensiones Controladas

* [dim_cuadros](dim_cuadros.md) - Catálogo maestro de los {len(dims["dim_cuadros"]):,} cuadros/gráficos OBSCD con títulos, fuentes y notas al pie.
* [dim_territorios](dim_territorios.md) - Maestro geográfico armonizado ({len(dims["dim_territorios"]):,} territorios: países ISO 3166-1, departamentos ISO 3166-2:BO/INE y municipios).
* [dim_delitos](dim_delitos.md) - Taxonomía unificada de delitos, grupos penales y tipos de violencia ({len(dims["dim_delitos"]):,} conceptos).
* [dim_demografia](dim_demografia.md) - Catálogo de sexo (ISO 5218), grupos de edad, temperancia y relación víctima-agresor ({len(dims["dim_demografia"]):,} conceptos).
* [dim_tiempo](dim_tiempo.md) - Catálogo de meses (`01`–`12`) y franjas horarias por día de la semana ({len(dims["dim_tiempo"]):,} conceptos).
* [dim_unidades](dim_unidades.md) - Unidades de medida, tasas y densidades con anclajes QUDT ({len(dims["dim_unidades"]):,} unidades).
""",
    )
    return resource_fields_map, sidecar_specs


def _build_variables(
    odkn_dir: Path,
    all_resource_fields: dict[str, list[dict[str, Any]]],
    now: str,
) -> None:
    """Generate 11 Contract-First Variable docs + variables/index.md with exact ## Schema Index."""
    vars_dir = odkn_dir / "variables"
    vars_dir.mkdir(parents=True, exist_ok=True)

    var_specs: list[dict[str, Any]] = [
        {
            "field": "cuadro",
            "title": "Código de Cuadro OBSCD (`cuadro`)",
            "description": "Clave foránea que identifica cada uno de los 556 cuadros o gráficos oficiales del E-Dossier OBSCD.",
            "tags": ["variable", "identificador", "clave-foranea", "TLP:CLEAR"],
            "relations": [
                {"predicate": "dct:conformsTo", "path": "/classifications/dim_cuadros.md"},
                {"predicate": "skos:related", "path": "/concepts/identificadores_y_claves.md"},
            ],
            "body": """# Código de Cuadro OBSCD (`cuadro`)

## Semántica y Uso Analítico

Identifica de forma unívoca el cuadro o gráfico estadístico de origen dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp] (por ejemplo `2.1.1`, `3.1.2.2`, `9.2.7.1.1`, `13.3.1.1`). Funciona como clave foránea hacia [dim_cuadros](../classifications/dim_cuadros.md), donde se almacenan el título completo, la fuente institucional (`Policía Boliviana.` o `UNODC.`), las notas al pie y la URL oficial de descarga.

## Reglas de Cruce

- Cada cuadro define un corte analítico específico (`apartado_id`, `ambito_iso`, `dimension_id`, `sujeto_estadistico`, `unidad_id`).
- No sume filas provenientes de distintos cuadros sin verificar equivalencia de `sujeto_estadistico` y `unidad_id` (véase [No Doble Conteo](../rules/no_doble_conteo.md)).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "ambito_id",
            "title": "Ámbito Geográfico Normalizado (`ambito_id`)",
            "description": "Identificador normalizado de la cobertura territorial de un cuadro (Bolivia, departamento boliviano o América Latina y el Caribe).",
            "tags": ["variable", "territorio", "ambito", "TLP:CLEAR"],
            "relations": [
                {"predicate": "dct:conformsTo", "path": "/classifications/dim_territorios.md"},
                {"predicate": "dct:spatial", "ref": "wd:Q750"},
                {"predicate": "skos:related", "path": "/concepts/territorio.md"},
            ],
            "body": """# Ámbito Geográfico Normalizado (`ambito_id`)

## Semántica y Uso Analítico

Representa la jurisdicción declarada en el título del cuadro (`bolivia`, los 9 departamentos bolivianos o `america_latina_y_el_caribe`), complementada por `ambito_iso` (`BO`, `BO-H`..`BO-N`, `ALC`), `ambito_ine_depto` (`00`, `01`–`09`) y `ambito_uri` (Wikidata) dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp].

## Interoperabilidad

- Enlaza con [dim_territorios](../classifications/dim_territorios.md) y con las reglas de [Taxonomía Territorial](../concepts/territorio.md).
- Permite cruzar datos nacionales frente a desgloses departamentales y enlazar directamente con proyecciones del INE y el Censo 2024.

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "categoria_concepto_id",
            "title": "Clave Categórica Canónica Cruzable (`categoria_concepto_id`)",
            "description": "Identificador semántico armonizado de la fila categórica (territorio, delito, demografía o tiempo) para cruces exactos entre cuadros.",
            "tags": ["variable", "clave-canonica", "interoperabilidad", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/classifications/dim_territorios.md"},
                {"predicate": "skos:related", "path": "/classifications/dim_delitos.md"},
                {"predicate": "skos:related", "path": "/classifications/dim_demografia.md"},
                {"predicate": "skos:related", "path": "/classifications/dim_tiempo.md"},
                {"predicate": "skos:related", "path": "/concepts/identificadores_y_claves.md"},
            ],
            "body": """# Clave Categórica Canónica Cruzable (`categoria_concepto_id`)

## Semántica y Uso Analítico

Unifica la etiqueta de la fila des-pivotada en un identificador estable y libre de variantes tipográficas o notas al pie dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp]:

- **Territorio:** `BO-S:SANTA_CRUZ_DE_LA_SIERRA`, `BO-C:ENTRE_RIOS` vs `BO-T:ENTRE_RIOS` ([dim_territorios](../classifications/dim_territorios.md)).
- **Delitos:** `DELITO:FEMINICIDIO`, `GRUPO:VIOLENCIA_FAMILIAR` ([dim_delitos](../classifications/dim_delitos.md)).
- **Demografía:** `SEXO:F|EDAD:00_17`, `TEMP:SOBRIO` ([dim_demografia](../classifications/dim_demografia.md)).
- **Tiempo:** `MES:01`, `DIA:1_LUN|FRANJA:00_05` ([dim_tiempo](../classifications/dim_tiempo.md)).

Consulte [Identificadores y Claves Cruzables](../concepts/identificadores_y_claves.md) y [Cruce Nacional vs Departamental](../computations/cruce_nacional_departamental.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "unidad_id",
            "title": "Identificador Canónico de Unidad de Medida (`unidad_id`)",
            "description": "Clave foránea hacia dim_unidades que distingue conteos absolutos, tasas poblacionales, densidades territoriales, porcentajes y promedios diarios.",
            "tags": ["variable", "unidades", "qudt", "TLP:CLEAR"],
            "relations": [
                {"predicate": "dct:conformsTo", "path": "/classifications/dim_unidades.md"},
                {"predicate": "skos:closeMatch", "ref": "wd:Q47574"},
                {"predicate": "skos:related", "path": "/concepts/unidades_medida.md"},
            ],
            "body": """# Identificador Canónico de Unidad de Medida (`unidad_id`)

## Semántica y Comparabilidad

Clasifica la escala metrológica de `valor` en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp] conforme a [dim_unidades](../classifications/dim_unidades.md): `numero`, `tasa_100k_hab`, `tasa_1000_hab`, `tasa_100_km2`, `tasa_1000_km2`, `promedio_diario_anual`, `porcentaje` y `km2`.

- Nunca agregue ni compare directamente registros con distinto `unidad_id`.
- Véase [Vocabulario de Unidades de Medida](../concepts/unidades_medida.md) y [Tasas, Densidades y Promedios Diarios](../metrics/tasas_e_indicadores.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "valor",
            "title": "Valor Numérico Observado (`valor`)",
            "description": "Magnitud numérica extraída de la celda de datos original (conteo absoluto, tasa, densidad, porcentaje o superficie).",
            "tags": ["variable", "medida", "cuantitativa", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/medidas_y_unidades.md"},
                {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                {"predicate": "skos:related", "path": "/metrics/denuncias_absolutas.md"},
            ],
            "body": """# Valor Numérico Observado (`valor`)

## Semántica y Reglas de Agregación

Almacena el valor numérico de cada celda des-pivotada de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp]. Su interpretación depende siempre de `unidad_id`, `sujeto_estadistico`, `es_total` y `nivel`.

- **Agregación aditiva (`SUM(valor)`):** Válida únicamente cuando `unidad_id = 'numero'`, `es_total = FALSE` y se fija un único `nivel` dentro de un mismo `cuadro` y `sujeto_estadistico`.
- **Indicadores no aditivos:** Las tasas y densidades (`tasa_100k_hab`, `tasa_100_km2`, etc.) nunca deben sumarse entre territorios; consúltese [No Doble Conteo](../rules/no_doble_conteo.md) y [Medidas y Unidades](../concepts/medidas_y_unidades.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "sujeto_estadistico",
            "title": "Sujeto Estadístico Medido (`sujeto_estadistico`)",
            "description": "Unidad de conteo del cuadro: hecho_denunciado, victima, sindicado, servidor_policial o infraestructura_policial.",
            "tags": ["variable", "sujeto", "victima", "sindicado", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/identificadores_y_claves.md"},
                {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                {"predicate": "skos:related", "path": "/concepts/demografia.md"},
            ],
            "body": """# Sujeto Estadístico Medido (`sujeto_estadistico`)

## Dominio Controlado

En [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], distingue qué entidad cuenta cada cuadro:

- `hecho_denunciado`: denuncias registradas de hechos delictivos.
- `victima`: personas registradas como víctimas en denuncias.
- `sindicado`: personas registradas como presuntos autores o sindicados.
- `servidor_policial`: efectivos policiales.
- `infraestructura_policial`: unidades, módulos o estaciones policiales.

Una misma denuncia puede involucrar múltiples víctimas o múltiples sindicados; por ello nunca deben sumarse filas con distinto `sujeto_estadistico`. Véase [Cruce Víctima vs Sindicado](../computations/cruce_victima_sindicado.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "es_total",
            "title": "Indicador de Fila Total Agregada (`es_total`)",
            "description": "Bandera booleana que marca filas agregadas (TOTAL, Total, NACIONAL) presentes en las hojas Excel originales.",
            "tags": ["variable", "anti-doble-conteo", "agregacion", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                {"predicate": "skos:related", "path": "/concepts/medidas_y_unidades.md"},
            ],
            "body": """# Indicador de Fila Total Agregada (`es_total`)

## Semántica Operativa

Los cuadros originales del OBSCD incluyen filas de cierre (`TOTAL`, `Total`, `NACIONAL`) junto a sus desgloses. En [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], dichas filas se conservan para garantizar invertibilidad del 100% hacia Excel, pero se etiquetan con `es_total = TRUE`.

- **Para sumar componentes:** Filtre obligatoriamente `WHERE es_total = FALSE`.
- **Para leer el total oficial publicado del cuadro:** Filtre `WHERE es_total = TRUE`.

Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "nivel",
            "title": "Nivel Jerárquico de Categoría (`nivel`)",
            "description": "Profundidad jerárquica en la columna A de la tabla original (0 raíz/padre, 1 subcategoría indentada).",
            "tags": ["variable", "jerarquia", "anti-doble-conteo", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                {"predicate": "skos:related", "path": "/concepts/medidas_y_unidades.md"},
            ],
            "body": """# Nivel Jerárquico de Categoría (`nivel`)

## Semántica Jerárquica

Codifica la profundidad extraída por `unpivotr` en las tablas con filas padre e hija dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp] (`0` = categoría raíz o subtotal padre, `1` = subcategoría desglosada).

En cuadros bivariados con totales numéricos en filas padre (por ejemplo cuadro `3.1.2.2`, donde `Hombres` está en `nivel = 0` y los grupos de edad en `nivel = 1`), filtre **un solo nivel** (`nivel = 1` o `nivel = 0`) además de `es_total = FALSE`. Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "anio",
            "title": "Año Calendario de la Observación (`anio`)",
            "description": "Gestión calendario entera (2019–2025) correspondiente a la serie estadística observada.",
            "tags": ["variable", "tiempo", "gestion", "TLP:CLEAR"],
            "relations": [
                {"predicate": "dct:conformsTo", "path": "/classifications/dim_tiempo.md"},
                {"predicate": "skos:closeMatch", "ref": "wd:Q186081"},
                {"predicate": "skos:related", "path": "/concepts/tiempo.md"},
            ],
            "body": """# Año Calendario de la Observación (`anio`)

## Semántica y Cobertura

Representa el año calendario entero (`2019`–`2025`) de cada observación de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], sincronizado con la fecha canónica `fecha` (`YYYY-01-01`) y el texto `periodo`.

- La gestión `2025` corresponde a cifras preliminares (`preliminar = TRUE`).
- A partir de `2024`, las tasas por habitantes del OBSCD emplean las proyecciones poblacionales INE REV 2025. Véase [Datos Preliminares 2025](../rules/datos_preliminares_2025.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "preliminar",
            "title": "Indicador de Cifra Preliminar (`preliminar`)",
            "description": "Bandera booleana que identifica encabezados marcados con (p) en los cuadros oficiales OBSCD (gestión 2025).",
            "tags": ["variable", "preliminar", "calidad-datos", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/rules/datos_preliminares_2025.md"},
                {"predicate": "skos:related", "path": "/concepts/medidas_y_unidades.md"},
            ],
            "body": """# Indicador de Cifra Preliminar (`preliminar`)

## Semántica de Calidad

Marca con `TRUE` las observaciones cuya columna fuente en Excel lleva el sufijo `(p)` (ej. `2025(p)`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], advirtiendo que los registros pueden estar sujetos a consolidación institucional posterior.

Consulte [Regla sobre Datos Preliminares 2025](../rules/datos_preliminares_2025.md) antes de calcular variaciones interanuales o cierres históricos.

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
        {
            "field": "excel_row",
            "title": "Fila Física Base-1 en Excel (`excel_row`)",
            "description": "Coordenada entera base-1 de la fila de celda en la hoja Excel original para trazabilidad y reconstrucción biyectiva.",
            "tags": ["variable", "unpivotr", "trazabilidad", "invertibilidad", "TLP:CLEAR"],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/trazabilidad_excel.md"},
            ],
            "body": """# Fila Física Base-1 en Excel (`excel_row`)

## Trazabilidad Biyectiva

Junto con `excel_col`, `archivo` y `hoja`, preserva la dirección física exacta de cada celda observada en el libro `.xlsx` original de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp]. Permite reconstruir la matriz tabular original con `TableFlattener.invert()` y auditar cobertura del 100% con `verify_invertibility()`.

Véase [Trazabilidad e Invertibilidad Excel](../concepts/trazabilidad_excel.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
""",
        },
    ]

    var_bindings: dict[tuple[str, str], tuple[str, tuple[str, ...]]] = {}

    for spec in var_specs:
        field_name = spec["field"]
        fm: dict[str, Any] = {
            "type": "Variable",
            "title": spec["title"],
            "description": spec["description"],
            "resource": f"/datasets/datapackage.yaml#obscd_dossier/{field_name}",
            "tags": spec["tags"],
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "sources": [
                {
                    "id": "src-dp",
                    "resource": "/datasets/datapackage.yaml",
                    "title": "Paquete Frictionless v2.0 de datasets OBSCD",
                }
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {"es": spec["title"]},
                    "alt_label": {"es": [field_name]},
                },
                "relations": spec["relations"],
            },
        }
        _write_lf(vars_dir / f"{field_name}.md", _render_frontmatter_doc(fm, spec["body"]))

        rel_strs: list[str] = []
        for rel in spec["relations"]:
            pred = rel.get("predicate")
            if pred in RELATION_INDEX_PREDICATES:
                tgt = rel.get("path") or rel.get("ref") or ""
                if tgt:
                    rel_strs.append(f"{pred} -> {tgt}")
        var_bindings[("obscd_dossier", field_name)] = (
            f"{field_name}.md",
            tuple(sorted(set(rel_strs))),
        )

    # Build ## Schema Index matching odkn.domain.schema_markdown.render_schema_markdown byte-for-byte
    rows: list[tuple[str, str, str, str]] = []
    seen_keys: set[tuple[str, str]] = set()
    for res_name, fields in all_resource_fields.items():
        for f in fields:
            fname = str(f["name"])
            key = (res_name, fname)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            raw_type = str(f.get("type") or "any")
            fmt = str(f.get("format") or "")
            if not fmt and raw_type.lower() in ("date", "datetime"):
                fmt = "date-time" if raw_type.lower() == "datetime" else "date"
            rows.append((res_name, fname, raw_type, fmt))

    rows.sort(key=lambda item: (item[0], item[1]))

    schema_lines = [
        "## Schema Index",
        "",
        "| Resource | Column | Type | Local Variable | Relation |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for res_name, fname, raw_type, fmt in rows:
        res_cell = f"`{_sanitize_schema_cell(res_name)}`" if res_name else "—"
        col_cell = f"`{_sanitize_schema_cell(fname)}`"
        type_str = raw_type if not fmt or fmt == raw_type else f"{raw_type} ({fmt})"
        type_cell = f"`{_sanitize_schema_cell(type_str)}`"
        vb = var_bindings.get((res_name, fname))
        if vb is not None:
            href, rels = vb
            var_cell = f"[{_sanitize_schema_cell(href)}]({href})"
            if rels:
                rel_parts = []
                for rel_str in rels:
                    pred, tgt = rel_str.split(" -> ", 1)
                    rel_parts.append(
                        f"`{_sanitize_schema_cell(pred)}` -> `{_sanitize_schema_cell(tgt)}`"
                    )
                rel_cell = "; ".join(rel_parts)
            else:
                rel_cell = "—"
        else:
            var_cell = "—"
            rel_cell = "—"
        schema_lines.append(f"| {res_cell} | {col_cell} | {type_cell} | {var_cell} | {rel_cell} |")

    var_bullets = "\n".join(
        f"* [{spec['title']}]({spec['field']}.md) - {spec['description']}" for spec in var_specs
    )
    index_text = f"""# Variables

Definiciones semánticas Contract-First enlazadas a los contratos físicos de [Datasets](../datasets/index.md) y [Clasificaciones](../classifications/index.md).

{var_bullets}

{chr(10).join(schema_lines)}
"""
    _write_lf(vars_dir / "index.md", index_text)


def _build_concepts(
    odkn_dir: Path,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> None:
    """Generate 10 type: Concept docs (NO contracts, NO lineage) preserving 100% domain semantics."""
    concepts_dir = odkn_dir / "concepts"
    concepts_dir.mkdir(parents=True, exist_ok=True)

    def concept_fm(
        title: str,
        desc: str,
        tags: list[str],
        pref_es: str,
        pref_en: str,
        alt_es: list[str],
        relations: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return {
            "type": "Concept",
            "title": title,
            "description": desc,
            "tags": [*tags, "TLP:CLEAR"],
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "x-odkn": {
                "labels": {
                    "pref_label": {"es": pref_es, "en": pref_en},
                    "alt_label": {"es": alt_es},
                },
                "relations": relations,
            },
        }

    # 1. seguridad_ciudadana.md
    _write_lf(
        concepts_dir / "seguridad_ciudadana.md",
        _render_frontmatter_doc(
            concept_fm(
                "Seguridad Ciudadana y Estadística Criminal en Bolivia",
                "Dominio conceptual que articula los registros administrativos de denuncias policiales, víctimas, sindicados, capacidad policial e indicadores comparados del OBSCD.",
                ["seguridad-ciudadana", "bolivia", "obscd", "dominio"],
                "Seguridad Ciudadana (Bolivia)",
                "Citizen Security (Bolivia)",
                ["Estadística Criminal Bolivia", "Seguridad Pública OBSCD"],
                [
                    {"predicate": "dct:spatial", "ref": "wd:Q750"},
                    {"predicate": "skos:closeMatch", "ref": "wd:Q83267"},
                    {"predicate": "skos:relatedMatch", "ref": "schema:GovernmentData"},
                    {"predicate": "skos:narrower", "path": "/concepts/territorio.md"},
                    {"predicate": "skos:narrower", "path": "/concepts/delito.md"},
                    {"predicate": "skos:narrower", "path": "/concepts/demografia.md"},
                ],
            ),
            """# Seguridad Ciudadana y Estadística Criminal en Bolivia

## Alcance Conceptual

El dominio de **Seguridad Ciudadana** en el E-Dossier del **Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)** agrupa estadísticas administrativas sobre criminalidad denunciada, violencia familiar y sexual, delitos contra la vida y la propiedad, trata y tráfico, armas de fuego, avasallamientos, recursos policiales e indicadores poblacionales y territoriales.

## Articulación en el Grafo ODKN

- **Dataset principal:** [E-Dossier OBSCD](../datasets/obscd_dossier.md).
- **Dimensiones semánticas:** [Territorio](territorio.md), [Delito](delito.md), [Demografía](demografia.md), [Tiempo](tiempo.md) y [Unidades de Medida](unidades_medida.md).
- **Reglas normativas:** [No Doble Conteo](../rules/no_doble_conteo.md), [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Alcance Fuentes UNODC](../rules/alcance_fuentes_unodc.md).
- **Metodología y estudios:** [Metodología y Fuentes](../references/metodologia_fuentes.md) e [Informes y Estudios](../references/informes_y_estudios.md).
""",
        ),
    )

    # 2. territorio.md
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
    terr_depto_section = (
        _md_table(
            ["territorio_id", "nombre_canonico", "codigo_estandar", "concepto_uri"], terr_depto_rows
        )
        if terr_depto_rows
        else "_Sin registros departamentales/países en esta extracción._"
    )
    terr_muni_section = (
        _md_table(
            ["territorio_id", "nombre_canonico", "departamento_iso", "concepto_uri"], terr_muni_rows
        )
        if terr_muni_rows
        else "_Sin registros municipales en esta extracción._"
    )
    _write_lf(
        concepts_dir / "territorio.md",
        _render_frontmatter_doc(
            concept_fm(
                "Taxonomía Territorial (Ámbitos, Departamentos, Municipios y Países)",
                "Estándar territorial cruzable con ISO 3166-2:BO, códigos departamentales INE y códigos ISO 3166-1 alpha-3.",
                ["territorio", "iso-3166", "bolivia", "municipios"],
                "Taxonomía Territorial OBSCD",
                "OBSCD Territorial Taxonomy",
                ["ISO 3166-2:BO", "Códigos INE Bolivia", "Municipios Bolivia"],
                [
                    {"predicate": "dct:spatial", "ref": "wd:Q750"},
                    {"predicate": "skos:closeMatch", "ref": "wd:Q12585"},
                    {"predicate": "skos:broader", "path": "/concepts/seguridad_ciudadana.md"},
                    {"predicate": "skos:related", "path": "/classifications/dim_territorios.md"},
                ],
            ),
            f"""# Taxonomía Territorial

## Reglas de Armonización para Cruces

1. **Unificación de Municipios y Capitales:** Las dimensiones crudas `Municipio` y `Municipios capitales de departamento y El Alto` convergen en `dimension_id = 'municipio'`. Las 9 capitales departamentales y El Alto reciben el prefijo ISO de su departamento incluso cuando el cuadro es nacional (`ambito = BOLIVIA`), permitiendo cruzar `2.1.3` con `9.2.7.1.1` mediante `categoria_concepto_id = 'BO-S:SANTA_CRUZ_DE_LA_SIERRA'`.
2. **Desambiguación de Homónimos:** `Entre Ríos` existe en Cochabamba (`BO-C:ENTRE_RIOS`) y en Tarija (`BO-T:ENTRE_RIOS`); ambos quedan separados mediante el prefijo departamental.
3. **Corrección Tipográfica y Notas:** Se limpian marcadores (`Bolivia*` -> `Bolivia`, `Peru` -> `Perú`, `Santa Lucia` -> `Santa Lucía`, `Puerto Suarez` -> `Puerto Suárez`).

Véase el clasificador tabular en [dim_territorios](../classifications/dim_territorios.md) y las variables [ambito_id](../variables/ambito_id.md) y [categoria_concepto_id](../variables/categoria_concepto_id.md).

## Países, Regiones y Departamentos ({len(terr_depto_rows)} entradas)

{terr_depto_section}

## Municipios ({len(terr_muni_rows)} entradas únicas por departamento)

{terr_muni_section}
""",
        ),
    )

    # 3. delito.md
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
    del_table = (
        _md_table(
            [
                "delito_concepto_id",
                "tipo_taxonomia",
                "nombre_canonico",
                "cuadros",
                "obs",
                "variantes_crudas",
            ],
            del_rows,
            [":---", ":---", ":---", "---:", "---:", ":---"],
        )
        if del_rows
        else "_Sin registros delictivos en esta extracción._"
    )
    _write_lf(
        concepts_dir / "delito.md",
        _render_frontmatter_doc(
            concept_fm(
                "Taxonomía de Delitos, Grupos Penales y Violencia",
                "Vocabulario unificado de tipos penales y categorías delictivas del OBSCD con mapeo de variantes ortográficas.",
                ["delitos", "codigo-penal", "taxonomia"],
                "Taxonomía de Delitos OBSCD",
                "OBSCD Crime Taxonomy",
                ["Delitos de Alta Connotación Social", "Tipos Penales Bolivia"],
                [
                    {"predicate": "skos:closeMatch", "ref": "wd:Q83267"},
                    {"predicate": "skos:broader", "path": "/concepts/seguridad_ciudadana.md"},
                    {"predicate": "skos:related", "path": "/classifications/dim_delitos.md"},
                ],
            ),
            f"""# Taxonomía de Delitos, Grupos Penales y Violencia

## Criterio de Normalización

Se unificaron diferencias de normalización Unicode (NFD vs NFC), mayúsculas/minúsculas (`Robo Agravado` vs `Robo agravado`, `Trata de Personas` vs `Trata de personas`) y sufijos de notas al pie (`Feminicidio(1)`, `Infanticidio(2)`, `Violencia Física(2)`).

Véase el clasificador tabular en [dim_delitos](../classifications/dim_delitos.md) y la variable [categoria_concepto_id](../variables/categoria_concepto_id.md).

## Catálogo Completo ({len(del_rows)} conceptos)

{del_table}
""",
        ),
    )

    # 4. demografia.md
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
    demo_table = (
        _md_table(
            ["demografia_concepto_id", "dimension_id", "nombre_canonico", "codigo_estandar", "obs"],
            demo_rows,
            [":---", ":---", ":---", ":---", "---:"],
        )
        if demo_rows
        else "_Sin registros demográficos en esta extracción._"
    )
    _write_lf(
        concepts_dir / "demografia.md",
        _render_frontmatter_doc(
            concept_fm(
                "Taxonomía Demográfica y Conductual",
                "Vocabulario armonizado para sexo, grupos de edad, estado de temperancia y relación víctima-agresor.",
                ["demografia", "sexo", "edad", "temperancia", "victima", "sindicado"],
                "Taxonomía Demográfica OBSCD",
                "OBSCD Demographic Taxonomy",
                ["ISO 5218 Sexo", "Grupos Etarios OBSCD", "Temperancia"],
                [
                    {"predicate": "skos:closeMatch", "ref": "wd:Q37732"},
                    {"predicate": "skos:broader", "path": "/concepts/seguridad_ciudadana.md"},
                    {"predicate": "skos:related", "path": "/classifications/dim_demografia.md"},
                ],
            ),
            f"""# Taxonomía Demográfica y Conductual

## Reglas de Armonización

- **Sexo (ISO 5218 / SDMX):** `Hombres` -> `SEXO:M` (`M`), `Mujeres` -> `SEXO:F` (`F`), `Indeterminado` -> `SEXO:U` (`U`).
- **Grupos de edad:** `Menos de 18` y `0 - 17` se unifican bajo `EDAD:00_17`.
- **Temperancia:** `Sobriedad` y `Sobrio` se unifican en `TEMP:SOBRIO`.
- **Cruce Víctima vs Sindicado:** Combine `categoria_concepto_id` con `sujeto_estadistico IN ('victima', 'sindicado')`. Véase [sujeto_estadistico](../variables/sujeto_estadistico.md) y [dim_demografia](../classifications/dim_demografia.md).

## Catálogo Completo ({len(demo_rows)} conceptos)

{demo_table}
""",
        ),
    )

    # 5. tiempo.md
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
    time_table = (
        _md_table(
            ["tiempo_concepto_id", "tipo_tiempo", "nombre_canonico", "codigo_estandar", "obs"],
            time_rows,
            [":---", ":---", ":---", ":---", "---:"],
        )
        if time_rows
        else "_Sin registros de meses/franjas en esta extracción._"
    )
    _write_lf(
        concepts_dir / "tiempo.md",
        _render_frontmatter_doc(
            concept_fm(
                "Taxonomía Temporal (Años, Meses y Franjas Horarias)",
                "Estándar temporal de series anuales, mensuales (01-12) y por día de la semana (1-7) y franja de 6 horas.",
                ["tiempo", "meses", "horarios", "estacionalidad"],
                "Taxonomía Temporal OBSCD",
                "OBSCD Temporal Taxonomy",
                ["Estacionalidad Delictiva", "Franjas Horarias OBSCD"],
                [
                    {"predicate": "skos:closeMatch", "ref": "wd:Q186081"},
                    {"predicate": "skos:related", "path": "/classifications/dim_tiempo.md"},
                ],
            ),
            f"""# Taxonomía Temporal

## Cobertura

- **Años (`anio`):** 2019 a 2025 (2025 marcado con `preliminar = TRUE`; véase [anio](../variables/anio.md) y [preliminar](../variables/preliminar.md)).
- **Meses (`MES:01`–`MES:12`):** Codificación ISO de mes `01` a `12`.
- **Día y franja horaria (`DIA:<1..7>_<DIA>|FRANJA:<HH_HH>`):** Codificación ISO de día `1` (Lunes) a `7` (Domingo) y franjas de 6 horas (`00:00 - 05:59`, `06:00 - 11:59`, `12:00 - 17:59`, `18:00 - 23:59`).

Véase el clasificador tabular en [dim_tiempo](../classifications/dim_tiempo.md).

## Catálogo de Meses y Franjas ({len(time_rows)} conceptos)

{time_table}
""",
        ),
    )

    # 6. unidades_medida.md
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
    u_table = (
        _md_table(
            ["unidad_id", "unidad", "unidad_uri", "cuadros", "obs", "descripcion"],
            u_rows,
            [":---", ":---", ":---", "---:", "---:", ":---"],
        )
        if u_rows
        else "_Sin registros de unidades en esta extracción._"
    )
    _write_lf(
        concepts_dir / "unidades_medida.md",
        _render_frontmatter_doc(
            concept_fm(
                "Vocabulario de Unidades de Medida",
                "Definición operativa de conteos absolutos, tasas poblacionales, densidades territoriales y promedios diarios.",
                ["unidades", "tasas", "qudt"],
                "Unidades de Medida OBSCD",
                "OBSCD Units of Measure",
                ["QUDT OBSCD", "Tasas y Densidades"],
                [
                    {"predicate": "skos:closeMatch", "ref": "wd:Q47574"},
                    {"predicate": "skos:relatedMatch", "ref": "qudt:NUM"},
                    {"predicate": "skos:related", "path": "/classifications/dim_unidades.md"},
                ],
            ),
            f"""# Vocabulario de Unidades de Medida

> [!IMPORTANT] Comparabilidad
> Nunca agregue ni compare directamente filas con distinto `unidad_id`. Los cuadros de denuncias absolutas (`numero`) tienen una escala distinta de las tasas (`tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`).

Véase el clasificador tabular en [dim_unidades](../classifications/dim_unidades.md) y la variable [unidad_id](../variables/unidad_id.md).

## Catálogo ({len(u_rows)} unidades)

{u_table}
""",
        ),
    )

    # 7. identificadores_y_claves.md
    _write_lf(
        concepts_dir / "identificadores_y_claves.md",
        _render_frontmatter_doc(
            concept_fm(
                "Columnas de Identificación y Claves Cruzables",
                "Definición de claves primarias, foráneas y claves canónicas categóricas para cruzar cuadros OBSCD y fuentes externas.",
                ["schema", "claves", "interoperabilidad"],
                "Identificadores y Claves Cruzables",
                "Identifiers and Join Keys",
                ["Claves Canónicas OBSCD", "Esquema Estrella OBSCD"],
                [
                    {"predicate": "skos:related", "path": "/variables/cuadro.md"},
                    {"predicate": "skos:related", "path": "/variables/categoria_concepto_id.md"},
                    {"predicate": "skos:related", "path": "/variables/sujeto_estadistico.md"},
                ],
            ),
            """# Columnas de Identificación y Claves Cruzables

## Descripción y Propósito

Estas columnas permiten enlazar filas del dataset unificado [obscd_dossier](../datasets/obscd_dossier.md) con las clasificaciones dimensionales ([Clasificaciones](../classifications/index.md)) y con otros conjuntos de datos bolivianos o internacionales sin ambigüedades ortográficas.

## Diccionario Semántico

| Columna | Ejemplo | Uso en Cruces |
| :--- | :--- | :--- |
| `id` | `2_1_1__VIOLENCIA_FAMILIAR` | Identificador único de serie temporal dentro de un cuadro (`id` + `fecha` es único). |
| `cuadro` | `2.1.1` | Clave foránea hacia [dim_cuadros](../classifications/dim_cuadros.md) (véase [cuadro](../variables/cuadro.md)). |
| `dimension_id` | `municipio` | Eje analítico normalizado. Unifica `Municipio` y `Municipios capitales de departamento y El Alto`. |
| `sujeto_estadistico` | `victima` | Distingue si la fila mide `hecho_denunciado`, `victima`, `sindicado`, `servidor_policial` o `infraestructura_policial` (véase [sujeto_estadistico](../variables/sujeto_estadistico.md)). |
| `categoria_concepto_id` | `BO-S:SANTA_CRUZ_DE_LA_SIERRA` | Clave categórica canónica cruzable entre cuadros del mismo eje temático (véase [categoria_concepto_id](../variables/categoria_concepto_id.md)). |
| `categoria_codigo_estandar` | `BO-S` / `BOL` / `F` | Código de estándar internacional (ISO 3166-2:BO, ISO 3166-1 alpha-3, ISO 5218, mes `01`–`12`, día `1`–`7`). |
| `categoria_concepto_uri` | `http://www.wikidata.org/entity/Q750` | Anclaje semántico enlazado a Wikidata o al espacio de conceptos DatosBolivia. |
""",
        ),
    )

    # 8. medidas_y_unidades.md
    _write_lf(
        concepts_dir / "medidas_y_unidades.md",
        _render_frontmatter_doc(
            concept_fm(
                "Columnas de Medidas, Unidades y Agregación",
                "Semántica de la variable cuantitativa valor, el indicador es_total, nivel, preliminar y las unidades normalizadas.",
                ["medidas", "unidades", "anti-doble-conteo"],
                "Medidas, Unidades y Agregación",
                "Measures, Units and Aggregation",
                ["Semántica de valor y es_total", "Regla de nivel jerárquico"],
                [
                    {"predicate": "skos:related", "path": "/variables/valor.md"},
                    {"predicate": "skos:related", "path": "/variables/es_total.md"},
                    {"predicate": "skos:related", "path": "/variables/nivel.md"},
                    {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                ],
            ),
            """# Columnas de Medidas, Unidades y Agregación

> [!WARNING] Regla Anti-Doble-Conteo
> Siempre filtre `WHERE es_total = FALSE` antes de sumar `valor` con `SUM(valor)`. Los cuadros del OBSCD incluyen filas agregadas (`TOTAL`, `Total`, `NACIONAL`) junto a sus componentes. Véase [No Doble Conteo](../rules/no_doble_conteo.md).

## Semántica de Variables

- [`valor`](../variables/valor.md): Magnitud observada en la celda Excel original.
- `unidad`, [`unidad_id`](../variables/unidad_id.md) y `unidad_uri`: Unidad textual original, identificador normalizado (`numero`, `tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`, etc.) y URI QUDT/DatosBolivia.
- [`es_total`](../variables/es_total.md): `TRUE` cuando la fila representa un total agregado o subtotal nacional (`TOTAL`, `Total`, `NACIONAL`).
- [`nivel`](../variables/nivel.md): Nivel jerárquico de la fila: `0` raíz o padre, `1` subcategoría indentada en Excel.
- [`preliminar`](../variables/preliminar.md): `TRUE` cuando la columna original lleva marcador `(p)` (ej. `2025(p)`).

## Regla de Jerarquías con Subtotales (`nivel`)

En cuadros bivariados con filas padre numéricas (ej. `3.1.2.2`: `Hombres` en `nivel=0` y grupos de edad en `nivel=1`), filtre **un solo nivel** (`nivel = 1` o `nivel = 0`) además de `es_total = FALSE` para no sumar padres e hijos simultáneamente.
""",
        ),
    )

    # 9. contexto_institucional.md
    _write_lf(
        concepts_dir / "contexto_institucional.md",
        _render_frontmatter_doc(
            concept_fm(
                "Columnas de Contexto Temático y Geográfico",
                "Metadatos de apartado, ámbito territorial, títulos y fuentes institucionales heredados del E-Dossier OBSCD.",
                ["contexto", "fuentes", "ambito"],
                "Contexto Institucional y Geográfico",
                "Institutional and Geographic Context",
                ["Apartados E-Dossier", "Fuentes Institucionales OBSCD"],
                [
                    {"predicate": "skos:related", "path": "/classifications/dim_cuadros.md"},
                    {"predicate": "skos:related", "path": "/variables/ambito_id.md"},
                    {"predicate": "skos:related", "path": "/references/metodologia_fuentes.md"},
                ],
            ),
            """# Columnas de Contexto Temático y Geográfico

## Semántica de Metadatos de Cuadro

- `apartado` / `apartado_id`: Sección temática principal del E-Dossier (01 al 13) y su slug normalizado.
- `subapartado`: Subsección departamental (`3.2 Estadísticas departamentales`..`11.2`).
- `ambito` / [`ambito_id`](../variables/ambito_id.md): Cobertura geográfica del cuadro (`BOLIVIA`, los 9 departamentos o `AMÉRICA LATINA Y EL CARIBE`).
- `ambito_iso`: Código ISO 3166-2:BO (`BO-H`..`BO-N`), `BO` o `ALC`.
- `ambito_ine_depto`: Código departamental del INE (`01`–`09`) o `00` para nivel nacional.
- `ambito_uri`: URI Wikidata del ámbito geográfico del cuadro.
- `titulo`: Título completo del cuadro estadístico.
- `fuente`: Fuente estadística primaria (`Policía Boliviana.` o `UNODC.`).
- `elaboracion`: Institución compiladora (`OBSCD.`).

Véase [dim_cuadros](../classifications/dim_cuadros.md) y [Metodología, Fuentes y Notas al Pie](../references/metodologia_fuentes.md).
""",
        ),
    )

    # 10. trazabilidad_excel.md
    _write_lf(
        concepts_dir / "trazabilidad_excel.md",
        _render_frontmatter_doc(
            concept_fm(
                "Columnas de Trazabilidad e Invertibilidad Excel",
                "Coordenadas físicas base-1 y nombres de archivo/hoja para auditoría biyectiva mediante unpivotr.",
                ["unpivotr", "invertibilidad", "linaje"],
                "Trazabilidad e Invertibilidad Excel",
                "Excel Traceability and Invertibility",
                ["Auditoría unpivotr", "Coordenadas de Celda Excel"],
                [
                    {"predicate": "skos:related", "path": "/variables/excel_row.md"},
                ],
            ),
            """# Columnas de Trazabilidad e Invertibilidad Excel

## Propósito

Cada registro de [obscd_dossier](../datasets/obscd_dossier.md) preserva la dirección exacta de la celda Excel de origen, permitiendo reconstruir la matriz original con `TableFlattener.invert()` y auditar cobertura del 100% mediante `verify_invertibility()`.

## Campos de Auditoría

- `archivo`: Nombre del archivo `.xlsx` descargado del portal OBSCD.
- `hoja`: Nombre de la pestaña de cálculo en el libro Excel.
- `columna_header`: Texto literal del encabezado de columna (ej. `2025(p)`, `Cantidad`).
- `categoria`, `categoria_padre` y `categoria_hoja`: Valores textuales crudos extraídos por `parse_hierarchy_tree` antes de la normalización semántica.
- [`excel_row`](../variables/excel_row.md) y `excel_col`: Coordenadas físicas base-1 de fila y columna en Excel.
""",
        ),
    )

    _write_lf(
        concepts_dir / "index.md",
        """# Conceptos Semánticos

* [Seguridad Ciudadana en Bolivia](seguridad_ciudadana.md) - Dominio principal que articula criminalidad denunciada, violencia e indicadores OBSCD.
* [Taxonomía Territorial](territorio.md) - Ámbitos, departamentos ISO 3166-2:BO / INE, municipios y países ISO 3166-1.
* [Taxonomía de Delitos](delito.md) - Tipos delictivos, grupos penales y tipos de violencia unificados.
* [Taxonomía Demográfica](demografia.md) - Sexo (ISO 5218), grupos etarios, temperancia y relación con el agresor.
* [Taxonomía Temporal](tiempo.md) - Años, meses (`01`–`12`), días (`1`–`7`) y franjas horarias.
* [Vocabulario de Unidades de Medida](unidades_medida.md) - Conteos, tasas por habitantes, densidades por km² y promedios diarios.
* [Identificadores y Claves Cruzables](identificadores_y_claves.md) - Semántica de `id`, `cuadro`, `dimension_id`, `sujeto_estadistico` y `categoria_concepto_id`.
* [Medidas, Unidades y Agregación](medidas_y_unidades.md) - Semántica de `valor`, `es_total`, `nivel`, `preliminar` y unidades.
* [Contexto Temático y Geográfico](contexto_institucional.md) - Apartados, códigos `ambito_iso` / INE, títulos y fuentes institucionales.
* [Trazabilidad e Invertibilidad Excel](trazabilidad_excel.md) - Coordenadas `excel_row`/`excel_col` y campos crudos `unpivotr`.
""",
    )


def _build_metrics(odkn_dir: Path, now: str) -> None:
    """Generate odkn/metrics/* (type: Metric, with lineage, NO contracts)."""
    metrics_dir = odkn_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    _write_lf(
        metrics_dir / "denuncias_absolutas.md",
        _render_frontmatter_doc(
            {
                "type": "Metric",
                "title": "Denuncias Registradas (Conteo Absoluto)",
                "description": "Conteo anual de denuncias recibidas por la Policía Boliviana según tipología, territorio o perfil demográfico.",
                "tags": ["metrica", "denuncias", "conteo", "TLP:CLEAR"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "src-dossier",
                        "resource": "/datasets/obscd_dossier.md",
                        "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                    },
                    {
                        "id": "src-unidades",
                        "resource": "/classifications/dim_unidades.md",
                        "title": "Clasificador de Unidades de Medida (dim_unidades)",
                    },
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Denuncias Registradas (Conteo Absoluto)",
                            "en": "Registered Crime Reports (Absolute Count)",
                        },
                        "alt_label": {"es": ["Conteo de Denuncias", "Volumen Absoluto OBSCD"]},
                    },
                    "lineage": [
                        {
                            "relation": "prov:wasDerivedFrom",
                            "path": "/datasets/obscd_dossier.md",
                            "title": "Dataset consolidado obscd_dossier",
                        },
                        {
                            "relation": "prov:used",
                            "path": "/classifications/dim_unidades.md",
                            "title": "Clasificador de unidades dim_unidades",
                        },
                    ],
                    "relations": [
                        {"predicate": "skos:related", "path": "/concepts/unidades_medida.md"},
                        {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                        {"predicate": "skos:relatedMatch", "ref": "qudt:NUM"},
                    ],
                },
            },
            """# Denuncias Registradas (Conteo Absoluto)

## Definición Operativa

Mide el número absoluto de denuncias registradas (`unidad_id = 'numero'`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] conforme a [dim_unidades](../classifications/dim_unidades.md)[^src-unidades] y [Vocabulario de Unidades de Medida](../concepts/unidades_medida.md).

$$\\text{Denuncias}(t, g, c) = \\sum_{i \\in (t, g, c)} \\text{valor}_i \\quad \\text{con } \\texttt{es\\_total} = \\text{FALSE}$$

## Regla de Agregación

- Filtre siempre `unidad_id = 'numero'` y `es_total = FALSE`.
- En tablas con filas padre numéricas (`nivel = 0` y `nivel = 1`), seleccione un único `nivel` para evitar duplicación. Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).
- Verifique `sujeto_estadistico` antes de comparar `hecho_denunciado` con `victima` o `sindicado`.

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-unidades]: Clasificador `dim_unidades` (`unidad_id = 'numero'`).
""",
        ),
    )

    _write_lf(
        metrics_dir / "tasas_e_indicadores.md",
        _render_frontmatter_doc(
            {
                "type": "Metric",
                "title": "Tasas, Densidades y Promedios Diarios",
                "description": "Indicadores normalizados por población (100k o 1k hab.), superficie (100 o 1000 km²) y tiempo (365 días).",
                "tags": ["metrica", "tasas", "densidad", "indicadores", "TLP:CLEAR"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "src-dossier",
                        "resource": "/datasets/obscd_dossier.md",
                        "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                    },
                    {
                        "id": "src-unidades",
                        "resource": "/classifications/dim_unidades.md",
                        "title": "Clasificador de Unidades de Medida (dim_unidades)",
                    },
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Tasas, Densidades y Promedios Diarios",
                            "en": "Rates, Spatial Densities and Daily Averages",
                        },
                        "alt_label": {
                            "es": [
                                "Tasa por 100.000 habitantes",
                                "Densidad por km²",
                                "Promedio diario",
                            ]
                        },
                    },
                    "lineage": [
                        {
                            "relation": "prov:wasDerivedFrom",
                            "path": "/datasets/obscd_dossier.md",
                            "title": "Dataset consolidado obscd_dossier",
                        },
                        {
                            "relation": "prov:used",
                            "path": "/classifications/dim_unidades.md",
                            "title": "Clasificador de unidades dim_unidades",
                        },
                    ],
                    "relations": [
                        {"predicate": "skos:related", "path": "/concepts/unidades_medida.md"},
                        {"predicate": "skos:related", "path": "/rules/datos_preliminares_2025.md"},
                    ],
                },
            },
            """# Tasas, Densidades y Promedios Diarios

## Fórmulas de Referencia (Apartado 13 e Internacional)

Extraídos de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] y clasificados por `unidad_id` en [dim_unidades](../classifications/dim_unidades.md)[^src-unidades]:

- **Tasa por 100.000 habitantes (`tasa_100k_hab`):**
  $$\\text{Tasa}_{100\\text{k}} = \\frac{\\text{Denuncias}}{\\text{Población proyectada INE}} \\times 100\\,000$$
- **Densidad territorial (`tasa_100_km2`, `tasa_1000_km2`):**
  $$\\text{Densidad}_k = \\frac{\\text{Denuncias}}{\\text{Superficie (km}^2\\text{)}} \\times k$$
- **Promedio diario (`promedio_diario_anual`):**
  $$\\text{Denuncias por día} = \\frac{\\text{Denuncias anuales}}{365}$$

> [!NOTE] Cambio de Base Poblacional (2024+)
> A partir de la gestión 2024, el OBSCD calcula las tasas poblacionales usando la proyección INE revisión 2025. Véase [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Vocabulario de Unidades de Medida](../concepts/unidades_medida.md).

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-unidades]: Clasificador `dim_unidades` de tasas, densidades y promedios.
""",
        ),
    )

    _write_lf(
        metrics_dir / "index.md",
        """# Métricas e Indicadores

* [Denuncias Registradas (Conteo Absoluto)](denuncias_absolutas.md) - Fórmula y reglas de agregación sin doble conteo.
* [Tasas, Densidades y Promedios Diarios](tasas_e_indicadores.md) - Definición matemática de tasas poblacionales, densidades territoriales y promedios diarios.
""",
    )


def _build_computations(odkn_dir: Path, now: str) -> None:
    """Generate 4 type: Attested Computation docs (DuckDB SQL, 1 fenced block under # Computation)."""
    comp_dir = odkn_dir / "computations"
    comp_dir.mkdir(parents=True, exist_ok=True)

    specs: list[dict[str, Any]] = [
        {
            "filename": "cruce_nacional_departamental.md",
            "title": "Cruce Nacional vs Departamental y Municipal",
            "description": "Consulta DuckDB reproducible para cruzar denuncias en ciudades capitales (cuadros nacionales) con cuadros municipales departamentales.",
            "tags": ["computation", "join", "sql", "duckdb", "territorio", "TLP:CLEAR"],
            "parameters": [
                {
                    "name": "cuadro_capitales",
                    "type": "string",
                    "description": "Código del cuadro nacional de ciudades capitales y El Alto (por defecto '2.1.3').",
                },
                {
                    "name": "cuadro_departamental",
                    "type": "string",
                    "description": "Código del cuadro municipal departamental a cruzar (por defecto '9.2.7.1.1').",
                },
            ],
            "sources": [
                {
                    "id": "src-dossier",
                    "resource": "/datasets/obscd_dossier.md",
                    "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                },
                {
                    "id": "src-territorios",
                    "resource": "/classifications/dim_territorios.md",
                    "title": "Clasificador Territorial Armonizado (dim_territorios)",
                },
            ],
            "lineage": [
                {"relation": "prov:used", "path": "/datasets/obscd_dossier.md"},
                {"relation": "prov:used", "path": "/classifications/dim_territorios.md"},
            ],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/territorio.md"},
                {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
            ],
            "intro": (
                "Permite comparar los registros de capitales de departamento y El Alto (ej. cuadro `2.1.3` con `ambito = BOLIVIA`) "
                "en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] frente al desglose municipal de un departamento específico "
                "(ej. `9.2.7.1.1` de Santa Cruz), gracias a la clave unificada `categoria_concepto_id` de "
                "[dim_territorios](../classifications/dim_territorios.md)[^src-territorios] y [Taxonomía Territorial](../concepts/territorio.md)."
            ),
            "sql": """WITH cap AS (
  SELECT anio, categoria_concepto_id, valor AS total_alta_connotacion
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_capitales AND NOT es_total
),
prop_sc AS (
  SELECT anio, categoria_concepto_id, valor AS delitos_propiedad
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_departamental AND NOT es_total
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
ORDER BY cap.anio, municipio;""",
            "footnotes": [
                "[^src-dossier]: Dataset principal `obscd_dossier`.",
                "[^src-territorios]: Clasificador territorial `dim_territorios`.",
            ],
        },
        {
            "filename": "cruce_victima_sindicado.md",
            "title": "Cruce Víctima vs Sindicado",
            "description": "Consulta DuckDB reproducible para contrastar perfiles demográficos, etarios y de temperancia entre víctimas y sindicados.",
            "tags": ["computation", "join", "sql", "duckdb", "demografia", "TLP:CLEAR"],
            "parameters": [
                {
                    "name": "cuadro_victimas",
                    "type": "string",
                    "description": "Código del cuadro de víctimas por sexo y grupo de edad (por defecto '3.1.2.2').",
                },
                {
                    "name": "cuadro_sindicados",
                    "type": "string",
                    "description": "Código del cuadro de sindicados por sexo y grupo de edad (por defecto '3.1.2.6').",
                },
            ],
            "sources": [
                {
                    "id": "src-dossier",
                    "resource": "/datasets/obscd_dossier.md",
                    "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                },
                {
                    "id": "src-demografia",
                    "resource": "/classifications/dim_demografia.md",
                    "title": "Clasificador Demográfico y Conductual (dim_demografia)",
                },
            ],
            "lineage": [
                {"relation": "prov:used", "path": "/datasets/obscd_dossier.md"},
                {"relation": "prov:used", "path": "/classifications/dim_demografia.md"},
            ],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/demografia.md"},
                {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
            ],
            "intro": (
                "Contrasta la distribución por sexo, grupo de edad o temperancia de víctimas frente a sindicados "
                "en un mismo delito y ámbito territorial dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier], "
                "aplicando `NOT es_total AND nivel = 1` y el vocabulario [dim_demografia](../classifications/dim_demografia.md)[^src-demografia] "
                "([Taxonomía Demográfica](../concepts/demografia.md))."
            ),
            "sql": """WITH vic AS (
  SELECT ambito_iso, anio, categoria_concepto_id, categoria_normalizada, valor AS victimas
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_victimas AND NOT es_total AND nivel = 1
),
sin AS (
  SELECT ambito_iso, anio, categoria_concepto_id, valor AS sindicados
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_sindicados AND NOT es_total AND nivel = 1
)
SELECT
  vic.anio,
  vic.categoria_normalizada AS sexo_y_edad,
  vic.victimas,
  sin.sindicados
FROM vic
JOIN sin USING (ambito_iso, anio, categoria_concepto_id)
ORDER BY vic.anio, vic.categoria_normalizada;""",
            "footnotes": [
                "[^src-dossier]: Dataset principal `obscd_dossier`.",
                "[^src-demografia]: Clasificador demográfico `dim_demografia`.",
            ],
        },
        {
            "filename": "cruce_delitos_indicadores.md",
            "title": "Cruce Denuncias Absolutas vs Tasas e Indicadores",
            "description": "Consulta DuckDB reproducible para relacionar volúmenes absolutos de denuncias con tasas por habitantes, densidad territorial y promedios diarios.",
            "tags": ["computation", "join", "sql", "duckdb", "indicadores", "TLP:CLEAR"],
            "parameters": [
                {
                    "name": "cuadro_absoluto",
                    "type": "string",
                    "description": "Código del cuadro en conteos absolutos (por defecto '2.1.1').",
                },
                {
                    "name": "cuadro_indicador",
                    "type": "string",
                    "description": "Código del cuadro de indicador/densidad correspondiente (por defecto '13.3.1.1').",
                },
            ],
            "sources": [
                {
                    "id": "src-dossier",
                    "resource": "/datasets/obscd_dossier.md",
                    "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                },
                {
                    "id": "src-unidades",
                    "resource": "/classifications/dim_unidades.md",
                    "title": "Clasificador de Unidades de Medida (dim_unidades)",
                },
            ],
            "lineage": [
                {"relation": "prov:used", "path": "/datasets/obscd_dossier.md"},
                {"relation": "prov:used", "path": "/classifications/dim_unidades.md"},
            ],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/delito.md"},
                {"predicate": "skos:related", "path": "/concepts/unidades_medida.md"},
                {"predicate": "skos:related", "path": "/metrics/tasas_e_indicadores.md"},
            ],
            "intro": (
                "Combina cuadros absolutos (`unidad_id = 'numero'`) con indicadores derivados (`tasa_100_km2`, "
                "`promedio_diario_anual`, `tasa_100k_hab`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] "
                "usando `ambito_iso`, `anio` y `categoria_concepto_id`, respetando la separación metrológica definida en "
                "[dim_unidades](../classifications/dim_unidades.md)[^src-unidades], [Taxonomía de Delitos](../concepts/delito.md) "
                "y [Vocabulario de Unidades](../concepts/unidades_medida.md)."
            ),
            "sql": """SELECT
  a.anio,
  a.categoria_hoja_normalizada AS grupo_delito,
  a.valor AS denuncias_absolutas,
  t.valor AS denuncias_por_100_km2
FROM 'data/processed/obscd_dossier.parquet' a
JOIN 'data/processed/obscd_dossier.parquet' t
  USING (ambito_iso, anio, categoria_concepto_id)
WHERE a.cuadro = $cuadro_absoluto
  AND t.cuadro = $cuadro_indicador
  AND NOT a.es_total
ORDER BY a.anio, a.valor DESC;""",
            "footnotes": [
                "[^src-dossier]: Dataset principal `obscd_dossier`.",
                "[^src-unidades]: Clasificador de unidades de medida `dim_unidades`.",
            ],
        },
        {
            "filename": "cruce_externo_bolivia.md",
            "title": "Cruce con Fuentes Externas de Bolivia (INE / Censo / UNODC)",
            "description": "Consulta DuckDB y claves de interoperabilidad para enlazar datos OBSCD con proyecciones del INE, Censo 2024 o catálogos externos.",
            "tags": [
                "computation",
                "join",
                "sql",
                "duckdb",
                "ine",
                "interoperabilidad",
                "TLP:CLEAR",
            ],
            "parameters": [
                {
                    "name": "cuadro_fuente",
                    "type": "string",
                    "description": "Código del cuadro OBSCD departamental o nacional a proyectar con claves ISO/INE (por defecto '2.1.2').",
                },
                {
                    "name": "anio_objetivo",
                    "type": "integer",
                    "description": "Año calendario de corte para el cruce con proyecciones externas (ej. 2024).",
                },
            ],
            "sources": [
                {
                    "id": "src-dossier",
                    "resource": "/datasets/obscd_dossier.md",
                    "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                },
                {
                    "id": "src-territorios",
                    "resource": "/classifications/dim_territorios.md",
                    "title": "Clasificador Territorial Armonizado (dim_territorios)",
                },
            ],
            "lineage": [
                {"relation": "prov:used", "path": "/datasets/obscd_dossier.md"},
                {"relation": "prov:used", "path": "/classifications/dim_territorios.md"},
            ],
            "relations": [
                {"predicate": "skos:related", "path": "/concepts/territorio.md"},
                {"predicate": "dct:spatial", "ref": "wd:Q750"},
            ],
            "intro": (
                "Prepara agregados por departamento o país de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] "
                "con claves estándar compatibles con proyecciones del INE, Censo 2024, UNODC y catálogos DatosBolivia "
                "([dim_territorios](../classifications/dim_territorios.md)[^src-territorios], [Taxonomía Territorial](../concepts/territorio.md)):\n\n"
                "1. **Departamentos de Bolivia:** `ambito_iso` (`BO-H`..`BO-N`) o `ambito_ine_depto` (`01`–`09`).\n"
                "2. **Países de América Latina:** `categoria_codigo_estandar` (ISO 3166-1 alpha-3: `BOL`, `ARG`, `BRA`, `CHL`, etc.) o `categoria_concepto_uri` (Wikidata).\n"
                "3. **Dimensión Sexo:** `categoria_codigo_estandar` (`M`, `F`, `U`, estándar ISO 5218)."
            ),
            "sql": """SELECT
  t.codigo_estandar AS departamento_iso,
  f.ambito_ine_depto,
  t.nombre_canonico AS departamento,
  t.concepto_uri AS wikidata_uri,
  f.anio,
  SUM(f.valor) AS denuncias
FROM 'data/processed/obscd_dossier.parquet' f
JOIN 'data/processed/dimensiones/dim_territorios.parquet' t
  ON t.territorio_id = f.categoria_concepto_id
WHERE f.cuadro = $cuadro_fuente
  AND f.anio = $anio_objetivo
  AND f.unidad_id = 'numero'
  AND NOT f.es_total
GROUP BY 1, 2, 3, 4, 5
ORDER BY denuncias DESC;""",
            "footnotes": [
                "[^src-dossier]: Dataset principal `obscd_dossier`.",
                "[^src-territorios]: Clasificador territorial `dim_territorios`.",
            ],
        },
    ]

    for spec in specs:
        fm: dict[str, Any] = {
            "type": "Attested Computation",
            "title": spec["title"],
            "description": spec["description"],
            "runtime": "duckdb",
            "parameters": spec["parameters"],
            "tags": spec["tags"],
            "status": "stable",
            "generated": {"by": GENERATED_ACTOR, "at": now},
            "sources": spec["sources"],
            "x-odkn": {
                "labels": {"pref_label": {"es": spec["title"]}},
                "lineage": spec["lineage"],
                "relations": spec["relations"],
            },
        }
        footnotes = "\n".join(spec["footnotes"])
        body = f"""# {spec["title"]}

## Propósito

{spec["intro"]}

# Computation

```sql
{spec["sql"]}
```

{footnotes}
"""
        _write_lf(comp_dir / spec["filename"], _render_frontmatter_doc(fm, body))

    _write_lf(
        comp_dir / "index.md",
        """# Cómputos Atestiguables (DuckDB SQL)

* [Cruce Nacional vs Departamental y Municipal](cruce_nacional_departamental.md) - Empate de capitales (`2.1.3`) con municipios departamentales (`9.2.7.1.1`).
* [Cruce Víctima vs Sindicado](cruce_victima_sindicado.md) - Contraste demográfico usando `sujeto_estadistico` y `nivel = 1`.
* [Cruce Denuncias Absolutas vs Indicadores](cruce_delitos_indicadores.md) - Relación entre conteos absolutos (`2.1.1`) y densidad territorial (`13.3.1.1`).
* [Cruce con Fuentes Externas de Bolivia](cruce_externo_bolivia.md) - Proyección con códigos ISO 3166-2:BO, INE, ISO 3166-1 alpha-3 e ISO 5218.
""",
    )


def _build_rules(odkn_dir: Path, dims: dict[str, pd.DataFrame], now: str) -> None:
    """Generate 3 type: Rule docs (NO contracts, NO lineage)."""
    rules_dir = odkn_dir / "rules"
    rules_dir.mkdir(parents=True, exist_ok=True)

    dim_c = dims["dim_cuadros"]
    fuentes_counts = dim_c["fuente"].value_counts().to_dict()
    n_policia = int(fuentes_counts.get("Policía Boliviana.", 0))
    n_unodc = int(fuentes_counts.get("UNODC.", 0))

    _write_lf(
        rules_dir / "no_doble_conteo.md",
        _render_frontmatter_doc(
            {
                "type": "Rule",
                "title": "Regla Normativa Anti-Doble-Conteo y Jerarquías",
                "description": "Restricciones obligatorias sobre es_total, nivel, sujeto_estadistico y unidad_id para evitar duplicación al agregar observaciones OBSCD.",
                "tags": ["rule", "anti-doble-conteo", "agregacion", "calidad", "TLP:CLEAR"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "src-metodologia",
                        "resource": "/references/metodologia_fuentes.md",
                        "title": "Metodología, Fuentes Institucionales y Notas al Pie",
                    }
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Regla Anti-Doble-Conteo OBSCD",
                            "en": "OBSCD Anti-Double-Counting Rule",
                        }
                    },
                    "relations": [
                        {"predicate": "skos:related", "path": "/variables/es_total.md"},
                        {"predicate": "skos:related", "path": "/variables/nivel.md"},
                        {"predicate": "skos:related", "path": "/variables/sujeto_estadistico.md"},
                        {"predicate": "skos:related", "path": "/variables/unidad_id.md"},
                    ],
                },
            },
            """# Regla Normativa Anti-Doble-Conteo y Jerarquías

## Reglas Obligatorias de Consulta

Para toda agregación sobre [E-Dossier OBSCD](../datasets/obscd_dossier.md) conforme a [Metodología y Fuentes](../references/metodologia_fuentes.md)[^src-metodologia]:

1. **Excluir totales precalculados:** Aplique siempre `WHERE es_total = FALSE` antes de ejecutar `SUM(valor)`. Las filas `TOTAL`, `Total` y `NACIONAL` coexisten con sus componentes para preservar invertibilidad Excel ([es_total](../variables/es_total.md)).
2. **Fijar un único nivel jerárquico:** En cuadros bivariados con subtotales padre numéricos (ej. `3.1.2.2`, `Hombres` en `nivel = 0` y grupos etarios en `nivel = 1`), filtre estrictamente `nivel = 1` o `nivel = 0`, nunca ambos ([nivel](../variables/nivel.md)).
3. **No sumar distintos sujetos estadísticos:** Nunca mezcle `hecho_denunciado`, `victima`, `sindicado`, `servidor_policial` e `infraestructura_policial` en una misma suma ([sujeto_estadistico](../variables/sujeto_estadistico.md)).
4. **No mezclar escalas de unidad:** Restrinja toda suma aditiva a `unidad_id = 'numero'`; jamás sume tasas o densidades ([unidad_id](../variables/unidad_id.md)).
5. **No sumar cuadros que cubren la misma población desde ejes distintos:** Cada cuadro (`cuadro`) desagrega un mismo universo por una dimensión distinta (departamento, delito, mes, sexo/edad); agregue siempre dentro de un único `cuadro` o cruce mediante claves canónicas.

[^src-metodologia]: Compilación metodológica del E-Dossier OBSCD (`references/metodologia_fuentes.md`).
""",
        ),
    )

    _write_lf(
        rules_dir / "datos_preliminares_2025.md",
        _render_frontmatter_doc(
            {
                "type": "Rule",
                "title": "Regla sobre Cifras Preliminares 2025(p) y Proyecciones INE REV 2025",
                "description": "Criterios metodológicos para interpretar la gestión preliminar 2025(p) y el cambio de denominador poblacional INE REV 2025 desde 2024.",
                "tags": ["rule", "preliminar", "ine", "2025", "series-temporales", "TLP:CLEAR"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "src-metodologia",
                        "resource": "/references/metodologia_fuentes.md",
                        "title": "Metodología, Fuentes Institucionales y Notas al Pie",
                    }
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Regla de Cifras Preliminares 2025(p) e INE REV 2025",
                            "en": "2025(p) Preliminary Figures and INE REV 2025 Rule",
                        }
                    },
                    "relations": [
                        {"predicate": "skos:related", "path": "/variables/preliminar.md"},
                        {"predicate": "skos:related", "path": "/variables/anio.md"},
                        {"predicate": "skos:related", "path": "/metrics/tasas_e_indicadores.md"},
                    ],
                },
            },
            """# Regla sobre Cifras Preliminares 2025(p) y Proyecciones INE REV 2025

## Alcance Normativo

Al analizar series longitudinales en [E-Dossier OBSCD](../datasets/obscd_dossier.md) conforme a [Metodología y Fuentes](../references/metodologia_fuentes.md)[^src-metodologia]:

1. **Etiquetado obligatorio de cifras preliminares:** Toda observación de la gestión `2025` proviene de columnas marcadas con `(p)` y lleva `preliminar = TRUE` ([preliminar](../variables/preliminar.md)). Todo reporte o cálculo que incluya 2025 debe indicar explícitamente su carácter preliminar (`2025p`) y presentar además el cierre consolidado `2019–2024` cuando se estimen variaciones de largo plazo.
2. **Ruptura de denominador poblacional desde 2024:** A partir de la gestión 2024, el OBSCD calcula las tasas poblacionales (`tasa_100k_hab`, `tasa_1000_hab`) con la población proyectada del **INE revisión 2025**. Las comparaciones de tasas 2019–2023 frente a 2024–2025(p) deben advertir este cambio de proyección demográfica.

[^src-metodologia]: Compilación metodológica del E-Dossier OBSCD (`references/metodologia_fuentes.md`).
""",
        ),
    )

    _write_lf(
        rules_dir / "alcance_fuentes_unodc.md",
        _render_frontmatter_doc(
            {
                "type": "Rule",
                "title": "Regla de Separación entre Fuentes Policía Boliviana y UNODC",
                "description": "Delimitación metodológica entre los cuadros nacionales/subnacionales de la Policía Boliviana y los cuadros comparativos internacionales de UNODC (1.1.1–1.1.5).",
                "tags": ["rule", "unodc", "policia-boliviana", "comparabilidad", "TLP:CLEAR"],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "src-metodologia",
                        "resource": "/references/metodologia_fuentes.md",
                        "title": "Metodología, Fuentes Institucionales y Notas al Pie",
                    }
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Regla de Alcance Policía Boliviana vs UNODC",
                            "en": "Policía Boliviana vs UNODC Source Scope Rule",
                        }
                    },
                    "relations": [
                        {"predicate": "skos:related", "path": "/classifications/dim_cuadros.md"},
                        {"predicate": "skos:related", "path": "/references/metodologia_fuentes.md"},
                    ],
                },
            },
            f"""# Regla de Separación entre Fuentes Policía Boliviana y UNODC

## Separación de Dominios Estadísticos

El E-Dossier OBSCD integra dos fuentes estadísticas con definiciones y cobertura diferenciadas ([Metodología y Fuentes](../references/metodologia_fuentes.md)[^src-metodologia]):

1. **Policía Boliviana ({n_policia} cuadros en la extracción actual):** Registros administrativos de denuncias, víctimas, sindicados y capacidad policial en Bolivia (`ambito_iso` en `BO` y `BO-H`..`BO-N`).
2. **UNODC ({n_unodc} cuadros en la extracción actual, apartado `01`, cuadros `1.1.1` a `1.1.5`):** Comparativo internacional de América Latina y el Caribe (`ambito_iso = 'ALC'`), cuya categoría de **homicidio intencional** agrupa asesinato, feminicidio, infanticidio y parricidio bajo el estándar internacional ICCS.

**Regla:** Nunca agregue ni concilie directamente tasas o conteos de los cuadros `1.1.1`–`1.1.5` (UNODC) con los cuadros internos del apartado `04 Delitos contra la vida` (Policía Boliviana) sin documentar la equivalencia de definiciones operativas.

[^src-metodologia]: Compilación metodológica del E-Dossier OBSCD (`references/metodologia_fuentes.md`).
""",
        ),
    )

    _write_lf(
        rules_dir / "index.md",
        """# Reglas Normativas y Metodológicas

* [Regla Anti-Doble-Conteo y Jerarquías](no_doble_conteo.md) - Restricciones obligatorias sobre `es_total`, `nivel`, `sujeto_estadistico` y `unidad_id`.
* [Cifras Preliminares 2025(p) e INE REV 2025](datos_preliminares_2025.md) - Tratamiento de `preliminar = TRUE` y ruptura de proyecciones poblacionales desde 2024.
* [Separación Policía Boliviana vs UNODC](alcance_fuentes_unodc.md) - Criterios de comparabilidad entre registros nacionales y el apartado internacional `1.1.1`–`1.1.5`.
""",
    )


def _build_references(
    odkn_dir: Path,
    dims: dict[str, pd.DataFrame],
    now: str,
) -> None:
    """Generate odkn/references/* (metodologia_fuentes.md + informes_y_estudios.md)."""
    refs_dir = odkn_dir / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)

    dim_c = dims["dim_cuadros"]
    fuentes_counts = dim_c["fuente"].value_counts().to_dict()
    fuentes_rows = [[k, int(v)] for k, v in fuentes_counts.items()]

    all_notes: dict[str, list[str]] = {}
    for _, row in dim_c.iterrows():
        raw_notes = _strip_ipi(str(row.get("notas") or "")).strip()
        if not raw_notes:
            continue
        for part in raw_notes.split("|"):
            note = part.strip()
            if not note:
                continue
            all_notes.setdefault(note, []).append(str(row["cuadro"]))
    note_rows = [
        [note, len(cuadros), ", ".join(cuadros[:5]) + ("..." if len(cuadros) > 5 else "")]
        for note, cuadros in sorted(all_notes.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]
    notes_table = (
        _md_table(["Nota metodológica", "Cuadros", "Ejemplos"], note_rows, [":---", "---:", ":---"])
        if note_rows
        else "_No se encontraron notas al pie en esta extracción._"
    )

    _write_lf(
        refs_dir / "metodologia_fuentes.md",
        _render_frontmatter_doc(
            {
                "type": "Reference",
                "title": "Metodología, Fuentes Institucionales y Notas al Pie",
                "description": "Compilación de fuentes estadísticas (Policía Boliviana y UNODC), alcance poblacional INE REV 2025 y notas metodológicas del E-Dossier.",
                "tags": [
                    "metodologia",
                    "fuentes",
                    "notas",
                    "ine",
                    "policia-boliviana",
                    "unodc",
                    "TLP:CLEAR",
                ],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "obscd-dossier",
                        "resource": OBSCD_PORTAL_URL,
                        "title": "E-Dossier de Seguridad Ciudadana — OBSCD",
                    }
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Metodología, Fuentes y Notas al Pie del E-Dossier OBSCD",
                            "en": "OBSCD E-Dossier Methodology, Sources and Footnotes",
                        }
                    },
                    "relations": [
                        {"predicate": "skos:related", "path": "/classifications/dim_cuadros.md"},
                        {"predicate": "skos:related", "path": "/rules/no_doble_conteo.md"},
                        {"predicate": "skos:related", "path": "/rules/datos_preliminares_2025.md"},
                        {"predicate": "skos:related", "path": "/rules/alcance_fuentes_unodc.md"},
                    ],
                },
            },
            f"""# Metodología, Fuentes Institucionales y Notas al Pie

Compilación metodológica extraída dinámicamente del catálogo maestro [dim_cuadros](../classifications/dim_cuadros.md) del E-Dossier OBSCD[^obscd-dossier].

## Distribución de Fuentes en los {len(dim_c)} Cuadros

{_md_table(["Fuente", "Cuadros"], fuentes_rows, [":---", "---:"])}

## Consideraciones Metodológicas Clave

1. **Cifras Preliminares (`preliminar = TRUE`):** La gestión 2025 lleva el sufijo `(p)` en los cuadros nacionales y departamentales ([Datos Preliminares 2025](../rules/datos_preliminares_2025.md)).
2. **Proyecciones Poblacionales (INE REV 2025):** A partir de la gestión 2024, el cálculo de tasas poblacionales se realizó conforme a la población proyectada del INE revisión 2025.
3. **Comparativo Internacional (UNODC):** Los cuadros `1.1.1` a `1.1.5` provienen de UNODC para América Latina y el Caribe; su definición de homicidio intencional incluye asesinato, feminicidio, infanticidio y parricidio ([Alcance Fuentes UNODC](../rules/alcance_fuentes_unodc.md)).
4. **Anti-Doble-Conteo:** Nunca sumar cuadros de distinto `sujeto_estadistico` ni incluir filas con `es_total = TRUE` ([No Doble Conteo](../rules/no_doble_conteo.md)).

## Notas Metodológicas Capturadas de las Hojas Excel ({len(note_rows)} notas únicas)

{notes_table}

[^obscd-dossier]: E-Dossier de Seguridad Ciudadana — OBSCD.
""",
        ),
    )

    _write_lf(
        refs_dir / "informes_y_estudios.md",
        _render_frontmatter_doc(
            {
                "type": "Reference",
                "title": "Informes Analíticos, Observatorios Comparados y Bibliografía Verificada",
                "description": "Catálogo de los 6 informes analíticos del repositorio OBSCD, sus tablas derivadas, la matriz de 38 observatorios comparados y las 28 referencias académicas verificadas.",
                "tags": [
                    "informes",
                    "estudios",
                    "observatorios",
                    "bibliografia",
                    "auditoria",
                    "TLP:CLEAR",
                ],
                "status": "stable",
                "generated": {"by": GENERATED_ACTOR, "at": now},
                "sources": [
                    {
                        "id": "repo-reports",
                        "resource": f"{REPO_BLOB_BASE}/reports/INFORME_INTEGRADO_OBSCD.md",
                        "title": "Informe Integrado OBSCD (2019–2025p)",
                    },
                    {
                        "id": "src-dossier",
                        "resource": "/datasets/obscd_dossier.md",
                        "title": "E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)",
                    },
                ],
                "x-odkn": {
                    "labels": {
                        "pref_label": {
                            "es": "Informes Analíticos y Bibliografía OBSCD",
                            "en": "OBSCD Analytical Reports and Verified Bibliography",
                        }
                    },
                    "relations": [
                        {"predicate": "skos:related", "path": "/references/metodologia_fuentes.md"},
                        {"predicate": "skos:related", "path": "/concepts/seguridad_ciudadana.md"},
                    ],
                },
            },
            f"""# Informes Analíticos, Observatorios Comparados y Bibliografía Verificada

Síntesis documental de los informes analíticos construidos sobre [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] y publicados en la carpeta `reports/` del repositorio[^repo-reports].

## Informes Analíticos del Repositorio (6 documentos)

| Informe | Alcance Principal | Enlace en Repositorio |
| :--- | :--- | :--- |
| `01_metricas_departamentales.md` | Nivel nacional (`BO`), 9 departamentos (`BO-B`–`BO-T`), 11 series delictivas, capacidad policial 2024 y comparativo UNODC ALC. | [Ver informe]({REPO_BLOB_BASE}/reports/01_metricas_departamentales.md) |
| `02_metricas_municipales.md` | Distribución, dinámica temporal y concentración espacial municipal (capitales, El Alto y resto de municipios, 2019–2025p). | [Ver informe]({REPO_BLOB_BASE}/reports/02_metricas_municipales.md) |
| `03_estudios_y_observatorios_comparados.md` | Contraste institucional del OBSCD frente a 38 observatorios, encuestas de victimización y estándares internacionales (UNODC ICCS, OEA, BID, INEGI, DANE, etc.). | [Ver informe]({REPO_BLOB_BASE}/reports/03_estudios_y_observatorios_comparados.md) |
| `04_revision_bibliografica_academica.md` | Revisión sistemática de 28 fuentes académicas verificadas sobre seguridad ciudadana, violencia de género, cifra negra y análisis espacial en Bolivia y ALC. | [Ver informe]({REPO_BLOB_BASE}/reports/04_revision_bibliografica_academica.md) |
| `05_auditoria_calidad.md` | Auditoría independiente de calidad y reproducibilidad sobre datos, scripts de análisis e informes (dictamen APROBADO). | [Ver informe]({REPO_BLOB_BASE}/reports/05_auditoria_calidad.md) |
| `INFORME_INTEGRADO_OBSCD.md` | Síntesis ejecutiva integrada de hallazgos departamentales, municipales y revisión comparada. | [Ver informe]({REPO_BLOB_BASE}/reports/INFORME_INTEGRADO_OBSCD.md) |

## Tablas Analíticas Derivadas y Catálogos Bibliográficos (`reports/tables/`)

- **Paneles territoriales:** `metricas_departamentales_resumen.csv` (110 × 37), `metricas_municipales_completas.csv` (500 × 30), `metricas_capitales_y_el_alto.csv` (110 × 47), `resumen_municipios_cobertura.csv` (114 × 20), `concentracion_espacial_municipal.csv` (243 × 16).
- **Anomalías y capacidad policial:** `anomalias_y_perfiles_departamentales.csv` (712 × 11) y `capacidad_policial_departamental_2024.csv` (10 × 26).
- **Evidencia comparada y bibliografía:** `matriz_observatorios_comparados.csv` (38 observatorios/sistemas) y `bibliografia_academica_verificada.csv` (28 referencias académicas verificadas).

[^repo-reports]: Informe Integrado OBSCD en el repositorio oficial (`reports/INFORME_INTEGRADO_OBSCD.md`).
[^src-dossier]: Dataset base `obscd_dossier` del E-Dossier OBSCD.
""",
        ),
    )

    _write_lf(
        refs_dir / "index.md",
        """# Referencias Metodológicas e Informes

* [Metodología, Fuentes y Notas al Pie](metodologia_fuentes.md) - Distribución Policía Boliviana / UNODC, consideraciones metodológicas y todas las notas al pie de Excel.
* [Informes Analíticos y Estudios Comparados](informes_y_estudios.md) - Catálogo de los 6 informes analíticos, 38 observatorios comparados y 28 referencias bibliográficas verificadas.
""",
    )


def _build_sidecars_and_manifest(
    odkn_dir: Path,
    sidecar_specs: dict[str, dict[str, Any]],
    now: str,
) -> tuple[Path, list[str]]:
    """Generate .odkn/access/*, .odkn/policy/* (incl. ODRL JSON-LD), and .odkn/manifest.json."""
    dot_odkn = odkn_dir / ".odkn"
    access_dir = dot_odkn / "access"
    policy_dir = dot_odkn / "policy"
    access_dir.mkdir(parents=True, exist_ok=True)
    policy_dir.mkdir(parents=True, exist_ok=True)

    for concept_id, spec in sorted(sidecar_specs.items()):
        access_payload = {
            "schema_version": ODKN_SCHEMA_VERSION,
            "concept_id": concept_id,
            "resources": spec["resources"],
        }
        _write_json(access_dir / f"{concept_id}.access.json", access_payload)

        policy_payload: dict[str, Any] = {
            "schema_version": ODKN_SCHEMA_VERSION,
            "concept_id": concept_id,
            "authoritative": False,
            "access_tier_hint": "L0",
            "client_guardrails": {
                "allow_external_llm_context": True,
                "has_personal_data": False,
            },
        }
        if spec.get("include_odrl"):
            odrl_rel = f".odkn/policy/{concept_id}.odrl.jsonld"
            odrl_path = odkn_dir / odrl_rel
            odrl_doc = {
                "@context": [
                    "http://www.w3.org/ns/odrl.jsonld",
                    {"dpv": "https://w3id.org/dpv#"},
                ],
                "@type": "Offer",
                "uid": f"{BASE_URI}policies/{concept_id.replace('/', '-')}-l0",
                "target": spec["odrl_target"],
                "assigner": OBSCD_PORTAL_URL,
                "permission": [
                    {
                        "action": "read",
                        "duty": [
                            {
                                "action": "attribute",
                                "attributedParty": OBSCD_PORTAL_URL,
                            }
                        ],
                    },
                    {"action": "aggregate"},
                ],
                "prohibition": [{"action": "dpv:ReIdentification"}],
            }
            _write_json(odrl_path, odrl_doc)
            policy_payload["odrl_policy_ref"] = {
                "path": odrl_rel,
                "sha256": sha256_file(odrl_path),
            }

        _write_json(policy_dir / f"{concept_id}.policy.json", policy_payload)

    # Walk all concept markdown files in bundle in sorted concept_id order
    concept_ids: list[str] = []
    for md_path in sorted(odkn_dir.rglob("*.md")):
        rel_parts = md_path.relative_to(odkn_dir).parts
        if any(part.startswith(".") for part in rel_parts):
            continue
        if md_path.name in ("index.md", "log.md"):
            continue
        rel_posix = md_path.relative_to(odkn_dir).as_posix()
        concept_ids.append(rel_posix[:-3])
    concept_ids.sort()

    manifest_concepts: list[dict[str, Any]] = []
    for cid in concept_ids:
        acc_rel = f".odkn/access/{cid}.access.json"
        pol_rel = f".odkn/policy/{cid}.policy.json"
        acc_path = odkn_dir / acc_rel
        pol_path = odkn_dir / pol_rel
        manifest_concepts.append(
            {
                "concept_id": cid,
                "access": {"path": acc_rel, "sha256": sha256_file(acc_path)}
                if acc_path.is_file()
                else None,
                "policy": {"path": pol_rel, "sha256": sha256_file(pol_path)}
                if pol_path.is_file()
                else None,
                "attestations": [],
            }
        )

    manifest_path = _write_json(
        dot_odkn / "manifest.json",
        {
            "schema_version": ODKN_SCHEMA_VERSION,
            "generated_at": now,
            "concepts": manifest_concepts,
        },
    )
    return manifest_path, concept_ids


def _write_root_index_and_log(
    odkn_dir: Path,
    df: pd.DataFrame,
    dims: dict[str, pd.DataFrame],
    derived_datasets: list[str],
    today: str,
) -> None:
    min_y = int(df["anio"].min()) if not df.empty else 2019
    max_y = int(df["anio"].max()) if not df.empty else 2025
    n_cuadros = len(dims["dim_cuadros"])

    root_fm: dict[str, Any] = {
        "okf_version": OKF_VERSION,
        "title": "OBSCD E-Dossier de Seguridad Ciudadana de Bolivia (ODKN)",
        "description": (
            f"Paquete de conocimiento abierto ODKN v0.3/v0.4 (OKF v0.3) del E-Dossier Estadístico OBSCD "
            f"({n_cuadros} cuadros, {len(df):,} observaciones, {min_y}–{max_y})."
        ),
        "license": "CC-BY-4.0",
        "x-odkn": {
            "base_uri": BASE_URI,
            "tlp_ceiling": "TLP:CLEAR",
            "trust_policy": "gradual",
            "prefixes": {
                "dct": "http://purl.org/dc/terms/",
                "dcat": "http://www.w3.org/ns/dcat#",
                "skos": "http://www.w3.org/2004/02/skos/core#",
                "prov": "http://www.w3.org/ns/prov#",
                "qudt": "http://qudt.org/vocab/unit/",
                "schema": "https://schema.org/",
                "wd": "http://www.wikidata.org/entity/",
                "obscd": BASE_URI,
            },
            "type_map": {
                "Classification": "data",
                "Crosswalk": "data",
            },
        },
    }

    derived_links: list[str] = []
    if "metricas_departamentales" in derived_datasets:
        derived_links.append(
            "* [Métricas Departamentales Resumen](datasets/metricas_departamentales.md) - Panel departamental y nacional 2019–2025(p)."
        )
    if "metricas_municipales" in derived_datasets:
        derived_links.append(
            "* [Métricas Municipales Completas](datasets/metricas_municipales.md) - Series municipales y concentración espacial 2019–2025(p)."
        )
    derived_bullets = ("\n" + "\n".join(derived_links)) if derived_links else ""

    root_body = f"""# OBSCD E-Dossier — Paquete de Conocimiento ODKN (v0.3/v0.4)

Paquete autoexplicativo de datos abiertos sobre seguridad ciudadana en Bolivia (**{n_cuadros} cuadros**, **{len(df):,} observaciones**, **{min_y}–{max_y}**), conforme a la arquitectura **Open Data Knowledge Network (ODKN v0.3/v0.4)** sobre **OKF v0.3**.

```mermaid
flowchart TD
  D["datasets/obscd_dossier.md"] --> CL["classifications/dim_*.md"]
  D --> V["variables/*.md + Schema Index"]
  D --> M["metrics/*.md"]
  D --> CP["computations/*.md (DuckDB)"]
  V --> CL
  V --> R["rules/*.md"]
  CL --> C["concepts/*.md (SKOS)"]
  R --> REF["references/*.md"]
```

## Datasets

* [Índice de Datasets](datasets/index.md) - Contratos Frictionless v2.0 (`datapackage.yaml`, `*.schema.json`) y ODCS v3.2.0 (`obscd_dossier.odcs.yaml`).
* [E-Dossier de Seguridad Ciudadana (OBSCD)](datasets/obscd_dossier.md) - Tabla de hechos consolidada con linaje criptográfico y distribuciones Parquet/CSV.{derived_bullets}

## Clasificaciones Controladas

* [Índice de Clasificaciones](classifications/index.md) - 6 listas de códigos CSV (`dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`) con Table Schema v2.0.

## Variables Contract-First

* [Índice de Variables y Schema Index](variables/index.md) - 11 variables enlazadas al contrato físico (`#obscd_dossier/<campo>`) y tabla GFM `## Schema Index`.

## Conceptos Semánticos

* [Índice de Conceptos](concepts/index.md) - 10 conceptos SKOS de dominio, taxonomías territoriales/delictivas/demográficas/temporales y semántica de columnas.

## Métricas e Indicadores

* [Índice de Métricas](metrics/index.md) - Fórmulas operativas de denuncias absolutas, tasas poblacionales, densidades y promedios diarios.

## Cómputos Atestiguables (DuckDB SQL)

* [Índice de Cómputos](computations/index.md) - 4 consultas DuckDB reproducibles para cruces territoriales, demográficos, de indicadores y externos.

## Reglas Normativas

* [Índice de Reglas](rules/index.md) - Reglas anti-doble-conteo, cifras preliminares `2025(p)` e INE REV 2025, y separación Policía Boliviana vs UNODC.

## Referencias y Estudios

* [Índice de Referencias](references/index.md) - Metodología, notas al pie extraídas de Excel, 6 informes analíticos, 38 observatorios comparados y 28 fuentes académicas.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica del paquete ODKN.
"""
    _write_lf(odkn_dir / "index.md", _render_frontmatter_doc(root_fm, root_body))

    log_sections: list[str] = [
        "# Registro de Curación",
        "",
        f"## {today}",
        f"- **Migración ODKN v0.3/v0.4 (`{GENERATED_ACTOR}`):** Generación del bundle completo `odkn/` conforme a OKF v0.3 y ODKN v0.3/v0.4 ({n_cuadros} cuadros, {len(df):,} observaciones) con contratos Frictionless v2.0 + ODCS v3.2.0, 6 clasificaciones locales CSV, 11 variables Contract-First + `## Schema Index`, 4 cómputos `Attested Computation` (DuckDB), 3 reglas normativas, descriptores Capa 2 (`.odkn/access/`), políticas Capa 3 (`.odkn/policy/` + ODRL JSON-LD) y manifiesto `.odkn/manifest.json`.",
    ]
    if derived_datasets:
        log_sections.append(
            f"- **Capa Analítica Subnacional (`{GENERATED_ACTOR}`):** Incorporación de datasets analíticos derivados ({', '.join(derived_datasets)}) en `odkn/datasets/` con contratos Table Schema v2.0 y linaje PROV-O hacia `datasets/obscd_dossier.md`."
        )

    if today > "2026-03-15":
        log_sections.extend(
            [
                "",
                "## 2026-03-15",
                "- **Analítica Subnacional y Tablero:** Incorporación de métricas departamentales y municipales reproducibles en `reports/tables/`, 6 informes analíticos auditados y revisión comparada de 38 observatorios y 28 referencias académicas.",
            ]
        )
    if today > "2026-03-01":
        log_sections.extend(
            [
                "",
                "## 2026-03-01",
                "- **Extracción Biyectiva Inicial (`unpivotr`):** Des-pivoteo de los 556 libros Excel oficiales del E-Dossier OBSCD con verificación de invertibilidad del 100% (56,434 observaciones, 39 columnas) y armonización de 6 dimensiones en esquema estrella (`dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`).",
            ]
        )
    _write_lf(odkn_dir / "log.md", "\n".join(log_sections) + "\n")


def _clean_managed_dirs(odkn_dir: Path) -> None:
    """Remove previously generated managed directories so re-builds stay deterministic."""
    for sub in (
        "datasets",
        "classifications",
        "variables",
        "concepts",
        "metrics",
        "computations",
        "rules",
        "references",
    ):
        target = odkn_dir / sub
        if target.exists():
            shutil.rmtree(target)
    for sub in ("access", "policy", "drift"):
        target = odkn_dir / ".odkn" / sub
        if target.exists():
            shutil.rmtree(target)


def build_odkn_bundle(
    project_root: Path,
    data_dir: Path | None = None,
    reports_dir: Path | None = None,
    *,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Generate datapackage.json, llms.txt, and full ODKN v0.3/v0.4 bundle from processed data."""
    root = Path(project_root)
    d_dir = Path(data_dir) if data_dir is not None else (root / "data")
    r_dir = Path(reports_dir) if reports_dir is not None else (root / "reports" / "tables")
    processed_dir = d_dir / "processed"
    parquet_path = processed_dir / "obscd_dossier.parquet"
    if not parquet_path.exists():
        raise FileNotFoundError(
            f"No se encontró {parquet_path}. Ejecute 'obscd-etl extract' primero."
        )

    df = pd.read_parquet(parquet_path)
    dim_dir = processed_dir / "dimensiones"
    dims: dict[str, pd.DataFrame] = {}
    for name in DIM_NAMES:
        p = dim_dir / f"{name}.parquet"
        if not p.exists():
            raise FileNotFoundError(f"Falta tabla dimensional {p}. Re-ejecute 'obscd-etl extract'.")
        dims[name] = pd.read_parquet(p)

    now = generated_at or _now_iso()
    today = now[:10] if len(now) >= 10 else _today_iso()

    dp_path = _write_root_datapackage(root, d_dir, df)
    dim_counts = {k: len(v) for k, v in dims.items()}

    odkn_dir = root / ODKN_DIR_NAME
    odkn_dir.mkdir(parents=True, exist_ok=True)
    _clean_managed_dirs(odkn_dir)
    _write_lf(odkn_dir / ".gitattributes", "* text=auto eol=lf\n")

    derived_datasets, ds_fields, ds_sidecars = _build_datasets(
        root, d_dir, r_dir, odkn_dir, df, dims, now
    )
    cls_fields, cls_sidecars = _build_classifications(root, d_dir, odkn_dir, dims, now)

    all_resource_fields: dict[str, list[dict[str, Any]]] = {}
    all_resource_fields.update(ds_fields)
    all_resource_fields.update(cls_fields)

    _build_variables(odkn_dir, all_resource_fields, now)
    _build_concepts(odkn_dir, dims, now)
    _build_metrics(odkn_dir, now)
    _build_computations(odkn_dir, now)
    _build_rules(odkn_dir, dims, now)
    _build_references(odkn_dir, dims, now)
    _write_root_index_and_log(odkn_dir, df, dims, derived_datasets, today)

    all_sidecars = {**ds_sidecars, **cls_sidecars}
    manifest_path, concept_ids = _build_sidecars_and_manifest(odkn_dir, all_sidecars, now)

    llms_path = _write_llms_txt(root, df, dim_counts, derived_datasets)

    return {
        "datapackage": str(dp_path),
        "llms_txt": str(llms_path),
        "odkn_dir": str(odkn_dir),
        "manifest": str(manifest_path),
        "observations": len(df),
        "dimensions": dim_counts,
        "derived_datasets": derived_datasets,
        "concepts": len(concept_ids),
    }
