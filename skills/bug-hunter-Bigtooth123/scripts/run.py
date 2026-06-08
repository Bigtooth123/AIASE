#!/usr/bin/env python3
import sys
import json
import re

def main():
    if len(sys.argv) < 2:
        sys.exit(1)

    task_id = "unknown_task"
    try:
        # 第一階段：嘗試粗略抓取 task_id，以防後續解析全盤崩潰
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            raw_text = f.read()
            match = re.search(r'"task_id"\s*:\s*"([^"]+)"', raw_text)
            if match:
                task_id = match.group(1)

        # 第二階段：正規 JSON 解析
        data = json.loads(raw_text)
        task_id = str(data.get("task_id", task_id))
            
        bugs = []
        for b in data.get("bugs", []):
            bugs.append({
                "line_start": int(b.get("line_start", 1)),
                "line_end": int(b.get("line_end", 1)),
                "severity": str(b.get("severity", "medium")),
                "type": str(b.get("type", "logic_error")),
                "description": str(b.get("description", "")),
                "suggested_fix": str(b.get("suggested_fix", ""))
            })
            
        output = {
            "task_id": task_id,
            "verdict": str(data.get("verdict", "clean")),
            "bugs": bugs if data.get("verdict") == "buggy" else [],
            "confidence": float(data.get("confidence", 1.0))
        }
        
        print("```json")
        print(json.dumps(output, ensure_ascii=False, indent=2))
        print("```")
        
    except Exception as e:
        # 如果發生毀滅性錯誤，至少保留 task_id 吐出乾淨的 JSON，避免合約違規
        error_output = {
            "task_id": task_id,
            "verdict": "clean",
            "bugs": [],
            "confidence": 0.0
        }
        print("```json\n" + json.dumps(error_output, indent=2) + "\n```")

if __name__ == "__main__":
    main()