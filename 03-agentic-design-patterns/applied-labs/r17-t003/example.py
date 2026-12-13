"""Deterministic keyword intent router and mock handler simulation.

Simulation / Mock Notice:
    This module is a local deterministic simulation/mock using the Python
    standard library only. It routes requests with static keyword priority
    rules and in-memory mock handlers. No LLM classifier, cloud API, network
    call, or GPU is used, and no claims are made about real hardware, cloud
    services, or trained-model performance.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import re

ROUTING_RULES: tuple[tuple[str, str, str], ...] = (
    ("rule_support", "help", "support"),
    ("rule_calculator", "calculate", "calculator"),
)

HANDLERS: dict[str, Callable[[str], str]] = {
    "support": lambda request: f"[mock support] handled: {request}",
    "calculator": lambda request: f"[mock calculator] handled: {request}",
    "fallback": lambda request: f"[mock fallback] handled: {request}",
}

EXPECTED_RESULT_TABLE: dict[str, tuple[str, str, bool]] = {
    "help reset my password": ("support", "rule_support", False),
    "calculate 12 * 4": ("calculator", "rule_calculator", False),
    "check weather today": ("fallback", "rule_fallback", False),
    "help calculate 12 * 4": ("support", "rule_support", True),
    "CALCULATE! help?": ("support", "rule_support", True),
    "   ": ("fallback", "rule_fallback", False),
}


@dataclass(frozen=True)
class DecisionRecord:
    """Audit record produced by routing a single simulated request."""

    request: str
    handler: str
    chosen_rule: str
    matched_rules: tuple[str, ...]
    ambiguous: bool
    response: str


def tokenize(request: str) -> set[str]:
    """Normalize a request string into lowercase alphanumeric word tokens."""
    if not isinstance(request, str):
        raise TypeError("Request must be a str.")
    return set(re.findall(r"[a-z0-9]+", request.lower()))


def route_request(request: str) -> DecisionRecord:
    """Route a request using priority keyword rules and deterministic mock handlers."""
    tokens = tokenize(request)
    matched = [
        (rule_name, handler_name)
        for rule_name, keyword, handler_name in ROUTING_RULES
        if keyword in tokens
    ]

    if matched:
        chosen_rule, handler = matched[0]
        matched_rules = tuple(rule_name for rule_name, _ in matched)
        ambiguous = len(matched) > 1
    else:
        chosen_rule = "rule_fallback"
        handler = "fallback"
        matched_rules = ()
        ambiguous = False

    response = HANDLERS[handler](request)
    return DecisionRecord(
        request=request,
        handler=handler,
        chosen_rule=chosen_rule,
        matched_rules=matched_rules,
        ambiguous=ambiguous,
        response=response,
    )


def compare_with_expected_table(
    table: dict[str, tuple[str, str, bool]] = EXPECTED_RESULT_TABLE,
) -> list[dict[str, object]]:
    """Compare live ``route_request`` outputs against an expected-result table."""
    rows: list[dict[str, object]] = []
    for request, expected in table.items():
        record = route_request(request)
        actual = (record.handler, record.chosen_rule, record.ambiguous)
        rows.append(
            {
                "request": request,
                "expected": expected,
                "actual": actual,
                "matched_rules": record.matched_rules,
                "matched": actual == expected,
            }
        )
    return rows


def main() -> None:
    """Print routed decision records and comparison against EXPECTED_RESULT_TABLE."""
    print(
        "R17-T003 Local Deterministic Simulation/Mock "
        "(keyword router + mock handlers; stdlib only)"
    )
    for request in EXPECTED_RESULT_TABLE:
        record = route_request(request)
        print(
            f"[route] request={record.request!r} handler={record.handler!r} "
            f"chosen_rule={record.chosen_rule!r} matched_rules={record.matched_rules!r} "
            f"ambiguous={record.ambiguous} response={record.response!r}"
        )

    rows = compare_with_expected_table()
    passed = sum(1 for row in rows if row["matched"])
    print(f"[expected_table_comparison] {passed}/{len(rows)} exact matches")
    for row in rows:
        status = "MATCH" if row["matched"] else "MISMATCH"
        print(
            f"  [{status}] request={row['request']!r} expected={row['expected']!r} "
            f"actual={row['actual']!r}"
        )


if __name__ == "__main__":
    main()
