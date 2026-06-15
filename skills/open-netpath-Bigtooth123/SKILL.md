---
name: open-netpath-Bigtooth123
description: Extract source/destination IP and port from a natural-language network request, evaluate firewall rules, and write a file-based result.
version: 2.0.0
metadata:
  hermes:
    tags: [network, security, firewall, aiase]
    category: utility
    requires_toolsets: [terminal]
---

# open-netpath (file-based output contract)

## When to Use
Use this skill when the user invokes `/open-netpath-Bigtooth123 {json}`.
The input JSON contains:

- `task_id`
- `description`: a natural-language network connection attempt with source, destination, and service/port information

## Procedure
You must produce a file-based result. The final chat answer is not graded.

1. Read `task_id` and `description` from the input JSON.
2. Extract:
   - `src_ip`: source IPv4 address
   - `dst_ip`: destination IPv4 address
   - `port`: integer port number
3. Map common service names to ports:
   - SSH: 22
   - HTTP: 80
   - HTTPS: 443
   - MySQL: 3306
4. If a value is missing or ambiguous, do not ask for clarification. Use safe defaults:
   - unknown IP: `0.0.0.0`
   - unknown port: `0`
5. Use the `terminal` tool synchronously. Do not use process/background tools. Do not just reply with JSON.
6. Find this skill's directory from the Hermes skill context line that looks like `[Skill directory: ...]`.
7. Write a temporary `payload.json` with the extracted fields:
   ```
   {
     "task_id": "...",
     "src_ip": "...",
     "dst_ip": "...",
     "port": 443,
     "rationale": "Short extraction rationale.",
     "confidence": 0.95
   }
   ```
8. Validate and evaluate the connection by running:
   ```
   python3 <skill_dir>/scripts/selftest.py payload.json
   ```
9. Read the JSON output from `selftest.py`.
   - If `"passed": true`, continue to the result-writing step.
   - If `"passed": false`, fix the extracted IP/port fields and retry once.
   - `selftest.py` writes the deterministic firewall `verdict` and `rule_hit` back into `payload.json`.
10. Write the final result file by running:
   ```
   python3 <skill_dir>/scripts/run.py payload.json
   ```
11. `scripts/run.py` writes the final JSON to `AIASE_RESULT_PATH`. If that environment variable is not set, it writes `./aiase_result.json` in the current working directory.
12. After the terminal command succeeds, stop. Do not output JSON or a fenced code block in the chat response.

Hard requirements:
- You must call `scripts/selftest.py` through the `terminal` tool before writing the final result.
- You must call `scripts/run.py` through the `terminal` tool.
- You must not answer with only a JSON code block.
- You must not print the result JSON yourself.
- The grader reads only the result file.

## Pitfalls
- Do not guess the firewall verdict yourself. `selftest.py` is the deterministic rule engine and overwrites `verdict` / `rule_hit`.
- Be strict about IPv4 format.
- Be strict about service-to-port mapping. HTTP is 80, HTTPS is 443, SSH is 22, MySQL is 3306.
- For unknown or malformed inputs, use the safe defaults instead of asking follow-up questions.
- Avoid extra fields; `scripts/run.py` keeps only the final contract fields.

## Verification
The result file must exist and contain a JSON object with:

- `task_id`
- `src_ip`
- `dst_ip`
- `port`
- `verdict`
- `rule_hit`
- `rationale`
- `confidence`
