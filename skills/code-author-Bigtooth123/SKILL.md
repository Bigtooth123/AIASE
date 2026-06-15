---
name: code-author-Bigtooth123
description: Pairwise Code Author. Given a task spec, produce Python code and write the result via scripts/run.py (file-based output contract).
version: 2.0.0
metadata:
  hermes:
    tags: [code, author, pairwise, aiase]
    category: aiase
    requires_toolsets: [terminal]
---

# code-author (file-based output contract)

## When to Use
Use this skill when the user invokes `/code-author-Bigtooth123 {json}`.
The input JSON includes `task_id`, `task_description`, and `constraints`.
`constraints` may include `entry_function`, `max_loc`, and `imports_forbidden`.

Example:
```
/code-author-Bigtooth123 {"task_id":"task_042","task_description":"Implement merge_intervals(intervals): merge overlapping intervals, empty input returns [].","constraints":{"entry_function":"merge_intervals","max_loc":500,"imports_forbidden":["os","sys"]}}
```

## Procedure
You must produce a file-based result. The final chat answer is not graded.

1. Read `task_id`, `task_description`, and `constraints` from the input JSON.
2. Identify the exact `constraints.entry_function` name. The submitted code must define that function exactly.
3. Respect `constraints.max_loc` and avoid every module listed in `constraints.imports_forbidden`.
4. Write clear, self-contained Python code. Do not use external I/O, network access, subprocesses, or print-based output.
5. Handle edge cases explicitly, especially empty input, single-element input, zero/negative values when relevant, boundary indices, and duplicate values.
6. Use the `terminal` tool synchronously. Do not use process/background tools. Do not just reply with code.
7. Find this skill's directory from the Hermes skill context line that looks like `[Skill directory: ...]`.
8. Build a temporary `payload.json` for local validation. It should contain:
   - `code`: the candidate Python code as a string
   - `constraints`: the original constraints object
   - `sample_inputs`: at least 3 tests, including a normal case, an empty/minimal case, and a tricky edge case
9. Run the self-test harness with the real absolute skill directory substituted for `<skill_dir>`:
   ```
   python3 <skill_dir>/scripts/selftest.py payload.json
   ```
10. Read the JSON output from `selftest.py`.
    - If tests fail, fix the code and run `selftest.py` again.
    - Retry at most once to avoid exceeding the 120 second task budget.
    - Use the reported `sloc` as the final `loc`.
    - Use the reported `passed` and `failed` counts as the final self-test counts.
11. After self-testing, write the final result file by running:
   ```
   python3 <skill_dir>/scripts/run.py --task_id "<task_id>" \
     --code "<final python code>" --loc <sloc> \
     --self_test_passed <passed> --self_test_failed <failed> \
     --rationale "<short reason>" --confidence 0.9
   ```
12. `scripts/run.py` writes the result JSON to `AIASE_RESULT_PATH`. If that environment variable is not set, it writes `./aiase_result.json` in the current working directory.
13. After the terminal command succeeds, stop. Do not output code, JSON, or a fenced code block in the chat response.

Hard requirements:
- You must call `scripts/run.py` through the `terminal` tool.
- You must not answer with only a Python code block.
- You must not print the result JSON yourself.
- The grader reads only the result file.

## Pitfalls
- Missing empty-input handling is the most common failure. Always consider `[]`, `""`, `0`, or `None` when relevant.
- Off-by-one errors are common in loops, slicing, interval merging, and binary/search-style logic.
- Do not mutate inputs unless the task clearly allows it.
- Do not use forbidden imports.
- Keep the code concise enough to stay under `max_loc`.
- If passing multiline code through the shell, quote it carefully so newlines and quotes are preserved.

## Verification
The result file must exist and contain a JSON object with:

- `task_id` matching the input
- `code` as a string defining the requested entry function
- `loc` as an integer
- `self_test_results` with `passed` and `failed`
- `rationale`
- `confidence` between 0.0 and 1.0
