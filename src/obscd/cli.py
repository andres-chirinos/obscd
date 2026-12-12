"""Command-line interface for the OBSCD E-Dossier ETL pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .crawler import DEFAULT_START_URL
from .odkn_builder import build_odkn_bundle
from .odkn_validator import validate_odkn_bundle
from .pipeline import run_crawl, run_download, run_extract
from .viewer import run_viewer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="obscd-etl",
        description="Crawl, download, and normalize OBSCD E-Dossier spreadsheets with unpivotr.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data"),
        help="Base directory for catalog, raw spreadsheets, and processed outputs (default: data).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_crawl = subparsers.add_parser("crawl", help="Crawl OBSCD E-Dossier and build catalog.")
    p_crawl.add_argument("--url", default=DEFAULT_START_URL, help="Start URL of E-Dossier.")
    p_crawl.add_argument("--workers", type=int, default=6, help="Concurrent HTTP workers.")

    p_dl = subparsers.add_parser("download", help="Download spreadsheets listed in catalog.")
    p_dl.add_argument("--force", action="store_true", help="Re-download existing files.")
    p_dl.add_argument("--workers", type=int, default=8, help="Concurrent download workers.")

    subparsers.add_parser("extract", help="Extract and verify spreadsheets using unpivotr.")

    p_run = subparsers.add_parser("run", help="Execute crawl, download, and extract end-to-end.")
    p_run.add_argument("--url", default=DEFAULT_START_URL, help="Start URL of E-Dossier.")
    p_run.add_argument("--force", action="store_true", help="Re-download existing files.")
    p_run.add_argument("--workers", type=int, default=8, help="Concurrent download workers.")

    p_view = subparsers.add_parser("viewer", help="Launch local verification web viewer.")
    p_view.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1).")
    p_view.add_argument("--port", type=int, default=8080, help="Bind port (default: 8080).")
    p_view.add_argument("--open", action="store_true", help="Open browser automatically.")

    p_bodkn = subparsers.add_parser(
        "build-odkn",
        help="Generate datapackage.json, llms.txt, and ODKN v0.3/v0.4 bundle.",
    )
    p_bodkn.add_argument(
        "--project-root", type=Path, default=Path("."), help="Project root directory."
    )

    p_vodkn = subparsers.add_parser(
        "validate-odkn",
        help="Validate ODKN v0.3/v0.4 bundle and datapackage.json.",
    )
    p_vodkn.add_argument(
        "--project-root", type=Path, default=Path("."), help="Project root directory."
    )
    p_vodkn.add_argument(
        "--strict", action="store_true", help="Treat warnings as non-zero exit status."
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    data_dir: Path = args.data_dir

    if args.command == "crawl":
        entries = run_crawl(data_dir=data_dir, start_url=args.url, max_workers=args.workers)
        payload = {"discovered_files": len(entries), "catalog": str(data_dir / "catalog.json")}
        print(json.dumps(payload))
        return 0

    if args.command == "download":
        manifest = run_download(data_dir=data_dir, force=args.force, max_workers=args.workers)
        ok = sum(1 for m in manifest if m["status"] in ("ok", "skipped"))
        err = sum(1 for m in manifest if m["status"] == "error")
        print(json.dumps({"downloaded_or_cached": ok, "errors": err}))
        return 1 if err else 0

    if args.command == "extract":
        summary = run_extract(data_dir=data_dir)
        compact = {k: v for k, v in summary.items() if k != "failed_sheets"}
        print(json.dumps(compact, ensure_ascii=False, indent=2))
        return 0

    if args.command == "run":
        entries = run_crawl(data_dir=data_dir, start_url=args.url, max_workers=min(args.workers, 6))
        manifest = run_download(data_dir=data_dir, force=args.force, max_workers=args.workers)
        summary = run_extract(data_dir=data_dir)
        odkn_info = build_odkn_bundle(project_root=Path("."), data_dir=data_dir)
        compact = {k: v for k, v in summary.items() if k != "failed_sheets"}
        compact["discovered_files"] = len(entries)
        compact["download_errors"] = sum(1 for m in manifest if m["status"] == "error")
        compact["odkn"] = odkn_info
        print(json.dumps(compact, ensure_ascii=False, indent=2))
        return 0

    if args.command == "build-odkn":
        odkn_info = build_odkn_bundle(project_root=args.project_root, data_dir=data_dir)
        print(json.dumps(odkn_info, ensure_ascii=False, indent=2))
        return 0

    if args.command == "validate-odkn":
        root = args.project_root
        report = validate_odkn_bundle(root / "odkn", datapackage_path=root / "datapackage.json")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        has_fail = (
            not report["valid"]
            or report["error_count"] > 0
            or (args.strict and report["warning_count"] > 0)
        )
        return 1 if has_fail else 0

    if args.command == "viewer":
        run_viewer(data_dir=data_dir, host=args.host, port=args.port, open_browser=args.open)
        return 0

    return 1
