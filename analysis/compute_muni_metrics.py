#!/usr/bin/env python3
"""
Métricas municipales, ciudades capitales + El Alto y concentración espacial
para el OBSCD E-Dossier (Bolivia, 2019-2025p).

Reglas metodológicas implementadas:
- Solo Python 3 estándar (sin pandas, numpy, duckdb ni pyarrow).
- Anti-doble-conteo: filtra `es_total == 'False'`, `nivel == '0'`,
  `sujeto_estadistico == 'hecho_denunciado'`, y verifica unicidad de clave.
- Armonización 2025(p) (Directiva Fase 1 - Opción A):
  * 2019-2024: reconciliación exacta (diff == 0) entre 2.1.3 y sum(9 apartados),
    y entre 2.1.2/2.1.1 y sum(9 apartados departamentales).
  * 2025(p): Apartado 05 (*_0.xlsx) y 13.1.1.*_0.xlsx incorporan revisión que
    reduce 64 casos nacionales (33 en capitales + El Alto) respecto a 2.1.1/2.1.2/2.1.3
    sin sufijo _0. Se usa la suma reconciliada `sum9` (76,999 nac. / 52,268 cap.+El Alto)
    como `v2025p` de `alta_connotacion_social` y denominador consistente con `13.1.1.3`.
- Vacío de fuente Chuquisaca (BO-H) Apartado 09: no existen cuadros 9.2.1.*.
  Para BO-H:SUCRE se incorpora 9.1.1.3; para el resto de municipios de BO-H se
  consigna `NA` (nunca 0) con `flag_bo_h_propiedad_na = True`.
"""

from __future__ import annotations

import csv
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/workspace/obscd")
DATA_DOSSIER = ROOT / "data" / "processed" / "obscd_dossier.csv"
DIM_CUADROS = ROOT / "data" / "processed" / "dimensiones" / "dim_cuadros.csv"
DIM_TERRITORIOS = ROOT / "data" / "processed" / "dimensiones" / "dim_territorios.csv"

OUT_DIR = ROOT / "reports" / "tables"
OUT_CAP = OUT_DIR / "metricas_capitales_y_el_alto.csv"
OUT_MUNI = OUT_DIR / "metricas_municipales_completas.csv"
OUT_RESUMEN = OUT_DIR / "resumen_municipios_cobertura.csv"
OUT_CONC = OUT_DIR / "concentracion_espacial_municipal.csv"

YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025]

APARTADOS = [
    ("03_delitos_en_violencia_familiar", "03 Delitos en Violencia Familiar", "3.1.1.1", "3.1.1.3"),
    ("04_delitos_contra_la_vida", "04 Delitos contra la vida", "4.1.1.1", "4.1.1.3"),
    ("05_delitos_contra_la_libertad_sexual", "05 Delitos contra la libertad sexual", "5.1.1.1", "5.1.1.3"),
    ("06_delitos_de_trata_y_trafico_de_personas", "06 Delitos de trata y tráfico de personas", "6.1.1.1", "6.1.1.3"),
    ("07_delitos_contra_la_libertad", "07 Delitos contra la libertad", "7.1.1.1", "7.1.1.3"),
    ("08_delitos_contra_las_personas", "08 Delitos contra las personas", "8.1.1.1", "8.1.1.3"),
    ("09_delitos_contra_la_propiedad", "09 Delitos contra la propiedad", "9.1.1.1", "9.1.1.3"),
    ("10_delitos_de_armas_de_fuego", "10 Delitos de armas de fuego", "10.1.1.1", "10.1.1.3"),
    ("11_avasallamientos", "11 Avasallamientos", "11.1.1.1", "11.1.1.2"),
]

AP_BY_ID = {a[0]: a for a in APARTADOS}
CAP_TO_AP = {a[3]: a[0] for a in APARTADOS}
DEPT_TO_AP = {a[2]: a[0] for a in APARTADOS}

RATE_CUADROS_10C = {
    "alta_connotacion_social": "13.1.1.3",
    "03_delitos_en_violencia_familiar": "13.1.2.2",
    "04_delitos_contra_la_vida": "13.1.3.3",
    "05_delitos_contra_la_libertad_sexual": "13.1.4.3",
    "06_delitos_de_trata_y_trafico_de_personas": "13.1.5.3",
    "07_delitos_contra_la_libertad": "13.1.6.3",
}

DENS_CUADROS_10C = {
    "alta_connotacion_social": "13.3.1.3",
    "03_delitos_en_violencia_familiar": "13.3.2.2",
    "04_delitos_contra_la_vida": "13.3.3.2",
    "05_delitos_contra_la_libertad_sexual": "13.3.4.2",
    "06_delitos_de_trata_y_trafico_de_personas": "13.3.5.2",
    "07_delitos_contra_la_libertad": "13.3.6.2",
    "08_delitos_contra_las_personas": "13.3.7.2",
    "09_delitos_contra_la_propiedad": "13.3.8.2",
    "10_delitos_de_armas_de_fuego": "13.3.9.2",
}

CAPITALS = {
    "BO-H:SUCRE",
    "BO-L:LA_PAZ",
    "BO-C:COCHABAMBA",
    "BO-O:ORURO",
    "BO-P:POTOSI",
    "BO-T:TARIJA",
    "BO-S:SANTA_CRUZ_DE_LA_SIERRA",
    "BO-B:TRINIDAD",
    "BO-N:COBIJA",
}
CAPITALS_AND_EL_ALTO = CAPITALS | {"BO-L:EL_ALTO"}

DEPT_CAPITAL = {
    "BO-H": "BO-H:SUCRE",
    "BO-L": "BO-L:LA_PAZ",
    "BO-C": "BO-C:COCHABAMBA",
    "BO-O": "BO-O:ORURO",
    "BO-P": "BO-P:POTOSI",
    "BO-T": "BO-T:TARIJA",
    "BO-S": "BO-S:SANTA_CRUZ_DE_LA_SIERRA",
    "BO-B": "BO-B:TRINIDAD",
    "BO-N": "BO-N:COBIJA",
}

DEPT_ORDER = ["BO-H", "BO-L", "BO-C", "BO-O", "BO-P", "BO-T", "BO-S", "BO-B", "BO-N"]

CITY_ORDER = [
    "BO-S:SANTA_CRUZ_DE_LA_SIERRA",
    "BO-L:LA_PAZ",
    "BO-C:COCHABAMBA",
    "BO-L:EL_ALTO",
    "BO-H:SUCRE",
    "BO-T:TARIJA",
    "BO-P:POTOSI",
    "BO-B:TRINIDAD",
    "BO-O:ORURO",
    "BO-N:COBIJA",
]

METROPOLITANO = {
    "BO-L:EL_ALTO",
    "BO-L:VIACHA",
    "BO-L:LAJA",
    "BO-C:SACABA",
    "BO-C:QUILLACOLLO",
    "BO-C:TIQUIPAYA",
    "BO-C:COLCAPIRHUA",
    "BO-C:VINTO",
    "BO-C:SIPE_SIPE",
    "BO-S:WARNES",
    "BO-S:LA_GUARDIA",
    "BO-S:COTOCA",
    "BO-S:EL_TORNO",
    "BO-S:PORONGO",
}
FRONTERIZO = {
    "BO-T:YACUIBA",
    "BO-T:BERMEJO",
    "BO-P:VILLAZON",
    "BO-S:PUERTO_QUIJARRO",
    "BO-S:PUERTO_SUAREZ",
    "BO-S:SAN_IGNACIO_DE_VELASCO",
    "BO-B:GUAYARAMERIN",
    "BO-L:COPACABANA",
    "BO-O:SABAYA",
    "BO-O:COIPASA",
    "BO-N:BOLPEBRA",
}
MINERO = {
    "BO-O:HUANUNI",
    "BO-O:POOPO",
    "BO-P:LLALLAGUA",
    "BO-P:UNCIA",
    "BO-P:CHAYANTA",
}
PRODUCTIVO = {
    "BO-S:MONTERO",
    "BO-S:YAPACANI",
    "BO-S:MINEROS",
    "BO-S:SAN_JULIAN",
    "BO-S:PAILON",
    "BO-S:PORTACHUELO",
    "BO-C:VILLA_TUNARI",
    "BO-C:CHIMORE",
    "BO-C:PUERTO_VILLARROEL",
    "BO-C:ENTRE_RIOS",
    "BO-L:CARANAVI",
    "BO-L:CHULUMANI",
    "BO-L:COROICO",
    "BO-L:CORIPATA",
    "BO-L:LA_ASUNTA",
    "BO-L:PALOS_BLANCOS",
    "BO-T:VILLAMONTES",
    "BO-T:CARAPARI",
    "BO-H:MONTEAGUDO",
    "BO-B:RIBERALTA",
    "BO-B:SAN_BORJA",
}


def classify_municipality(muni_id: str) -> str:
    """Asigna tipología territorial estándar a cada entrada municipal."""
    if muni_id.endswith(":RESTO_DE_MUNICIPIOS"):
        return "resto_de_municipios"
    if muni_id in CAPITALS:
        return "capital_departamental"
    if muni_id in METROPOLITANO:
        return "metropolitano"
    if muni_id in FRONTERIZO:
        return "fronterizo"
    if muni_id in MINERO:
        return "minero"
    if muni_id in PRODUCTIVO:
        return "productivo"
    return "intermedio_rural"


def pct_change(new_val: float | None, old_val: float | None) -> float | None:
    if new_val is None or old_val is None or old_val == 0:
        return None
    return 100.0 * (new_val - old_val) / old_val


def cagr(new_val: float | None, old_val: float | None, periods: int) -> float | None:
    if new_val is None or old_val is None or old_val <= 0 or new_val < 0:
        return None
    return 100.0 * ((new_val / old_val) ** (1.0 / periods) - 1.0)


def theil_sen_slope(series: list[float]) -> float:
    """Pendiente mediana de Theil-Sen sobre años consecutivos."""
    n = len(series)
    slopes = []
    for i in range(n):
        for j in range(i + 1, n):
            slopes.append((series[j] - series[i]) / (j - i))
    return statistics.median(slopes)


def mann_kendall(series: list[float]) -> tuple[float, float]:
    """
    Prueba de tendencia de Mann-Kendall (tau-b y valor-p bilateral normal
    con corrección por empates y continuidad).
    """
    n = len(series)
    s = 0
    for i in range(n):
        for j in range(i + 1, n):
            diff = series[j] - series[i]
            if diff > 0:
                s += 1
            elif diff < 0:
                s -= 1

    counts = Counter(series)
    tie_var = sum(t * (t - 1) * (2 * t + 5) for t in counts.values() if t > 1)
    tie_pairs = sum(t * (t - 1) // 2 for t in counts.values() if t > 1)
    total_pairs = n * (n - 1) // 2

    denom_pairs = math.sqrt((total_pairs - tie_pairs) * total_pairs) if total_pairs > tie_pairs else 0.0
    tau = (s / denom_pairs) if denom_pairs > 0 else 0.0

    var_s = (n * (n - 1) * (2 * n + 5) - tie_var) / 18.0
    if var_s <= 0 or s == 0:
        return tau, 1.0

    z = (s - 1.0) / math.sqrt(var_s) if s > 0 else (s + 1.0) / math.sqrt(var_s)
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return tau, p


def fmt_int(val: float | None) -> str:
    if val is None:
        return "NA"
    return str(int(round(val)))


def fmt_float(val: float | None, decimals: int = 2) -> str:
    if val is None or math.isnan(val) or math.isinf(val):
        return "NA"
    return f"{val:.{decimals}f}"


def load_inputs():
    with DIM_TERRITORIOS.open(encoding="utf-8") as f:
        terrs = list(csv.DictReader(f))
    with DIM_CUADROS.open(encoding="utf-8") as f:
        cuadros = {r["cuadro"]: r for r in csv.DictReader(f)}
    with DATA_DOSSIER.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return terrs, cuadros, rows


def main() -> None:
    terrs, cuadros_meta, rows = load_inputs()

    depts = {t["territorio_id"]: t["nombre_canonico"] for t in terrs if t["nivel_territorial"] == "departamento"}
    munis = {t["territorio_id"]: t for t in terrs if t["nivel_territorial"] == "municipio"}
    assert len(depts) == 9, f"Esperados 9 departamentos, hallados {len(depts)}"
    assert len(munis) == 114, f"Esperadas 114 entradas municipales, halladas {len(munis)}"

    # Verificación anti-doble-conteo sobre todos los cuadros municipales y departamentales usados
    relevant_cuadros = (
        {"2.1.1", "2.1.2", "2.1.3"}
        | set(CAP_TO_AP.keys())
        | set(DEPT_TO_AP.keys())
        | set(RATE_CUADROS_10C.values())
        | set(DENS_CUADROS_10C.values())
        | {"13.2.1.3", "13.3.4.1"}
    )

    dept_muni_cuadros = {
        c
        for c, meta in cuadros_meta.items()
        if ".2." in c and meta["dimension_id"] == "municipio" and meta["unidad_id"] == "numero"
    }
    assert len(dept_muni_cuadros) == 80, f"Esperados 80 cuadros *.2.<depto>.1.1, hallados {len(dept_muni_cuadros)}"
    all_target_cuadros = relevant_cuadros | dept_muni_cuadros

    vals: dict[tuple[str, int, str], float] = {}
    totals_row: dict[tuple[str, int], float] = {}
    dm_meta: dict[str, tuple[str, str, str]] = {}

    for r in rows:
        c = r["cuadro"]
        if c not in all_target_cuadros:
            continue
        assert r["nivel"] == "0", f"Fila con nivel != 0 en {c}: {r['nivel']}"
        assert r["sujeto_estadistico"] == "hecho_denunciado", f"Sujeto inesperado en {c}: {r['sujeto_estadistico']}"
        y = int(r["anio"])
        v = float(r["valor"])
        if r["es_total"] == "False":
            key = (c, y, r["categoria_concepto_id"])
            assert key not in vals, f"Duplicado en {key}"
            vals[key] = v
            if c in dept_muni_cuadros:
                dm_meta[c] = (r["ambito_iso"], r["apartado_id"], r["apartado"])
        else:
            totals_row[(c, y)] = v

    # Validar unidades estrictas por tipo de cuadro
    for c in ({"2.1.1", "2.1.2", "2.1.3"} | set(CAP_TO_AP.keys()) | set(DEPT_TO_AP.keys()) | dept_muni_cuadros):
        assert cuadros_meta[c]["unidad_id"] == "numero", f"Unidad inesperada en {c}"

    # 1. Reconciliación 2019-2024 (diff == 0 estricto) y 2025(p) (Opción A)
    cap_cuadros_9 = [a[3] for a in APARTADOS]
    dept_cuadros_9 = [a[2] for a in APARTADOS]

    expected_delta_2025_dept = {
        "BO-C": 5, "BO-L": 13, "BO-O": 4, "BO-P": 2, "BO-S": 38, "BO-T": 2,
        "BO-B": 0, "BO-H": 0, "BO-N": 0,
    }
    expected_delta_2025_cap = {
        "BO-S:SANTA_CRUZ_DE_LA_SIERRA": 14,
        "BO-L:LA_PAZ": 9,
        "BO-L:EL_ALTO": 4,
        "BO-O:ORURO": 4,
        "BO-C:COCHABAMBA": 1,
        "BO-T:TARIJA": 1,
        "BO-H:SUCRE": 0,
        "BO-P:POTOSI": 0,
        "BO-B:TRINIDAD": 0,
        "BO-N:COBIJA": 0,
    }

    sum9_cap: dict[tuple[int, str], float] = {}
    sum9_dept: dict[tuple[int, str], float] = {}
    sum9_nac: dict[int, float] = {}

    for y in YEARS:
        for city in CITY_ORDER:
            s9 = sum(vals[(c, y, city)] for c in cap_cuadros_9)
            sum9_cap[(y, city)] = s9
            v213 = vals[("2.1.3", y, city)]
            if y <= 2024:
                assert v213 - s9 == 0, f"Mismatch 2.1.3 vs sum9 {city} {y}: {v213} vs {s9}"
            else:
                diff = int(round(v213 - s9))
                assert diff == expected_delta_2025_cap[city], f"Delta 2025 inesperado {city}: {diff}"

        for dep in DEPT_ORDER:
            s9d = sum(vals[(c, y, dep)] for c in dept_cuadros_9)
            sum9_dept[(y, dep)] = s9d
            v212 = vals[("2.1.2", y, dep)]
            if y <= 2024:
                assert v212 - s9d == 0, f"Mismatch 2.1.2 vs sum9 {dep} {y}: {v212} vs {s9d}"
            else:
                diff = int(round(v212 - s9d))
                assert diff == expected_delta_2025_dept[dep], f"Delta 2025 inesperado {dep}: {diff}"

        sum9_nac[y] = sum(sum9_dept[(y, dep)] for dep in DEPT_ORDER)
        if y <= 2024:
            assert sum9_nac[y] == totals_row[("2.1.1", y)] == totals_row[("2.1.2", y)]
        else:
            assert sum9_nac[y] == 76999.0
            assert totals_row[("2.1.2", y)] - sum9_nac[y] == 64.0
            assert vals[("2.1.1", y, "GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD_SEXUAL")] - totals_row[("5.1.1.1", y)] == 64.0

    # 2. Reconciliación 89 pares capital/El Alto en *.1.1.3/11.1.1.2 vs *.2.<depto>.1.1 (2019-2025)
    overlap_pairs = set()
    for c in sorted(dept_muni_cuadros):
        dep, ap_id, _ = dm_meta[c]
        cap_c = AP_BY_ID[ap_id][3]
        dept_c = AP_BY_ID[ap_id][2]
        muni_keys = sorted({m for (cu, y, m) in vals if cu == c})
        for y in YEARS:
            s_muni = sum(vals[(c, y, m)] for m in muni_keys)
            assert s_muni - vals[(dept_c, y, dep)] == 0, f"Sum muni != depto en {c} {y}"
            for m in muni_keys:
                if m in CAPITALS_AND_EL_ALTO:
                    overlap_pairs.add((c, m))
                    assert vals[(c, y, m)] - vals[(cap_c, y, m)] == 0, (
                        f"Mismatch par {c} vs {cap_c} en {m} {y}"
                    )
    assert len(overlap_pairs) == 89, f"Esperados 89 pares de traslape, hallados {len(overlap_pairs)}"

    # 3. Población implícita y superficie implícita de las 10 ciudades
    pob_imp: dict[tuple[int, str], float] = {}
    area_imp: dict[str, float] = {}
    for city in CITY_ORDER:
        areas_y = []
        for y in YEARS:
            # Opción A: usa sum9_cap como numerador consistente con 13.1.1.3_0.xlsx
            pob_acs = sum9_cap[(y, city)] / vals[("13.1.1.3", y, city)] * 100000.0
            pob_vf = vals[("3.1.1.3", y, city)] / vals[("13.1.2.2", y, city)] * 100000.0
            assert abs(pob_acs - pob_vf) < 5.0, (
                f"Población implícita inconsistente {city} {y}: {pob_acs} vs {pob_vf}"
            )
            pob_imp[(y, city)] = pob_acs
            # 13.3.1.3 mantiene 2.1.3 previo sin revisar en 2025
            areas_y.append(vals[("2.1.3", y, city)] / vals[("13.3.1.3", y, city)] * 100.0)
        assert max(areas_y) - min(areas_y) < 0.05, f"Área implícita variable en {city}: {areas_y}"
        area_imp[city] = statistics.mean(areas_y)

    # =========================================================================
    # TABLA 1: metricas_capitales_y_el_alto.csv
    # =========================================================================
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cap_fields = [
        "departamento_iso", "departamento", "municipio_id", "municipio",
        "serie_id", "serie_nombre", "fuente_cuadro",
        "v2019", "v2020", "v2021", "v2022", "v2023", "v2024", "v2025p",
        "acumulado_2019_2025p",
        "share_depto_2019_pct", "share_depto_2024_pct", "share_depto_2025p_pct",
        "share_nac_2019_pct", "share_nac_2024_pct", "share_nac_2025p_pct",
        "var_2019_2024_pct", "var_2019_2025p_pct", "yoy_2024_2025p_pct", "rebote_2020_2025p_pct",
        "cagr_2019_2024_pct", "cagr_2019_2025p_pct",
        "theil_sen_anual", "mann_kendall_tau", "mann_kendall_p",
        "lq_vs_10ciudades_2024", "lq_vs_10ciudades_2025p",
        "tasa_100k_2019", "tasa_100k_2024", "tasa_100k_2025p", "tasa_100k_fuente",
        "densidad_100km2_2024", "densidad_100km2_2025p", "densidad_fuente",
        "prom_diario_acs_2024", "prom_diario_acs_2025p",
        "prom_diario_serie_2024", "prom_diario_serie_2025p",
        "pob_implicita_2023", "pob_implicita_2024", "pob_implicita_2025p",
        "delta_pob_implicita_23_24_pct",
    ]

    series_defs = [("alta_connotacion_social", "02 Alta Connotación Social (reconciliada sum9 en 2025p)", "2.1.3 / sum9")]
    for ap_id, ap_name, _, cap_c in APARTADOS:
        series_defs.append((ap_id, ap_name, cap_c))

    # Totales de las 10 ciudades por serie y año
    agg10: dict[tuple[str, int], float] = {}
    for s_id, _, cap_c in series_defs:
        for y in YEARS:
            if s_id == "alta_connotacion_social":
                agg10[(s_id, y)] = sum(sum9_cap[(y, city)] for city in CITY_ORDER)
            else:
                agg10[(s_id, y)] = sum(vals[(cap_c, y, city)] for city in CITY_ORDER)

    pob_10c = {y: sum(pob_imp[(y, city)] for city in CITY_ORDER) for y in YEARS}
    area_10c = sum(area_imp[city] for city in CITY_ORDER)

    def get_nac_total(s_id: str, y: int) -> float:
        if s_id == "alta_connotacion_social":
            return sum9_nac[y]
        dept_c = AP_BY_ID[s_id][2]
        return totals_row[(dept_c, y)]

    def get_dept_total(s_id: str, dep: str, y: int) -> float:
        if s_id == "alta_connotacion_social":
            return sum9_dept[(y, dep)]
        dept_c = AP_BY_ID[s_id][2]
        return vals[(dept_c, y, dep)]

    cap_rows = []
    targets_cap = list(CITY_ORDER) + ["AGG:10_CIUDADES"]
    for target in targets_cap:
        is_agg = target == "AGG:10_CIUDADES"
        if is_agg:
            dep_iso = "BO"
            dep_name = "Bolivia (10 ciudades)"
            m_name = "Total 10 Ciudades (9 Capitales + El Alto)"
            pob23, pob24, pob25 = pob_10c[2023], pob_10c[2024], pob_10c[2025]
        else:
            dep_iso = munis[target]["departamento_iso"]
            dep_name = depts[dep_iso]
            m_name = munis[target]["nombre_canonico"]
            pob23, pob24, pob25 = pob_imp[(2023, target)], pob_imp[(2024, target)], pob_imp[(2025, target)]
        delta_pob_23_24 = pct_change(pob24, pob23)

        for s_id, s_name, cap_c in series_defs:
            if is_agg:
                seq = [agg10[(s_id, y)] for y in YEARS]
                sh_dep19 = sh_dep24 = sh_dep25 = None
                lq24 = lq25 = 1.0
                fuente_str = f"{cap_c} (agregado 10 ciudades)"
                tasa19 = 100000.0 * seq[0] / pob_10c[2019]
                tasa24 = 100000.0 * seq[5] / pob24
                tasa25 = 100000.0 * seq[6] / pob25
                tasa_src = "agregada_10_ciudades"
                dens24 = 100.0 * seq[5] / area_10c
                dens25 = 100.0 * seq[6] / area_10c
                dens_src = "agregada_10_ciudades"
                pd_acs24 = agg10[("alta_connotacion_social", 2024)] / 365.0
                pd_acs25 = agg10[("alta_connotacion_social", 2025)] / 365.0
                pd_s24 = seq[5] / 365.0
                pd_s25 = seq[6] / 365.0
            else:
                if s_id == "alta_connotacion_social":
                    seq = [sum9_cap[(y, target)] for y in YEARS]
                    fuente_str = "2.1.3 (2019-2024) / sum9_3.1.1.3..11.1.1.2 (2025p)"
                else:
                    seq = [vals[(cap_c, y, target)] for y in YEARS]
                    fuente_str = cap_c

                dep19 = get_dept_total(s_id, dep_iso, 2019)
                dep24 = get_dept_total(s_id, dep_iso, 2024)
                dep25 = get_dept_total(s_id, dep_iso, 2025)
                sh_dep19 = 100.0 * seq[0] / dep19 if dep19 > 0 else None
                sh_dep24 = 100.0 * seq[5] / dep24 if dep24 > 0 else None
                sh_dep25 = 100.0 * seq[6] / dep25 if dep25 > 0 else None

                if s_id == "alta_connotacion_social":
                    lq24 = lq25 = 1.0
                else:
                    city_acs24 = sum9_cap[(2024, target)]
                    city_acs25 = sum9_cap[(2025, target)]
                    agg_acs24 = agg10[("alta_connotacion_social", 2024)]
                    agg_acs25 = agg10[("alta_connotacion_social", 2025)]
                    lq24 = (
                        (seq[5] / city_acs24) / (agg10[(s_id, 2024)] / agg_acs24)
                        if city_acs24 > 0 and agg10[(s_id, 2024)] > 0
                        else None
                    )
                    lq25 = (
                        (seq[6] / city_acs25) / (agg10[(s_id, 2025)] / agg_acs25)
                        if city_acs25 > 0 and agg10[(s_id, 2025)] > 0
                        else None
                    )

                if s_id in RATE_CUADROS_10C:
                    rc = RATE_CUADROS_10C[s_id]
                    tasa19 = vals[(rc, 2019, target)]
                    tasa24 = vals[(rc, 2024, target)]
                    tasa25 = vals[(rc, 2025, target)]
                    tasa_src = f"oficial ({rc})"
                else:
                    tasa19 = 100000.0 * seq[0] / pob_imp[(2019, target)]
                    tasa24 = 100000.0 * seq[5] / pob24
                    tasa25 = 100000.0 * seq[6] / pob25
                    tasa_src = "derivada_pob_implicita"

                if s_id in DENS_CUADROS_10C:
                    dc = DENS_CUADROS_10C[s_id]
                    dens24 = vals[(dc, 2024, target)]
                    dens25 = vals[(dc, 2025, target)]
                    dens_src = f"oficial ({dc})"
                else:
                    dens24 = 100.0 * seq[5] / area_imp[target]
                    dens25 = 100.0 * seq[6] / area_imp[target]
                    dens_src = "derivada_area_implicita"

                pd_acs24 = vals[("13.2.1.3", 2024, target)]
                pd_acs25 = vals[("13.2.1.3", 2025, target)]
                pd_s24 = pd_acs24 if s_id == "alta_connotacion_social" else seq[5] / 365.0
                pd_s25 = pd_acs25 if s_id == "alta_connotacion_social" else seq[6] / 365.0

            nac19 = get_nac_total(s_id, 2019)
            nac24 = get_nac_total(s_id, 2024)
            nac25 = get_nac_total(s_id, 2025)
            sh_nac19 = 100.0 * seq[0] / nac19 if nac19 > 0 else None
            sh_nac24 = 100.0 * seq[5] / nac24 if nac24 > 0 else None
            sh_nac25 = 100.0 * seq[6] / nac25 if nac25 > 0 else None

            ts = theil_sen_slope(seq)
            mk_tau, mk_p = mann_kendall(seq)

            cap_rows.append({
                "departamento_iso": dep_iso,
                "departamento": dep_name,
                "municipio_id": target,
                "municipio": m_name,
                "serie_id": s_id,
                "serie_nombre": s_name,
                "fuente_cuadro": fuente_str,
                "v2019": fmt_int(seq[0]),
                "v2020": fmt_int(seq[1]),
                "v2021": fmt_int(seq[2]),
                "v2022": fmt_int(seq[3]),
                "v2023": fmt_int(seq[4]),
                "v2024": fmt_int(seq[5]),
                "v2025p": fmt_int(seq[6]),
                "acumulado_2019_2025p": fmt_int(sum(seq)),
                "share_depto_2019_pct": fmt_float(sh_dep19),
                "share_depto_2024_pct": fmt_float(sh_dep24),
                "share_depto_2025p_pct": fmt_float(sh_dep25),
                "share_nac_2019_pct": fmt_float(sh_nac19),
                "share_nac_2024_pct": fmt_float(sh_nac24),
                "share_nac_2025p_pct": fmt_float(sh_nac25),
                "var_2019_2024_pct": fmt_float(pct_change(seq[5], seq[0])),
                "var_2019_2025p_pct": fmt_float(pct_change(seq[6], seq[0])),
                "yoy_2024_2025p_pct": fmt_float(pct_change(seq[6], seq[5])),
                "rebote_2020_2025p_pct": fmt_float(pct_change(seq[6], seq[1])),
                "cagr_2019_2024_pct": fmt_float(cagr(seq[5], seq[0], 5)),
                "cagr_2019_2025p_pct": fmt_float(cagr(seq[6], seq[0], 6)),
                "theil_sen_anual": fmt_float(ts, 2),
                "mann_kendall_tau": fmt_float(mk_tau, 4),
                "mann_kendall_p": fmt_float(mk_p, 4),
                "lq_vs_10ciudades_2024": fmt_float(lq24, 3),
                "lq_vs_10ciudades_2025p": fmt_float(lq25, 3),
                "tasa_100k_2019": fmt_float(tasa19, 2),
                "tasa_100k_2024": fmt_float(tasa24, 2),
                "tasa_100k_2025p": fmt_float(tasa25, 2),
                "tasa_100k_fuente": tasa_src,
                "densidad_100km2_2024": fmt_float(dens24, 2),
                "densidad_100km2_2025p": fmt_float(dens25, 2),
                "densidad_fuente": dens_src,
                "prom_diario_acs_2024": fmt_float(pd_acs24, 2),
                "prom_diario_acs_2025p": fmt_float(pd_acs25, 2),
                "prom_diario_serie_2024": fmt_float(pd_s24, 2),
                "prom_diario_serie_2025p": fmt_float(pd_s25, 2),
                "pob_implicita_2023": fmt_int(pob23),
                "pob_implicita_2024": fmt_int(pob24),
                "pob_implicita_2025p": fmt_int(pob25),
                "delta_pob_implicita_23_24_pct": fmt_float(delta_pob_23_24),
            })

    with OUT_CAP.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cap_fields)
        w.writeheader()
        w.writerows(cap_rows)

    # =========================================================================
    # TABLA 2: metricas_municipales_completas.csv
    # =========================================================================
    muni_fields = [
        "departamento_iso", "departamento", "municipio_id", "municipio",
        "es_capital_o_el_alto", "es_resto_municipios",
        "apartado_id", "apartado", "fuente_cuadro", "flag_bo_h_propiedad_na",
        "v2019", "v2020", "v2021", "v2022", "v2023", "v2024", "v2025p",
        "acumulado_2019_2025p",
        "share_depto_2019_pct", "share_depto_2024_pct", "share_depto_2025p_pct",
        "var_2019_2024_pct", "var_2019_2025p_pct", "yoy_2024_2025p_pct", "rebote_2020_2025p_pct",
        "cagr_2019_2024_pct", "cagr_2019_2025p_pct",
        "theil_sen_anual", "mann_kendall_tau", "mann_kendall_p",
    ]

    # Mapear (muni_id, apartado_id) -> (fuente_cuadro, [v2019..v2025])
    muni_series: dict[tuple[str, str], tuple[str, list[float]]] = {}
    for c in sorted(dept_muni_cuadros):
        _, ap_id, _ = dm_meta[c]
        muni_keys = sorted({m for (cu, y, m) in vals if cu == c})
        for m in muni_keys:
            seq = [vals[(c, y, m)] for y in YEARS]
            muni_series[(m, ap_id)] = (c, seq)

    # Incorporar 9.1.1.3 para BO-H:SUCRE
    sucre_prop_seq = [vals[("9.1.1.3", y, "BO-H:SUCRE")] for y in YEARS]
    muni_series[("BO-H:SUCRE", "09_delitos_contra_la_propiedad")] = ("9.1.1.3", sucre_prop_seq)

    muni_rows = []
    # Ordenar determinísticamente por depto, tipo (cap, nominales, resto), municipio_id, apartado_id
    def muni_sort_key(mid: str):
        dep = munis[mid]["departamento_iso"]
        is_resto = 1 if mid.endswith(":RESTO_DE_MUNICIPIOS") else 0
        is_noncap = 0 if mid in CAPITALS_AND_EL_ALTO else 1
        return (DEPT_ORDER.index(dep), is_resto, is_noncap, mid)

    sorted_munis = sorted(munis.keys(), key=muni_sort_key)

    for mid in sorted_munis:
        t = munis[mid]
        dep_iso = t["departamento_iso"]
        dep_name = depts[dep_iso]
        m_name = t["nombre_canonico"]
        is_cap = mid in CAPITALS_AND_EL_ALTO
        is_resto = mid.endswith(":RESTO_DE_MUNICIPIOS")

        for ap_id, ap_name, dept_c, _ in APARTADOS:
            if (mid, ap_id) in muni_series:
                fuente_c, seq = muni_series[(mid, ap_id)]
                sh19 = 100.0 * seq[0] / vals[(dept_c, 2019, dep_iso)] if vals[(dept_c, 2019, dep_iso)] > 0 else None
                sh24 = 100.0 * seq[5] / vals[(dept_c, 2024, dep_iso)] if vals[(dept_c, 2024, dep_iso)] > 0 else None
                sh25 = 100.0 * seq[6] / vals[(dept_c, 2025, dep_iso)] if vals[(dept_c, 2025, dep_iso)] > 0 else None
                ts = theil_sen_slope(seq)
                mk_tau, mk_p = mann_kendall(seq)
                muni_rows.append({
                    "departamento_iso": dep_iso,
                    "departamento": dep_name,
                    "municipio_id": mid,
                    "municipio": m_name,
                    "es_capital_o_el_alto": str(is_cap),
                    "es_resto_municipios": str(is_resto),
                    "apartado_id": ap_id,
                    "apartado": ap_name,
                    "fuente_cuadro": fuente_c,
                    "flag_bo_h_propiedad_na": "False",
                    "v2019": fmt_int(seq[0]),
                    "v2020": fmt_int(seq[1]),
                    "v2021": fmt_int(seq[2]),
                    "v2022": fmt_int(seq[3]),
                    "v2023": fmt_int(seq[4]),
                    "v2024": fmt_int(seq[5]),
                    "v2025p": fmt_int(seq[6]),
                    "acumulado_2019_2025p": fmt_int(sum(seq)),
                    "share_depto_2019_pct": fmt_float(sh19),
                    "share_depto_2024_pct": fmt_float(sh24),
                    "share_depto_2025p_pct": fmt_float(sh25),
                    "var_2019_2024_pct": fmt_float(pct_change(seq[5], seq[0])),
                    "var_2019_2025p_pct": fmt_float(pct_change(seq[6], seq[0])),
                    "yoy_2024_2025p_pct": fmt_float(pct_change(seq[6], seq[5])),
                    "rebote_2020_2025p_pct": fmt_float(pct_change(seq[6], seq[1])),
                    "cagr_2019_2024_pct": fmt_float(cagr(seq[5], seq[0], 5)),
                    "cagr_2019_2025p_pct": fmt_float(cagr(seq[6], seq[0], 6)),
                    "theil_sen_anual": fmt_float(ts, 2),
                    "mann_kendall_tau": fmt_float(mk_tau, 4),
                    "mann_kendall_p": fmt_float(mk_p, 4),
                })
            elif dep_iso == "BO-H" and ap_id == "09_delitos_contra_la_propiedad":
                # Vacío explícito de fuente en BO-H (no existe 9.2.1.1.1) -> NA, nunca 0
                muni_rows.append({
                    "departamento_iso": dep_iso,
                    "departamento": dep_name,
                    "municipio_id": mid,
                    "municipio": m_name,
                    "es_capital_o_el_alto": str(is_cap),
                    "es_resto_municipios": str(is_resto),
                    "apartado_id": ap_id,
                    "apartado": ap_name,
                    "fuente_cuadro": "NA (sin 9.2.1.1.1)",
                    "flag_bo_h_propiedad_na": "True",
                    "v2019": "NA", "v2020": "NA", "v2021": "NA", "v2022": "NA",
                    "v2023": "NA", "v2024": "NA", "v2025p": "NA",
                    "acumulado_2019_2025p": "NA",
                    "share_depto_2019_pct": "NA", "share_depto_2024_pct": "NA", "share_depto_2025p_pct": "NA",
                    "var_2019_2024_pct": "NA", "var_2019_2025p_pct": "NA",
                    "yoy_2024_2025p_pct": "NA", "rebote_2020_2025p_pct": "NA",
                    "cagr_2019_2024_pct": "NA", "cagr_2019_2025p_pct": "NA",
                    "theil_sen_anual": "NA", "mann_kendall_tau": "NA", "mann_kendall_p": "NA",
                })

    assert len(muni_rows) == 500, f"Esperadas 500 filas (486 + 1 Sucre + 13 BO-H NA), halladas {len(muni_rows)}"
    with OUT_MUNI.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=muni_fields)
        w.writeheader()
        w.writerows(muni_rows)

    # =========================================================================
    # TABLA 3: resumen_municipios_cobertura.csv
    # =========================================================================
    resumen_fields = [
        "departamento_iso", "departamento", "municipio_id", "municipio",
        "tipologia_territorial", "es_capital_o_el_alto", "es_resto_municipios",
        "apartados_reportados_de_9", "lista_apartados", "flag_bo_h_propiedad_na",
        "total_exacto_acs_2019", "total_exacto_acs_2024", "total_exacto_acs_2025p",
        "suma_parcial_reportados_2019", "suma_parcial_reportados_2024", "suma_parcial_reportados_2025p",
        "var_2019_2024_pct", "var_2019_2025p_pct", "yoy_2024_2025p_pct",
        "apartado_principal_2024",
    ]

    resumen_rows = []
    for mid in sorted_munis:
        t = munis[mid]
        dep_iso = t["departamento_iso"]
        dep_name = depts[dep_iso]
        m_name = t["nombre_canonico"]
        is_cap = mid in CAPITALS_AND_EL_ALTO
        is_resto = mid.endswith(":RESTO_DE_MUNICIPIOS")
        tipologia = classify_municipality(mid)

        rep_aps = [(ap_id, muni_series[(mid, ap_id)][1]) for ap_id, _, _, _ in APARTADOS if (mid, ap_id) in muni_series]
        n_rep = len(rep_aps)
        lista_aps = "|".join(ap_id[:2] for ap_id, _ in rep_aps)
        flag_na = (dep_iso == "BO-H") and (mid != "BO-H:SUCRE")

        sp19 = sum(seq[0] for _, seq in rep_aps)
        sp24 = sum(seq[5] for _, seq in rep_aps)
        sp25 = sum(seq[6] for _, seq in rep_aps)

        if is_cap:
            assert n_rep == 9, f"Ciudad capital/El Alto sin 9 apartados: {mid}"
            ex19 = vals[("2.1.3", 2019, mid)]
            ex24 = vals[("2.1.3", 2024, mid)]
            ex25 = sum9_cap[(2025, mid)]  # Opción A
            assert ex19 == sp19 and ex24 == sp24 and ex25 == sp25
            var19_24 = pct_change(ex24, ex19)
            var19_25 = pct_change(ex25, ex19)
            yoy24_25 = pct_change(ex25, ex24)
        else:
            ex19 = ex24 = ex25 = None
            var19_24 = pct_change(sp24, sp19)
            var19_25 = pct_change(sp25, sp19)
            yoy24_25 = pct_change(sp25, sp24)

        if sp24 > 0:
            top_ap_id = max(rep_aps, key=lambda x: x[1][5])[0]
            ap_princ = AP_BY_ID[top_ap_id][1]
        else:
            ap_princ = "NA (sin denuncias en 2024)"

        resumen_rows.append({
            "departamento_iso": dep_iso,
            "departamento": dep_name,
            "municipio_id": mid,
            "municipio": m_name,
            "tipologia_territorial": tipologia,
            "es_capital_o_el_alto": str(is_cap),
            "es_resto_municipios": str(is_resto),
            "apartados_reportados_de_9": str(n_rep),
            "lista_apartados": lista_aps,
            "flag_bo_h_propiedad_na": str(flag_na),
            "total_exacto_acs_2019": fmt_int(ex19),
            "total_exacto_acs_2024": fmt_int(ex24),
            "total_exacto_acs_2025p": fmt_int(ex25),
            "suma_parcial_reportados_2019": fmt_int(sp19),
            "suma_parcial_reportados_2024": fmt_int(sp24),
            "suma_parcial_reportados_2025p": fmt_int(sp25),
            "var_2019_2024_pct": fmt_float(var19_24),
            "var_2019_2025p_pct": fmt_float(var19_25),
            "yoy_2024_2025p_pct": fmt_float(yoy24_25),
            "apartado_principal_2024": ap_princ,
        })

    assert len(resumen_rows) == 114, f"Esperadas 114 filas en resumen, halladas {len(resumen_rows)}"
    with OUT_RESUMEN.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=resumen_fields)
        w.writeheader()
        w.writerows(resumen_rows)

    # =========================================================================
    # TABLA 4: concentracion_espacial_municipal.csv
    # =========================================================================
    conc_fields = [
        "departamento_iso", "departamento", "apartado_id", "apartado",
        "anio", "fuente_cuadro",
        "n_municipios_nominales_desagregados", "total_depto",
        "pct_capital_cr1", "pct_capital_mas_el_alto", "pct_top3_nominales_cr3",
        "pct_resto_municipios", "hhi_nominales_base10000",
        "hhi_incluyendo_resto_cota_inf", "hhi_incluyendo_resto_cota_sup",
        "top3_municipios",
    ]

    # Mapear (dep, ap_id) -> cuadro *.2.<depto>.1.1 (salvo BO-H 09)
    cuadro_by_dep_ap: dict[tuple[str, str], str] = {}
    for c, (dep, ap_id, _) in dm_meta.items():
        cuadro_by_dep_ap[(dep, ap_id)] = c

    conc_rows = []
    for dep in DEPT_ORDER:
        dep_name = depts[dep]
        cap_id = DEPT_CAPITAL[dep]
        for ap_id, ap_name, dept_c, _ in APARTADOS:
            c = cuadro_by_dep_ap.get((dep, ap_id))
            for y in (2019, 2024, 2025):
                anio_lbl = "2025p" if y == 2025 else str(y)
                if c is None:
                    # Caso único: BO-H Apartado 09 (sin 9.2.1.1.1; se usa 9.1.1.1 para total y 9.1.1.3 para Sucre)
                    assert dep == "BO-H" and ap_id == "09_delitos_contra_la_propiedad"
                    fuente_c = "9.1.1.1 + 9.1.1.3 (sin 9.2.1.1.1)"
                    tot_dep = vals[("9.1.1.1", y, dep)]
                    sucre_v = vals[("9.1.1.3", y, "BO-H:SUCRE")]
                    resto_imp = tot_dep - sucre_v
                    n_nom = 1
                    cr1 = 100.0 * sucre_v / tot_dep if tot_dep > 0 else None
                    cr1_ea = None
                    cr3 = cr1
                    pct_resto = 100.0 * resto_imp / tot_dep if tot_dep > 0 else None
                    hhi_nom = 10000.0 if sucre_v > 0 else None
                    hhi_inf = (100.0 * sucre_v / tot_dep) ** 2 if tot_dep > 0 else None
                    hhi_sup = hhi_inf + ((100.0 * resto_imp / tot_dep) ** 2) if tot_dep > 0 else None
                    top3_str = f"Sucre ({int(sucre_v)}); resto implícito no desagregado ({int(resto_imp)})"
                else:
                    fuente_c = c
                    muni_keys = [m for (cu, yr, m) in vals if cu == c and yr == y]
                    noms = [(m, vals[(c, y, m)]) for m in muni_keys if not m.endswith(":RESTO_DE_MUNICIPIOS")]
                    resto_v = sum(vals[(c, y, m)] for m in muni_keys if m.endswith(":RESTO_DE_MUNICIPIOS"))
                    tot_dep = sum(v for _, v in noms) + resto_v
                    assert tot_dep == vals[(dept_c, y, dep)]
                    n_nom = len(noms)
                    noms_sorted = sorted(noms, key=lambda x: (-x[1], x[0]))
                    cap_v = dict(noms).get(cap_id, 0.0)
                    el_alto_v = dict(noms).get("BO-L:EL_ALTO", 0.0) if dep == "BO-L" else 0.0
                    nom_sum = sum(v for _, v in noms)

                    if tot_dep > 0:
                        cr1 = 100.0 * cap_v / tot_dep
                        cr1_ea = 100.0 * (cap_v + el_alto_v) / tot_dep if dep == "BO-L" else None
                        cr3 = 100.0 * sum(v for _, v in noms_sorted[:3]) / tot_dep
                        pct_resto = 100.0 * resto_v / tot_dep
                        hhi_nom = sum((100.0 * v / nom_sum) ** 2 for _, v in noms) if nom_sum > 0 else None
                        hhi_inf = sum((100.0 * v / tot_dep) ** 2 for _, v in noms)
                        hhi_sup = hhi_inf + (100.0 * resto_v / tot_dep) ** 2
                        top3_nonzero = [(m, v) for m, v in noms_sorted[:3] if v > 0]
                        top3_str = (
                            "; ".join(f"{munis[m]['nombre_canonico']} ({int(v)})" for m, v in top3_nonzero)
                            if top3_nonzero
                            else "Sin denuncias"
                        )
                    else:
                        cr1 = cr1_ea = cr3 = pct_resto = hhi_nom = hhi_inf = hhi_sup = None
                        top3_str = "Sin denuncias"

                conc_rows.append({
                    "departamento_iso": dep,
                    "departamento": dep_name,
                    "apartado_id": ap_id,
                    "apartado": ap_name,
                    "anio": anio_lbl,
                    "fuente_cuadro": fuente_c,
                    "n_municipios_nominales_desagregados": str(n_nom),
                    "total_depto": fmt_int(tot_dep),
                    "pct_capital_cr1": fmt_float(cr1),
                    "pct_capital_mas_el_alto": fmt_float(cr1_ea),
                    "pct_top3_nominales_cr3": fmt_float(cr3),
                    "pct_resto_municipios": fmt_float(pct_resto),
                    "hhi_nominales_base10000": fmt_float(hhi_nom, 1),
                    "hhi_incluyendo_resto_cota_inf": fmt_float(hhi_inf, 1),
                    "hhi_incluyendo_resto_cota_sup": fmt_float(hhi_sup, 1),
                    "top3_municipios": top3_str,
                })

    assert len(conc_rows) == 243, f"Esperadas 243 filas (9x9x3), halladas {len(conc_rows)}"
    with OUT_CONC.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=conc_fields)
        w.writeheader()
        w.writerows(conc_rows)

    print("ASSERTIONS PASSED: all reconciliation, overlap, and schema invariants verified.")
    print(f"Wrote {len(cap_rows)} rows -> {OUT_CAP}")
    print(f"Wrote {len(muni_rows)} rows -> {OUT_MUNI}")
    print(f"Wrote {len(resumen_rows)} rows -> {OUT_RESUMEN}")
    print(f"Wrote {len(conc_rows)} rows -> {OUT_CONC}")


if __name__ == "__main__":
    main()
