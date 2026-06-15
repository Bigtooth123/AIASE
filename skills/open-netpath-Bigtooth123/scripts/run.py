#!/usr/bin/env python3
"""open-netpath / scripts/run.py — file-based output contract entrypoint.

This script reads the payload JSON updated by selftest.py and writes the final
result to AIASE_RESULT_PATH. It intentionally does not import aiase_contract,
because installed skills run outside the repo root.
"""
import os, sys, json


def resolve_result_path() -> str:
    return os.environ.get("AIASE_RESULT_PATH") or os.path.join(os.getcwd(), "aiase_result.json")


def write_result(result: dict) -> None:
    path = resolve_result_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)
    os.replace(tmp, path)
    print(f"written ok -> {path}")


def main() -> int:
    if len(sys.argv) < 2:
        write_result({
            "task_id": "error",
            "src_ip": "",
            "dst_ip": "",
            "port": 0,
            "verdict": "Block",
            "rule_hit": "run.py invoked without payload path",
            "rationale": "Missing payload.json argument.",
            "confidence": 0.0,
        })
        return 1

    task_id = "error"
    try:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            data = json.load(f)

        task_id = str(data.get("task_id", task_id))
        result = {
            "task_id": task_id,
            "src_ip": str(data.get("src_ip", "")),
            "dst_ip": str(data.get("dst_ip", "")),
            "port": int(data.get("port", 0)),
            "verdict": str(data.get("verdict", "Block")),
            "rule_hit": str(data.get("rule_hit", "Evaluation Failed")),
            "rationale": str(data.get("rationale", "")),
            "confidence": float(data.get("confidence", 1.0)),
        }
    except Exception as e:
        result = {
            "task_id": task_id,
            "src_ip": "",
            "dst_ip": "",
            "port": 0,
            "verdict": "Block",
            "rule_hit": "run.py failed",
            "rationale": f"CLI run failed: {e}",
            "confidence": 0.0,
        }

    write_result(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
