"""Unit tests for OKF v0.2 bundle builder and conformance validator."""

from __future__ import annotations

import json
from pathlib import Path

import openpyxl

from obscd.crawler import DossierFile, save_catalog
from obscd.okf_builder import build_okf_bundle
from obscd.okf_validator import validate_okf_bundle
from obscd.pipeline import run_extract


def _create_mini_project(root: Path) -> Path:
    data_dir = root / "data"
    raw_dir = data_dir / "raw" / "02_alta_connotacion_social"
    raw_dir.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "2.1.1"
    ws["A2"] = "CUADRO N° 2.1.1"
    ws["A3"] = "BOLIVIA: DENUNCIAS POR AÑO, SEGÚN GRUPO DE DELITOS, 2023 – 2024"
    ws["A4"] = "(En número)"
    ws["A5"], ws["B5"], ws["C5"] = "Grupo de delitos", 2023, 2024
    ws["A6"], ws["B6"], ws["C6"] = "TOTAL", 100, 120
    ws["A7"], ws["B7"], ws["C7"] = "Violencia Familiar", 60, 70
    ws["A8"], ws["B8"], ws["C8"] = "Delitos contra la propiedad(1)", 40, 50
    ws["A9"] = "Elaboración: OBSCD."
    ws["A10"] = "Fuente: Policía Boliviana."
    ws["A11"] = "(1): Incluye hurto y robo."

    xlsx_path = raw_dir / "2.1.1_mini.xlsx"
    wb.save(xlsx_path)

    save_catalog(
        [
            DossierFile(
                apartado_node="352",
                apartado_title="02 Alta connotación social",
                subapartado_node="",
                subapartado_title="",
                link_text=xlsx_path.name,
                url="https://obscd.mingobierno.gob.bo/sites/default/files/2.1.1.xlsx",
                filename=xlsx_path.name,
                local_path=str(xlsx_path),
            )
        ],
        data_dir,
    )
    run_extract(data_dir)
    return data_dir


def test_build_and_validate_okf_bundle_passes_cleanly(tmp_path: Path) -> None:
    data_dir = _create_mini_project(tmp_path)
    info = build_okf_bundle(project_root=tmp_path, data_dir=data_dir)

    assert Path(info["datapackage"]).is_file()
    assert Path(info["llms_txt"]).is_file()
    assert (tmp_path / "okf" / "index.md").is_file()
    assert (tmp_path / "okf" / "log.md").is_file()

    report = validate_okf_bundle(tmp_path / "okf", datapackage_path=tmp_path / "datapackage.json")
    assert report["valid"] is True
    assert report["total_errors"] == 0
    assert report["total_warnings"] == 0
    assert report["concept_count"] >= 15

    dp = json.loads((tmp_path / "datapackage.json").read_text(encoding="utf-8"))
    assert len(dp["resources"]) == 14  # fact + 6 dim tables, each in parquet and csv


def test_validator_catches_defects_and_cycles(tmp_path: Path) -> None:
    bundle = tmp_path / "bad_okf"
    bundle.mkdir()

    # Concept A missing type and invalid skos URI + links to B
    (bundle / "a.md").write_text(
        "---\ntitle: Concept A\nskos: [not-a-uri]\n---\n\nSee [B](b.md).\n",
        encoding="utf-8",
    )
    # Concept B links back to A (cycle) and has bad SHA-256 hash format
    (bundle / "b.md").write_text(
        "---\ntype: Concept\nlineage:\n  transformations:\n"
        "    - tool: x.py\n      hash: badhash\n---\n\nBack to [A](a.md).\n",
        encoding="utf-8",
    )

    report = validate_okf_bundle(bundle)
    codes = {issue["code"] for issue in report["issues"]}
    assert report["valid"] is False
    assert "PE2-TYPE-REQUIRED" in codes
    assert "RULE-03-SKOS-INVALID" in codes
    assert "PE5-HASH-FORMAT" in codes
    assert "RULE-12-CIRCULAR-REFERENCE" in codes
