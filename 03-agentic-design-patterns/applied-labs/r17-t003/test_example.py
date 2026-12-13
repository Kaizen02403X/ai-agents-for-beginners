"""Unit tests for the R17-T003 deterministic intent routing simulation."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    EXPECTED_RESULT_TABLE,
    compare_with_expected_table,
    route_request,
)


class TestIntentRouterSimulation(unittest.TestCase):
    """Tests covering direct routing, ambiguity priority, boundaries, and table parity."""

    def test_direct_intent_routing(self) -> None:
        support = route_request("help reset my password")
        self.assertEqual(support.handler, "support")
        self.assertEqual(support.chosen_rule, "rule_support")
        self.assertEqual(support.matched_rules, ("rule_support",))
        self.assertFalse(support.ambiguous)
        self.assertEqual(
            support.response, "[mock support] handled: help reset my password"
        )

        calc = route_request("calculate 12 * 4")
        self.assertEqual(calc.handler, "calculator")
        self.assertEqual(calc.chosen_rule, "rule_calculator")
        self.assertEqual(calc.matched_rules, ("rule_calculator",))
        self.assertFalse(calc.ambiguous)
        self.assertEqual(calc.response, "[mock calculator] handled: calculate 12 * 4")

        fallback = route_request("check weather today")
        self.assertEqual(fallback.handler, "fallback")
        self.assertEqual(fallback.chosen_rule, "rule_fallback")
        self.assertEqual(fallback.matched_rules, ())
        self.assertFalse(fallback.ambiguous)
        self.assertEqual(
            fallback.response, "[mock fallback] handled: check weather today"
        )

    def test_ambiguous_intent_priority_and_audit_log(self) -> None:
        for req in ("help calculate 12 * 4", "CALCULATE! help?"):
            with self.subTest(request=req):
                record = route_request(req)
                self.assertEqual(record.handler, "support")
                self.assertEqual(record.chosen_rule, "rule_support")
                self.assertEqual(
                    record.matched_rules, ("rule_support", "rule_calculator")
                )
                self.assertTrue(record.ambiguous)

    def test_boundary_cases(self) -> None:
        for req in ("", "   ", "?!.", "helpful"):
            with self.subTest(request=req):
                record = route_request(req)
                self.assertEqual(record.handler, "fallback")
                self.assertEqual(record.chosen_rule, "rule_fallback")
                self.assertEqual(record.matched_rules, ())
                self.assertFalse(record.ambiguous)

    def test_invalid_inputs_raise_type_error(self) -> None:
        for bad_input in (None, 123):
            with self.subTest(bad_input=bad_input):
                with self.assertRaises(TypeError):
                    route_request(bad_input)  # type: ignore[arg-type]

    def test_expected_table_comparison(self) -> None:
        rows = compare_with_expected_table()
        self.assertEqual(len(rows), len(EXPECTED_RESULT_TABLE))
        self.assertTrue(all(row["matched"] for row in rows))

    def test_cli_fresh_process(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("R17-T003 Local Deterministic Simulation/Mock", proc.stdout)
        self.assertIn("[expected_table_comparison] 6/6 exact matches", proc.stdout)
        self.assertIn(
            "[route] request='help calculate 12 * 4' handler='support' "
            "chosen_rule='rule_support' "
            "matched_rules=('rule_support', 'rule_calculator') ambiguous=True",
            proc.stdout,
        )


if __name__ == "__main__":
    unittest.main()
