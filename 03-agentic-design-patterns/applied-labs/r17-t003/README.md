# Applied Lab R17-T003: Intent Routing Rules, Ambiguity Priority & Audit Log

> **Simulation / Mock Notice:** This lab is a **local deterministic simulation/mock** built with the Python standard library only (a static keyword rule router + in-memory mock handlers). No LLM classifier, cloud API, external service, or GPU is used, and no claims are made about real hardware, cloud services, or trained-model performance.

## Connection to Lesson 03 (`03-agentic-design-patterns/README.md`)

[Lesson 03](../../README.md) emphasizes embracing ambiguity/uncertainty while establishing trust through **Transparency** (showing how the system functions and what past actions it took), **Control**, and **Consistency**. This lab demonstrates those design principles at a minimal deterministic boundary:

1. **Explicit Routing Rules (`ROUTING_RULES`):** Priority-ordered tuples (`rule_support` for `"help"`, `rule_calculator` for `"calculate"`, with `rule_fallback` when neither matches) keep routing decisions predictable and inspectable.
2. **Ambiguity Resolution & Audit Log (`DecisionRecord`):** When multiple rules match (e.g., `"help calculate 12 * 4"` or `"CALCULATE! help?"`), the router selects the highest-priority rule (`rule_support`) while recording `ambiguous=True` and the full `matched_rules` tuple (`('rule_support', 'rule_calculator')`).
3. **Component Boundaries:** Token normalization (`tokenize`), priority routing (`route_request`), audit logging (`DecisionRecord`), and execution (`HANDLERS`) are cleanly separated so handlers never perform routing logic and invalid non-string requests fail fast with `TypeError`.

### Where These Simplifications Stop

- **Exact word matching instead of semantic intent classification:** `"helpful"` does not trigger `"help"` (`fallback`), and synonyms like `"assist"` or `"compute"` are not recognized.
- **No confidence scoring or multi-turn clarification:** Ambiguous inputs deterministically follow rule priority rather than asking the user to clarify.
- **Static in-memory mock handlers:** `HANDLERS` return formatted `[mock ...]` strings instead of calling real support ticketing systems or math evaluators.

## Direct Implementation vs. Explicit Expected-Result Table Comparison

`compare_with_expected_table()` runs `route_request(request)` on every fixture in `EXPECTED_RESULT_TABLE` and checks `(record.handler, record.chosen_rule, record.ambiguous)` against the expected tuple:

| Request Fixture | Expected `(handler, chosen_rule, ambiguous)` | Observed `(handler, chosen_rule, ambiguous)` | `matched_rules` Logged | Match |
|---|---|---|---|---|
| `"help reset my password"` | `('support', 'rule_support', False)` | `('support', 'rule_support', False)` | `('rule_support',)` | `True` |
| `"calculate 12 * 4"` | `('calculator', 'rule_calculator', False)` | `('calculator', 'rule_calculator', False)` | `('rule_calculator',)` | `True` |
| `"check weather today"` | `('fallback', 'rule_fallback', False)` | `('fallback', 'rule_fallback', False)` | `()` | `True` |
| `"help calculate 12 * 4"` | `('support', 'rule_support', True)` | `('support', 'rule_support', True)` | `('rule_support', 'rule_calculator')` | `True` |
| `"CALCULATE! help?"` | `('support', 'rule_support', True)` | `('support', 'rule_support', True)` | `('rule_support', 'rule_calculator')` | `True` |
| `"   "` | `('fallback', 'rule_fallback', False)` | `('fallback', 'rule_fallback', False)` | `()` | `True` |

Result: **6/6 exact matches**.

## Invocation Commands & Expected Outputs

Run all commands from the repository root:

### 1. Run the CLI simulation (`example.py`)

```bash
python3 03-agentic-design-patterns/applied-labs/r17-t003/example.py
```

Expected stdout (exit code `0`):

```text
R17-T003 Local Deterministic Simulation/Mock (keyword router + mock handlers; stdlib only)
[route] request='help reset my password' handler='support' chosen_rule='rule_support' matched_rules=('rule_support',) ambiguous=False response='[mock support] handled: help reset my password'
[route] request='calculate 12 * 4' handler='calculator' chosen_rule='rule_calculator' matched_rules=('rule_calculator',) ambiguous=False response='[mock calculator] handled: calculate 12 * 4'
[route] request='check weather today' handler='fallback' chosen_rule='rule_fallback' matched_rules=() ambiguous=False response='[mock fallback] handled: check weather today'
[route] request='help calculate 12 * 4' handler='support' chosen_rule='rule_support' matched_rules=('rule_support', 'rule_calculator') ambiguous=True response='[mock support] handled: help calculate 12 * 4'
[route] request='CALCULATE! help?' handler='support' chosen_rule='rule_support' matched_rules=('rule_support', 'rule_calculator') ambiguous=True response='[mock support] handled: CALCULATE! help?'
[route] request='   ' handler='fallback' chosen_rule='rule_fallback' matched_rules=() ambiguous=False response='[mock fallback] handled:    '
[expected_table_comparison] 6/6 exact matches
  [MATCH] request='help reset my password' expected=('support', 'rule_support', False) actual=('support', 'rule_support', False)
  [MATCH] request='calculate 12 * 4' expected=('calculator', 'rule_calculator', False) actual=('calculator', 'rule_calculator', False)
  [MATCH] request='check weather today' expected=('fallback', 'rule_fallback', False) actual=('fallback', 'rule_fallback', False)
  [MATCH] request='help calculate 12 * 4' expected=('support', 'rule_support', True) actual=('support', 'rule_support', True)
  [MATCH] request='CALCULATE! help?' expected=('support', 'rule_support', True) actual=('support', 'rule_support', True)
  [MATCH] request='   ' expected=('fallback', 'rule_fallback', False) actual=('fallback', 'rule_fallback', False)
```

### 2. Run the unit test suite (`test_example.py`)

```bash
python3 -m unittest discover -s 03-agentic-design-patterns/applied-labs/r17-t003 -p "test_*.py" -v
```

Expected: 6 tests pass (`OK`), exit code `0`.

### 3. Run the applied check script (`check_applied.py`)

```bash
python3 03-agentic-design-patterns/applied-labs/r17-t003/check_applied.py
```

Expected stdout (exit code `0`):

```text
[PASS] direct route: help -> support (rule_support)
[PASS] direct route: calculate -> calculator (rule_calculator)
[PASS] fallback route: unknown -> fallback (rule_fallback)
[PASS] ambiguous priority + audit log: chosen_rule='rule_support', matched_rules=('rule_support', 'rule_calculator')
[PASS] expected-result table parity: 6/6 exact matches
```
