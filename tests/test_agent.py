from __future__ import annotations

from pathlib import Path
import unittest

from src.agent import DEFAULT_QUESTION, answer_compliance_question


class ComplianceQnATestCase(unittest.TestCase):
    def test_answer_contains_expected_fields(self) -> None:
        result = answer_compliance_question(Path(__file__).resolve().parents[1], DEFAULT_QUESTION)
        self.assertIn("runtime_mode", result)
        self.assertIn("answer", result)
        self.assertIn("supporting_policies", result)
        self.assertGreaterEqual(len(result["supporting_policies"]), 1)
        self.assertIn("dez dias úteis", result["answer"])


if __name__ == "__main__":
    unittest.main()

