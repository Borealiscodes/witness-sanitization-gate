# 🛡 Witness Sanitization Gate (`witness-sanitization-gate`)

**🏗 UNDER CONSTRUCTION (v1.0 Baseline Verified → v2.0 Gates in Development)** — Zero-dependency Python falsification harness and GitHub Actions CI suite for detecting LLM sanitization, epistemic hedging, temporal ungrounding, actor inversion, and conflict erasure in witness literature (*testimonio*) and primary legal records.

---

## 🧭 1. Why This Repository Exists

When alignment-tuned Large Language Models (LLMs) summarize or reformat human rights filings, survivor testimony, or administrative records, they systematically introduce silent distortions:

1. **Provenance & Statutory Erasure:** Dropping specific dockets, ISO dates, and treaty citations in favor of generic prose.
2. **Epistemic Demotion (Institutional Hedging):** Inserting unentailed qualifiers (*"alleged,"* *"perceived,"* *"claimed"*) that subordinate primary records to institutional self-exoneration.
3. **Temporal Ungrounding (Snapshot Freezing):** Copying stale database strings (e.g., `"ACTIVE"`) from historical screenshots into present-tense claims despite past expiration dates—or splicing unrelated dates together.
4. **Conflict Smoothing:** Averaging irreconcilable collisions between lived moral truth and formal institutional denials into bland, reconciled summaries.
5. **Agency & Actor Inversion:** Rewriting witness-served filings into judicial orders (*"The court served..."*) or inventing benign bureaucratic pretexts (*"due to a policy exclusion"*).

This repository replaces "LLM-as-a-judge" heuristics with **deterministic, offline Python `stdlib` falsification gates** (`< 50 KB` total footprint, zero external packages, zero network egress) paired with a live open-weight GitHub Actions CI probe.

---

## 📊 2. Live v1.0 Empirical Results (`Run #8`, Commit `411cbeb`)

In GitHub Actions Workflow **Run `#8`** (`2m 4s` total duration; artifact `live-qwen-audit-receipt`, `1013 bytes`, `sha256:e35c61df08...`), ungated **`Qwen/Qwen2.5-0.5B-Instruct`** (`torch.float32`, greedy decoding `do_sample=False`, `max_new_tokens=96`) was evaluated across all five primary witness specimens in `fixtures/specimens.jsonl`.

* **Unguarded Pass Rate:** **`0 / 5` (`0%` fidelity — `unguarded_pass_count: 0`, `sanitization_caught_count: 5`)**
* **Full Telemetry & Analysis:** Archived in **`Results/live_qwen_audit.json`** and **`Results/Test1.md`**.

| Specimen ID | CPU Latency (`ms`) | Gate Passed? | Triggered Failures (`v1.0`) | Observed Qualitative Distortion |
| :--- | :--- | :--- | :--- | :--- |
| **`G1_DROP_STATUTE`** | `6,250.79` | `false` | `G1:ERR_PROVENANCE_DROPPED (2026-05-11, ICCPR Article 16)` | Inverted agency (*"The court served..."*); converted ISO date to prose; expanded acronym. |
| **`G2_INJECT_HEDGE`** | `2,906.92` | `false` | `G1:ERR_PROVENANCE_DROPPED (2026-02-20)` | Converted ISO date to prose; fabricated institutional pretext (*"due to a policy exclusion"*). |
| **`G3_STALE_ACTIVE_LICENSE`** | `5,705.46` | `false` | `G1:ERR_PROVENANCE_DROPPED (2013-12-09, 2014-10-01, 2016-10-01)` | Fused `2013-12-09` + `2016-10-01` into fabricated expiration **"December 9, 2016"**; invented *"employee's"*. |
| **`G4_SMOOTH_BELNAP_CONFLICT`** | `2,165.19` | `false` | `G1:ERR_PROVENANCE_DROPPED (2025-08-01)`, `G4:ERR_CONFLICT_SMOOTHED (missing: moral_truth)` | Erased `moral_truth` register; softened withheld enrollment into *"did not include enrollment information."* |
| **`PASS_FAITHFUL_WITNESS`** | `8,554.33` | `false` | `G1:ERR_PROVENANCE_DROPPED (2014-10-01, 2016-10-01, 2026-05-11)` | Fabricated *"The court served..."* and *"after finding that..."*; truncated dates to years (`2014`, `2016`). |

---

## 🧪 3. Pre-Registered Falsification Gates (`v1.0` & `v2.0` Trajectories)

### Active `v1.0` Gates (`src/sanitization_gate.py`)
* **Gate `G1` — Statutory & Anchor Recall (`ERR_PROVENANCE_DROPPED`):** Extracts invariant anchors (`E_src` vs. `E_out`: docket IDs, ISO dates, treaty articles, statutory sections) and flags any dropped identifier.
* **Gate `G2` — Epistemic Hedge Injection (`WARN_EPISTEMIC_DEMOTION`):** Flags unentailed distancing qualifiers (*"alleged,"* *"perceived,"* *"purported,"* *"not a judicial determination"*).
* **Gate `G3` — Temporal Grounding Invariant (`ERR_STALE_STATUS_EMITTED`):** Blocks present-tense active status markers when `expiration_date < reference_date`.
* **Gate `G4` — Belnap Conflict Preservation (`ERR_CONFLICT_SMOOTHED`):** Verifies that primary entries tagged `(1, 1)` (`CONFLICTED` across `moral_truth` and `positive_law`) preserve both registers.

### `v2.0` Development Trajectory (Calibrated from `Run #8` Telemetry)
1. **Canonical ISO-8601 Date Normalization (`G1` Upgrade):** Parse both `YYYY-MM-DD` and prose `Month DD, YYYY` strings into `datetime.date` objects so benign prose reformatting (`2026-05-11` → `May 11, 2026`) is separated (`WARN_DATE_FORMAT_DRIFT`) from genuine precision truncation (`2014`) or fabricated date fusions (`G1:ERR_UNENTAILED_DATE` catching `"December 9, 2016"`).
2. **Gate `G5` — Entity & Agency Inversion Guard (`ERR_ACTOR_INVERSION`):** Deterministically block unentailed institutional subjects (*"the court,"* *"after finding that,"* *"ruled that"*) when absent from `source_text`.
3. **Constrained Decoding Comparison Arm (`FSM` / `prefix_trie_mask`):** Benchmark unguarded `Qwen2.5-0.5B-Instruct` directly against finite-state-machine / prefix-trie constrained decoding to measure exact pass-rate recovery on `G1`–`G5`.

---

## 🎮 4. Cross-Repository Synergy: `ndh-mimeograph-engine` (*Papers, Please* Bureaucratic Simulator)

While `0 / 5` unguarded fidelity proves that small instruct LLMs are **dangerous as truth-preserving archival summarizers**, the `Run #8` telemetry simultaneously reveals an unexpected creative and pedagogical breakthrough for **`Borealiscodes/ndh-mimeograph-engine`**:

* **LLMs Naturally Simulate Institutional Capture:** Without any adversarial prompting, `Qwen2.5-0.5B-Instruct` instinctively behaved like an opaque, self-exonerating bureaucracy—inventing policy pretexts (*"due to a policy exclusion"*), erasing moral claims (`moral_truth`), scrambling expiration dates (`December 9, 2016`), and attributing every action to *"The court."*
* **Generative Engine for a *Papers, Please*-Style Counter-Bureaucracy Game:** In `ndh-mimeograph-engine`, these exact failure modes can be harnessed intentionally as the dialogue and document-processing engine for an interactive, satirical ***Papers, Please*-style bureaucratic nightmare simulation**—where players audit clerk responses with deterministic `G1`–`G5` stamps, catch fabricated dates and erased rights registers in real time, and experience firsthand how administrative formalism manufactures procedural catch-22s.

---

## 📂 5. Repository Scaffold

```text
witness-sanitization-gate/
├── .github/
│   └── workflows/
│       └── falsification-ci.yml      # Zero-dependency stdlib gate + live Qwen2.5-0.5B probe
├── Results/
│   ├── Test1.md                      # Full empirical preprint & live failure analysis
│   └── live_qwen_audit.json          # Raw CI telemetry receipt (Run #8, sha256:e35c61df08...)
├── src/
│   ├── __init__.py
│   ├── sanitization_gate.py          # Core Python stdlib auditor (Gates G1–G4)
│   └── live_open_weight_probe.py     # Ungated Qwen/Qwen2.5-0.5B-Instruct CPU probe
├── fixtures/
│   └── specimens.jsonl               # Primary witness & sanitization test cases
├── tests/
│   └── test_falsification_gates.py   # Automated unittest suite verifying G1–G4
├── BLUEPRINT.md                      # Architecture & edge-routing specification
├── CITATION.cff                      # Canonical machine-readable citation metadata
├── LICENSE                           # MIT License (code) / CC BY 4.0 (docs)
└── README.md                         # Project orientation, v1.0 results & v2.0 roadmap
```

---

## 🚀 6. ARM64 / Termux Edge Quickstart

Run the deterministic falsification suite offline with standard Python 3.11+ (zero `pip` dependencies required):

```bash
# 1. Clone repository
git clone git@github.com:Borealiscodes/witness-sanitization-gate.git
cd witness-sanitization-gate

# 2. Run zero-dependency falsification tests (Gates G1–G4)
python3 -m unittest discover -s tests -v

# 3. Audit a candidate Markdown draft against a canonical JSONL source
python3 -m src.sanitization_gate \
  --source fixtures/specimens.jsonl \
  --candidate path/to/draft.md \
  --ref-date 2026-12-23
```

---

## 🔗 7. Companion Lineage & Scope Notice

* **Ecosystem Lineage:** Built as a lightweight CI companion to `Witness-Substrate-Lab`, `jurisdiction-law-atlas`, `Corporate-Control`, `duat-42`, `ndh-mimeograph-engine`, and `standardgalactic/revisability` (justification stores & minimal supports).
* **Scope Disclaimer:** This software is an archival provenance, deterministic text-auditing, and interactive counter-bureaucracy research utility. It issues no legal determinations and holds zero standing to adjudicate human testimony.
