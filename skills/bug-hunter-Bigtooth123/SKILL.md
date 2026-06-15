---
name: bug-hunter-Bigtooth123
description: Pairwise Bug Hunter. Given code + task, produce a structured bug report and write the result via scripts/run.py (file-based output contract).
version: 2.0.0
metadata:
  hermes:
    tags: [bug, review, pairwise, aiase]
    category: aiase
    requires_toolsets: [terminal]
---

# bug-hunter (file-based output contract)

## When to Use
Use this skill when the user invokes `/bug-hunter-Bigtooth123 {json}`.
The input JSON includes `task_id`, `task_description`, `code`, and may include `constraints` or sample tests.

## Procedure
You must produce a file-based result. The final chat answer is not graded.

1. Read `task_id`, `task_description`, and `code` from the input JSON.
2. Analyze the code for real functional bugs only. Do not report style, formatting, naming, or subjective maintainability issues.
3. Check the classic failure modes explicitly:
   - empty input, single-element input, zero/negative values when relevant
   - off-by-one loop or boundary errors
   - binary-search boundary mistakes such as `<` vs `<=`
   - mutation of inputs when the spec implies a pure result
   - string parsing edge cases such as empty fields or escaped quotes
   - wrong handling of duplicates, touching intervals, endpoints, or ordering
4. If the code is correct for the task, use verdict `"clean"` and an empty `bugs` array.
5. If the code is buggy, produce one or more bug objects. Each bug must use 1-indexed line numbers from the provided `code` string.
6. Valid bug object fields:
   - `line_start`: integer >= 1
   - `line_end`: integer >= `line_start`
   - `severity`: one of `critical`, `high`, `medium`, `low`
   - `type`: one of `off_by_one`, `null_deref`, `type_error`, `logic_error`, `edge_case`, `api_misuse`, `inefficient`, `unhandled_input`
   - `description`: concrete explanation of the failure
   - `suggested_fix`: concrete fix, not just "fix the bug"
7. Use the `terminal` tool synchronously. Do not use process/background tools. Do not just reply with JSON.
8. Find this skill's directory from the Hermes skill context line that looks like `[Skill directory: ...]`.
9. Build a temporary `payload.json` containing `task_id`, `verdict`, `bugs`, and `confidence`.
10. Validate the report shape by running:
   ```
   python3 <skill_dir>/scripts/analyze.py payload.json
   ```
11. Read the JSON output from `analyze.py`.
   - If `"passed": true`, continue to the result-writing step.
   - If `"passed": false`, fix the report and retry once.
12. Write the final result file by running `scripts/run.py`. Pass `--bugs` as a JSON array string:
   ```
   python3 <skill_dir>/scripts/run.py --task_id "<task_id>" \
     --verdict "buggy" --confidence 0.75 \
     --bugs '[{"line_start":8,"line_end":8,"severity":"high","type":"edge_case","description":"Empty input reaches intervals[0] and raises IndexError.","suggested_fix":"Add if not intervals: return [] before accessing intervals[0]."}]'
   ```
   For clean code, run:
   ```
   python3 <skill_dir>/scripts/run.py --task_id "<task_id>" \
     --verdict "clean" --confidence 0.80 --bugs '[]'
   ```
13. `scripts/run.py` writes the result JSON to `AIASE_RESULT_PATH`. If that environment variable is not set, it writes `./aiase_result.json` in the current working directory.
14. After the terminal command succeeds, stop. Do not output JSON or a fenced code block in the chat response.

Hard requirements:
- You must call `scripts/analyze.py` through the `terminal` tool before writing the final result.
- You must call `scripts/run.py` through the `terminal` tool.
- You must not answer with only a JSON code block.
- You must not print the result JSON yourself.
- The grader reads only the result file.

## Pitfalls
- False positives hurt. If the code is clean, report `verdict: clean` with no bugs.
- `line_start` and `line_end` are 1-indexed.
- Use exact enum strings for `type` and `severity`.
- Keep descriptions concise but specific.
- Be careful when passing JSON through the shell. Use single quotes around the `--bugs` JSON array, and avoid unescaped single quotes inside its string values.

## Verification
The result file must exist and contain a JSON object with:

- `task_id` matching the input
- `verdict` as `"buggy"` or `"clean"`
- `bugs` as an array
- `confidence` between 0.0 and 1.0
