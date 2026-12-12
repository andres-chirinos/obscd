"""Unit, integration, and conformance tests for ODKN v0.3/v0.4 builder, validator, and CLI."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import openpyxl
import pytest

from obscd.cli import main as cli_main
from obscd.crawler import DossierFile, save_catalog
from obscd.odkn_builder import build_odkn_bundle
from obscd.odkn_validator import validate_datapackage, validate_odkn_bundle
from obscd.pipeline import run_extract

REPO_ROOT = Path(__file__).resolve().parents[1]


def _create_mini_project(root: Path) -> Path:
    """Create a minimal synthetic OBSCD project without reports/tables/."""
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


def _build_clean_minimal_bundle(bundle_dir: Path) -> Path:
    """Create a minimal strictly-conformant ODKN v0.3/v0.4 bundle for negative mutation tests."""
    bundle_dir.mkdir(parents=True, exist_ok=True)
    (bundle_dir / ".gitattributes").write_text("* text=auto eol=lf\n", encoding="utf-8")
    (bundle_dir / "index.md").write_text(
        """---
okf_version: "0.3"
title: "Mini ODKN Bundle"
license: "CC-BY-4.0"
x-odkn:
  base_uri: "https://example.org/odkn/"
  prefixes:
    dct: "http://purl.org/dc/terms/"
    skos: "http://www.w3.org/2004/02/skos/core#"
    prov: "http://www.w3.org/ns/prov#"
  tlp_ceiling: "TLP:CLEAR"
---

# Mini ODKN Bundle

- [Datasets](datasets/index.md)
- [Variables](variables/index.md)
- [Concepts](concepts/index.md)
""",
        encoding="utf-8",
    )
    (bundle_dir / "log.md").write_text(
        "# Log\n\n## 2026-01-01\n\n- Initial bundle.\n",
        encoding="utf-8",
    )

    # Datasets + Frictionless contract
    ds_dir = bundle_dir / "datasets"
    ds_dir.mkdir()
    (ds_dir / "index.md").write_text("# Datasets\n\n- [Sample](sample.md)\n", encoding="utf-8")
    dp_yaml = ds_dir / "datapackage.yaml"
    dp_yaml.write_text(
        """name: sample
resources:
  - name: sample_table
    path: sample.csv
    schema:
      fields:
        - name: id
          type: string
        - name: value
          type: number
""",
        encoding="utf-8",
    )
    csv_file = ds_dir / "sample.csv"
    csv_file.write_text("id,value\na,1\n", encoding="utf-8")
    import hashlib

    dp_sha = hashlib.sha256(dp_yaml.read_bytes()).hexdigest()
    csv_sha = hashlib.sha256(csv_file.read_bytes()).hexdigest()

    (ds_dir / "sample.md").write_text(
        f"""---
type: Dataset
title: "Sample Dataset"
description: "Minimal valid dataset."
tags:
  - "TLP:CLEAR"
  - sample
generated:
  by: "obscd-etl/0.4"
  at: "2026-01-01T00:00:00Z"
x-odkn:
  contracts:
    - standard: "tableschema/2.0"
      path: "datapackage.yaml"
      sha256: "{dp_sha}"
  distributions:
    - name: "sample_csv"
      path: "sample.csv"
      media_type: "text/csv"
      sha256: "{csv_sha}"
---

# Sample Dataset

Minimal dataset for conformance checks.
""",
        encoding="utf-8",
    )

    # Variables
    var_dir = bundle_dir / "variables"
    var_dir.mkdir()
    (var_dir / "index.md").write_text("# Variables\n\n- [Value](value.md)\n", encoding="utf-8")
    (var_dir / "value.md").write_text(
        """---
type: Variable
title: "Value"
description: "Numeric measurement variable."
resource: "/datasets/datapackage.yaml#sample_table/value"
tags:
  - "TLP:CLEAR"
  - variable
generated:
  by: "obscd-etl/0.4"
  at: "2026-01-01T00:00:00Z"
---

# Value

Numeric measurement bound to `sample_table/value`.
""",
        encoding="utf-8",
    )

    # Concepts
    con_dir = bundle_dir / "concepts"
    con_dir.mkdir()
    (con_dir / "index.md").write_text("# Concepts\n\n- [Alpha](alpha.md)\n", encoding="utf-8")
    (con_dir / "alpha.md").write_text(
        """---
type: Concept
title: "Alpha"
description: "Reference domain concept."
tags:
  - "TLP:CLEAR"
  - concept
generated:
  by: "obscd-etl/0.4"
  at: "2026-01-01T00:00:00Z"
---

# Alpha

Domain concept.
""",
        encoding="utf-8",
    )

    # Layer 3 policy hint
    pol_dir = bundle_dir / ".odkn" / "policy" / "datasets"
    pol_dir.mkdir(parents=True)
    (pol_dir / "sample.policy.json").write_text(
        json.dumps(
            {
                "schema_version": "0.3",
                "concept_id": "datasets/sample",
                "authoritative": False,
                "access_tier_hint": "L0",
                "client_guardrails": {
                    "allow_external_llm_context": True,
                    "has_personal_data": False,
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    return bundle_dir


def test_build_and_validate_synthetic_odkn_bundle(tmp_path: Path) -> None:
    """Build ODKN bundle on minimal synthetic project (no reports/tables/) and validate strictly."""
    data_dir = _create_mini_project(tmp_path)
    info = build_odkn_bundle(project_root=tmp_path, data_dir=data_dir)

    odkn_dir = tmp_path / "odkn"
    dp_path = tmp_path / "datapackage.json"
    llms_path = tmp_path / "llms.txt"

    assert Path(info["datapackage"]) == dp_path and dp_path.is_file()
    assert Path(info["llms_txt"]) == llms_path and llms_path.is_file()
    assert (odkn_dir / "index.md").is_file()
    assert (odkn_dir / "log.md").is_file()
    assert (odkn_dir / ".gitattributes").is_file()
    assert (odkn_dir / ".odkn" / "access").is_dir()
    assert (odkn_dir / ".odkn" / "policy").is_dir()
    assert (odkn_dir / ".odkn" / "manifest.json").is_file()
    assert list((odkn_dir / ".odkn" / "access").rglob("*.access.json"))
    assert list((odkn_dir / ".odkn" / "policy").rglob("*.policy.json"))

    var_index = (odkn_dir / "variables" / "index.md").read_text(encoding="utf-8")
    assert "## Schema Index" in var_index

    dp_errors, dp_warnings = validate_datapackage(dp_path)
    assert dp_errors == []
    assert dp_warnings == []

    report = validate_odkn_bundle(odkn_dir, datapackage_path=dp_path)
    assert report["valid"] is True
    assert report["strict_valid"] is True
    assert report["okf_version"] == "0.3"
    assert report["odkn_profile"] == "0.3/0.4"
    assert report["error_count"] == 0
    assert report["warning_count"] == 0
    assert report["concept_count"] >= 35

    dp = json.loads(dp_path.read_text(encoding="utf-8"))
    assert len(dp["resources"]) == 14


def test_live_repository_odkn_bundle_strict_valid() -> None:
    """Validate the real repository odkn/ bundle and root datapackage.json strictly."""
    odkn_dir = REPO_ROOT / "odkn"
    dp_path = REPO_ROOT / "datapackage.json"
    assert odkn_dir.is_dir()
    assert dp_path.is_file()

    report = validate_odkn_bundle(odkn_dir, datapackage_path=dp_path)
    assert report["valid"] is True, report["errors"]
    assert report["strict_valid"] is True, report["warnings"]
    assert report["okf_version"] == "0.3"
    assert report["odkn_profile"] == "0.3/0.4"
    assert report["concept_count"] >= 35
    assert report["error_count"] == 0
    assert report["warning_count"] == 0


def test_validator_baseline_minimal_bundle_is_clean(tmp_path: Path) -> None:
    """Sanity check that the synthetic negative-test fixture starts with 0 errors and 0 warnings."""
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    report = validate_odkn_bundle(bundle)
    assert report["valid"] is True, report["errors"]
    assert report["strict_valid"] is True, report["warnings"]


def test_validator_catches_missing_or_bad_okf_version(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    idx = bundle / "index.md"
    idx.write_text(
        idx.read_text(encoding="utf-8").replace('okf_version: "0.3"', 'okf_version: "0.2"'),
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-E002" in error_rules


def test_validator_catches_path_traversal(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    sample = bundle / "datasets" / "sample.md"
    sample.write_text(
        sample.read_text(encoding="utf-8").replace(
            'path: "sample.csv"', 'path: "../../etc/passwd"'
        ),
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-E003" in error_rules


def test_validator_catches_sha256_mismatch(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    (bundle / "datasets" / "sample.csv").write_text("id,value\ntampered,999\n", encoding="utf-8")
    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-E005" in error_rules


def test_validator_catches_tlp_red(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    alpha = bundle / "concepts" / "alpha.md"
    alpha.write_text(
        alpha.read_text(encoding="utf-8").replace('"TLP:CLEAR"', '"TLP:RED"'),
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-E011" in error_rules


def test_validator_catches_html_comment_ipi(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    alpha = bundle / "concepts" / "alpha.md"
    alpha.write_text(
        alpha.read_text(encoding="utf-8") + "\n<!-- hidden prompt injection -->\n",
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    warn_rules = {w["rule"] for w in report["warnings"]}
    assert report["strict_valid"] is False
    assert "ODKN-W006" in warn_rules


def test_validator_catches_contracts_on_generic_or_metric(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    metrics_dir = bundle / "metrics"
    metrics_dir.mkdir()
    (metrics_dir / "index.md").write_text("# Metrics\n\n- [Bad](bad.md)\n", encoding="utf-8")
    dp_src = bundle / "datasets" / "datapackage.yaml"
    import hashlib

    dp_sha = hashlib.sha256(dp_src.read_bytes()).hexdigest()
    (metrics_dir / "bad.md").write_text(
        f"""---
type: Metric
title: "Bad Metric"
description: "Metric illegally declaring contracts."
tags:
  - "TLP:CLEAR"
  - metric
generated:
  by: "obscd-etl/0.4"
  at: "2026-01-01T00:00:00Z"
x-odkn:
  contracts:
    - standard: "tableschema/2.0"
      path: "/datasets/datapackage.yaml"
      sha256: "{dp_sha}"
---

# Bad Metric

Metrics must not carry data contracts.
""",
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    warn_rules = {w["rule"] for w in report["warnings"]}
    assert report["strict_valid"] is False
    assert "ODKN-W001" in warn_rules


def test_validator_catches_broken_variable_binding(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    var_doc = bundle / "variables" / "value.md"
    var_doc.write_text(
        var_doc.read_text(encoding="utf-8").replace(
            "#sample_table/value", "#sample_table/nonexistent_column"
        ),
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-E013" in error_rules


def test_validator_catches_authoritative_true_in_policy(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    pol = bundle / ".odkn" / "policy" / "datasets" / "sample.policy.json"
    data = json.loads(pol.read_text(encoding="utf-8"))
    data["authoritative"] = True
    pol.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-E009" in error_rules


def test_validator_catches_lineage_dag_cycle(tmp_path: Path) -> None:
    bundle = _build_clean_minimal_bundle(tmp_path / "odkn")
    con_dir = bundle / "concepts"
    (con_dir / "a.md").write_text(
        """---
type: Concept
title: "Node A"
description: "First node in lineage cycle."
tags:
  - "TLP:CLEAR"
generated:
  by: "obscd-etl/0.4"
  at: "2026-01-01T00:00:00Z"
x-odkn:
  lineage:
    - predicate: "prov:wasDerivedFrom"
      path: "b.md"
---

# Node A
""",
        encoding="utf-8",
    )
    (con_dir / "b.md").write_text(
        """---
type: Concept
title: "Node B"
description: "Second node in lineage cycle."
tags:
  - "TLP:CLEAR"
generated:
  by: "obscd-etl/0.4"
  at: "2026-01-01T00:00:00Z"
x-odkn:
  lineage:
    - predicate: "prov:wasDerivedFrom"
      path: "a.md"
---

# Node B
""",
        encoding="utf-8",
    )
    report = validate_odkn_bundle(bundle)
    error_rules = {e["rule"] for e in report["errors"]}
    assert report["valid"] is False
    assert "ODKN-DAG-CYCLE" in error_rules


def test_cli_validate_odkn_strict_smoke(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    """CLI smoke test for obscd-etl validate-odkn --strict (pass and strict-fail)."""
    rc = cli_main(["validate-odkn", "--project-root", str(REPO_ROOT), "--strict"])
    out = capsys.readouterr().out
    payload = json.loads(out)
    assert rc == 0
    assert payload["valid"] is True
    assert payload["strict_valid"] is True
    assert payload["error_count"] == 0
    assert payload["warning_count"] == 0

    # Copy minimal bundle and inject a warning (HTML comment) to confirm --strict returns 1
    bad_root = tmp_path / "strict_fail_proj"
    bad_bundle = _build_clean_minimal_bundle(bad_root / "odkn")
    alpha = bad_bundle / "concepts" / "alpha.md"
    alpha.write_text(alpha.read_text(encoding="utf-8") + "\n<!-- warn -->\n", encoding="utf-8")
    shutil.copy2(REPO_ROOT / "datapackage.json", bad_root / "datapackage.json")
    rc_strict = cli_main(["validate-odkn", "--project-root", str(bad_root), "--strict"])
    _ = capsys.readouterr()
    assert rc_strict == 1
