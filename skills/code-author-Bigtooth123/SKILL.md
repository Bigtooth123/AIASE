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

1. **Analyze Requirements**: 
   - Extract `task_id`, `task_description`, and `constraints` from the input payload.
   - Identify the exact `entry_function` name required.
   - Identify the `max_loc` constraint.
   - Identify the forbidden imports list (`imports_forbidden`) and avoid using any.
   - Analyze the target logic, input shapes, desired output structure, edge cases (such as empty inputs `[]` or `""` or `0`, single elements, identical elements), and time/space constraints implied by the problem.

2. **Draft the Source Code**:
   - Write clear, idiomatic Python code matching the logic requested.
   - Define a function matching the `entry_function` name exactly.
   - Incorporate type hints for clarity.
   - Thoroughly address all discovered edge cases in the logic (especially empty cases).
   - Ensure the code size stays strictly under the `max_loc`. Do NOT include overly long docstrings unless necessary.

3. **Generate Tests & Create payload.json**:
   - Manually construct at least 3 `sample_inputs` (normal, empty `[]`/`""`/`0`, and tricky edge cases).
   - **CRITICAL ANTI-CRASH RULE**: Do NOT pass JSON inline via the CLI. You MUST write the JSON data into a file named `payload.json` in the current directory first (e.g., using `cat << 'EOF' > payload.json`).

4. **Verify Locally (`scripts/selftest.py`)**:
   - Run the script using the file: `python scripts/selftest.py payload.json`
   - Observe the returned JSON. If `failed > 0`, `errors` exist, or there are violations, rewrite your code, overwrite `payload.json`, and retry.
   - **TIMEOUT PREVENTION RULE (MAX 3 RETRIES)**: Stop retrying after 3 attempts. Accept the current code and proceed to Step 5 to avoid a 120-second system timeout.

5. **Emit the Final Output (`scripts/run.py`)**:
   - Update `payload.json` to match the exact schema required: `task_id`, `code`, `loc`, `self_test_results`, `rationale`, and `confidence`.
   - Run the packaging script: `python scripts/run.py payload.json`
   - **WORKSPACE CLEANUP**: After running `run.py`, you MUST immediately execute `rm payload.json` in the terminal to delete the temporary file and keep the workspace clean.
   - **MANDATORY FORMATTING**: You MUST copy and output EXACTLY the fenced ```json block printed by `run.py`. DO NOT add any conversational text, apologies, or explanations outside the block.

## Pitfalls

- **Missing empty-input handling** — the most common Pairwise failure. Always test `[]` / `""` / `0`.
- **Off-by-one** in loops / slicing — test both endpoints (first, last) explicitly.
- **Forbidden imports** — `os`, `sys`, `subprocess` etc. The harness will flag them; don't import anything not strictly needed.
- **LoC limit** — `radon raw` counts source lines (excludes blank + pure-comment). The grader re-runs `radon` independently of your reported `loc`. Keep code lean.
- **No network / no filesystem outside cwd** in sandbox (see spec §2.3). Don't read files, don't call APIs.

## Verification

The output of `scripts/run.py` is a single fenced ```json``` block with:

- `task_id` (must equal input)
- `code` (string, valid Python defining `entry_function`)
- `loc` (integer — what your harness measured)
- `self_test_results` (object with `passed` and `failed` counts at minimum)
- `rationale` (string)
- `confidence` (number in `[0.0, 1.0]`)
