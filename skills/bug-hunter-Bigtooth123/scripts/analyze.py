#!/usr/bin/env python3
import sys
import json

VALID_TYPES = {"off_by_one", "null_deref", "type_error", "logic_error", "edge_case", "api_misuse", "inefficient", "unhandled_input"}
VALID_SEVERITIES = {"critical", "high", "medium", "low"}

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"passed": False, "error": "Missing payload.json"}))
        return

    try:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            data = json.load(f)
            
        verdict = data.get("verdict")
        bugs = data.get("bugs", [])
        errors = []

        if verdict not in ["buggy", "clean"]:
            errors.append("Verdict must be 'buggy' or 'clean'.")
            
        if verdict == "clean" and len(bugs) > 0:
            errors.append("Verdict is 'clean' but bugs array is not empty.")
            
        if verdict == "buggy" and len(bugs) == 0:
            errors.append("Verdict is 'buggy' but bugs array is empty.")
            
        for i, bug in enumerate(bugs):
            start = bug.get("line_start", 0)
            end = bug.get("line_end", 0)
            if not isinstance(start, int) or not isinstance(end, int):
                errors.append(f"Bug {i}: line numbers must be integers.")
            elif start < 1:
                errors.append(f"Bug {i}: line_start must be >= 1.")
            elif end < start:
                errors.append(f"Bug {i}: line_end must be >= line_start.")
                
            if bug.get("type") not in VALID_TYPES:
                errors.append(f"Bug {i}: Invalid type '{bug.get('type')}'.")
                
            if bug.get("severity") not in VALID_SEVERITIES:
                errors.append(f"Bug {i}: Invalid severity '{bug.get('severity')}'.")

        if errors:
            print(json.dumps({"passed": False, "error": " | ".join(errors)}))
        else:
            print(json.dumps({"passed": True, "error": ""}))
            
    except Exception as e:
        print(json.dumps({"passed": False, "error": str(e)}))

if __name__ == "__main__":
    main()