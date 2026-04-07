from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

PROJECT_DIRS = [
    "data/raw",
    "data/processed",
    "data/knowledge_base",
    "data/feedback",
    "reports/cases",
    "reports/batches",
    "reports/logs",
    "models",
    "vectorstore",
    "demo",
    "scripts",
]


def main() -> None:
    for directory in PROJECT_DIRS:
        path = PROJECT_ROOT / directory
        path.mkdir(parents=True, exist_ok=True)
        print(f"Created/verified: {path}")


if __name__ == "__main__":
    main()