from __future__ import annotations

import subprocess
import sys


def test_cli_help():
    result = subprocess.run(
        [sys.executable, "-m", "trial_parser", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "clinical-trial-parser" in result.stdout.lower()


def test_cli_parse_help():
    result = subprocess.run(
        [sys.executable, "-m", "trial_parser", "parse", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--input" in result.stdout


def test_cli_parse_demo(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "trial_parser",
            "parse",
            "--input",
            "demo_data/trial_1.txt",
            "--output",
            str(tmp_path / "result.json"),
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert (tmp_path / "result.json").exists()
