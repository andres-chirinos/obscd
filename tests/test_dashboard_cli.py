"""Mocked unit tests for the local dashboard preview CLI (`obscd-etl dashboard`)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import obscd.dashboard as dashboard_mod
from obscd import normalize_base_path, resolve_dashboard_dir, run_dashboard
from obscd.cli import build_parser
from obscd.cli import main as cli_main


def _make_dashboard_repo(
    tmp_path: Path,
    *,
    with_node_modules: bool = True,
    with_lockfile: bool = True,
    with_dist: bool = False,
) -> Path:
    dash_dir = tmp_path / "dashboard"
    dash_dir.mkdir(parents=True, exist_ok=True)
    (dash_dir / "package.json").write_text('{"name": "obscd-dashboard"}\n', encoding="utf-8")
    if with_node_modules:
        (dash_dir / "node_modules").mkdir(exist_ok=True)
    if with_lockfile:
        (dash_dir / "package-lock.json").write_text("{}\n", encoding="utf-8")
    if with_dist:
        (dash_dir / "dist").mkdir(exist_ok=True)
    return dash_dir


def _mock_bins(monkeypatch: pytest.MonkeyPatch, mapping: dict[str, str | None]) -> None:
    monkeypatch.setattr(shutil, "which", lambda name: mapping.get(name))


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, "/"),
        ("", "/"),
        ("   ", "/"),
        ("/", "/"),
        ("///", "/"),
        ("/obscd", "/obscd/"),
        ("obscd", "/obscd/"),
        ("/obscd/", "/obscd/"),
        ("///obscd///", "/obscd/"),
        ("/a/b", "/a/b/"),
        ("  /a/b/  ", "/a/b/"),
    ],
)
def test_normalize_base_path(raw: str | None, expected: str) -> None:
    assert normalize_base_path(raw) == expected


def test_dashboard_parser_defaults_and_overrides() -> None:
    parser = build_parser()

    defaults = parser.parse_args(["dashboard"])
    assert defaults.command == "dashboard"
    assert defaults.project_root is None
    assert defaults.host == "127.0.0.1"
    assert defaults.port == 4321
    assert defaults.mode == "dev"
    assert defaults.build is False
    assert defaults.no_sync is False
    assert defaults.base_path is None
    assert defaults.install is False
    assert defaults.open is False

    custom = parser.parse_args(
        [
            "dashboard",
            "--project-root",
            "/tmp/repo",
            "--host",
            "0.0.0.0",
            "--port",
            "5000",
            "--mode",
            "preview",
            "--build",
            "--no-sync",
            "--base-path",
            "/obscd",
            "--install",
            "--open",
        ]
    )
    assert custom.project_root == Path("/tmp/repo")
    assert custom.host == "0.0.0.0"
    assert custom.port == 5000
    assert custom.mode == "preview"
    assert custom.build is True
    assert custom.no_sync is True
    assert custom.base_path == "/obscd"
    assert custom.install is True
    assert custom.open is True


def test_resolve_dashboard_dir_explicit_cwd_and_parent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    dash_dir = _make_dashboard_repo(tmp_path)

    assert resolve_dashboard_dir(tmp_path) == dash_dir.resolve()

    monkeypatch.chdir(tmp_path)
    assert resolve_dashboard_dir() == dash_dir.resolve()

    nested = tmp_path / "src" / "nested" / "sub"
    nested.mkdir(parents=True)
    monkeypatch.chdir(nested)
    assert resolve_dashboard_dir() == dash_dir.resolve()


def test_resolve_dashboard_dir_missing_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(FileNotFoundError, match="dashboard/package.json"):
        resolve_dashboard_dir(tmp_path)

    fake_pkg = tmp_path / "pkg" / "src" / "obscd" / "dashboard.py"
    fake_pkg.parent.mkdir(parents=True)
    fake_pkg.write_text("", encoding="utf-8")
    monkeypatch.setattr(dashboard_mod, "__file__", str(fake_pkg))
    monkeypatch.chdir(tmp_path)

    with pytest.raises(FileNotFoundError, match="--project-root"):
        resolve_dashboard_dir()


@pytest.mark.parametrize("bad_port", [0, -1, 65536])
def test_invalid_port_returns_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], bad_port: int
) -> None:
    _make_dashboard_repo(tmp_path)
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--port", str(bad_port)])
    captured = capsys.readouterr()
    assert rc == 1
    assert "Puerto inválido" in captured.err
    assert captured.out == ""


def test_invalid_bool_port_and_mode_direct(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _make_dashboard_repo(tmp_path)

    assert run_dashboard(project_root=tmp_path, port=True) == 1
    assert "Puerto inválido" in capsys.readouterr().err

    assert run_dashboard(project_root=tmp_path, mode="static") == 1
    assert "Modo inválido" in capsys.readouterr().err


def test_missing_dashboard_dir_returns_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = cli_main(["dashboard", "--project-root", str(tmp_path)])
    captured = capsys.readouterr()
    assert rc == 1
    assert "dashboard/package.json" in captured.err
    assert captured.out == ""


def test_missing_npm_returns_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _make_dashboard_repo(tmp_path)
    _mock_bins(monkeypatch, {"npm": None, "npx": "/usr/bin/npx"})

    rc = cli_main(["dashboard", "--project-root", str(tmp_path)])
    captured = capsys.readouterr()
    assert rc == 1
    assert "npm" in captured.err
    assert "Node.js 22+" in captured.err


def test_missing_npx_with_no_sync_returns_error_before_banner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _make_dashboard_repo(tmp_path)
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": None})
    called: list[Any] = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: called.append((a, k)))

    rc_dev = cli_main(["dashboard", "--project-root", str(tmp_path), "--no-sync"])
    out_dev = capsys.readouterr()
    assert rc_dev == 1
    assert "npx" in out_dev.err
    assert out_dev.out == ""

    rc_build = cli_main(["dashboard", "--project-root", str(tmp_path), "--build", "--no-sync"])
    out_build = capsys.readouterr()
    assert rc_build == 1
    assert "npx" in out_build.err
    assert out_build.out == ""
    assert called == []


def test_missing_node_modules_without_install_returns_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _make_dashboard_repo(tmp_path, with_node_modules=False)
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": "/usr/bin/npx"})

    rc = cli_main(["dashboard", "--project-root", str(tmp_path)])
    captured = capsys.readouterr()
    assert rc == 1
    assert "npm ci" in captured.err
    assert "--install" in captured.err
    assert captured.out == ""


def test_install_uses_npm_ci_with_lockfile_and_npm_install_without(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": "/usr/bin/npx"})
    monkeypatch.delenv("BASE_PATH", raising=False)

    repo_lock = tmp_path / "with_lock"
    dash_lock = _make_dashboard_repo(repo_lock, with_node_modules=False, with_lockfile=True)
    calls_lock: list[tuple[list[str], Path]] = []

    def fake_run_lock(cmd: list[str], cwd: Path, **kwargs: Any) -> SimpleNamespace:
        calls_lock.append((cmd, cwd))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_run_lock)
    assert cli_main(["dashboard", "--project-root", str(repo_lock), "--install"]) == 0
    assert calls_lock[0] == (["/usr/bin/npm", "ci"], dash_lock.resolve())
    assert calls_lock[1][0][:4] == ["/usr/bin/npm", "run", "dev", "--"]

    repo_nolock = tmp_path / "no_lock"
    dash_nolock = _make_dashboard_repo(repo_nolock, with_node_modules=False, with_lockfile=False)
    calls_nolock: list[tuple[list[str], Path]] = []

    def fake_run_nolock(cmd: list[str], cwd: Path, **kwargs: Any) -> SimpleNamespace:
        calls_nolock.append((cmd, cwd))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_run_nolock)
    assert cli_main(["dashboard", "--project-root", str(repo_nolock), "--install"]) == 0
    assert calls_nolock[0] == (["/usr/bin/npm", "install"], dash_nolock.resolve())


def test_install_failure_propagates_exit_code_without_starting_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _make_dashboard_repo(tmp_path, with_node_modules=False, with_lockfile=True)
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": "/usr/bin/npx"})
    calls: list[list[str]] = []

    def fake_run(cmd: list[str], **kwargs: Any) -> SimpleNamespace:
        calls.append(cmd)
        return SimpleNamespace(returncode=3)

    monkeypatch.setattr(subprocess, "run", fake_run)
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--install"])
    captured = capsys.readouterr()
    assert rc == 3
    assert calls == [["/usr/bin/npm", "ci"]]
    assert captured.out == ""


def test_dev_mode_default_open_base_path_env_and_no_sync(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    dash_dir = _make_dashboard_repo(tmp_path)
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": "/usr/bin/npx"})
    monkeypatch.delenv("BASE_PATH", raising=False)

    recorded: list[tuple[list[str], Path, dict[str, str] | None]] = []

    def fake_run(
        cmd: list[str], cwd: Path, env: dict[str, str] | None = None, **kwargs: Any
    ) -> SimpleNamespace:
        recorded.append((cmd, cwd, env))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    # 1. Default dev mode
    rc = cli_main(["dashboard", "--project-root", str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "OBSCD Explorador activo en http://127.0.0.1:4321/" in out
    cmd, cwd, env = recorded.pop()
    assert cmd == ["/usr/bin/npm", "run", "dev", "--", "--host", "127.0.0.1", "--port", "4321"]
    assert cwd == dash_dir.resolve()
    assert env is not None
    assert env["BASE_PATH"] == "/"
    assert env["SITE_URL"] == "http://127.0.0.1:4321"

    # 2. Custom host, port, --base-path, --open
    rc = cli_main(
        [
            "dashboard",
            "--project-root",
            str(tmp_path),
            "--host",
            "0.0.0.0",
            "--port",
            "5173",
            "--base-path",
            "obscd",
            "--open",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "OBSCD Explorador activo en http://0.0.0.0:5173/obscd/" in out
    cmd, _, env = recorded.pop()
    assert cmd == [
        "/usr/bin/npm",
        "run",
        "dev",
        "--",
        "--host",
        "0.0.0.0",
        "--port",
        "5173",
        "--open",
    ]
    assert env is not None
    assert env["BASE_PATH"] == "/obscd/"
    assert env["SITE_URL"] == "http://0.0.0.0:5173"

    # 3. BASE_PATH environment fallback when --base-path is omitted
    monkeypatch.setenv("BASE_PATH", "/custom/prefix")
    rc = cli_main(["dashboard", "--project-root", str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "OBSCD Explorador activo en http://127.0.0.1:4321/custom/prefix/" in out
    _, _, env = recorded.pop()
    assert env is not None
    assert env["BASE_PATH"] == "/custom/prefix/"

    # 4. Explicit --base-path overrides env var + --no-sync runs npx astro dev
    rc = cli_main(
        [
            "dashboard",
            "--project-root",
            str(tmp_path),
            "--base-path",
            "/",
            "--no-sync",
            "--open",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "OBSCD Explorador activo en http://127.0.0.1:4321/" in out
    cmd, _, env = recorded.pop()
    assert cmd == [
        "/usr/bin/npx",
        "astro",
        "dev",
        "--host",
        "127.0.0.1",
        "--port",
        "4321",
        "--open",
    ]
    assert env is not None
    assert env["BASE_PATH"] == "/"


def test_preview_mode_build_behavior_and_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    dash_dir = _make_dashboard_repo(tmp_path, with_dist=False)
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": "/usr/bin/npx"})
    monkeypatch.delenv("BASE_PATH", raising=False)

    # 1. Missing dist/ in preview mode triggers npm run build then preview
    calls: list[list[str]] = []

    def fake_ok(cmd: list[str], **kwargs: Any) -> SimpleNamespace:
        calls.append(cmd)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_ok)
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--mode", "preview"])
    assert rc == 0
    assert "OBSCD Explorador activo en http://127.0.0.1:4321/" in capsys.readouterr().out
    assert calls == [
        ["/usr/bin/npm", "run", "build"],
        ["/usr/bin/npm", "run", "preview", "--", "--host", "127.0.0.1", "--port", "4321"],
    ]

    # 2. Existing dist/ skips build when --build is False
    (dash_dir / "dist").mkdir()
    calls.clear()
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--mode", "preview"])
    capsys.readouterr()
    assert rc == 0
    assert calls == [
        ["/usr/bin/npm", "run", "preview", "--", "--host", "127.0.0.1", "--port", "4321"],
    ]

    # 3. --build implies preview AND forces rebuild even with existing dist/
    calls.clear()
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--build", "--open"])
    capsys.readouterr()
    assert rc == 0
    assert calls == [
        ["/usr/bin/npm", "run", "build"],
        [
            "/usr/bin/npm",
            "run",
            "preview",
            "--",
            "--host",
            "127.0.0.1",
            "--port",
            "4321",
            "--open",
        ],
    ]

    # 4. --build --no-sync uses npx astro build then npm run preview
    calls.clear()
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--build", "--no-sync"])
    capsys.readouterr()
    assert rc == 0
    assert calls == [
        ["/usr/bin/npx", "astro", "build"],
        ["/usr/bin/npm", "run", "preview", "--", "--host", "127.0.0.1", "--port", "4321"],
    ]

    # 5. Build failure stops before banner and preview
    calls.clear()

    def fake_build_fail(cmd: list[str], **kwargs: Any) -> SimpleNamespace:
        calls.append(cmd)
        return SimpleNamespace(returncode=2)

    monkeypatch.setattr(subprocess, "run", fake_build_fail)
    rc = cli_main(["dashboard", "--project-root", str(tmp_path), "--build"])
    captured = capsys.readouterr()
    assert rc == 2
    assert calls == [["/usr/bin/npm", "run", "build"]]
    assert captured.out == ""


def test_keyboard_interrupt_and_nonzero_exit_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _make_dashboard_repo(tmp_path)
    _mock_bins(monkeypatch, {"npm": "/usr/bin/npm", "npx": "/usr/bin/npx"})

    def raise_interrupt(*args: Any, **kwargs: Any) -> SimpleNamespace:
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess, "run", raise_interrupt)
    assert cli_main(["dashboard", "--project-root", str(tmp_path)]) == 0
    capsys.readouterr()

    # KeyboardInterrupt during build does not print active banner
    assert cli_main(["dashboard", "--project-root", str(tmp_path), "--build"]) == 0
    assert capsys.readouterr().out == ""

    # Non-zero exit code from server propagates accurately
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=7))
    assert cli_main(["dashboard", "--project-root", str(tmp_path)]) == 7
