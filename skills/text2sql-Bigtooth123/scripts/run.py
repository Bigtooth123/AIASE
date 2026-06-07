#!/usr/bin/env python3
import argparse
import json
import sys

def main():
    parser = argparse.ArgumentParser(description="AIASE 2026 Basic Track Output Packager")
    parser.add_argument("--task_id", required=True, help="The input task_id")
    parser.add_argument("--sql", required=True, help="The verified SQL query")
    parser.add_argument("--rationale", required=True, help="Explanation of the SQL logic")
    parser.add_argument("--confidence", type=float, required=True, help="Confidence score between 0.0 and 1.0")
    
    args = parser.parse_args()
    
    # 建立嚴格符合規格書 §1.4 與 §2.2 要求的資料結構
    output_dict = {
        "task_id": args.task_id,
        "sql": args.sql,
        "rationale": args.rationale,
        "confidence": args.confidence
    }


    # 規格書要求：最後一個動作必須輸出單一一段 fenced JSON 區塊
    # 我們在這裡直接幫 LLM 把 ```json ... ``` 做好
    print(json.dumps(output_dict, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()