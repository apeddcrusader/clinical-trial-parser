from __future__ import annotations

from pathlib import Path

from trial_parser.core import parse_trial

DEMO_DATA = Path(__file__).parent.parent / "demo_data"


def test_import():
    import trial_parser

    assert hasattr(trial_parser, "__version__")


def test_full_pipeline():
    """End-to-end: parse all demo trials and verify structured output."""
    for trial_file in sorted(DEMO_DATA.glob("trial_*.txt")):
        text = trial_file.read_text(encoding="utf-8")
        result = parse_trial(text)

        assert result.trial.phase != "", f"No phase found in {trial_file.name}"
        assert result.confidence > 0.0
        assert isinstance(result.warnings, list)
