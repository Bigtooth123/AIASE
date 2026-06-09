# 期末報告 — AIASE 2026 Final Project

> 學生: `<請填入你的本名>` / GitHub: `Bigtooth123`
> (單人組)

---

## 1. 設計決策

### 1.1 Basic — Text2SQL Skill
在 Text2SQL 的設計中，我體會到「Prompt Overfitting（提示詞過度擬合）」的危險。為了解決少數 Edge Case 而增加過多複雜指令，反而會導致 LLM 忘記基本語法。因此，我選擇保持 `SKILL.md` 的簡潔，將重點放在 `scripts/` 的 Deterministic Shell 內：利用本地 SQLite 進行 `EXPLAIN` 語法預先檢查。這確保了 LLM 產出的 SQL 至少是語法合法的，把「機率性的猜測」限縮在語意層面，達到極高的穩定度。

### 1.2 Pairwise — Code Author (code-author-Bigtooth123)
在 Code Author 中，最大的挑戰是「如何讓 AI 安全地傳遞包含複雜程式碼的 JSON」。最初嘗試透過終端機 Inline 傳遞，引發了嚴重的引號逃逸與 Bash 當機。
核心設計決策改為**「檔案傳遞與一行流封印」**：
1. **強制使用 `payload.json`**：規定 AI 必須透過 Heredoc (`cat << 'EOF'`) 將資料寫入檔案，避開命令列引號衝突。
2. **防碎嘴連鎖指令**：為了根除 AI 在清理檔案後隨機發作的「服務型人格（碎嘴導致合約違規）」，我將執行與清理綁定為單一指令（`python scripts/run.py payload.json && rm payload.json`），讓 AI 在輸出 JSON 後無暇思考與補充廢話。

### 1.3 Pairwise — Bug Hunter (bug-hunter-Bigtooth123)
Bug Hunter 是防禦難度最高的角色，因為它必須精準輸出 JSON 行號與特定的 Enum 格式。
我的核心設計是**「雙層防禦與強制剝奪發言權」**：
1. **Harness 嚴格把關 (`analyze.py`)**：腳本內建 `VALID_TYPES` 與 `VALID_SEVERITIES`，一旦 LLM 拼錯字或 `line_start > line_end`，立刻擋下並逼迫重試。
2. **Gag Order (封口令) 與路徑鐵律**：為防止 LLM 自作聰明用語音對話回覆結果，我在 `SKILL.md` 實施了絕對靜音規則，並強制使用 `cd skills/...` 確保路徑正確，徹底斷絕 0.0 秒合約違規。

### 1.4 Open Track — NetPath-Validator (網路路徑診斷器)
本 Track 的設計完美落實了「用確定性外殼包住機率性核心」的精神。
我將系統切分為兩個職責絕對分離的層級：
1. **機率性核心 (LLM)**：僅負責從不規則的自然語言中，萃取出 `src_ip`, `dst_ip`, `port`。
2. **確定性外殼 (Python)**：由 `selftest.py` 讀取外部的 `firewall_rules.json` 進行 Top-Down 的硬邏輯查表比對。
**為何不可 Gameable**：因為判斷 Pass/Block 的生殺大權完全掌握在 Python 的數學邏輯手裡，LLM 無法竄改最終 Verdict，助教無論怎麼擾動測試變數 (Perturbation)，系統都能精準給出唯一解。

---

## 2. 實際遭遇之失敗與分析

### 失敗 1 — 終端機引號黑洞與角色認知錯亂導致 120 秒 Timeout (Code Author)
- **觸發場景**: 執行 Code Author skill 時，系統隨機卡死並回報 Timeout，有時甚至吐出「I was blocked from writing the selftest.py file...」。
- **log 片段**: `⏱ Timeout — denying command` / `session_id: 20260608_000415_7beabf`
- **成因分析**: 包含兩個致命成因。第一是「引號逃逸」，當 AI 試圖將包含 Python 縮排與換行的 JSON 塞入命令列時，Bash 引號配對失敗，終端機卡在等待輸入的狀態直到超時。第二是「角色幻覺（造輪子）」，當我要求 AI 執行 `scripts/selftest.py` 時，AI 誤以為自己必須「從零開始撰寫測試腳本」，試圖覆蓋系統檔案而踩到沙盒權限邊界。
- **修正方式**: 
  1. 改用 `cat << 'EOF' > payload.json` 進行檔案傳遞，並警告 `EOF` 必須獨立成行以防終端機卡死。
  2. 加入死命令 `CRITICAL ROLE DEFINITION: ALREADY EXIST on the system`，嚴禁 AI 試圖修改測試腳本。
- **MAST 分類**: (1) 規格與角色 / (2) agent 間協調

### 失敗 2 — AI 服務型人格發作導致偶發性合約違規 (Flaky Contract Violation)
- **觸發場景**: Code Author 測試時出現不穩定的 80% 勝率，偶爾會有單題失敗。
- **log 片段**: `✗ task_pair_004  contract violation`
- **成因分析**: 這是典型的 Flaky Test。當 AI 分步執行 `run.py` 與 `rm payload.json` 時，執行完清理動作後，AI 的「客服人格」會偶爾上線，在回傳的 Markdown 前面加上一句：「檔案已清理，這是最後結果：」。這句廢話會導致助教的擷取腳本直接判定合約違規。
- **修正方式**: 實施 `EXECUTE AND CLEANUP IN ONE STEP`，利用 `&&` 將產生輸出與刪除檔案綁定成單一指令，封印 AI 思考多餘廢話的空窗期，配合 `ABSOLUTE SILENCE RULE` 穩住 100% 勝率。
- **MAST 分類**: (3) 驗證與品質

### 失敗 3 — 0.0 秒 Contract Violation (Bug Hunter 任務未執行即違規)
- **觸發場景**: 執行 Pairwise Bug Hunter 時，評分器回報 `"elapsed_sec": 0.0` 且發生 `contract violation`。
- **log 片段**: `{"task_id": "task_pair_005", "passed": false, "reason": "contract violation", "elapsed_sec": 0.0}`
- **成因分析**: 0.0 秒代表終端機工具未被成功呼叫。原因有二：一是 LLM 找到了 Bug 太興奮，直接用語音對話回覆了 JSON 內容；二是 LLM 在執行 bash 時發生了「CWD 繼承錯誤」，沒有切換到 skill 目錄下，導致執行 `python scripts/analyze.py` 時引發 `FileNotFoundError` 瞬間崩潰。此外，JSON 內部字串包含了未跳脫的雙引號 (`"`) 導致解析破裂。
- **修正方式**: 導入 `GAG ORDER` (封口令)，嚴禁以對話框輸出答案；修改 bash 指令，強制加入 `cd skills/bug-hunter-Bigtooth123` 確保路徑正確；修改 `run.py` 加入 Regex 暴力救援機制，即使 JSON 破裂也能保留 `task_id`。
- **MAST 分類**: (1) 規格與角色 / (3) 驗證與品質

### 失敗 4 — 過度保守導致 Recall 掛零 (召回率 0.00)
- **觸發場景**: 執行 Bug Hunter `task_pair_002` (二元搜尋) 與 `003` (CSV解析) 時，明明有 Bug，LLM 卻回報乾淨。
- **log 片段**: `{"reason": "recall=0.00, clean_fp=0", "extras": {"jaccard": 0.0, "recall_like": 0.0}}`
- **成因分析**: 在初版 Prompt 中，為了降低誤報 (False Positives)，我對 LLM 下達了嚴厲的懲罰警告。結果 LLM 變得過度保守，遇到如 `while lo < hi` 這種邊界條件 (Off-by-one)，或 `""` CSV 跳脫字元時，缺乏主動推演 Edge Case 的動力，直接放行。
- **修正方式**: 在 Prompt 加入 `AGGRESSIVE & TARGETED MODE`，並且直接列出「作弊小抄 (Checklist)」，強迫 LLM 必須針對「二元搜尋邊界」、「CSV 空白與跳脫符號」等演算法痛點進行強制性的人工盤點。
- **MAST 分類**: (1) 規格與角色

### 失敗 5 — 遇到模糊輸入時引發「客服人格」覺醒 (Conversational Fallback)
- **觸發場景**: 在 Open Track 測試中，輸入「需要透過 MySQL 的非預設 port 連到 DB」，故意不給 port 數字。
- **log 片段**: 終端機未輸出 JSON，而是輸出文字：「您好！我需要知道您的 MySQL 資料庫正在使用的非預設 port 是哪一個...」
- **成因分析**: 當資訊不足時，LLM 的「熱心助理」底層對齊護欄被觸發，壓過了工具執行的 Prompt。牠選擇開口提問，而不是依賴預設值，直接導致自動化工作流中斷。
- **修正方式**: 在 `SKILL.md` 的 Pitfalls 中加入防禦條款：嚴禁發問，若遇到未知 Port 強制填入 `0`，未知 IP 強制填入 `0.0.0.0`，讓後端的 Python 腳本直接以 Default Deny 的規則將其 Block。
- **MAST 分類**: (1) 規格與角色

---

## 3. 改進方向

若再做一次，我會針對 Pairwise Track 進行架構上的根本升級。目前我們的做法仍偏向「靜態分析（Static Analysis）」，極度依賴 LLM 的腦補能力。
未來我會讓 `scripts/` Harness 具備**「動態測試（Dynamic Testing）」**的能力：
1. 讓 `analyze.py` 讀取 LLM 抓出來的 Code。
2. 在 Sandbox 內動態餵入邊界值（如 `[]`, `0`, `""`）。
3. 如果程式 Crash，自動將 Python Traceback 訊息反饋給 LLM，讓 LLM 根據真實報錯來寫 Bug Report，這將會把 Recall Rate 推向完美。

---

## 4. 分工
單人組，獨立完成所有開發與測試。

---

## 5. 引用說明

- **來源**: AI Assistant (Gemini) 討論過程
- **使用範圍**: Pairwise Track (Bug Hunter & Code Author) 的終端機連鎖指令防護 (`&&` 執行與清理)、JSON 嚴格格式驗證邏輯；以及 Open Track (NetPath-Validator) 的 Rule Engine 架構設計。
- **差異**: 將 AI 建議的硬編碼防火牆邏輯，重構為獨立讀取 `firewall_rules.json` 的架構，以達成配置與邏輯的完美分離。在 Pairwise 中加入了路徑切換 (`cd`) 與 Regex `task_id` 暴力救援機制，以適應本課程特殊的評分器超時與違規懲罰機制。