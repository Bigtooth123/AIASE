---
name: code-author-Bigtooth123
description: Implement a Python function from a natural-language task description, self-test, and emit the AIASE 2026 Pairwise Code Author contract.
version: 0.1.0
metadata:
  hermes:
    tags: [code, python, aiase-2026]
    category: code
---

# Code Author Skill (Pairwise Track)

## When to Use

When the user sends a JSON payload with `task_description`, `constraints` (entry_function, max_loc, imports_forbidden), and `task_id`. The skill must produce a Python implementation that:

- defines exactly the entry function named in `constraints.entry_function`,
- does not exceed `constraints.max_loc` source lines (measured by `radon raw`),
- does not import anything in `constraints.imports_forbidden`,
- handles realistic edge cases (empty input, single element, extremes — see Pitfalls).

Trigger example:

```
/code-author-Bigtooth123 {"task_id":"task_042",
  "task_description":"Implement merge_intervals(intervals): merge overlapping intervals, empty input returns [].",
  "constraints":{"entry_function":"merge_intervals","max_loc":500,"imports_forbidden":["os","sys"]}}
```

## Procedure

1. **Analyze Requirements & Edge Cases (CRITICAL)**: 
   - Extract `task_id`, `task_description`, and `constraints` from the input payload.
   - Identify the exact `entry_function` name and `max_loc` constraint.
   - Identify the `imports_forbidden` list and avoid using any.
   - **EDGE CASE MANDATE**: You MUST anticipate and explicitly handle edge cases at the very beginning of your function. What if the input is empty (`[]` or `""`)? What if it's `0` or negative? What if there is only one element? Failing to handle these will result in 100% failure on hidden test cases.

2. **Draft the Source Code**:
   - Write clear, idiomatic Python code matching the logic requested.
   - Define a function matching the `entry_function` name exactly.
   - Incorporate type hints for clarity.
   - Thoroughly address all discovered edge cases in the logic (especially empty cases).
   - Ensure the code size stays strictly under the `max_loc`. Do NOT include overly long docstrings unless necessary.

3. **Generate Tests & Create payload.json**:
   - Manually construct at least 3 `sample_inputs` (normal, empty `[]`/`""`/`0`, and tricky edge cases).
   - **CRITICAL ANTI-CRASH RULE**: Do NOT pass JSON inline via the CLI. You MUST write the JSON data into a file named `payload.json` in the current directory first (e.g., using `cat << 'EOF' > payload.json`).

4. **Verify Locally (`skills/code-author-Bigtooth123/scripts/selftest.py`)**:
   - Run the script using the file: `python skills/code-author-Bigtooth123/scripts/selftest.py payload.json`
   - Observe the returned JSON. If it fails, rewrite your code, overwrite `payload.json`, and retry.
   - **TIMEOUT PREVENTION RULE (MAX 1 RETRY)**: You only have 120 seconds total for this entire task! You are strictly limited to a MAXIMUM OF 1 RETRY. If your code still fails after 1 retry, DO NOT keep retrying. Accept the current code and proceed IMMEDIATELY to Step 5.

5. **Emit the Final Output (`skills/code-author-Bigtooth123/scripts/run.py`)**:
   - Update `payload.json` to contain EXACTLY the final schema: `task_id`, `code`, `loc`, `self_test_results`, `rationale`, and `confidence`.
   - Run the final script: `python skills/code-author-Bigtooth123/scripts/run.py payload.json`
   - **Cleanup**: Execute `rm payload.json` to keep the workspace clean.
   - **ABSOLUTE SILENCE RULE**: EVEN IF your code failed the local tests, YOU MUST NOT APOLOGIZE OR EXPLAIN. Your response MUST be EXACTLY and ONLY the ```json block printed by the script. NO greetings, NO apologies, NO extra text.

## Pitfalls

- **Algorithmic Edge Cases**: 100% of pairwise logic failures come from unhandled edge cases. Always explicitly check for `if not input_data:` or similar empty/null states at the very beginning of your function.
- **Missing empty-input handling** — the most common Pairwise failure. Always test `[]` / `""` / `0`.
- **Off-by-one** in loops / slicing — test both endpoints (first, last) explicitly.
- **Forbidden imports** — `os`, `sys`, `subprocess` etc. The harness will flag them; don't import anything not strictly needed.
- **LoC limit** — Keep code lean to stay under the `max_loc` limit.

## Verification

The output of `skills/code-author-Bigtooth123/scripts/run.py` is a single fenced ```json``` block with:

- `task_id` (must equal input)
- `code` (string, valid Python defining `entry_function`)
- `loc` (integer — what your harness measured)
- `self_test_results` (object with `passed` and `failed` counts at minimum)
- `rationale` (string)
- `confidence` (number in `[0.0, 1.0]`)
