[English](README.md) | **繁體中文**

# corn-stack

`corn-stack` 是為 Antigravity CLI（`agy`）、Claude Code 與 Codex 建置的 skills playbook 與 subagent 設定套件。本套件包含 7 個 subagent 與 10 個 skill，並以 [`/mode`](./skills/mode/SKILL.md) 作為統一入口（Plugin 模式呼叫為 `/corn-stack:mode`）。

請只修改 `agents/` 與 `skills/` 中的來源檔。執行 [`build.ps1`](./build.ps1) 會自動產生 `targets/` 下的 Claude Code 與 Codex 版本。

## Playbook 與路由規則

輸入 [`/corn-stack:mode`](./skills/mode/SKILL.md)（獨立安裝為 `/mode`）即可依任務類型對應到劇本或 skill。`/corn-stack:mode` 派發子代理時會注入 [`worker.md`](./skills/mode/worker.md)，確保子代理遵守同一套驗證規範。

| 任務類型 | 路由目標 | 產出 |
|---|---|---|
| 分析底層原理或檢驗設計前提 | [`/first-principle`](./skills/first-principle/SKILL.md) | 公理清單、重建解法與風險對照 |
| 重寫 prompt 或補齊外部驗收條件 | [`/sharpen`](./skills/sharpen/SKILL.md) | 附一手來源與驗收標準的新 prompt |
| 動手前釐清模糊需求與術語 | [`/reframe`](./skills/reframe/SKILL.md) | 消歧義的問題定義與關鍵術語表 |
| 翻譯某個領域的專業詞彙給人類 | [`playbooks/lexicon.md`](./skills/mode/playbooks/lexicon.md) 與 [`/lexicon`](./skills/lexicon/SKILL.md) | 名詞、動詞、形容詞表、易混詞辨析與例句 |
| 稽核測試集並執行黑箱驗證 | [`playbooks/verify.md`](./skills/mode/playbooks/verify.md) 與 [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | 實測證據紀錄與二元裁決（`APPROVED` 或 `REJECTED`） |
| 實作明確範圍的功能 | [`playbooks/build.md`](./skills/mode/playbooks/build.md) | 計畫、程式碼、測試與獨立檢查結果 |
| 重現並修復程式錯誤 | [`playbooks/bugfix.md`](./skills/mode/playbooks/bugfix.md) | 失敗重現、根因修正與通過驗證的回歸測試 |
| 效能優化、降低記憶體、精簡程式碼、性質測試或形式證明 | [`/forge`](./skills/forge/SKILL.md) | 基線與修改後的實測數據與驗證 diff |
| 回顧近期對話紀錄並歸納使用習慣 | [`/session-review`](./skills/session-review/SKILL.md) | 規則、腳本或 skill 改進提案 |
| 稽核 agent 說明文件並移除無效文字 | [`/context-audit`](./skills/context-audit/SKILL.md) | 規則盤點、程式化替代方案與消融測試結果 |

呼叫 `/corn-stack:mode` 重寫 prompt 時，若原始需求仍有歧義，路由器會先執行 `/reframe` 再接 `/sharpen`。

### 指令範例

```text
/corn-stack:mode verify src/auth
/corn-stack:mode lexicon 分散式共識
/corn-stack:mode 分析快取失效發生競態條件的原理
/corn-stack:mode 重寫這段 prompt，要求附帶可重現的基準測試
/corn-stack:mode bugfix Windows 下標準輸入為空時 CLI 會卡住
/corn-stack:mode build 幫匯出器加上 dry-run 差異預覽
/corn-stack:mode forge prune src/parser
/corn-stack:mode review 最近 30 天
```

## 執行規範

`/corn-stack:mode` 與 [`worker.md`](./skills/mode/worker.md) 強制執行六項規範：

1. 所有通過、修復或加速結論都必須附指令輸出、退出碼或 diff。僅閱讀程式碼視為 `UNVERIFIED`。
2. 實作與驗證分離。修改程式碼的 agent 不得自行核准，必須派發新的 `checker` 或 Breaker 子代理檢查。
3. 測試必須滿足雙改條件：破壞外部行為時測試失敗，僅重構內部實作時測試維持通過。
4. 追蹤錯誤至狀態第一次偏離預期的位置並做最小幅度修正。
5. 大範圍搜尋、多檔稽核、網路查證與黑箱測試交由子代理執行，維持主對話精簡。
6. 可逆的本機讀取、測試與範圍內編輯直接執行。進行 `git push`、開啟 PR、刪除使用者資料或覆寫家目錄較新檔案前，必須先取得確認。

## Skills

全部 10 個 skill 均為手動觸發。Antigravity 依描述中的 `"Use only when ..."` 限制，Claude Code 依 `disable-model-invocation: true` 限制，Codex 依 `agents/openai.yaml` 限制。

呼叫方式：以 Antigravity 或 Claude Code Plugin 安裝時輸入 `/corn-stack:<名稱>`，獨立部署時輸入 `/名稱`，在 Codex 輸入 `$名稱`。其中 9 個 skill 可單獨使用；`/mode` 會讀取 `../<name>/SKILL.md`，需要整包安裝。

<details>
<summary>全部 10 個 skill</summary>

| Skill | 支援工具 | 功能 |
|---|---|---|
| [`/mode`](./skills/mode/SKILL.md) | Antigravity CLI、Claude Code、Codex | 統一入口路由器（Plugin 模式為 `/corn-stack:mode`），串接劇本、`/adversarial-qa`、`/lexicon`、`/first-principle`、`/sharpen`、`/reframe`、`/forge` 與 `/session-review`。 |
| [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Antigravity CLI、Claude Code、Codex | 執行 [`audit_test_slop.py`](./skills/adversarial-qa/scripts/audit_test_slop.py) 掃描測試集、依 [`attack-matrix.md`](./skills/adversarial-qa/references/attack-matrix.md) 執行 6 類黑箱測試、第一輪零錯誤時追加複合壓力測試，最後輸出 `APPROVED` 或 `REJECTED`。 |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Antigravity CLI、Claude Code、Codex | 核對來源後輸出某領域的名詞、動詞與形容詞對照表，包含譯名、使用邊界、易混詞比較與查詢關鍵字。唯讀。 |
| [`/first-principle`](./skills/first-principle/SKILL.md) | Antigravity CLI、Claude Code、Codex | 將假設分類為公理、慣例與未驗證看法，再僅由公理推導解法。 |
| [`/sharpen`](./skills/sharpen/SKILL.md) | Antigravity CLI、Claude Code、Codex | 查閱一手來源、以小實驗決定技術選項、區分使用者取捨、定義外部驗收條件並重寫 prompt。 |
| [`/reframe`](./skills/reframe/SKILL.md) | Antigravity CLI、Claude Code、Codex | 釐清多義需求、整理 8 至 12 個附出處的關鍵術語、借鏡相鄰領域做法並重寫問題定義，不寫程式碼。 |
| [`/forge`](./skills/forge/SKILL.md) | Antigravity CLI、Claude Code、Codex | 依據量測基線執行 `speed`、`memory`、`prune`、`props`、`prove` 或 `all` 工程任務。 |
| [`/restate`](./skills/restate/SKILL.md) | Antigravity CLI、Claude Code、Codex | 開始前重述目標、假設與待確認問題。唯讀。 |
| [`/session-review`](./skills/session-review/SKILL.md) | Antigravity CLI、Claude Code、Codex | 以 `uv run --no-project python -I` 執行 [`session_review.py`](./skills/session-review/session_review.py) 分析 Antigravity 或 Claude Code 紀錄並列出建議項目。 |
| [`/context-audit`](./skills/context-audit/SKILL.md) | Antigravity CLI、Claude Code、Codex | 盤點給 agent 閱讀的 markdown 文件、將可機械執行的規則轉為程式或測試，並以盲測消融實驗驗證剩餘文字。 |

</details>

## Subagent 與模型設定

設定檔不固定任何帶版本號的模型名稱。所有 subagent 預設繼承目前對話使用的模型。當任務需要較快或較深層的推論時，`/corn-stack:mode` 依工具選用無版本號別名（Antigravity 使用 `flash` 或 `pro`，Claude Code 使用 `haiku`、`sonnet` 或 `opus`，Codex 使用對話預設值）。

<details>
<summary>全部 7 個 subagent</summary>

| Agent | Antigravity 工具 | Claude Code 工具 | 職責 |
|---|---|---|---|
| [`explore`](./agents/explore.md) | `read_file`、`run_command` | `Read, Grep, Glob` | 已知目標的本機唯讀查找，回傳 `path:line`。 |
| [`search`](./agents/search.md) | `read_file`、`run_command` | `Read, Grep, Glob` | 需要判斷的本機唯讀搜尋，用於跨檔追蹤與根因定位。 |
| [`web-research`](./agents/web-research.md) | `search_web` | `WebSearch, WebFetch` | 查詢一手文件與規格，每項結論附網址與日期。 |
| [`audit`](./agents/audit.md) | `read_file`、`run_command` | `Read, Grep, Glob` | 依明確清單檢查多份檔案，僅回報違規項目。 |
| [`worker`](./agents/worker.md) | 完整工具清單 | 完整工具清單 | 可機械驗證的批次重複編輯，不撰寫程式邏輯。 |
| [`builder`](./agents/builder.md) | 完整工具清單 | 完整工具清單 | 依規格實作程式碼與檔案變更。 |
| [`checker`](./agents/checker.md) | `read_file`、`run_command`、`manage_task` | `Read, Grep, Glob, Bash`（`disallowedTools: Write, Edit, NotebookEdit`） | 獨立唯讀驗證成果，回報 `PASS` 或 `FAIL`。 |

各工具差異：

- Antigravity CLI 直接讀取 `agents/*.md`，以說明約束唯讀角色。
- Claude Code 讀取 `targets/claude/agents/*.md`，附帶原生 `tools` 與 `disallowedTools` 欄位，不設定 `model` 欄位。
- Codex 讀取 `targets/codex/agents/*.toml`，不設定 `model` 欄位，以說明約束工具權限。

</details>

## 安裝方式

每台機器請擇一方式安裝。同時安裝 Antigravity Plugin 與獨立部署副本會導致 skill 重複載入。

### Antigravity Plugin

安裝 [`plugin.json`](./plugin.json) 封裝包，所有 skill 會註冊於 `/corn-stack:<名稱>` 下：

```powershell
agy plugin install https://github.com/YuMingCorn/agent_setting
```

### Claude Code Plugin

註冊 [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) 安裝 `targets/claude` 封裝包，所有 skill 會註冊於 `/corn-stack:<名稱>` 下：

```text
/plugin marketplace add YuMingCorn/agent_setting
/plugin install corn-stack@corn-stack-marketplace
```

### 獨立部署

在 Windows 上複製 repo 並執行 [`deploy.ps1`](./deploy.ps1)：

```powershell
git clone https://github.com/YuMingCorn/agent_setting.git
cd agent_setting

# 僅安裝到 Antigravity CLI（預設）
powershell -ExecutionPolicy Bypass -File .\deploy.ps1

# 僅安裝到 Claude Code
powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -Claude

# 安裝到 Antigravity CLI、Claude Code 與 Codex
powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -All
```

在 macOS 或 Linux 上請手動複製檔案：

| 工具 | 來源 | 目標路徑 |
|---|---|---|
| Antigravity CLI | `agents/*`、`skills/*` | `~/.gemini/config/agents/`、`~/.agents/skills/` |
| Claude Code | `targets/claude/agents/*`、`targets/claude/skills/*` | `~/.claude/agents/`、`~/.claude/skills/` |
| Codex | `targets/codex/agents/*`、`targets/codex/skills/*` | `~/.codex/agents/`、`~/.agents/skills/` |

安裝完成後重新啟動 CLI。

## Repo 結構

| 路徑 | 內容 |
|---|---|
| [`plugin.json`](./plugin.json) | `corn-stack` 的 Antigravity Plugin 清單檔。 |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | 指向 `./targets/claude` 的 Claude Code Marketplace 清單檔。 |
| `agents/` | 7 個 subagent，Antigravity CLI 格式。來源檔。 |
| `skills/` | 10 個 skill，Agent Skills 格式。來源檔。 |
| `targets/` | 自動產生的 Claude Code（`targets/claude/`）與 Codex（`targets/codex/`）版本，勿手動編輯。 |
| [`build.ps1`](./build.ps1) | 從 `agents/`、`skills/` 與 `plugin.json` 重新產生 `targets/`。 |
| [`deploy.ps1`](./deploy.ps1) | 將設定部署至家目錄（支援 `-DryRun`、`-All`、`-Claude`、`-Codex`、`-Prune`、`-Force`）。 |
| [`check.ps1`](./check.ps1) | 檢查 agents、skills、雙語 README 同步、`targets/`、純 ASCII `.ps1`、`plugin.json` 與內部連結。 |
| [`backup.ps1`](./backup.ps1) | 將家目錄中直接修改過的本 repo Antigravity 檔案複製回 repo。 |

<details>
<summary>修改流程</summary>

1. 編輯 `agents/` 或 `skills/` 中的檔案。
2. 執行 `powershell -ExecutionPolicy Bypass -File .\build.ps1`。
3. 同步更新 `README.md` 與 `README.zh-TW.md`。
4. 執行 `powershell -ExecutionPolicy Bypass -File .\check.ps1`，確認輸出 `PASS`。
5. 部署前先預覽：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -All -DryRun
   powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -All
   ```
   `deploy.ps1` 會先備份現有檔案至 `%TEMP%\agent-deploy-backup\`，若家目錄檔案較新會停止執行。
6. 將 `targets/` 與來源檔一併 commit。腳本需 Windows PowerShell 5.1 與 `robocopy`，`.ps1` 檔維持純 ASCII，換行固定為 LF（`.gitattributes`）。

</details>

## 授權

[MIT](./LICENSE)
