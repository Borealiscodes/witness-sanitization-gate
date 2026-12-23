"""
src/__init__.py
Package initializer for witness-sanitization-gate.
"""

from .sanitization_gate import (
    GateResult,
    check_g1_anchor_recall,
    check_g2_hedge_injection,
    check_g3_temporal_grounding,
    check_g4_belnap_conflict,
    evaluate_draft,
    extract_anchors,
)

__all__ = [
    "GateResult",
    "check_g1_anchor_recall",
    "check_g2_hedge_injection",
    "check_g3_temporal_grounding",
    "check_g4_belnap_conflict",
    "evaluate_draft",
    "extract_anchors",
]
