---
name: bug-hunter-Bigtooth123
description: Analyzes code for bugs, validates edge cases, and emits strict bug reports.
version: 1.0.0
metadata:
  hermes:
    tags: [code, python, code-review]
    category: code
---

# Pairwise Track Skill: Bug Hunter

## When to Use
Triggered when receiving a JSON payload containing a `task_id`, `code` (the Python code to review), and a `task_description`.

## Procedure
1. **Hunt for Actual Bugs (AGGRESSIVE & TARGETED MODE)**:
   - The code you receive is HIGHLY LIKELY to contain subtle functional bugs.
   - **TARGETED CHECKLIST**: You MUST explicitly verify the following classic algorithmic traps:
     1. **Binary Search Boundaries**: Check `while lo < hi` vs `while lo <= hi`. Check inclusive vs exclusive bounds (`hi = mid` vs `hi = mid - 1`).
     2. **String/State Parsing**: Trace edge cases manually! Does it handle escaped quotes (like `""` in CSV)? Does it handle empty fields?
     3. **Off-by-one & Emptiness**: Trace empty inputs (`[]`, `""`), single-element inputs, and loop terminations. Does `[0]` raise IndexError?
   - If you find ANY logical flaw, you MUST report it. **DO NOT report stylistic issues** (PEP8, etc.).

2. **Generate the Bug Report (payload.json)**:
   - Identify line numbers strictly based on the provided `code` string (1-indexed).
   - **CRITICAL JSON SAFETY RULE**: You MUST NOT use unescaped double quotes inside your JSON string values! If you need to quote code, use single quotes (e.g., `Change '<' to '<='`). Unescaped double quotes will crash the system.
   - Write the JSON to `payload.json` using EXACTLY this syntax:
     ```bash
     cat << 'EOF' > payload.json
     {
       "task_id": "...",
       "verdict": "buggy", 
       "bugs": [
         {
           "line_start": 4,
           "line_end": 4,
           "severity": "high",
           "type": "off_by_one",
           "description": "Uses '<' instead of '<=', failing on single-element arrays.",
           "suggested_fix": "Change 'lo < hi' to 'lo <= hi'."
         }
       ],
       "confidence": 0.90
     }
     EOF
     ```

3. **Verify Locally (`skills/bug-hunter-Bigtooth123/scripts/analyze.py`)**:
   - DO NOT modify `skills/bug-hunter-Bigtooth123/scripts/analyze.py`. It already exists.
   - Run: `python skills/bug-hunter-Bigtooth123/scripts/analyze.py payload.json`
   - If `"passed": false`, read the error (especially JSON decode errors), correct your string quoting, overwrite `payload.json`, and retry.
   - **MAX 1 RETRY**: Stop retrying after 1 attempt.

4. **Emit the Final Output (`skills/bug-hunter-Bigtooth123/scripts/run.py`)**:
   - **CRITICAL TERMINAL RULE**: You MUST use the terminal to run this command. DO NOT just reply with text!
   - `python skills/bug-hunter-Bigtooth123/scripts/run.py payload.json && rm payload.json`
   - **ABSOLUTE SILENCE RULE**: Output EXACTLY the printed ```json block. NO extra text.

## Pitfalls
- **Enum Violations**: You MUST use exact enum strings. 
  - `type`: ["off_by_one", "null_deref", "type_error", "logic_error", "edge_case", "api_misuse", "inefficient", "unhandled_input"]
  - `severity`: ["critical", "high", "medium", "low"]
- **JSON Crashing**: Putting `"` inside a JSON string value breaks the parser. ALWAYS use `'` for inner quotes.
- **Bypassing Tools**: Replying with the JSON text directly instead of using `cat` and `python` tools will cause an instant 0-score failure.

## Verification
The final output must be a single fenced ```json``` block containing:
- `task_id` (string)
- `verdict` (string, strictly "buggy" or "clean")
- `bugs` (array)
- `confidence` (number)