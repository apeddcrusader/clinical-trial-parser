from __future__ import annotations

from pathlib import Path

from trial_parser import __version__
from trial_parser.core import (
    extract_disease,
    extract_duration,
    extract_endpoints,
    extract_intervention,
    extract_phase,
    extract_sample_size,
    extract_study_design,
    parse_trial,
)

DEMO_DATA = Path(__file__).parent.parent / "demo_data"


def test_version():
    assert __version__ == "0.1.0"


def test_extract_phase_iii():
    assert extract_phase("A Phase III randomized study") == "Phase III"


def test_extract_phase_i():
    assert extract_phase("Phase I dose-escalation") == "Phase I"


def test_extract_phase_missing():
    assert extract_phase("A study of drug effects") == ""


def test_extract_disease_cancer():
    result = extract_disease("patients with non-small cell lung cancer")
    assert result.lower() == "cancer"


def test_extract_disease_arthritis():
    result = extract_disease("moderate-to-severe rheumatoid arthritis")
    assert "arthritis" in result.lower()


def test_extract_sample_size_n_equals():
    assert extract_sample_size("The study will enroll N=200 patients") == 200


def test_extract_sample_size_patients():
    assert extract_sample_size("approximately 450 patients across 60 sites") == 450


def test_extract_duration():
    result = extract_duration("Treatment for up to 24 months")
    assert "24" in result and "month" in result


def test_extract_endpoints_primary():
    text = (
        "The primary endpoint is progression-free survival."
        " Secondary endpoint is overall survival."
    )
    primary, secondary = extract_endpoints(text)
    assert len(primary) >= 1
    assert len(secondary) >= 1


def test_extract_intervention():
    result = extract_intervention("receiving XR-7 200mg orally")
    assert "XR-7" in result


def test_extract_study_design_rct():
    result = extract_study_design("randomized, double-blind, placebo-controlled")
    assert "double-blind" in result


def test_parse_trial_1():
    text = (DEMO_DATA / "trial_1.txt").read_text(encoding="utf-8")
    result = parse_trial(text)
    assert result.trial.phase == "Phase III"
    assert result.trial.sample_size == 450
    assert result.confidence > 0.5
    assert len(result.trial.primary_endpoints) >= 1


def test_parse_trial_2():
    text = (DEMO_DATA / "trial_2.txt").read_text(encoding="utf-8")
    result = parse_trial(text)
    assert result.trial.phase == "Phase II"
    assert result.trial.sample_size == 120


def test_parse_trial_3():
    text = (DEMO_DATA / "trial_3.txt").read_text(encoding="utf-8")
    result = parse_trial(text)
    assert result.trial.phase == "Phase I"
    assert result.trial.sample_size == 30
