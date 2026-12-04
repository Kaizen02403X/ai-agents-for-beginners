# Applied Lab R17-T010: Deterministic Lexical Retriever Test Double

> **Scope Note:** This lab is a **local lexical test double** operating over a fixed in-memory corpus (`A="red apple"`, `B="green apple"`, `C="blue sky"`). It is **not** a production vector search, hybrid Azure AI Search index, or embedding-based RAG pipeline.

## Files

- `example.py`: Standard-library-only `LexicalRetrieverDouble`, `RetrievalHit`, `tokenize`, and `FIXTURE_DOCUMENTS`.
- `test_example.py`: `unittest` suite covering normal queries, tie-breaking, unmatched queries, blank/punctuation boundaries, case normalization, and fresh-process CLI output.
- `check_applied.py`: Executable applied verification script checking output prediction, zero-overlap miss diagnosis, and boundary handling.

## Design Mechanics

- **Query Normalization (`tokenize`)**: Extracts lowercase alphanumeric tokens via `re.findall(r"[a-z0-9]+", text.lower())` and deduplicates them into a `set[str]`. Case and punctuation differences (e.g., `"GREEN Apple"` or `"BLUE Sky"`) normalize consistently.
- **Scoring & Tie-Breaking (`search`)**: Scores each fixture document by token set intersection size (`len(query_tokens & doc_tokens)`), excludes documents with score `0`, and sorts hits by `(-score, doc_id)` so highest overlap comes first and ties break deterministically by ascending `doc_id` (e.g., `"apple"` -> `[("A", 1), ("B", 1)]`).
- **Empty-Result Boundary Handling**: Queries with no alphanumeric tokens (`""`, `"   "`, `"!!!"`, `"?!."`) or zero token overlap (`"ocean"`) return `[]` instead of raising an exception or returning fabricated low-confidence hits.
- **Citations**: Each `RetrievalHit(doc_id, text, score)` carries the exact fixture `doc_id` (`"A"`, `"B"`, or `"C"`) alongside the verbatim document `text` for grounded attribution.
- **Where Simplifications Stop**: Because scoring relies strictly on exact token set intersection, it does not model term frequency (TF-IDF/BM25), phrase order, stemming/lemmatization, synonyms, semantic similarity (vector embeddings), or external Azure AI Search / LLM answer synthesis.

## Verification Commands

Run from the repository root:

```bash
python3 -m unittest discover -s 05-agentic-rag/applied-labs/r17-t010 -p "test_*.py" -v
```

Expected output (6 tests passing):

```text
test_blank_and_punctuation_queries (test_example.LexicalRetrieverDoubleTests.test_blank_and_punctuation_queries) ... ok
test_case_normalization (test_example.LexicalRetrieverDoubleTests.test_case_normalization) ... ok
test_cli_execution_fresh_process (test_example.LexicalRetrieverDoubleTests.test_cli_execution_fresh_process) ... ok
test_normal_query (test_example.LexicalRetrieverDoubleTests.test_normal_query) ... ok
test_tie_break_query (test_example.LexicalRetrieverDoubleTests.test_tie_break_query) ... ok
test_unmatched_query (test_example.LexicalRetrieverDoubleTests.test_unmatched_query) ... ok

----------------------------------------------------------------------
Ran 6 tests in ...s

OK
```

Run the applied checks script:

```bash
python3 05-agentic-rag/applied-labs/r17-t010/check_applied.py
```

Expected output:

```text
[PASS] Q1 (Predict output): 'GREEN Apple' -> [('B', 2), ('A', 1)]
[PASS] Q2 (Diagnose zero-overlap miss): 'ocean' -> []
[PASS] Q3 (Boundary policy): '', '   ', '?!.' -> []
```
