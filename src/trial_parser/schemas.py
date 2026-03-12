"""clinical-trial-parser data schemas."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TrialRecord:
    disease: str = ""
    intervention: str = ""
    phase: str = ""
    primary_endpoints: list[str] = field(default_factory=list)
    secondary_endpoints: list[str] = field(default_factory=list)
    sample_size: int | None = None
    duration: str = ""
    inclusion_notes: list[str] = field(default_factory=list)
    exclusion_notes: list[str] = field(default_factory=list)
    study_design: str = ""
    source_text: str = ""


@dataclass
class ParseResult:
    trial: TrialRecord
    confidence: float
    warnings: list[str] = field(default_factory=list)
