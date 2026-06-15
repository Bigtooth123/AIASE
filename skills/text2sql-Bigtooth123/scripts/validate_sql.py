#!/usr/bin/env python3
import sys
import sqlite3
import json
import re


def is_read_only_sql(sql: str) -> tuple[bool, str]:
    if not isinstance(sql, str) or not sql.strip():
        return False, "empty sql"
    stripped = sql.strip()
    if ";" in stripped.rstrip(";"):
        return False, "multiple statements are not allowed"
    forbidden = re.search(
        r"\b(CREATE|DROP|ALTER|INSERT|UPDATE|DELETE|REPLACE|TRUNCATE|ATTACH|DETACH|PRAGMA|VACUUM)\b",
        stripped,
        flags=re.IGNORECASE,
    )
    if forbidden:
        return False, f"DDL/DML is not allowed: {forbidden.group(1).upper()}"
    if not re.match(r"^\s*SELECT\b", stripped, flags=re.IGNORECASE):
        return False, "only SELECT queries are allowed"
    return True, ""


def validate(schema_ddl: str, sql: str) -> tuple[bool, str]:
    ok, reason = is_read_only_sql(sql)
    if not ok:
        return False, reason

    # 在記憶體中建立一個臨時資料庫
    con = sqlite3.connect(":memory:")
    try:
        # 1. 先執行 Schema DDL 建立資料表結構
        con.executescript(schema_ddl)
        
        # 2. 使用 EXPLAIN 來讓 SQLite 解析這段 SQL 語法
        # EXPLAIN 只會檢查語法與欄位是否存在，不需要實際資料也可以驗證
        con.execute(f"EXPLAIN {sql}")
        return True, ""
    except sqlite3.Error as e:
        # 如果出錯，回傳錯誤訊息讓 LLM 知道怎麼改
        return False, str(e)
    finally:
        con.close()


def syntax_ok(sql: str, schema_ddl: str) -> tuple[bool, str]:
    return validate(schema_ddl, sql)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(json.dumps({"ok": False, "error": "參數不足。用法: validate_sql.py <SQL> <SCHEMA>"}))
        sys.exit(1)
        
    target_sql = sys.argv[1]
    db_schema = sys.argv[2]
    
    passed, err_msg = validate(db_schema, target_sql)
    
    # 輸出 JSON 字串，讓 Hermes Agent 讀取
    print(json.dumps({"ok": passed, "error": err_msg}, ensure_ascii=False))
