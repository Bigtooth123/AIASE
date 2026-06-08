#!/usr/bin/env python3
import sys
import os
import json
import ipaddress

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"passed": False, "error": "Missing payload.json"}))
        return

    try:
        # 讀取 LLM 萃取出的 payload
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            data = json.load(f)
        
        src_ip = data.get("src_ip", "")
        dst_ip = data.get("dst_ip", "")
        port = data.get("port")
        
        # 1. 嚴格驗證 IP 與 Port 格式
        try:
            ipaddress.ip_address(src_ip)
            ipaddress.ip_address(dst_ip)
            port = int(port)
            # 允許 port 為 0 (用來代表未知的 port)
            if not (0 <= port <= 65535):
                raise ValueError("Port out of range")
        except Exception as e:
            print(json.dumps({"passed": False, "error": f"Invalid format: {e}"}))
            return

        # 2. 讀取外部防火牆規則 (JSON)
        rules_path = os.path.join(os.path.dirname(__file__), "firewall_rules.json")
        try:
            with open(rules_path, "r", encoding="utf-8") as rf:
                firewall_config = json.load(rf)
        except Exception as e:
            print(json.dumps({"passed": False, "error": f"Failed to load firewall_rules.json: {e}"}))
            return

        # 3. 確定性防火牆規則引擎 (查表比對)
        verdict = "Block"
        rule_hit = f"Port {port} not permitted from {src_ip} (Default Deny)"
        src_obj = ipaddress.ip_address(src_ip)
        
        for rule in firewall_config.get("rules", []):
            allowed_subnet = ipaddress.ip_network(rule.get("src_subnet", "0.0.0.0/32"))
            allowed_ports = rule.get("allowed_ports", [])
            
            if port in allowed_ports and src_obj in allowed_subnet:
                verdict = "Allow"
                rule_hit = rule.get("rule_name", "Allowed by rule")
                break  # 命中規則就允許並跳出

        # 4. 將判斷結果強制寫回 payload，確保 LLM 無法竄改
        data["verdict"] = verdict
        data["rule_hit"] = rule_hit
        
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        print(json.dumps({"passed": True, "error": ""}))
        
    except Exception as e:
        print(json.dumps({"passed": False, "error": f"Internal error: {str(e)}"}))

if __name__ == "__main__":
    main()