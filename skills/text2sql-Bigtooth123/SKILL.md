---
name: text2sql-Bigtooth123
description: Convert a natural-language question + SQLite schema into verified SQL, then write the result via scripts/run.py (file-based output contract).
version: 2.0.0
metadata:
  hermes:
    tags: [sql, text2sql, data, aiase]
    category: data
    requires_toolsets: [terminal]
---

# text2sql (file-based output contract)

## When to Use
Use this skill when the user invokes `/text2sql-Bigtooth123 {json}`.
The input JSON has this shape:
`{"task_id":"...","question":"...","db_schema":"CREATE TABLE ...","dialect":"sqlite"}`.

## Procedure
You must produce a file-based result. The final answer is not graded.

1. Read `task_id`, `question`, `db_schema`, and `dialect` from the input JSON.
2. Generate one valid, read-only SQLite SQL query that answers the question using only columns and tables present in `db_schema`.
3. Use the `terminal` tool synchronously. Do not use process/background tools. Do not just reply with SQL.
4. Find this skill's directory from the Hermes skill context line that looks like `[Skill directory: ...]`.
5. Validate the SQL before writing the final result. Run this command with the real absolute skill directory substituted for `<skill_dir>`:
   ```
   python3 <skill_dir>/scripts/validate_sql.py "<your SQL>" "<db_schema>"
   ```
6. Read the JSON output from `validate_sql.py`.
   - If `"ok": true`, continue to the result-writing step.
   - If `"ok": false`, use the `"error"` message to fix the SQL, then run `validate_sql.py` again.
   - Retry validation up to 3 times. If validation still fails, write the best read-only SQL you have with a lower confidence score.
7. After validation succeeds, run this command to write the final result file:
   ```
   python3 <skill_dir>/scripts/run.py \
     --task_id "<task_id>" --sql "<validated SQL>" --rationale "<short reason>" --confidence 0.8
   ```
8. The script writes the result JSON to `AIASE_RESULT_PATH`. If that environment variable is not set, it writes `./aiase_result.json` in the current working directory.
9. After the terminal command succeeds, stop. Do not output SQL, JSON, or a fenced code block in the chat response.

Hard requirements:
- You must validate the SQL by calling `scripts/validate_sql.py` through the `terminal` tool before writing the result.
- You must call `scripts/run.py` through the `terminal` tool.
- You must not answer with only a SQL code block.
- You must not print the result JSON yourself.
- The grader reads only the result file.

## Pitfalls
- SQL must be a single statement.
- SQL must be valid SQLite.
- SQL must be read-only. Do not generate `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `DROP`, or other DDL/DML.
- Use single quotes for SQL string literals.
- If the question asks to list entities and joins may duplicate rows, use `SELECT DISTINCT`.

## Verification
The result file must exist and contain a JSON object with matching `task_id`, non-empty `sql`, optional `rationale`, and `confidence` between 0.0 and 1.0.
