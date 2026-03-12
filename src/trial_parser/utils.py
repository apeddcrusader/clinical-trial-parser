"""clinical-trial-parser utilities."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from trial_parser.schemas import ParseResult


def load_trial_text(path: Path) -> str:
    """Load trial description text from a file."""
    return path.read_text(encoding="utf-8").strip()


def result_to_dict(result: ParseResult) -> dict:
    """Convert ParseResult to serializable dict."""
    return asdict(result)


def write_json(data: dict, path: Path) -> None:
    """Write dict to JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
