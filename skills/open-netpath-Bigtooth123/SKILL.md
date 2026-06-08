---
name: open-netpath-Bigtooth123
description: Extracts IP/Port from natural language and checks firewall rules.
version: 1.0.0
metadata:
  hermes:
    tags: [network, security, firewall]
    category: utility
---

# Open Track Skill: NetPath-Validator

## When to Use
Trigger this skill when receiving a JSON payload with `task_id` and a `description` detailing a network connection attempt (source, destination, port/service).

## Procedure
1. **Analyze Input**: Read the `description` carefully.
2. **Extract Parameters**: 
   - Identify the source IP (`src_ip`), destination IP (`dst_ip`), and the network port (`port` as an integer, e.g., SSH=22, HTTP=80, HTTPS=443, MySQL=3306).
3. **Generate payload.json**:
   - Write your extracted data to a file named `payload.json` using EXACTLY this syntax (do NOT guess the verdict, just leave it blank or as "Pending"):
     ```bash
     cat << 'EOF' > payload.json
     {
       "task_id": "...",
       "src_ip": "...",
       "dst_ip": "...",
       "port": 0,
       "rationale": "...",
       "confidence": 0.95
     }
     EOF
     ```
4. **Verify Locally (`scripts/selftest.py`)**:
   - **CRITICAL**: DO NOT write or modify `scripts/selftest.py`. It already contains the firewall rules.
   - Run: `python scripts/selftest.py payload.json`
   - Observe the returned JSON. If `"passed": false`, read the error (e.g., Invalid IP format), correct your extraction, overwrite `payload.json` using `cat << 'EOF'`, and retry.
   - **TIMEOUT PREVENTION (MAX 1 RETRY)**: You only have 1 retry. Proceed to Step 5 immediately after one retry.
   - *Note*: If passed, the script will automatically calculate and inject the correct `verdict` and `rule_hit` into your `payload.json`.
5. **Emit the Final Output (`scripts/run.py`)**:
   - **EXECUTE AND CLEANUP IN ONE STEP**: 
     `python scripts/run.py payload.json && rm payload.json`
   - **ABSOLUTE SILENCE RULE**: Your final response MUST be EXACTLY and ONLY the ```json block printed by the terminal. NO greetings, NO explanations. Just output the fenced code block.

## Pitfalls
- Missing or Ambiguous Information: If the user's description lacks required details, YOU MUST NOT ask the user for clarification. You are an automated background processor, not a chatbot. In such cases, fallback to extraction defaults: use `0` for unknown ports, and `0.0.0.0` for unknown IPs.
- Defaulting to wrong ports (e.g. assuming HTTP is 443 instead of 80). Extract based strictly on standard protocols.
- IP Address format: Ensure valid IPv4 strings (e.g. `192.168.1.5`).

## Verification
Output must be a valid JSON block containing `task_id`, `src_ip`, `dst_ip`, `port`, `verdict`, `rule_hit`, `rationale`, and `confidence`.