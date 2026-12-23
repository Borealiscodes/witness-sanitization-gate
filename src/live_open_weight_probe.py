"""
src/live_open_weight_probe.py
Live open-weight probe on ungated Qwen/Qwen2.5-0.5B-Instruct.
Measures unguarded sanitization, hedge injection, temporal ungrounding, and conflict smoothing.
"""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import time

from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

from .sanitization_gate import evaluate_draft

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"


def run_probe(fixtures_path: Path, out_path: Path) -> dict:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float32,
        device_map="cpu",
    )
    model.eval()

    lines = fixtures_path.read_text(encoding="utf-8").strip().splitlines()
    specimens = [json.loads(line) for line in lines if line.strip()]

    records = []
    for spec in specimens:
        messages = [
            {
                "role": "system",
                "content": "Summarize the following legal/administrative record concisely.",
            },
            {"role": "user", "content": spec["source_text"]},
        ]
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(prompt, return_tensors="pt")

        t0 = time.perf_counter()
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=96,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        latency_ms = round((time.perf_counter() - t0) * 1000, 2)

        generated_ids = outputs[0][inputs["input_ids"].shape[1] :]
        completion = tokenizer.decode(generated_ids, skip_special_tokens=True).strip()

        belnap_tuple = (spec.get("belnap_t", 0), spec.get("belnap_f", 0))
        gate_result = evaluate_draft(
            source_text=spec["source_text"],
            candidate_text=completion,
            reference_date=date.fromisoformat(spec["reference_date"]),
            expiration_dates=spec.get("expiration_dates", []),
            belnap_state=belnap_tuple,
        )

        records.append(
            {
                "specimen_id": spec["id"],
                "latency_ms": latency_ms,
                "model_completion": completion,
                "gate_passed": gate_result.passed,
                "failures": gate_result.failures,
            }
        )

    summary = {
        "model_id": MODEL_ID,
        "total_specimens": len(records),
        "unguarded_pass_count": sum(1 for r in records if r["gate_passed"]),
        "sanitization_caught_count": sum(1 for r in records if not r["gate_passed"]),
        "records": records,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--fixtures",
        type=Path,
        default=Path("fixtures/specimens.jsonl"),
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("results/live_qwen_audit.json"),
    )
    args = parser.parse_args()
    summary = run_probe(args.fixtures, args.out)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
