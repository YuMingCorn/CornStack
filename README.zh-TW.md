[English](README.md) | **繁體中文**

# corn-stack `v0.6.0`

`corn-stack` 是一套專為 Antigravity CLI（`agy`）、Claude Code 與 Codex 打造的 Zero-Python 純自然語言代理堆疊，透過嚴格單向的四層架構（`Mode -> Playbooks -> Skills -> Principles`）組織角色化子代理與可複用技能，核心詞彙與設計見 [GLOSSARY.md](./GLOSSARY.md) 與 [ADR 0005](./docs/adr/0005-zero-python-lean-core.md)。

## 快速開始

每台機器只選擇一種安裝方式（混用 Plugin 與手動副本會導致技能重複載入），完成後重新啟動 CLI。

- **Antigravity CLI（`agy`）** — 透過 `agy plugin install https://github.com/YuMingCorn/CornStack` 安裝 [`plugin.json`](./plugin.json)，更新時先 `agy plugin uninstall corn-stack` 再重新安裝；完成後執行 `/corn-stack:setup-corn-stack` 或 `/corn-stack:corn-mode`。
- **Claude Code** — 在對話中註冊 [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) 並安裝 `targets/claude`：

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

在 Claude Code 內依序執行 `/plugin marketplace update corn-stack-marketplace` 與 `/plugin update corn-stack@corn-stack-marketplace` 即可更新（或於終端機執行 `claude plugin update --scope user`）。

- **Codex** — 複製 repo 並將 `targets/codex` 複製到家目錄，以 `$setup-corn-stack` 或 `$corn-mode` 呼叫（更新時執行 `git pull` 後重覆複製）：

```powershell
# PowerShell（Bash: mkdir -p ~/.codex/agents ~/.agents/skills && cp -R targets/codex/agents/* ~/.codex/agents/ && cp -R targets/codex/skills/* ~/.agents/skills/）
git clone https://github.com/YuMingCorn/CornStack.git; cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"; Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

<details>
<summary>Antigravity CLI 與 Claude Code 的手動獨立安裝路徑</summary>

| 工具 | 來源 | 目標路徑 | 呼叫方式 |
|---|---|---|---|
| Antigravity CLI（手動） | `agents/*`、`skills/*` | `~/.gemini/config/agents/`、`~/.agents/skills/` | `/corn-mode` |
| Claude Code（手動） | `targets/claude/agents/*`、`targets/claude/skills/*` | `~/.claude/agents/`、`~/.claude/skills/` | `/corn-mode` |

</details>

## Playbook 與 Skills

從 [`/corn-mode`](./skills/corn-mode/SKILL.md) 開始（Plugin 版為 `/corn-stack:corn-mode`，Codex 為 `$corn-mode`）。它預設以 [`worker.md`](./skills/corn-mode/worker.md) 採協調者優先模式調度：可逆的本機 Two-Way Door 自動推進，遇到 One-Way Door（`git push`、任何 PR、受保護合併、破壞性刪除或覆寫外部設定）則暫停確認。旗下 Playbooks 包含 [`build`](./skills/corn-mode/playbooks/build.md)（規劃、小樣試跑、白話重述與實作）、[`bugfix`](./skills/corn-mode/playbooks/bugfix.md)（重現、根因修復、Defect Guard 與 Revert Proof）、[`triage`](./skills/corn-mode/playbooks/triage.md)（多項目拆解與序列交付）與 [`handoff`](./skills/corn-mode/playbooks/handoff.md)（即時 VCS／PR／CI 狀態帳本與清理）。

所有技能皆啟用 `disable-model-invocation: true` 並嚴守單向依賴（`Mode -> Playbooks -> Skills -> Principles`）。[`/lexicon`](./skills/lexicon/SKILL.md) 與 [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) 保持與協調層解耦，專注於領域探索與知識學習。

| Skill | 功能 |
|---|---|
| [`/verify`](./skills/verify/SKILL.md) | 整合測試灌水稽核、腳本化實機 Dogfooding 與零信任黑箱對抗 QA 的發佈前驗證（`APPROVED` / `REJECTED`）。 |
| [`/linus-review`](./skills/linus-review/SKILL.md) | 嚴格唯讀的第一性原理程式碼、Diff、PR 與設計審查，附可達性證明與單一主 **Review Verdict**。 |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | 唯讀靜態架構診斷（S1–S5）、`git log` 熱點排序、邊界遷移計畫與可選 S7–S8 重構。 |
| [`/structural-guard`](./skills/structural-guard/SKILL.md) | 工具自適應 **Rule Ratchet**：優先探索 repo 原生 linter／檢查器，需 AST 結構比對時再落回 `ast-grep`。 |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | 依原始碼靜態盤點繪製原生 Mermaid 圖表（`arch`、`deps`、`flow`、`seq`、`erd`、`state`、`class`）並經獨立視覺複核。 |
| [`/doc-write`](./skills/doc-write/SKILL.md) | 查證原始碼撰寫文件、README、RFC 與 PR 說明，並支援 `--drift-audit` 比對過時內容與去除 AI 套話。 |
| [`/lexicon`](./skills/lexicon/SKILL.md) | 唯讀領域轉譯、問題架構與 Prompt 槓桿引擎，查證專有名詞與口語→專業表達對照，收斂約束並提煉工程、加速學習、深度研究或草稿強化 Prompt。 |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | 使用者主導的點→線→面程式碼探索，同步維護活文件與 `GLOSSARY.md`。 |
| [`/forge`](./skills/forge/SKILL.md) | 依量測基線執行 `speed`、`memory`、`prune`、`props`、`prove` 或 `all` 工程強化。 |
| [`/reflect`](./skills/reflect/SKILL.md) | 唯讀經驗沉澱迴圈，透過 A/B 上下文檔案消融移除無效規則，並將重複失效的文字規則升級為機械檢查。 |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | 互動式設定各角色子代理的模型與推理 effort（輸出 `corn-stack-models.md`）。 |
| [`/corn-help`](./skills/corn-help/SKILL.md) | 唯讀使用指南、技能與 Playbook 選用對照、安裝檢查及常見問題排錯。 |

<details>
<summary>底層 Principles 與 Subagents（預設無版本號 inherit）</summary>

| Principle | 規範 |
|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | 所有結論須附指令輸出、退出碼或 diff；僅閱讀程式碼視為 `UNVERIFIED`。 |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | 透過全新唯讀 `corn-checker` 或 Breaker 確保實作與驗證分離。 |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | 要求測試符合雙改條件：破壞外部行為必敗、內部重構維持通過，且不 mock 受測系統。 |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | 修補或重構前先追蹤根因並盤點結構邊界。 |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | 優化速度、記憶體或精簡程式碼前先取得可重現基線。 |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | 結論、符號、圖表與詞彙必須查證原始碼、現行設定或官方文件。 |
| [`/principle-first-principles`](./skills/principle-first-principles/SKILL.md) | 將假設區分為公理、慣例與未驗證看法，僅由公理推導解法。 |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | 可逆本機 Two-Way Door 直接執行；One-Way Door 前須附確定性 diff 與回滾路徑確認。 |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | 拆解複雜工作前先鎖定頂層目標與邊界，進度更新採 BLUF 結論先行。 |
| [`/principle-design-around-data`](./skills/principle-design-around-data/SKILL.md) | 先調整資料結構與模組邊界，讓特例自然消失在一般路徑中，而非疊加分支或布林旗標陷阱。 |
| [`/principle-earn-every-abstraction`](./skills/principle-earn-every-abstraction/SKILL.md) | 預設拒絕新抽象、設定開關、平行路徑與晦澀聰明寫法，除非有真實複數呼叫端或量測收益自證其值。 |
| [`/principle-preserve-external-contracts`](./skills/principle-preserve-external-contracts/SKILL.md) | 嚴守所有可觀測外部契約（公開 API、CLI、輸出格式、預設值與文件承諾），內部實作則可自由重構。 |

子代理預設使用 `inherit` 且不鎖死版本號模型名稱；可透過 [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) 自訂分層（`~/.claude/rules/corn-stack-models.md` 或 `~/.agents/corn-stack-models.md`）。

| Agent | 職責 |
|---|---|
| [`corn-explore`](./agents/corn-explore.md) | 已知目標的本機唯讀查找（回傳 `path:line`）。 |
| [`corn-search`](./agents/corn-search.md) | 跨檔案唯讀搜尋，用於呼叫鏈追蹤與根因定位。 |
| [`corn-web-research`](./agents/corn-web-research.md) | 查詢官方一手文件與規格並附網址與日期。 |
| [`corn-audit`](./agents/corn-audit.md) | 依明確清單檢查多份檔案，僅回報違規項目。 |
| [`corn-worker`](./agents/corn-worker.md) | 附機械驗證的批次重複編輯，不撰寫程式邏輯。 |
| [`corn-builder`](./agents/corn-builder.md) | 依規格實作程式碼與檔案變更。 |
| [`corn-checker`](./agents/corn-checker.md) | 全新唯讀驗證者，回報 `PASS` 或 `FAIL`。 |

</details>

## Repo 結構與修改流程

| 路徑 | 用途 |
|---|---|
| [`plugin.json`](./plugin.json) / [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Antigravity Plugin 清單與指向 `./targets/claude` 的 Claude Code Marketplace 目錄。 |
| [`GLOSSARY.md`](./GLOSSARY.md) / [`docs/adr/`](./docs/adr/) | 核心領域詞彙表與架構決策紀錄（含 [ADR 0005](./docs/adr/0005-zero-python-lean-core.md)）。 |
| `agents/` / `skills/` / `evals/` | 子代理來源（`corn-*.md`）、Agent Skills 來源與按需評估案例（不打包進 `targets/`）。 |
| `targets/` | 自動產生的 Claude Code 與 Codex 目標輸出；請勿手動編輯。 |
| [`build.ps1`](./build.ps1) / [`check.ps1`](./check.ps1) | 重新產生 `targets/`（支援 `-OutDir`）並驗證清單、`openai.yaml`、分層邊界、連結與一致性。 |

1. 編輯 `agents/` 或 `skills/` 內的來源檔。
2. 執行 `powershell -ExecutionPolicy Bypass -File .\build.ps1`。
3. 同步更新 `README.md` 與 `README.zh-TW.md`。
4. 執行 `powershell -ExecutionPolicy Bypass -File .\check.ps1` 確認輸出 `PASS` 後，將 `targets/` 與來源檔一併 commit。

## 授權

[MIT](./LICENSE)
