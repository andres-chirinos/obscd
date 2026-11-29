#!/usr/bin/env python3
"""Cálculo reproducible de métricas departamentales del OBSCD E-Dossier (2019-2025p).

Usa exclusivamente la biblioteca estándar de Python 3. Lee los archivos CSV
normalizados en data/processed/ y genera:
  - reports/tables/metricas_departamentales_resumen.csv
  - reports/tables/capacidad_policial_departamental_2024.csv
  - reports/tables/anomalias_y_perfiles_departamentales.csv

Aplica la Directiva #8 (Opción A) de armonización 2025(p) ante la revisión
parcial de archivos *_0.xlsx del Apartado 05 (-64 casos nacionales / -33 en
capitales+El Alto frente a 2.1.1/2.1.2/2.1.3 previos).
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOSSIER_CSV = ROOT / "data" / "processed" / "obscd_dossier.csv"
CUADROS_CSV = ROOT / "data" / "processed" / "dimensiones" / "dim_cuadros.csv"
TERRITORIOS_CSV = ROOT / "data" / "processed" / "dimensiones" / "dim_territorios.csv"
OUT_TABLES_DIR = ROOT / "reports" / "tables"

YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025]

DEPT_NAMES = {
    "BO": "Bolivia (Nacional)",
    "BO-B": "Beni",
    "BO-C": "Cochabamba",
    "BO-H": "Chuquisaca",
    "BO-L": "La Paz",
    "BO-N": "Pando",
    "BO-O": "Oruro",
    "BO-P": "Potosí",
    "BO-S": "Santa Cruz",
    "BO-T": "Tarija",
}
DEPT_ORDER = ["BO", "BO-B", "BO-C", "BO-H", "BO-L", "BO-N", "BO-O", "BO-P", "BO-S", "BO-T"]
DEPTS_ONLY = DEPT_ORDER[1:]

SERIES_META = [
    {
        "serie_id": "alta_connotacion_social",
        "serie_nombre": "Alta Connotación Social",
        "cuadro_abs": "2.1.2",
        "cuadro_tasa": "13.1.1.2",
        "tasa_fuente": "oficial",
        "cuadro_diario": "13.2.1.2",
        "cuadro_dens": "13.3.1.2",
        "dens_unidad": "tasa_100_km2",
        "dens_scale": 100.0,
    },
    {
        "serie_id": "03_violencia_familiar",
        "serie_nombre": "Violencia Familiar",
        "cuadro_abs": "3.1.1.1",
        "cuadro_tasa": "13.1.2.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": "13.2.2.1",
        "cuadro_dens": "13.3.2.1",
        "dens_unidad": "tasa_100_km2",
        "dens_scale": 100.0,
        "grupo_211": "GRUPO_DELITO:VIOLENCIA_FAMILIAR",
    },
    {
        "serie_id": "04_delitos_contra_la_vida",
        "serie_nombre": "Delitos contra la vida",
        "cuadro_abs": "4.1.1.1",
        "cuadro_tasa": "13.1.3.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": None,
        "cuadro_dens": "13.3.3.1",
        "dens_unidad": "tasa_1000_km2",
        "dens_scale": 1000.0,
        "grupo_211": "GRUPO_DELITO:DELITOS_CONTRA_LA_VIDA",
    },
    {
        "serie_id": "05_delitos_contra_la_libertad_sexual",
        "serie_nombre": "Delitos contra la libertad sexual",
        "cuadro_abs": "5.1.1.1",
        "cuadro_tasa": "13.1.4.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": "13.2.3.1",
        "cuadro_dens": "13.3.4.1",
        "dens_unidad": "tasa_100_km2",
        "dens_scale": 100.0,
        "grupo_211": "GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD_SEXUAL",
    },
    {
        "serie_id": "06_trata_y_trafico_de_personas",
        "serie_nombre": "Trata de personas, delitos conexos y tráfico de personas",
        "cuadro_abs": "6.1.1.1",
        "cuadro_tasa": "13.1.5.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": None,
        "cuadro_dens": "13.3.5.1",
        "dens_unidad": "tasa_1000_km2",
        "dens_scale": 1000.0,
        "grupo_211": "GRUPO_DELITO:TRATA_DE_PERSONAS_DELITOS_CONEXOS_Y_TRAFICO_DE_PERSONAS",
    },
    {
        "serie_id": "07_delitos_contra_la_libertad",
        "serie_nombre": "Delitos contra la libertad",
        "cuadro_abs": "7.1.1.1",
        "cuadro_tasa": "13.1.6.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": None,
        "cuadro_dens": "13.3.6.1",
        "dens_unidad": "tasa_1000_km2",
        "dens_scale": 1000.0,
        "grupo_211": "GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD",
    },
    {
        "serie_id": "08_delitos_contra_las_personas",
        "serie_nombre": "Delitos contra las personas",
        "cuadro_abs": "8.1.1.1",
        "cuadro_tasa": "13.1.7.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": "13.2.4.1",
        "cuadro_dens": "13.3.7.1",
        "dens_unidad": "tasa_100_km2",
        "dens_scale": 100.0,
        "grupo_211": "GRUPO_DELITO:DELITOS_CONTRA_LAS_PERSONAS",
    },
    {
        "serie_id": "09_delitos_contra_la_propiedad",
        "serie_nombre": "Delitos contra la propiedad",
        "cuadro_abs": "9.1.1.1",
        "cuadro_tasa": None,
        "tasa_fuente": "derivada_pob_implicita",
        "cuadro_diario": "13.2.5.1",
        "cuadro_dens": "13.3.8.1",
        "dens_unidad": "tasa_100_km2",
        "dens_scale": 100.0,
        "grupo_211": "GRUPO_DELITO:DELITOS_CONTRA_LA_PROPIEDAD",
    },
    {
        "serie_id": "10_delitos_de_armas_de_fuego",
        "serie_nombre": "Delitos de armas de fuego",
        "cuadro_abs": "10.1.1.1",
        "cuadro_tasa": None,
        "tasa_fuente": "derivada_pob_implicita",
        "cuadro_diario": None,
        "cuadro_dens": "13.3.9.1",
        "dens_unidad": "tasa_1000_km2",
        "dens_scale": 1000.0,
        "grupo_211": "GRUPO_DELITO:DELITOS_DE_ARMAS_DE_FUEGO",
    },
    {
        "serie_id": "11_avasallamientos",
        "serie_nombre": "Delito de avasallamiento",
        "cuadro_abs": "11.1.1.1",
        "cuadro_tasa": None,
        "tasa_fuente": "derivada_pob_implicita",
        "cuadro_diario": None,
        "cuadro_dens": "13.3.10.1",
        "dens_unidad": "tasa_1000_km2",
        "dens_scale": 1000.0,
        "grupo_211": "GRUPO_DELITO:DELITO_DE_AVASALLAMIENTO",
    },
    {
        "serie_id": "feminicidio",
        "serie_nombre": "Feminicidio",
        "cuadro_abs": "4.3.1.1",
        "cuadro_tasa": "13.1.3.5.1",
        "tasa_fuente": "oficial",
        "cuadro_diario": None,
        "cuadro_dens": None,
        "dens_unidad": "tasa_1000_km2_derivada",
        "dens_scale": 1000.0,
    },
]

APARTADO_CUADROS = [s["cuadro_abs"] for s in SERIES_META if s["serie_id"][:2].isdigit()]

EXPECTED_REV05_DEPT_2025 = {
    "BO-B": 0,
    "BO-C": 5,
    "BO-H": 0,
    "BO-L": 13,
    "BO-N": 0,
    "BO-O": 4,
    "BO-P": 2,
    "BO-S": 38,
    "BO-T": 2,
}

EXPECTED_REV05_CAP_2025 = {
    "BO-B:TRINIDAD": 0,
    "BO-C:COCHABAMBA": 1,
    "BO-H:SUCRE": 0,
    "BO-L:EL_ALTO": 4,
    "BO-L:LA_PAZ": 9,
    "BO-N:COBIJA": 0,
    "BO-O:ORURO": 4,
    "BO-P:POTOSI": 0,
    "BO-S:SANTA_CRUZ_DE_LA_SIERRA": 14,
    "BO-T:TARIJA": 1,
}

VIDA_DEPT_CUADROS = {
    "BO-H": ("4.2.1.1.2", "4.2.1.1.3"),
    "BO-L": ("4.2.2.1.2", "4.2.2.1.3"),
    "BO-C": ("4.2.3.1.2", "4.2.3.1.3"),
    "BO-O": ("4.2.4.1.2", "4.2.4.1.3"),
    "BO-P": ("4.2.5.1.2", "4.2.5.1.3"),
    "BO-T": ("4.2.6.1.2", "4.2.6.1.3"),
    "BO-S": ("4.2.7.1.2", "4.2.7.1.3"),
    "BO-B": ("4.2.8.1.2", "4.2.8.1.3"),
    "BO-N": ("4.2.9.1.2", "4.2.9.1.3"),
}

CAP_CUADROS_9 = ["3.1.1.3", "4.1.1.3", "5.1.1.3", "6.1.1.3", "7.1.1.3", "8.1.1.3", "9.1.1.3", "10.1.1.3", "11.1.1.2"]


def load_dossier() -> tuple[dict[str, list[dict[str, str]]], dict[str, dict[str, str]]]:
    """Carga obscd_dossier.csv agrupado por cuadro y dim_cuadros.csv."""
    by_cuadro: dict[str, list[dict[str, str]]] = defaultdict(list)
    with DOSSIER_CSV.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            by_cuadro[row["cuadro"]].append(row)

    with CUADROS_CSV.open(encoding="utf-8", newline="") as f:
        cuadros_meta = {r["cuadro"]: r for r in csv.DictReader(f)}

    return by_cuadro, cuadros_meta


def extract_dept_matrix(rows: list[dict[str, str]]) -> dict[str, dict[int, float]]:
    """Extrae diccionario {ambito_iso: {anio: valor}} incluyendo 'BO' desde es_total == 'True'."""
    out: dict[str, dict[int, float]] = defaultdict(dict)
    seen: set[tuple[str, int]] = set()
    for r in rows:
        yr = int(r["anio"])
        key_id = "BO" if r["es_total"] == "True" else r["categoria_concepto_id"]
        assert (key_id, yr) not in seen, f"Duplicado en {r['cuadro']}: {key_id}, {yr}"
        seen.add((key_id, yr))
        out[key_id][yr] = float(r["valor"])
    return out


def pct_change(base: float, curr: float) -> float | None:
    """Variación porcentual; retorna None si base == 0."""
    if base == 0:
        return None
    return 100.0 * (curr - base) / base


def calc_cagr(base: float, curr: float, n_years: int) -> float | None:
    """Tasa de crecimiento anual compuesta; retorna None si base == 0."""
    if base == 0:
        return None
    return 100.0 * ((curr / base) ** (1.0 / n_years) - 1.0)


def theil_sen_slope(values: list[float]) -> float:
    """Pendiente de Theil-Sen para serie equiespaciada anual."""
    slopes = [
        (values[j] - values[i]) / (j - i)
        for i in range(len(values))
        for j in range(i + 1, len(values))
    ]
    return statistics.median(slopes)


def mann_kendall_test(values: list[float]) -> tuple[float, float, str]:
    """Prueba de Mann-Kendall con corrección por empates (Kendall tau-b y p bilateral)."""
    n = len(values)
    s = 0
    for i in range(n):
        for j in range(i + 1, n):
            diff = values[j] - values[i]
            if diff > 0:
                s += 1
            elif diff < 0:
                s -= 1

    counts: dict[float, int] = defaultdict(int)
    for v in values:
        counts[v] += 1
    tie_groups = [c for c in counts.values() if c > 1]

    n_pairs = n * (n - 1) / 2.0
    t_y = sum(t * (t - 1) / 2.0 for t in tie_groups)
    denom_tau = math.sqrt(n_pairs * (n_pairs - t_y)) if n_pairs > t_y else 0.0
    tau = s / denom_tau if denom_tau > 0 else 0.0

    tie_var_adj = sum(t * (t - 1) * (2 * t + 5) for t in tie_groups)
    var_s = (n * (n - 1) * (2 * n + 5) - tie_var_adj) / 18.0

    if var_s <= 0 or s == 0:
        z = 0.0
        p = 1.0
    else:
        z = (s - 1.0) / math.sqrt(var_s) if s > 0 else (s + 1.0) / math.sqrt(var_s)
        p = math.erfc(abs(z) / math.sqrt(2.0))

    if p < 0.05:
        label = "creciente_significativa" if tau > 0 else "decreciente_significativa"
    elif tau > 0:
        label = "creciente_no_significativa"
    elif tau < 0:
        label = "decreciente_no_significativa"
    else:
        label = "sin_tendencia"
    return tau, p, label


def fmt_num(val: float | int | None, decimals: int = 4) -> str:
    """Formatea número o 'NA' si es None."""
    if val is None:
        return "NA"
    if isinstance(val, int):
        return str(val)
    return f"{val:.{decimals}f}"


def validate_reconciliation(by_cuadro: dict[str, list[dict[str, str]]]) -> dict[str, dict[int, float]]:
    """Ejecuta aserciones obligatorias y retorna matriz armonizada de ACS (sum9 en 2025p)."""
    # 1. Validar que cada cuadro departamental sume exactamente a su fila TOTAL en 2019-2025
    matrices: dict[str, dict[str, dict[int, float]]] = {}
    for s in SERIES_META:
        c = s["cuadro_abs"]
        mat = extract_dept_matrix(by_cuadro[c])
        matrices[c] = mat
        for y in YEARS:
            dept_sum = int(round(sum(mat[d][y] for d in DEPTS_ONLY)))
            bo_tot = int(round(mat["BO"][y]))
            assert dept_sum == bo_tot, f"Suma de deptos != TOTAL en {c} {y}: {dept_sum} != {bo_tot}"

    # 2. Validar 2.1.1 vs apartados y TOTAL
    mat_211: dict[str, dict[int, float]] = defaultdict(dict)
    tot_211: dict[int, float] = {}
    for r in by_cuadro["2.1.1"]:
        yr = int(r["anio"])
        if r["es_total"] == "True":
            tot_211[yr] = float(r["valor"])
        else:
            mat_211[r["categoria_concepto_id"]][yr] = float(r["valor"])

    for y in YEARS:
        sum_211 = int(round(sum(mat_211[g][y] for g in mat_211)))
        assert sum_211 == int(round(tot_211[y])), f"2.1.1 grupos != TOTAL en {y}"
        assert sum_211 == int(round(matrices["2.1.2"]["BO"][y])), f"2.1.1 != 2.1.2 TOTAL en {y}"

    # 3. Reconciliación estricta 2019-2024 y verificación exacta del delta *_0.xlsx en 2025(p)
    acs_harmonized: dict[str, dict[int, float]] = defaultdict(dict)
    m13341 = extract_dept_matrix(by_cuadro["13.3.4.1"])
    m13312 = extract_dept_matrix(by_cuadro["13.3.1.2"])
    m13112 = extract_dept_matrix(by_cuadro["13.1.1.2"])
    m13121 = extract_dept_matrix(by_cuadro["13.1.2.1"])

    for y in YEARS:
        for d in DEPTS_ONLY:
            sum9 = int(round(sum(matrices[c][d][y] for c in APARTADO_CUADROS)))
            v212 = int(round(matrices["2.1.2"][d][y]))
            if y <= 2024:
                assert sum9 == v212, f"Diff != 0 en {d} {y}: sum9={sum9}, 2.1.2={v212}"
                acs_harmonized[d][y] = float(v212)
            else:
                diff = v212 - sum9
                assert diff == EXPECTED_REV05_DEPT_2025[d], (
                    f"Delta 2025 inesperado en {d}: {diff} vs {EXPECTED_REV05_DEPT_2025[d]}"
                )
                area = round(matrices["2.1.2"][d][2024] / m13312[d][2024] * 100.0)
                implied_5_from_13341 = round(m13341[d][2025] * area / 100.0)
                diff_05 = implied_5_from_13341 - int(round(matrices["5.1.1.1"][d][2025]))
                assert diff == diff_05, f"Delta 2.1.2-sum9 ({diff}) != delta 13.3.4.1-5.1.1.1 ({diff_05}) en {d}"
                acs_harmonized[d][y] = float(sum9)
        acs_harmonized["BO"][y] = sum(acs_harmonized[d][y] for d in DEPTS_ONLY)

    # Verificar 2.1.1 vs cada apartado en 2019-2024 y exactitud del delta 64 en 2025
    for s in SERIES_META:
        if "grupo_211" not in s:
            continue
        c = s["cuadro_abs"]
        g = s["grupo_211"]
        for y in YEARS:
            v_ap = int(round(matrices[c]["BO"][y]))
            v_211 = int(round(mat_211[g][y]))
            if y <= 2024 or c != "5.1.1.1":
                assert v_ap == v_211, f"Mismatch {c} vs 2.1.1 en {y}: {v_ap} vs {v_211}"
            else:
                assert v_211 - v_ap == 64, f"Mismatch 2.1.1 - 5.1.1.1 en 2025: {v_211 - v_ap}"

    # Verificar consistencia de población implícita 2025 usando sum9 / 13.1.1.2 vs 3.1.1.1 / 13.1.2.1
    for d in DEPTS_ONLY:
        pop_acs_25 = acs_harmonized[d][2025] / m13112[d][2025] * 100000.0
        pop_vf_25 = matrices["3.1.1.1"][d][2025] / m13121[d][2025] * 100000.0
        assert abs(pop_acs_25 - pop_vf_25) < 5.0, (
            f"Pob implícita 2025 inconsistente en {d}: {pop_acs_25:.2f} vs {pop_vf_25:.2f}"
        )

    # Verificar reconciliación de capitales 2.1.3 vs sum9_cap
    cap_mats = {c: defaultdict(dict) for c in ["2.1.3"] + CAP_CUADROS_9}
    for c in ["2.1.3"] + CAP_CUADROS_9:
        for r in by_cuadro[c]:
            if r["es_total"] == "False":
                cap_mats[c][r["categoria_concepto_id"]][int(r["anio"])] = float(r["valor"])
    for city in EXPECTED_REV05_CAP_2025:
        for y in YEARS:
            s_cap = int(round(sum(cap_mats[c][city][y] for c in CAP_CUADROS_9)))
            v213 = int(round(cap_mats["2.1.3"][city][y]))
            if y <= 2024:
                assert s_cap == v213, f"Capital diff != 0 en {city} {y}: {s_cap} vs {v213}"
            else:
                assert v213 - s_cap == EXPECTED_REV05_CAP_2025[city], (
                    f"Capital delta 2025 inesperado en {city}: {v213 - s_cap}"
                )

    # Verificar reconciliación 4.1.1.2, 4.1.1.4 y 4.2.*.1.2/.1.3
    for y in YEARS:
        tot4 = int(round(matrices["4.1.1.1"]["BO"][y]))
        s4112 = int(round(sum(float(r["valor"]) for r in by_cuadro["4.1.1.2"] if int(r["anio"]) == y and r["es_total"] == "False")))
        s4114 = int(round(sum(float(r["valor"]) for r in by_cuadro["4.1.1.4"] if int(r["anio"]) == y and r["es_total"] == "False")))
        assert tot4 == s4112 == s4114, f"Mismatch nacional Vida {y}: {tot4}, {s4112}, {s4114}"
    for d, (c_del, c_mes) in VIDA_DEPT_CUADROS.items():
        for y in YEARS:
            vd = int(round(matrices["4.1.1.1"][d][y]))
            sd = int(round(sum(float(r["valor"]) for r in by_cuadro[c_del] if int(r["anio"]) == y and r["es_total"] == "False")))
            sm = int(round(sum(float(r["valor"]) for r in by_cuadro[c_mes] if int(r["anio"]) == y and r["es_total"] == "False")))
            assert vd == sd == sm, f"Mismatch depto Vida {d} {y}: {vd}, {sd}, {sm}"

    return acs_harmonized


def compute_areas_and_pops(
    by_cuadro: dict[str, list[dict[str, str]]],
    acs_harm: dict[str, dict[int, float]],
) -> tuple[dict[str, int], dict[str, dict[int, float]]]:
    """Recupera superficies exactas (km2) y poblaciones implícitas 2019-2025p."""
    m212 = extract_dept_matrix(by_cuadro["2.1.2"])
    m13312 = extract_dept_matrix(by_cuadro["13.3.1.2"])
    m13112 = extract_dept_matrix(by_cuadro["13.1.1.2"])

    areas: dict[str, int] = {}
    for d in DEPTS_ONLY:
        raw_area = m212[d][2024] / m13312[d][2024] * 100.0
        area_int = round(raw_area)
        assert abs(raw_area - area_int) < 1e-6, f"Área no entera en {d}: {raw_area}"
        areas[d] = area_int
    areas["BO"] = sum(areas[d] for d in DEPTS_ONLY)
    raw_bo_area = m212["BO"][2024] / m13312["BO"][2024] * 100.0
    assert abs(raw_bo_area - areas["BO"]) < 1e-6, f"Área BO inconsistente: {raw_bo_area} vs {areas['BO']}"

    pops: dict[str, dict[int, float]] = defaultdict(dict)
    for d in DEPTS_ONLY:
        for y in YEARS:
            pops[d][y] = acs_harm[d][y] / m13112[d][y] * 100000.0
    for y in YEARS:
        pops["BO"][y] = acs_harm["BO"][y] / m13112["BO"][y] * 100000.0
    return areas, pops


def build_table_1_resumen(
    by_cuadro: dict[str, list[dict[str, str]]],
    acs_harm: dict[str, dict[int, float]],
    areas: dict[str, int],
    pops: dict[str, dict[int, float]],
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Construye metricas_departamentales_resumen.csv y tabla auxiliar de sensibilidad 2019-2024."""
    fieldnames = [
        "ambito_iso", "departamento", "serie_id", "serie_nombre",
        "v2019", "v2020", "v2021", "v2022", "v2023", "v2024", "v2025p", "acumulado_2019_2025p",
        "share_nac_2019_pct", "share_nac_2024_pct", "share_nac_2025p_pct", "delta_share_2019_2025p_pp",
        "var_2019_2024_pct", "var_2019_2025p_pct", "yoy_2024_2025p_pct", "rebote_2020_2025p_pct",
        "cagr_2019_2024_pct", "cagr_2019_2025p_pct",
        "theil_sen_anual", "mann_kendall_tau", "mann_kendall_p", "tendencia_mk",
        "lq_2024", "lq_2025p",
        "tasa_100k_2019", "tasa_100k_2024", "tasa_100k_2025p", "tasa_100k_fuente",
        "prom_diario_2024", "prom_diario_2025p",
        "densidad_territorial_2024", "densidad_territorial_2025p", "densidad_unidad",
    ]

    mats_abs = {s["serie_id"]: extract_dept_matrix(by_cuadro[s["cuadro_abs"]]) for s in SERIES_META}
    mats_abs["alta_connotacion_social"] = acs_harm

    mats_tasa = {
        s["serie_id"]: extract_dept_matrix(by_cuadro[s["cuadro_tasa"]])
        for s in SERIES_META
        if s["cuadro_tasa"] is not None
    }
    mats_dens = {
        s["serie_id"]: extract_dept_matrix(by_cuadro[s["cuadro_dens"]])
        for s in SERIES_META
        if s["cuadro_dens"] is not None
    }

    rows_out: list[dict[str, str]] = []
    sensitivity_rows: list[dict[str, str]] = []

    for scope in DEPT_ORDER:
        for s in SERIES_META:
            sid = s["serie_id"]
            vals = [mats_abs[sid][scope][y] for y in YEARS]
            v19, v20, v21, v22, v23, v24, v25 = vals
            acum = sum(vals)

            bo_19 = mats_abs[sid]["BO"][2019]
            bo_24 = mats_abs[sid]["BO"][2024]
            bo_25 = mats_abs[sid]["BO"][2025]

            sh19 = 100.0 if scope == "BO" else 100.0 * v19 / bo_19
            sh24 = 100.0 if scope == "BO" else 100.0 * v24 / bo_24
            sh25 = 100.0 if scope == "BO" else 100.0 * v25 / bo_25
            d_sh = sh25 - sh19

            ts_25 = theil_sen_slope(vals)
            tau_25, p_25, tend_25 = mann_kendall_test(vals)

            ts_24 = theil_sen_slope(vals[:6])
            tau_24, p_24, tend_24 = mann_kendall_test(vals[:6])
            if tend_24 != tend_25:
                sensitivity_rows.append({
                    "ambito_iso": scope,
                    "serie_id": sid,
                    "ts_2019_2024": f"{ts_24:.3f}",
                    "ts_2019_2025p": f"{ts_25:.3f}",
                    "tau_2019_2024": f"{tau_24:.3f}",
                    "p_2019_2024": f"{p_24:.4f}",
                    "tend_2019_2024": tend_24,
                    "tau_2019_2025p": f"{tau_25:.3f}",
                    "p_2019_2025p": f"{p_25:.4f}",
                    "tend_2019_2025p": tend_25,
                })

            if scope == "BO" or sid == "alta_connotacion_social":
                lq24, lq25 = 1.0, 1.0
            else:
                acs_d24 = acs_harm[scope][2024]
                acs_d25 = acs_harm[scope][2025]
                acs_b24 = acs_harm["BO"][2024]
                acs_b25 = acs_harm["BO"][2025]
                lq24 = (v24 / acs_d24) / (bo_24 / acs_b24)
                lq25 = (v25 / acs_d25) / (bo_25 / acs_b25)

            if s["tasa_fuente"] == "oficial":
                t19 = mats_tasa[sid][scope][2019]
                t24 = mats_tasa[sid][scope][2024]
                t25 = mats_tasa[sid][scope][2025]
            else:
                t19 = v19 / pops[scope][2019] * 100000.0
                t24 = v24 / pops[scope][2024] * 100000.0
                t25 = v25 / pops[scope][2025] * 100000.0

            prom24 = v24 / 365.0
            prom25 = v25 / 365.0

            # Densidad territorial: oficial 2024 (y 2025p consistente con v2025p armonizado)
            if s["cuadro_dens"] is not None:
                dens24 = mats_dens[sid][scope][2024]
                assert abs(dens24 - (v24 / areas[scope] * s["dens_scale"])) < 1e-6
                if sid in ("alta_connotacion_social", "05_delitos_contra_la_libertad_sexual"):
                    dens25 = v25 / areas[scope] * s["dens_scale"]
                else:
                    dens25 = mats_dens[sid][scope][2025]
                    assert abs(dens25 - (v25 / areas[scope] * s["dens_scale"])) < 1e-6
            else:
                dens24 = v24 / areas[scope] * s["dens_scale"]
                dens25 = v25 / areas[scope] * s["dens_scale"]

            rows_out.append({
                "ambito_iso": scope,
                "departamento": DEPT_NAMES[scope],
                "serie_id": sid,
                "serie_nombre": s["serie_nombre"],
                "v2019": str(int(round(v19))),
                "v2020": str(int(round(v20))),
                "v2021": str(int(round(v21))),
                "v2022": str(int(round(v22))),
                "v2023": str(int(round(v23))),
                "v2024": str(int(round(v24))),
                "v2025p": str(int(round(v25))),
                "acumulado_2019_2025p": str(int(round(acum))),
                "share_nac_2019_pct": fmt_num(sh19, 2),
                "share_nac_2024_pct": fmt_num(sh24, 2),
                "share_nac_2025p_pct": fmt_num(sh25, 2),
                "delta_share_2019_2025p_pp": fmt_num(d_sh, 2),
                "var_2019_2024_pct": fmt_num(pct_change(v19, v24), 2),
                "var_2019_2025p_pct": fmt_num(pct_change(v19, v25), 2),
                "yoy_2024_2025p_pct": fmt_num(pct_change(v24, v25), 2),
                "rebote_2020_2025p_pct": fmt_num(pct_change(v20, v25), 2),
                "cagr_2019_2024_pct": fmt_num(calc_cagr(v19, v24, 5), 2),
                "cagr_2019_2025p_pct": fmt_num(calc_cagr(v19, v25, 6), 2),
                "theil_sen_anual": fmt_num(ts_25, 3),
                "mann_kendall_tau": fmt_num(tau_25, 4),
                "mann_kendall_p": fmt_num(p_25, 4),
                "tendencia_mk": tend_25,
                "lq_2024": fmt_num(lq24, 3),
                "lq_2025p": fmt_num(lq25, 3),
                "tasa_100k_2019": fmt_num(t19, 2),
                "tasa_100k_2024": fmt_num(t24, 2),
                "tasa_100k_2025p": fmt_num(t25, 2),
                "tasa_100k_fuente": s["tasa_fuente"],
                "prom_diario_2024": fmt_num(prom24, 3),
                "prom_diario_2025p": fmt_num(prom25, 3),
                "densidad_territorial_2024": fmt_num(dens24, 4),
                "densidad_territorial_2025p": fmt_num(dens25, 4),
                "densidad_unidad": s["dens_unidad"],
            })

    out_path = OUT_TABLES_DIR / "metricas_departamentales_resumen.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)

    return rows_out, sensitivity_rows


def build_table_2_capacidad_policial(
    by_cuadro: dict[str, list[dict[str, str]]],
    areas: dict[str, int],
    pops: dict[str, dict[int, float]],
) -> list[dict[str, str]]:
    """Construye capacidad_policial_departamental_2024.csv verificando enteros exactos."""
    m212 = extract_dept_matrix(by_cuadro["2.1.2"])
    m13112 = extract_dept_matrix(by_cuadro["13.1.1.2"])
    m134 = extract_dept_matrix(by_cuadro["13.4.1.1"])
    m135 = extract_dept_matrix(by_cuadro["13.5.1.1"])
    m136 = extract_dept_matrix(by_cuadro["13.6.1.1"])
    m137 = extract_dept_matrix(by_cuadro["13.7.1.1"])

    efectivos: dict[str, int] = {}
    infras: dict[str, int] = {}
    pop_censo_prelim: dict[str, int] = {}

    for d in DEPTS_ONLY:
        raw_pol = m135[d][2024] * areas[d] / 100.0
        pol_int = round(raw_pol)
        assert abs(raw_pol - pol_int) < 1e-6, f"Efectivos no enteros en {d}: {raw_pol}"
        efectivos[d] = pol_int

        raw_inf = areas[d] / m137[d][2024]
        inf_int = round(raw_inf)
        assert abs(raw_inf - inf_int) < 1e-6, f"Infraestructura no entera en {d}: {raw_inf}"
        infras[d] = inf_int

        p134 = pol_int / m134[d][2024] * 1000.0
        p136 = inf_int * m136[d][2024]
        p_int = round(p134)
        assert abs(p134 - p_int) < 1e-4 and abs(p136 - p_int) < 1e-4, (
            f"Población Censo 2024 preliminar inconsistente entre 13.4 y 13.6 en {d}: {p134} vs {p136}"
        )
        pop_censo_prelim[d] = p_int

    efectivos["BO"] = sum(efectivos[d] for d in DEPTS_ONLY)
    infras["BO"] = sum(infras[d] for d in DEPTS_ONLY)
    pop_censo_prelim["BO"] = sum(pop_censo_prelim[d] for d in DEPTS_ONLY)

    assert abs(m135["BO"][2024] * areas["BO"] / 100.0 - efectivos["BO"]) < 1e-6
    assert abs(areas["BO"] / m137["BO"][2024] - infras["BO"]) < 1e-6
    assert efectivos["BO"] == 31468
    assert infras["BO"] == 1106
    assert pop_censo_prelim["BO"] == 11312620

    fieldnames = [
        "ambito_iso", "departamento", "superficie_km2",
        "denuncias_acs_2024", "tasa_acs_100k_2024",
        "servidores_policiales_1000_hab_2024", "servidores_policiales_100_km2_2024",
        "hab_por_infraestructura_2024", "km2_por_infraestructura_2024",
        "pob_implicita_2019", "pob_implicita_2020", "pob_implicita_2021",
        "pob_implicita_2022", "pob_implicita_2023", "pob_implicita_2024", "pob_implicita_2025p",
        "delta_pob_implicita_23_24_pct",
        "pob_base_policial_censo2024_prelim", "brecha_pob_ine25_vs_censo24_pct",
        "efectivos_policiales_2024", "infraestructuras_policiales_2024",
        "servidores_1000_hab_recalc_ine25", "hab_por_infra_recalc_ine25",
        "denuncias_acs_por_policia_2024", "denuncias_acs_por_infraestructura_2024",
        "policias_por_infraestructura_2024",
    ]

    rows_out: list[dict[str, str]] = []
    for scope in DEPT_ORDER:
        den24 = m212[scope][2024]
        tasa24 = m13112[scope][2024]
        p23 = pops[scope][2023]
        p24 = pops[scope][2024]
        delta_23_24 = (p24 / p23 - 1.0) * 100.0
        p_cen = pop_censo_prelim[scope]
        brecha_cen = (p24 / p_cen - 1.0) * 100.0
        pol = efectivos[scope]
        inf = infras[scope]

        rows_out.append({
            "ambito_iso": scope,
            "departamento": DEPT_NAMES[scope],
            "superficie_km2": str(areas[scope]),
            "denuncias_acs_2024": str(int(round(den24))),
            "tasa_acs_100k_2024": fmt_num(tasa24, 2),
            "servidores_policiales_1000_hab_2024": fmt_num(m134[scope][2024], 4),
            "servidores_policiales_100_km2_2024": fmt_num(m135[scope][2024], 4),
            "hab_por_infraestructura_2024": fmt_num(m136[scope][2024], 2),
            "km2_por_infraestructura_2024": fmt_num(m137[scope][2024], 2),
            "pob_implicita_2019": str(round(pops[scope][2019])),
            "pob_implicita_2020": str(round(pops[scope][2020])),
            "pob_implicita_2021": str(round(pops[scope][2021])),
            "pob_implicita_2022": str(round(pops[scope][2022])),
            "pob_implicita_2023": str(round(p23)),
            "pob_implicita_2024": str(round(p24)),
            "pob_implicita_2025p": str(round(pops[scope][2025])),
            "delta_pob_implicita_23_24_pct": fmt_num(delta_23_24, 2),
            "pob_base_policial_censo2024_prelim": str(p_cen),
            "brecha_pob_ine25_vs_censo24_pct": fmt_num(brecha_cen, 2),
            "efectivos_policiales_2024": str(pol),
            "infraestructuras_policiales_2024": str(inf),
            "servidores_1000_hab_recalc_ine25": fmt_num(pol / p24 * 1000.0, 4),
            "hab_por_infra_recalc_ine25": fmt_num(p24 / inf, 2),
            "denuncias_acs_por_policia_2024": fmt_num(den24 / pol, 2),
            "denuncias_acs_por_infraestructura_2024": fmt_num(den24 / inf, 2),
            "policias_por_infraestructura_2024": fmt_num(pol / inf, 2),
        })

    out_path = OUT_TABLES_DIR / "capacidad_policial_departamental_2024.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)
    return rows_out


def _make_tidy_row(
    bloque: str,
    ambito_iso: str,
    ambito: str,
    subcategoria: str,
    dimension: str,
    anio_o_periodo: str,
    valor: float | int,
    valor_comparado: float | int | None,
    delta_abs: float | int | None,
    delta_pct: float | None,
    unidad_o_nota: str,
    val_dec: int = 0,
    cmp_dec: int = 0,
    dabs_dec: int = 0,
) -> dict[str, str]:
    return {
        "bloque": bloque,
        "ambito_iso": ambito_iso,
        "ambito": ambito,
        "subcategoria": subcategoria,
        "dimension": dimension,
        "anio_o_periodo": anio_o_periodo,
        "valor": str(int(round(valor))) if val_dec == 0 else fmt_num(float(valor), val_dec),
        "valor_comparado": (
            "NA" if valor_comparado is None
            else (str(int(round(valor_comparado))) if cmp_dec == 0 else fmt_num(float(valor_comparado), cmp_dec))
        ),
        "delta_abs": (
            "NA" if delta_abs is None
            else (str(int(round(delta_abs))) if dabs_dec == 0 else fmt_num(float(delta_abs), dabs_dec))
        ),
        "delta_pct": fmt_num(delta_pct, 2),
        "unidad_o_nota": unidad_o_nota,
    }


def build_table_3_anomalias_y_perfiles(
    by_cuadro: dict[str, list[dict[str, str]]],
    acs_harm: dict[str, dict[int, float]],
) -> list[dict[str, str]]:
    """Construye anomalias_y_perfiles_departamentales.csv con bloques (a)-(d) + trazabilidad 2025p."""
    rows_out: list[dict[str, str]] = []

    # (a) Desglose Delitos contra la vida 2023-2025(p) por departamento x delito y por mes
    vida_sources = [("BO", "4.1.1.2", "4.1.1.4")] + [
        (d, VIDA_DEPT_CUADROS[d][0], VIDA_DEPT_CUADROS[d][1]) for d in DEPTS_ONLY
    ]
    for scope, c_del, c_mes in vida_sources:
        del_map: dict[str, dict[int, float]] = defaultdict(dict)
        for r in by_cuadro[c_del]:
            yr = int(r["anio"])
            if yr in (2023, 2024, 2025):
                cat = "Total" if r["es_total"] == "True" else r["categoria_normalizada"]
                del_map[cat][yr] = float(r["valor"])
        for delito in ["Asesinato", "Feminicidio", "Homicidio", "Infanticidio", "Parricidio", "Total"]:
            if delito not in del_map:
                continue
            for yr, prev_yr in [(2023, None), (2024, 2023), (2025, 2024)]:
                v = del_map[delito][yr]
                vc = del_map[delito][prev_yr] if prev_yr else None
                da = (v - vc) if vc is not None else None
                dp = pct_change(vc, v) if vc is not None else None
                nota = (
                    f"denuncias ({c_del}); vs {prev_yr}" if prev_yr
                    else f"denuncias ({c_del}); año base"
                )
                rows_out.append(_make_tidy_row(
                    "vida_2025_delito", scope, DEPT_NAMES[scope], delito, "delito",
                    "2025p" if yr == 2025 else str(yr), v, vc, da, dp, nota,
                ))

        mes_map: dict[tuple[str, str], dict[int, float]] = defaultdict(dict)
        for r in by_cuadro[c_mes]:
            yr = int(r["anio"])
            if yr in (2023, 2024, 2025) and r["es_total"] == "False":
                mes_map[(r["categoria_concepto_id"], r["categoria_normalizada"])][yr] = float(r["valor"])
        for cid, mname in sorted(mes_map.keys()):
            for yr, prev_yr in [(2023, None), (2024, 2023), (2025, 2024)]:
                v = mes_map[(cid, mname)][yr]
                vc = mes_map[(cid, mname)][prev_yr] if prev_yr else None
                da = (v - vc) if vc is not None else None
                dp = pct_change(vc, v) if vc is not None else None
                nota = (
                    f"denuncias ({c_mes}, {cid}); vs {prev_yr}" if prev_yr
                    else f"denuncias ({c_mes}, {cid}); año base"
                )
                rows_out.append(_make_tidy_row(
                    "vida_2025_mes", scope, DEPT_NAMES[scope], f"{cid[4:]}_{mname}", "mes",
                    "2025p" if yr == 2025 else str(yr), v, vc, da, dp, nota,
                ))
        # Tramo Ene-Ago vs Sep-Dic para evaluar estacionalidad vs reclasificación preliminar
        for tramo_lbl, meses_set in [("Ene-Ago", {f"MES:{m:02d}" for m in range(1, 9)}),
                                     ("Sep-Dic", {f"MES:{m:02d}" for m in range(9, 13)})]:
            s24 = sum(mes_map[k][2024] for k in mes_map if k[0] in meses_set)
            s25 = sum(mes_map[k][2025] for k in mes_map if k[0] in meses_set)
            rows_out.append(_make_tidy_row(
                "vida_2025_mes_tramo", scope, DEPT_NAMES[scope], tramo_lbl, "tramo_anual",
                "2025p_vs_2024", s25, s24, s25 - s24, pct_change(s24, s25),
                f"denuncias acumuladas {tramo_lbl} ({c_mes}); evalúa concentración temporal del salto 2025p",
            ))

    # (b) Peso de capital (+ El Alto en La Paz) vs resto del departamento en 2019, 2024, 2025(p)
    cap_harm: dict[str, dict[int, float]] = defaultdict(dict)
    cap_213_raw: dict[str, dict[int, float]] = defaultdict(dict)
    cap_names: dict[str, str] = {}
    for c in CAP_CUADROS_9:
        for r in by_cuadro[c]:
            if r["es_total"] == "False":
                cid = r["categoria_concepto_id"]
                yr = int(r["anio"])
                cap_names[cid] = r["categoria_normalizada"]
                cap_harm[cid][yr] = cap_harm[cid].get(yr, 0.0) + float(r["valor"])
    for r in by_cuadro["2.1.3"]:
        if r["es_total"] == "False":
            cap_213_raw[r["categoria_concepto_id"]][int(r["anio"])] = float(r["valor"])

    for yr in (2019, 2024, 2025):
        yr_lbl = "2025p" if yr == 2025 else str(yr)
        tot_10_cities = sum(cap_harm[c][yr] for c in cap_harm)
        tot_bo = acs_harm["BO"][yr]
        rows_out.append(_make_tidy_row(
            "capital_vs_resto", "BO", DEPT_NAMES["BO"], "Total 10 ciudades (9 capitales + El Alto)",
            "concentracion_urbana", yr_lbl, tot_10_cities, tot_bo, tot_bo - tot_10_cities,
            100.0 * tot_10_cities / tot_bo,
            "valor=10 ciudades sum9; valor_comparado=total nacional ACS; delta_abs=resto del país; delta_pct=share %",
        ))
        for d in DEPTS_ONLY:
            d_cities = sorted(c for c in cap_harm if c.startswith(f"{d}:"))
            d_tot = acs_harm[d][yr]
            d_cap_sum = 0.0
            for cid in d_cities:
                vc = cap_harm[cid][yr]
                d_cap_sum += vc
                rows_out.append(_make_tidy_row(
                    "capital_vs_resto", d, DEPT_NAMES[d], cap_names[cid],
                    "municipio_capital", yr_lbl, vc, d_tot, d_tot - vc, 100.0 * vc / d_tot,
                    "valor=denuncias ciudad (reconciliado sum9); valor_comparado=total depto; delta_abs=resto; delta_pct=share %",
                ))
            if d == "BO-L":
                rows_out.append(_make_tidy_row(
                    "capital_vs_resto", d, DEPT_NAMES[d], "La Paz + El Alto (combinado)",
                    "conurbacion_capital", yr_lbl, d_cap_sum, d_tot, d_tot - d_cap_sum, 100.0 * d_cap_sum / d_tot,
                    "valor=La Paz + El Alto; valor_comparado=total La Paz depto; delta_abs=resto depto; delta_pct=share %",
                ))
            resto = d_tot - d_cap_sum
            rows_out.append(_make_tidy_row(
                "capital_vs_resto", d, DEPT_NAMES[d], "Resto del departamento",
                "resto_departamental", yr_lbl, resto, d_tot, d_cap_sum, 100.0 * resto / d_tot,
                "valor=resto depto (total - capital/El Alto); valor_comparado=total depto; delta_abs=capital(+El Alto); delta_pct=share %",
            ))

    # (c) Contexto UNODC ALC (1.1.1 - 1.1.5)
    unodc_meta = [
        ("1.1.1", "Homicidio intencional (número)", "numero", "2024"),
        ("1.1.2", "Tasa homicidio intencional (por 100k hab)", "tasa_100k_hab", "2024"),
        ("1.1.3", "Violencia sexual (número)", "numero", "2024"),
        ("1.1.4", "Tasa violencia sexual (por 100k hab)", "tasa_100k_hab", "2024"),
        ("1.1.5", "Trata de personas (número)", "numero", "2023"),
    ]
    focus_isos = {"BOL", "ARG", "BRA", "CHL", "COL", "ECU", "PER", "PRY", "URY", "MEX", "SLV"}
    for cuadro, label, unit, yr_lbl in unodc_meta:
        rs = sorted(
            [r for r in by_cuadro[cuadro] if r["es_total"] == "False"],
            key=lambda x: float(x["valor"]),
            reverse=True,
        )
        vals = [float(r["valor"]) for r in rs]
        med = statistics.median(vals)
        n_countries = len(rs)
        top_iso = rs[0]["categoria_codigo_estandar"]
        dec = 2 if unit == "tasa_100k_hab" else 0
        for rank, r in enumerate(rs, 1):
            iso = r["categoria_codigo_estandar"]
            if iso in focus_isos or rank == 1 or rank == n_countries:
                v = float(r["valor"])
                rows_out.append(_make_tidy_row(
                    "unodc_alc", iso, r["categoria_normalizada"], label, "ranking_unodc",
                    yr_lbl, v, med, v - med, pct_change(med, v),
                    f"cuadro {cuadro}; rank={rank}/{n_countries}; valor_comparado=mediana ALC; unidad={unit}; líder={top_iso}",
                    val_dec=dec, cmp_dec=2, dabs_dec=2,
                ))

    # (d) Perfil demográfico y temporal nacional
    # d1. Peso femenino en violencia familiar, sexual y otros apartados con cuadro por sexo
    sex_cuadros = [
        ("3.1.2.1", "Violencia Familiar - Víctimas mujeres"),
        ("5.1.2.1", "Libertad Sexual - Víctimas mujeres"),
        ("4.1.2.1", "Delitos contra la vida - Víctimas mujeres"),
        ("6.1.2.1", "Trata y tráfico - Víctimas mujeres"),
        ("7.1.2.1", "Delitos contra la libertad - Víctimas mujeres"),
        ("8.1.2.1", "Delitos contra las personas - Víctimas mujeres"),
        ("9.1.2.1", "Delitos contra la propiedad - Víctimas mujeres"),
    ]
    for c_sex, lbl in sex_cuadros:
        for yr in (2019, 2024, 2025):
            yr_lbl = "2025p" if yr == 2025 else str(yr)
            by_code = {
                r["categoria_codigo_estandar"]: float(r["valor"])
                for r in by_cuadro[c_sex]
                if int(r["anio"]) == yr and r["es_total"] == "False"
            }
            tot = sum(by_code.values())
            fem = by_code.get("F", 0.0)
            hom = by_code.get("M", 0.0)
            rows_out.append(_make_tidy_row(
                "perfil_demografico", "BO", DEPT_NAMES["BO"], lbl, "sexo_victima",
                yr_lbl, fem, tot, hom, 100.0 * fem / tot,
                f"cuadro {c_sex}; valor=mujeres; valor_comparado=total víctimas; delta_abs=hombres; delta_pct=% mujeres",
            ))

    # d2. Grupo etario principal en víctimas femeninas VF (3.1.2.2) y Libertad Sexual (5.1.2.2)
    for c_age, lbl in [("3.1.2.2", "Violencia Familiar"), ("5.1.2.2", "Libertad Sexual")]:
        for yr in (2024, 2025):
            yr_lbl = "2025p" if yr == 2025 else str(yr)
            age_rows = [
                r for r in by_cuadro[c_age]
                if int(r["anio"]) == yr and r["es_total"] == "False" and r["nivel"] == "1"
            ]
            tot_age = sum(float(r["valor"]) for r in age_rows)
            peak_r = max(age_rows, key=lambda r: float(r["valor"]))
            pv = float(peak_r["valor"])
            rows_out.append(_make_tidy_row(
                "perfil_demografico", "BO", DEPT_NAMES["BO"],
                f"{lbl} - Franja etaria pico ({peak_r['categoria_normalizada']})",
                "edad_victima", yr_lbl, pv, tot_age, tot_age - pv, 100.0 * pv / tot_age,
                f"cuadro {c_age}; valor=víctimas franja pico; valor_comparado=total denuncias; delta_pct=% sobre total",
            ))

    # d3. Mes pico nacional y día/hora pico nacional (suma de apartados)
    mes_cuadros = ["3.1.1.4", "4.1.1.4", "5.1.1.4", "6.1.1.4", "7.1.1.4", "8.1.1.4", "9.1.1.4", "10.1.1.4", "11.1.1.3"]
    dh_cuadros = ["3.1.1.5", "4.1.1.5", "5.1.1.5", "6.1.1.5", "7.1.1.5", "8.1.1.5", "9.1.1.5", "10.1.1.5"]
    for yr in (2019, 2024, 2025):
        yr_lbl = "2025p" if yr == 2025 else str(yr)
        mes_sum: dict[str, float] = defaultdict(float)
        for c in mes_cuadros:
            for r in by_cuadro[c]:
                if int(r["anio"]) == yr and r["es_total"] == "False":
                    mes_sum[r["categoria_normalizada"]] += float(r["valor"])
        tot_m = sum(mes_sum.values())
        peak_m, peak_mv = max(mes_sum.items(), key=lambda x: x[1])
        low_m, low_mv = min(mes_sum.items(), key=lambda x: x[1])
        rows_out.append(_make_tidy_row(
            "perfil_temporal", "BO", DEPT_NAMES["BO"], f"Mes pico ACS ({peak_m} vs valle {low_m})",
            "mes_pico_nacional", yr_lbl, peak_mv, tot_m, peak_mv - low_mv, 100.0 * peak_mv / tot_m,
            f"suma 9 apartados (*.1.1.4/11.1.1.3); valor=mes pico; valor_comparado=total año; delta_abs=pico-valle ({low_m}={int(low_mv)})",
        ))

        by_day: dict[str, float] = defaultdict(float)
        by_hour: dict[str, float] = defaultdict(float)
        by_cell: dict[str, float] = defaultdict(float)
        for c in dh_cuadros:
            for r in by_cuadro[c]:
                if int(r["anio"]) == yr and r["es_total"] == "False" and r["nivel"] == "1":
                    cat = r["categoria_normalizada"]
                    day, hour = [x.strip() for x in cat.split(">")]
                    v = float(r["valor"])
                    by_day[day] += v
                    by_hour[hour] += v
                    by_cell[cat] += v
        tot_dh = sum(by_cell.values())
        peak_day, peak_dv = max(((k, v) for k, v in by_day.items() if k != "Indeterminado"), key=lambda x: x[1])
        peak_hr, peak_hv = max(((k, v) for k, v in by_hour.items() if k != "Indeterminado"), key=lambda x: x[1])
        peak_cell, peak_cv = max(((k, v) for k, v in by_cell.items() if "Indeterminado" not in k), key=lambda x: x[1])
        indet_day = by_day.get("Indeterminado", 0.0)
        rows_out.append(_make_tidy_row(
            "perfil_temporal", "BO", DEPT_NAMES["BO"], f"Día pico ACS ({peak_day})",
            "dia_pico_nacional", yr_lbl, peak_dv, tot_dh, indet_day, 100.0 * peak_dv / tot_dh,
            "suma apartados 03-10 (*.1.1.5, excl. 11 sin tabla día/hora); delta_abs=casos día Indeterminado",
        ))
        rows_out.append(_make_tidy_row(
            "perfil_temporal", "BO", DEPT_NAMES["BO"], f"Franja horaria pico ACS ({peak_hr})",
            "hora_pico_nacional", yr_lbl, peak_hv, tot_dh, by_hour.get("Indeterminado", 0.0), 100.0 * peak_hv / tot_dh,
            "suma apartados 03-10 (*.1.1.5); delta_abs=casos hora Indeterminado",
        ))
        rows_out.append(_make_tidy_row(
            "perfil_temporal", "BO", DEPT_NAMES["BO"], f"Celda día×hora pico ACS ({peak_cell})",
            "dia_hora_pico_nacional", yr_lbl, peak_cv, tot_dh, None, 100.0 * peak_cv / tot_dh,
            "suma apartados 03-10 (*.1.1.5); celda específica sin Indeterminado",
        ))

    # Bloque de trazabilidad: discrepancias *_0.xlsx en 2025(p) e intercambio 13.3.1.1
    m212 = extract_dept_matrix(by_cuadro["2.1.2"])
    for scope in DEPT_ORDER:
        v_raw = m212[scope][2025]
        v_harm = acs_harm[scope][2025]
        diff = v_raw - v_harm
        rows_out.append(_make_tidy_row(
            "reconciliacion_2025p_rev0", scope, DEPT_NAMES[scope],
            "ACS 2.1.2 previo vs sum9 revisado (5.1.1.1_0.xlsx)",
            "discrepancia_fuente", "2025p", v_harm, v_raw, diff, pct_change(v_raw, v_harm),
            "valor=sum9 armonizado (Opción A); valor_comparado=2.1.2 previo; delta_abs=casos restados en revisión *_0.xlsx",
        ))

    out_path = OUT_TABLES_DIR / "anomalias_y_perfiles_departamentales.csv"
    fieldnames = [
        "bloque", "ambito_iso", "ambito", "subcategoria", "dimension",
        "anio_o_periodo", "valor", "valor_comparado", "delta_abs", "delta_pct", "unidad_o_nota",
    ]
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)
    return rows_out


def main() -> None:
    OUT_TABLES_DIR.mkdir(parents=True, exist_ok=True)
    by_cuadro, _ = load_dossier()
    acs_harm = validate_reconciliation(by_cuadro)
    areas, pops = compute_areas_and_pops(by_cuadro, acs_harm)

    resumen_rows, sensitivity_rows = build_table_1_resumen(by_cuadro, acs_harm, areas, pops)
    cap_rows = build_table_2_capacidad_policial(by_cuadro, areas, pops)
    anom_rows = build_table_3_anomalias_y_perfiles(by_cuadro, acs_harm)

    summary = {
        "status": "OK",
        "rows_metricas_departamentales_resumen": len(resumen_rows),
        "rows_capacidad_policial_departamental_2024": len(cap_rows),
        "rows_anomalias_y_perfiles_departamentales": len(anom_rows),
        "mk_sensitivity_flips_2019_2024_vs_2025p": len(sensitivity_rows),
        "sensitivity_details": sensitivity_rows,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
