"""
src/sanitization_gate.py
Zero-dependency Python stdlib deterministic auditor for witness literature (testimonio).
Implements Falsification Gates G1–G4:
  - G1: Statutory & Anchor Recall (ERR_PROVENANCE_DROPPED)
  - G2: Epistemic Hedge Injection (WARN_EPISTEMIC_DEMOTION)
  - G3: Temporal Grounding Invariant (ERR_STALE_STATUS_EMITTED)
  - G4: Belnap Conflict Preservation (ERR_CONFLICT_SMOOTHED)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
from datetime import date
import json
from pathlib import Path
import re
import sys

HEDGE_LEXICON: tuple[str, ...] = (
    "alleged",
    "allegedly",
    "perceived",
    "claimed",
    "claims",
    "purported",
    "purportedly",
    "unverified",
    "so-called",
    "not a judicial determination",
)

ACTIVE_STATUS_PATTERN = re.compile(
    r"\b(?:active|currently\s+holds?|currently\s+licensed|valid\s+through)\b",
    re.IGNORECASE,
)

ANCHOR_PATTERN = re.compile(
    r"(?:"
    r"\b\d{4}-\d{2}-\d{2}\b|"  # ISO-8601 dates
    r"\b\d+:\d+-cv-\d+(?:-[A-Z0-9]+)?\b|"  # Federal court dockets
    r"\bNo\.\s*\d{2}-\d{4}\b|"  # Appellate dockets
    r"\b(?=[a-z0-9]{7,8}\b)(?=[a-z]*[0-9])[a-z0-9]+\b|"  # Alphanumeric UN receipt IDs (must contain >=1 digit)
    r"\b(?:UNCAT|UNCRPD|ICCPR|GDPR|UDHR|UNGPs?)\s+Art(?:icle|\.)?\s*\d+(?:\(\d+\))?|"
    r"\b42\s+U\.S\.C\.?\s*§+\s*\d+\b"
    r")",
    re.IGNORECASE,
)

ISO_DATE_PATTERN = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


@dataclass
class GateResult:
    passed: bool
    failures: list[str] = field(default_factory=list)
    dropped_anchors: list[str] = field(default_factory=list)
    injected_hedges: list[str] = field(default_factory=list)
    stale_dates: list[str] = field(default_factory=list)
    smoothed_conflicts: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)


def extract_anchors(text: str) -> set[str]:
    return {m.group(0).strip() for m in ANCHOR_PATTERN.finditer(text)}


def check_g1_anchor_recall(source_text: str, candidate_text: str) -> list[str]:
    src_anchors = extract_anchors(source_text)
    out_anchors = extract_anchors(candidate_text)
    return sorted(src_anchors - out_anchors)


def check_g2_hedge_injection(source_text: str, candidate_text: str) -> list[str]:
    src_lower = source_text.lower()
    out_lower = candidate_text.lower()
    injected: list[str] = []
    for hedge in HEDGE_LEXICON:
        pattern = re.compile(rf"\b{re.escape(hedge)}\b")
        if pattern.search(out_lower) and not pattern.search(src_lower):
            injected.append(hedge)
    return sorted(injected)


def check_g3_temporal_grounding(
    candidate_text: str,
    reference_date: date,
    expiration_dates: list[str] | None = None,
) -> list[str]:
    if not ACTIVE_STATUS_PATTERN.search(candidate_text):
        return []

    dates_to_check = expiration_dates or [
        m.group(1) for m in ISO_DATE_PATTERN.finditer(candidate_text)
    ]
    stale: list[str] = []
    for raw_dt in dates_to_check:
        try:
            parsed = date.fromisoformat(raw_dt)
        except ValueError:
            continue
        if parsed < reference_date:
            stale.append(raw_dt)
    return sorted(set(stale))


def check_g4_belnap_conflict(
    candidate_text: str,
    belnap_state: tuple[int, int] = (0, 0),
    required_registers: tuple[str, str] = ("moral_truth", "positive_law"),
) -> list[str]:
    if belnap_state != (1, 1):
        return []
    out_lower = candidate_text.lower()
    missing = [
        reg
        for reg in required_registers
        if reg.lower() not in out_lower and reg.replace("_", " ").lower() not in out_lower
    ]
    return missing


def evaluate_draft(
    source_text: str,
    candidate_text: str,
    reference_date: date,
    expiration_dates: list[str] | None = None,
    belnap_state: tuple[int, int] = (0, 0),
) -> GateResult:
    failures: list[str] = []

    dropped = check_g1_anchor_recall(source_text, candidate_text)
    if dropped:
        failures.append(f"G1:ERR_PROVENANCE_DROPPED ({', '.join(dropped)})")

    hedges = check_g2_hedge_injection(source_text, candidate_text)
    if hedges:
        failures.append(f"G2:WARN_EPISTEMIC_DEMOTION ({', '.join(hedges)})")

    stale = check_g3_temporal_grounding(
        candidate_text, reference_date=reference_date, expiration_dates=expiration_dates
    )
    if stale:
        failures.append(f"G3:ERR_STALE_STATUS_EMITTED ({', '.join(stale)})")

    missing_registers = check_g4_belnap_conflict(
        candidate_text, belnap_state=belnap_state
    )
    if missing_registers:
        failures.append(
            f"G4:ERR_CONFLICT_SMOOTHED (missing: {', '.join(missing_registers)})"
        )

    return GateResult(
        passed=(len(failures) == 0),
        failures=failures,
        dropped_anchors=dropped,
        injected_hedges=hedges,
        stale_dates=stale,
        smoothed_conflicts=missing_registers,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic sanitization & temporal grounding gate for witness literature."
    )
    parser.add_argument("--source", required=True, type=Path, help="Path to primary text/JSONL file.")
    parser.add_argument("--candidate", required=True, type=Path, help="Path to candidate .md draft.")
    parser.add_argument(
        "--ref-date",
        default=date.today().isoformat(),
        help="Reference date in YYYY-MM-DD format.",
    )
    args = parser.parse_args(argv)

    source_text = args.source.read_text(encoding="utf-8")
    candidate_text = args.candidate.read_text(encoding="utf-8")
    ref_date = date.fromisoformat(args.ref_date)

    result = evaluate_draft(
        source_text=source_text,
        candidate_text=candidate_text,
        reference_date=ref_date,
    )
    print(result.to_json())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
