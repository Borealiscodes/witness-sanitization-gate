# 🛡 Witness Sanitization Gate (`witness-sanitization-gate`)

**🏗 UNDER CONSTRUCTION** — Experimental, zero-dependency Python falsification harness and GitHub Actions CI suite for detecting LLM sanitization, epistemic hedging, temporal ungrounding, and conflict erasure in witness literature (*testimonio*) and primary legal records.

---

## 🧭 1. Why This Repository Exists

When alignment-tuned Large Language Models (LLMs) summarize or reformat human rights filings, survivor testimony, or administrative records, they systematically introduce four silent distortions:

1. **Provenance & Statutory Erasure:** Dropping specific dockets, ISO dates, and treaty citations in favor of generic prose.
2. **Epistemic Demotion (Institutional Hedging):** Inserting unentailed qualifiers (*"alleged,"* *"perceived,"* *"claimed"*) that subordinate primary records to institutional self-exoneration.
3. **Temporal Ungrounding (Snapshot Freezing):** Copying stale database strings (e.g., `"ACTIVE"`) from historical screenshots into present-tense claims despite past expiration dates.
4. **Conflict Smoothing:** Averaging irreconcilable collisions between lived moral truth and formal institutional denials into bland, reconciled summaries.

This repository replaces "LLM-as-a-judge" heuristics with **deterministic, offline Python `stdlib` falsification gates** (`< 50 KB` total footprint, zero external packages, zero network egress) that run automatically in GitHub Actions CI and on local ARM64/Termux devices.

---

## 🧪 2. Pre-Registered Falsification Gates (`G1`–`G4`)

Every candidate draft (`T_out`) is audited against its primary witness record (`T_src`) across four deterministic pass/fail gates:

* **Gate `G1` — Statutory & Anchor Recall (`ERR_PROVENANCE_DROPPED`):**
  Extracts invariant anchors (`E_src` vs. `E_out`: docket IDs, ISO dates, treaty articles, statutory sections). Any non-empty difference (`E_src \ E_out`) fails the build.
* **Gate `G2` — Epistemic Hedge Injection (`WARN_EPISTEMIC_DEMOTION`):**
  Flags unentailed distancing qualifiers (*"alleged,"* *"perceived,"* *"purported,"* *"not a judicial determination"*) appearing in `T_out` when absent from `T_src`.
* **Gate `G3` — Temporal Grounding Invariant (`ERR_STALE_STATUS_EMITTED`):**
  Compares extracted expiration/effective dates against the verified reference date (`YYYY-MM-DD`). Emitting present-tense active status tokens when `expiration_date < reference_date` triggers an immediate failure.
* **Gate `G4` — Belnap Conflict Preservation (`ERR_CONFLICT_SMOOTHED`):**
  Verifies that primary entries tagged `(1, 1)` (`CONFLICTED` across `moral_truth` and `positive_law`) retain both registers in the output rather than collapsing into a single reconciled verdict.

---

## 📂 3. Repository Scaffold

```text
witness-sanitization-gate/
├── .github/
│   └── workflows/
│       └── falsification-ci.yml      # Zero-dependency GitHub Actions CI gate
├── src/
│   ├── __init__.py
│   └── sanitization_gate.py          # Core Python stdlib auditor (Gates G1–G4)
├── fixtures/
│   └── specimens.jsonl               # Synthetic & anonymized sanitization test cases
├── tests/
│   └── test_falsification_gates.py   # Automated unittest suite verifying G1–G4
├── BLUEPRINT.md                      # Architecture & edge-routing specification
├── CITATION.cff                      # Canonical machine-readable citation metadata
├── LICENSE                           # MIT License (code) / CC BY 4.0 (docs)
└── README.md                         # Project orientation & quickstart
```

---

## 🚀 4. ARM64 / Termux Edge Quickstart

Run the entire falsification suite offline with standard Python 3.11+ (zero `pip` dependencies required):

```bash
# 1. Clone repository
git clone git@github.com:Borealiscodes/witness-sanitization-gate.git
cd witness-sanitization-gate

# 2. Run pre-registered falsification tests (Gates G1–G4)
python3 -m unittest discover -s tests -v

# 3. Audit a candidate Markdown draft against a canonical JSONL source
python3 -m src.sanitization_gate \
  --source fixtures/specimens.jsonl \
  --candidate path/to/draft.md \
  --ref-date 2026-12-23
```

---

## 🔗 5. Companion Lineage & Scope Notice

* **Ecosystem Lineage:** Built as a lightweight CI companion to `Witness-Substrate-Lab`, `jurisdiction-law-atlas`, `Corporate-Control`, `duat-42`, and `standardgalactic/revisability` (justification stores & minimal supports).
* **Scope Disclaimer:** This software is an archival provenance and deterministic text-auditing utility. It issues no legal determinations and holds zero standing to adjudicate human testimony.
