"""Applied verification script for the R17-T003 deterministic intent router."""

from __future__ import annotations

from pathlib import Path
import sys

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    EXPECTED_RESULT_TABLE,
    compare_with_expected_table,
    route_request,
)


def main() -> None:
    """Verify routing, ambiguity resolution, and expected-result table parity."""
    support = route_request("help reset my password")
    assert support.handler == "support" and support.chosen_rule == "rule_support", (
        f"unexpected support route: {support!r}"
    )
    print("[PASS] direct route: help -> support (rule_support)")

    calc = route_request("calculate 12 * 4")
    assert calc.handler == "calculator" and calc.chosen_rule == "rule_calculator", (
        f"unexpected calculator route: {calc!r}"
    )
    print("[PASS] direct route: calculate -> calculator (rule_calculator)")

    unknown = route_request("check weather today")
    assert unknown.handler == "fallback" and unknown.chosen_rule == "rule_fallback", (
        f"unexpected fallback route: {unknown!r}"
    )
    print("[PASS] fallback route: unknown -> fallback (rule_fallback)")

    ambiguous = route_request("help calculate 12 * 4")
    assert ambiguous.handler == "support", f"expected 'support', got {ambiguous.handler!r}"
    assert ambiguous.chosen_rule == "rule_support", (
        f"expected 'rule_support', got {ambiguous.chosen_rule!r}"
    )
    assert ambiguous.matched_rules == ("rule_support", "rule_calculator"), (
        f"unexpected matched_rules: {ambiguous.matched_rules!r}"
    )
    assert ambiguous.ambiguous is True, "expected ambiguous=True"
    print(
        "[PASS] ambiguous priority + audit log: "
        "chosen_rule='rule_support', matched_rules=('rule_support', 'rule_calculator')"
    )

    rows = compare_with_expected_table()
    assert len(rows) == len(EXPECTED_RESULT_TABLE), "row count mismatch"
    assert all(row["matched"] for row in rows), f"table mismatch: {rows!r}"
    print(
        f"[PASS] expected-result table parity: {len(rows)}/{len(EXPECTED_RESULT_TABLE)} exact matches"
    )


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
