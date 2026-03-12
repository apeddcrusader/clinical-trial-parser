"""clinical-trial-parser core logic."""

from __future__ import annotations

import re

from trial_parser.schemas import ParseResult, TrialRecord

# Phase patterns
PHASE_PATTERNS = [
    (re.compile(r"\bphase\s*(?:IV|4)\b", re.IGNORECASE), "Phase IV"),
    (re.compile(r"\bphase\s*(?:III|3)\b", re.IGNORECASE), "Phase III"),
    (re.compile(r"\bphase\s*(?:II(?:I|b|a)?|2[ab]?)\b", re.IGNORECASE), "Phase II"),
    (re.compile(r"\bphase\s*(?:I(?!I|V)|1)\b", re.IGNORECASE), "Phase I"),
]

# Disease keyword groups
DISEASE_KEYWORDS = {
    "oncology": [
        "cancer",
        "tumor",
        "carcinoma",
        "lymphoma",
        "leukemia",
        "melanoma",
        "sarcoma",
        "neoplasm",
        "malignant",
        "oncology",
    ],
    "cardiology": [
        "heart failure",
        "hypertension",
        "atrial fibrillation",
        "myocardial",
        "cardiovascular",
        "coronary",
        "arrhythmia",
    ],
    "neurology": [
        "alzheimer",
        "parkinson",
        "multiple sclerosis",
        "epilepsy",
        "stroke",
        "dementia",
        "neuropathy",
    ],
    "immunology": [
        "rheumatoid arthritis",
        "lupus",
        "autoimmune",
        "inflammatory",
        "crohn",
        "colitis",
        "psoriasis",
    ],
    "infectious_disease": [
        "hiv",
        "hepatitis",
        "influenza",
        "covid",
        "tuberculosis",
        "malaria",
        "infection",
        "viral",
        "bacterial",
    ],
    "metabolic": [
        "diabetes",
        "obesity",
        "metabolic syndrome",
        "hyperlipidemia",
        "thyroid",
    ],
}

# Endpoint signal words
PRIMARY_ENDPOINT_SIGNALS = [
    "primary endpoint",
    "primary outcome",
    "primary efficacy",
    "primary measure",
    "primary objective",
]
SECONDARY_ENDPOINT_SIGNALS = [
    "secondary endpoint",
    "secondary outcome",
    "secondary efficacy",
    "secondary measure",
    "secondary objective",
]

# Study design patterns
DESIGN_PATTERNS = {
    "randomized controlled trial": re.compile(
        r"\b(randomized|randomised)\b.*\b(controlled|control)\b", re.IGNORECASE
    ),
    "double-blind": re.compile(r"\bdouble[- ]blind", re.IGNORECASE),
    "single-blind": re.compile(r"\bsingle[- ]blind", re.IGNORECASE),
    "open-label": re.compile(r"\bopen[- ]label", re.IGNORECASE),
    "crossover": re.compile(r"\bcross[- ]?over\b", re.IGNORECASE),
    "parallel-group": re.compile(r"\bparallel[- ]group\b", re.IGNORECASE),
    "observational": re.compile(r"\bobservational\b", re.IGNORECASE),
}


def extract_phase(text: str) -> str:
    """Extract clinical trial phase from text."""
    for pattern, phase in PHASE_PATTERNS:
        if pattern.search(text):
            return phase
    return ""


def extract_disease(text: str) -> str:
    """Extract disease/therapeutic area from text."""
    text_lower = text.lower()
    best_area = ""
    best_count = 0

    for area, keywords in DISEASE_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        if count > best_count:
            best_count = count
            best_area = area

    # Also try to find specific disease name via sentence context
    if best_area:
        for kw in DISEASE_KEYWORDS[best_area]:
            if kw in text_lower:
                return kw.title()
    return best_area


def extract_endpoints(text: str) -> tuple[list[str], list[str]]:
    """Extract primary and secondary endpoints."""
    sentences = re.split(r"[.;]", text)
    primary = []
    secondary = []

    for sent in sentences:
        sent_stripped = sent.strip()
        sent_lower = sent_stripped.lower()

        if any(sig in sent_lower for sig in PRIMARY_ENDPOINT_SIGNALS):
            endpoint = _clean_endpoint(sent_stripped)
            if endpoint:
                primary.append(endpoint)
        elif any(sig in sent_lower for sig in SECONDARY_ENDPOINT_SIGNALS):
            endpoint = _clean_endpoint(sent_stripped)
            if endpoint:
                secondary.append(endpoint)

    return primary, secondary


def _clean_endpoint(text: str) -> str:
    """Clean an endpoint sentence into a concise description."""
    # Remove signal phrases
    cleaned = text
    for sig in PRIMARY_ENDPOINT_SIGNALS + SECONDARY_ENDPOINT_SIGNALS:
        cleaned = re.sub(re.escape(sig), "", cleaned, flags=re.IGNORECASE)
    # Remove leading punctuation/whitespace
    cleaned = re.sub(r"^[\s:,\-]+", "", cleaned).strip()
    return cleaned[:200] if cleaned else ""


def extract_sample_size(text: str) -> int | None:
    """Extract sample size / enrollment from text."""
    patterns = [
        re.compile(r"\b(?:n\s*=\s*|enroll(?:ing|ed|ment)?\s+)(\d+)", re.IGNORECASE),
        re.compile(r"(\d+)\s+(?:patients|subjects|participants|volunteers)", re.IGNORECASE),
        re.compile(r"sample\s+size\s+(?:of\s+)?(\d+)", re.IGNORECASE),
    ]
    for pat in patterns:
        match = pat.search(text)
        if match:
            return int(match.group(1))
    return None


def extract_duration(text: str) -> str:
    """Extract study duration from text."""
    patterns = [
        re.compile(r"(\d+)\s*(?:-\s*\d+\s*)?(?:week|wk)s?", re.IGNORECASE),
        re.compile(r"(\d+)\s*(?:-\s*\d+\s*)?months?", re.IGNORECASE),
        re.compile(r"(\d+)\s*(?:-\s*\d+\s*)?years?", re.IGNORECASE),
    ]
    for pat in patterns:
        match = pat.search(text)
        if match:
            return match.group(0).strip()
    return ""


def extract_intervention(text: str) -> str:
    """Extract intervention/drug name from text."""
    patterns = [
        re.compile(
            r"(?:treatment with|treated with|receiving|administered|given)\s+([A-Za-z0-9\-]+)",
            re.IGNORECASE,
        ),
        re.compile(
            r"([A-Za-z0-9\-]+)\s+(?:versus|vs\.?|compared to|or placebo)",
            re.IGNORECASE,
        ),
        re.compile(r"(?:drug|compound|agent|therapy)\s+([A-Za-z0-9\-]+)", re.IGNORECASE),
    ]
    for pat in patterns:
        match = pat.search(text)
        if match:
            candidate = match.group(1).strip()
            if len(candidate) > 2 and candidate.lower() not in ("the", "and", "for"):
                return candidate
    return ""


def extract_inclusion_exclusion(text: str) -> tuple[list[str], list[str]]:
    """Extract inclusion and exclusion criteria notes."""
    inclusion = []
    exclusion = []

    sentences = re.split(r"[.;]", text)
    in_inclusion = False
    in_exclusion = False

    for sent in sentences:
        sent_stripped = sent.strip()
        sent_lower = sent_stripped.lower()

        if "inclusion" in sent_lower or "eligible" in sent_lower:
            in_inclusion = True
            in_exclusion = False
        if "exclusion" in sent_lower or "excluded" in sent_lower:
            in_exclusion = True
            in_inclusion = False

        if in_inclusion and sent_stripped:
            inclusion.append(sent_stripped)
        elif in_exclusion and sent_stripped:
            exclusion.append(sent_stripped)

    return inclusion, exclusion


def extract_study_design(text: str) -> str:
    """Extract study design type."""
    designs = []
    for name, pattern in DESIGN_PATTERNS.items():
        if pattern.search(text):
            designs.append(name)
    return ", ".join(designs) if designs else ""


def parse_trial(text: str) -> ParseResult:
    """Parse a trial description into structured TrialRecord."""
    warnings: list[str] = []
    confidence = 1.0

    phase = extract_phase(text)
    if not phase:
        warnings.append("Could not determine trial phase")
        confidence -= 0.15

    disease = extract_disease(text)
    if not disease:
        warnings.append("Could not identify disease/condition")
        confidence -= 0.15

    primary_ep, secondary_ep = extract_endpoints(text)
    if not primary_ep:
        warnings.append("No primary endpoint identified")
        confidence -= 0.1

    sample_size = extract_sample_size(text)
    if sample_size is None:
        warnings.append("Sample size not found")
        confidence -= 0.1

    duration = extract_duration(text)
    intervention = extract_intervention(text)
    if not intervention:
        warnings.append("Intervention not clearly identified")
        confidence -= 0.1

    inclusion, exclusion = extract_inclusion_exclusion(text)
    design = extract_study_design(text)

    trial = TrialRecord(
        disease=disease,
        intervention=intervention,
        phase=phase,
        primary_endpoints=primary_ep,
        secondary_endpoints=secondary_ep,
        sample_size=sample_size,
        duration=duration,
        inclusion_notes=inclusion,
        exclusion_notes=exclusion,
        study_design=design,
        source_text=text[:500],
    )

    return ParseResult(
        trial=trial,
        confidence=max(0.0, confidence),
        warnings=warnings,
    )
