#!/usr/bin/env python3
import sys
import json

def main():
    if len(sys.argv) < 2:
        sys.exit(1)

    try:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # 嚴格重組 JSON，丟棄任何 LLM 亂加的多餘欄位
        output = {
            "task_id": str(data.get("task_id", "")),
            "src_ip": str(data.get("src_ip", "")),
            "dst_ip": str(data.get("dst_ip", "")),
            "port": int(data.get("port", 0)),
            "verdict": str(data.get("verdict", "Error")),
            "rule_hit": str(data.get("rule_hit", "Evaluation Failed")),
            "rationale": str(data.get("rationale", "")),
            "confidence": float(data.get("confidence", 1.0))
        }
        
        # 確保最後輸出合約規定的 Fenced JSON block
        print("```json")
        print(json.dumps(output, ensure_ascii=False, indent=2))
        print("```")
        
    except Exception as e:
        # 如果發生極端崩潰，也要符合輸出契約
        error_output = {
            "task_id": "error",
            "verdict": "Block",
            "rationale": f"CLI run failed: {str(e)}",
            "confidence": 0.0
        }
        print("```json\n" + json.dumps(error_output, indent=2) + "\n```")

if __name__ == "__main__":
    main()