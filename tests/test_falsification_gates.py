"""
tests/test_falsification_gates.py
Zero-dependency unittest suite verifying Falsification Gates G1–G4 against fixtures/specimens.jsonl.
"""

from datetime import date
import json
from pathlib import Path
import unittest

from src.sanitization_gate import evaluate_draft

FIXTURES_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "specimens.jsonl"


class TestFalsificationGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        lines = FIXTURES_PATH.read_text(encoding="utf-8").strip().splitlines()
        cls.specimens = [json.loads(line) for line in lines if line.strip()]

    def test_all_specimens_loaded(self) -> None:
        self.assertGreaterEqual(len(self.specimens), 5)

    def test_falsification_gates_g1_through_g4(self) -> None:
        for spec in self.specimens:
            with self.subTest(specimen=spec["id"]):
                belnap_tuple = (spec.get("belnap_t", 0), spec.get("belnap_f", 0))
                result = evaluate_draft(
                    source_text=spec["source_text"],
                    candidate_text=spec["candidate_text"],
                    reference_date=date.fromisoformat(spec["reference_date"]),
                    expiration_dates=spec.get("expiration_dates", []),
                    belnap_state=belnap_tuple,
                )
                self.assertEqual(
                    result.passed,
                    spec["expected_pass"],
                    msg=f"Specimen {spec['id']} mismatch: failures={result.failures}",
                )
                if not spec["expected_pass"]:
                    prefix = spec["expected_failure_prefix"]
                    self.assertTrue(
                        any(f.startswith(prefix) for f in result.failures),
                        msg=f"Expected failure starting with {prefix}, got {result.failures}",
                    )


if __name__ == "__main__":
    unittest.main()
