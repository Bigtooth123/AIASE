## 1. Skill 簡介
本 Skill 為「網路路徑診斷器 (NetPath-Validator)」。它能解析工程師輸入的自然語言網路需求（如「Web server 想要用 ssh 連到 DB」），精準擷取來源、目的 IP 與 Port，並利用本地 Python 規則引擎，判斷該連線會被防火牆「Allow」還是「Block」。

## 2. Skill 名稱與目錄
skills/open-netpath-Bigtooth123/

## 3. 呼叫方式
評分環境可以透過以下 `hermes chat -q` 指令呼叫，以下提供 3 個 Public Scenarios 供測試：

**情境 A (允許的 Web 流量)：**
`hermes chat --toolsets skills,terminal --yolo -Q -q '/open-netpath-Bigtooth123 {"task_id": "diag_001", "description": "外部使用者 8.8.8.8 想要存取我們的網頁伺服器 192.168.1.10 的 HTTPS 服務。"}'`

**情境 B (被阻擋的 SSH 流量)：**
`hermes chat --toolsets skills,terminal --yolo -Q -q '/open-netpath-Bigtooth123 {"task_id": "diag_002", "description": "192.168.1.10 試圖透過 port 22 連線至資料庫 10.0.0.5"}'`

**情境 C (允許的特定內部資料庫連線)：**
`hermes chat --toolsets skills,terminal --yolo -Q -q '/open-netpath-Bigtooth123 {"task_id": "diag_003", "description": "我的 API 伺服器 192.168.1.50 需要透過 MySQL 預設 port 連到 DB 10.0.0.5"}'`

新版 file-based 契約下，結果會寫入 `AIASE_RESULT_PATH` 指定的檔案；評分器讀檔，不看對話輸出。
預期結果檔 JSON 範例：
```json
{
  "task_id": "diag_001",
  "src_ip": "8.8.8.8",
  "dst_ip": "192.168.1.10",
  "port": 443,
  "verdict": "Allow",
  "rule_hit": "Web traffic allowed",
  "rationale": "User requested HTTPS, meaning port 443.",
  "confidence": 0.95
}
```

## 4. 自定 Verifiable Scenario
- **Metric 與驗證方式**：評分標準為 `verdict` (Allow/Block) 的 **100% Exact Match**。
- **不可作弊性 (Anti-gameable)**：
  1. **職責分離**：LLM 僅負責從自然語言中萃取 `src_ip`, `dst_ip`, `port`。真正的 Pass/Block 邏輯是由 `scripts/selftest.py` 中的硬邏輯引擎（Rule Engine）判斷並自動覆寫結果，LLM 無法竄改最終 Verdict。
  2. **抗擾動 (Anti-Perturbation)**：助教可隨意改變輸入文本中的 IP 網段或服務名稱（如將 HTTP 寫為 80，或變更為未知 IP）。因為 LLM 無法背誦答案，必須精準擷取後交由 Python 查表，只要違反 Python 腳本內建的規則就會精準回報 Block，不可能靠 hardcode 關鍵字矇混過關。

## 5. 預期失敗模式
1. **(3) 驗證與品質問題 - 型別或萃取錯誤**：LLM 可能抓錯 IP 格式（如抓到 `10.0.0`）或把 port 寫成字串。
   - **處理方式**：`scripts/selftest.py` 會利用 `ipaddress` 進行嚴格檢驗，若報錯會回傳具體 Error，強制 LLM 進行重試修正。
2. **(1) 規格與角色問題 - 合約違規**：LLM 可能在最後輸出加入道歉或解釋。
   - **處理方式**：在 SKILL.md 實施 Absolute Silence Rule 與 `&&` 連鎖指令防禦，將輸出違規機率降至最低。

## 6. 互動對象
本 Skill 獨立運作，處理自然語言轉確定性防火牆邏輯的工作，不需與其他 Skill 協作。

## 7. Token Budget 估算
預估每個 scenario 消耗 < 2000 tokens。因任務僅為參數擷取，且限制最多重試 1 次，不會引發死迴圈或高昂 token 消耗。
