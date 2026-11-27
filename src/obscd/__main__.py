"""Module entrypoint for python -m obscd."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
