"""Rode com: python scripts/check_imports.py (na raiz do projeto, com venv ativo)."""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def main() -> None:
    import app.main  # noqa: F401

    print("import ok")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Falhou:", e, file=sys.stderr)
        sys.exit(1)
