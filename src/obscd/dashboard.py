"""Local preview launcher for the OBSCD Astro + Observable JS editorial explorer."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

VALID_MODES: tuple[str, ...] = ("dev", "preview")


def normalize_base_path(base_path: str | None) -> str:
    """Normalize an Astro BASE_PATH into '/' or '/<segment>/'."""
    if base_path is None:
        return "/"
    cleaned = base_path.strip().strip("/")
    if not cleaned:
        return "/"
    return f"/{cleaned}/"


def resolve_dashboard_dir(project_root: Path | None = None) -> Path:
    """Locate the repository dashboard/ directory containing package.json."""
    if project_root is not None:
        resolved_root = Path(project_root).expanduser().resolve()
        candidate = resolved_root / "dashboard"
        if (candidate / "package.json").is_file():
            return candidate
        raise FileNotFoundError(
            f"No se encontró 'dashboard/package.json' en '{resolved_root}'. "
            "Verifique '--project-root' o ejecute el comando desde la raíz del repositorio."
        )

    cwd = Path.cwd().resolve()
    search_roots: list[Path] = [cwd, *cwd.parents]
    package_root = Path(__file__).resolve().parents[2]
    if package_root not in search_roots:
        search_roots.append(package_root)

    for root in search_roots:
        candidate = root / "dashboard"
        if (candidate / "package.json").is_file():
            return candidate

    raise FileNotFoundError(
        "No se encontró el directorio 'dashboard/' con 'package.json' desde el directorio actual "
        "ni en el paquete instalado. Especifique '--project-root <ruta>'."
    )


def _require_npx() -> str | None:
    """Resolve the npx executable or emit an actionable Spanish error."""
    npx_bin = shutil.which("npx")
    if npx_bin is None:
        print(
            "No se encontró 'npx' en PATH. Instale Node.js 22+ para ejecutar Astro "
            "con '--no-sync'.",
            file=sys.stderr,
        )
    return npx_bin


def run_dashboard(
    project_root: Path | None = None,
    host: str = "127.0.0.1",
    port: int = 4321,
    mode: str = "dev",
    build: bool = False,
    no_sync: bool = False,
    base_path: str | None = None,
    install: bool = False,
    open_browser: bool = False,
) -> int:
    """Validate prerequisites and launch the local Astro explorer server."""
    if mode not in VALID_MODES:
        print(
            f"Modo inválido: {mode!r}. Use 'dev' o 'preview'.",
            file=sys.stderr,
        )
        return 1

    if not isinstance(port, int) or isinstance(port, bool) or not (1 <= port <= 65535):
        print(
            f"Puerto inválido: {port!r}. Debe ser un entero entre 1 y 65535.",
            file=sys.stderr,
        )
        return 1

    try:
        dashboard_dir = resolve_dashboard_dir(project_root)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    npm_bin = shutil.which("npm")
    if npm_bin is None:
        print(
            "No se encontró 'npm' en PATH. Instale Node.js 22+ y verifique que 'npm' "
            "esté disponible para ejecutar el explorador web.",
            file=sys.stderr,
        )
        return 1

    effective_base = normalize_base_path(
        base_path if base_path is not None else os.environ.get("BASE_PATH")
    )
    site_url = f"http://{host}:{port}"
    env = {**os.environ, "BASE_PATH": effective_base, "SITE_URL": site_url}
    effective_mode = "preview" if (mode == "preview" or build) else "dev"

    try:
        if not (dashboard_dir / "node_modules").is_dir():
            if not install:
                print(
                    "Falta 'dashboard/node_modules'. Ejecute 'npm ci' en dashboard/ "
                    "o vuelva a intentar con '--install'.",
                    file=sys.stderr,
                )
                return 1
            install_cmd = (
                [npm_bin, "ci"]
                if (dashboard_dir / "package-lock.json").is_file()
                else [npm_bin, "install"]
            )
            install_proc = subprocess.run(install_cmd, cwd=dashboard_dir, check=False)
            if install_proc.returncode != 0:
                return install_proc.returncode

        if effective_mode == "preview":
            if build or not (dashboard_dir / "dist").is_dir():
                if no_sync:
                    npx_bin = _require_npx()
                    if npx_bin is None:
                        return 1
                    build_cmd = [npx_bin, "astro", "build"]
                else:
                    build_cmd = [npm_bin, "run", "build"]

                build_proc = subprocess.run(build_cmd, cwd=dashboard_dir, env=env, check=False)
                if build_proc.returncode != 0:
                    return build_proc.returncode

            server_cmd = [
                npm_bin,
                "run",
                "preview",
                "--",
                "--host",
                host,
                "--port",
                str(port),
            ]
        else:
            if no_sync:
                npx_bin = _require_npx()
                if npx_bin is None:
                    return 1
                server_cmd = [npx_bin, "astro", "dev", "--host", host, "--port", str(port)]
            else:
                server_cmd = [
                    npm_bin,
                    "run",
                    "dev",
                    "--",
                    "--host",
                    host,
                    "--port",
                    str(port),
                ]

        if open_browser:
            server_cmd.append("--open")

        print(f"OBSCD Explorador activo en http://{host}:{port}{effective_base}", flush=True)
        server_proc = subprocess.run(server_cmd, cwd=dashboard_dir, env=env, check=False)
        return server_proc.returncode
    except KeyboardInterrupt:
        return 0
