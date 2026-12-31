[English](README.md) | **繁體中文**

# corn-stack `v0.6.0`

`corn-stack` 是專為 Antigravity CLI（`agy`）、Claude Code 與 Codex 打造的 Zero-Python 純自然語言代理庫，依嚴格單向的四層架構（`Mode -> Playbooks -> Skills -> Principles`）組織角色化子代理與可複用技能。詞彙定義與核心設計見 [GLOSSARY.md](./GLOSSARY.md) 與 [ADR 0005](./docs/adr/0005-zero-python-lean-core.md)。

## 快速開始

每台機器只選一種安裝方式，避免混用 Plugin 與手動副本造成技能重複載入。安裝完成後重新啟動 CLI。

- **Antigravity CLI（`agy`）。** 執行 `agy plugin install https://github.com/YuMingCorn/CornStack` 安裝 [`plugin.json`](./plugin.json)。更新時先執行 `agy plugin uninstall corn-stack` 再重新安裝。安裝後執行 `/corn-stack:corn-help`、`/corn-stack:setup-corn-stack` 或 `/corn-stack:corn-mode` 確認生效。
- **Claude Code。** 在對話中註冊 [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) 並安裝 `targets/claude`：

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

更新時在 Claude Code 內依序執行 `/plugin marketplace update corn-stack-marketplace` 與 `/plugin update corn-stack@corn-stack-marketplace`，或在終端機執行 `claude plugin update --scope user`。安裝後執行 `/corn-stack:corn-help`、`/corn-stack:setup-corn-stack` 或 `/corn-stack:corn-mode` 確認生效。

- **Codex。** 複製此 repo 並將 `targets/codex` 複製到家目錄：

```powershell
# PowerShell（Bash: mkdir -p ~/.codex/agents ~/.agents/skills && cp -R targets/codex/agents/* ~/.codex/agents/ && cp -R targets/codex/skills/* ~/.agents/skills/）
git clone https://github.com/YuMingCorn/CornStack.git; cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"; Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

更新時執行 `git pull` 後重複複製指令。安裝後執行 `$corn-help`、`$setup-corn-stack` 或 `$corn-mode` 確認生效。

<details>
<summary>Antigravity CLI 與 Claude Code 的手動獨立安裝路徑</summary>

| 宿主工具 | 來源 | 目標路徑 | 呼叫方式 |
|---|---|---|---|
| Antigravity CLI（手動） | `agents/*`、`skills/*` | `~/.gemini/config/agents/`、`~/.agents/skills/` | `/corn-mode` |
| Claude Code（手動） | `targets/claude/agents/*`、`targets/claude/skills/*` | `~/.claude/agents/`、`~/.claude/skills/` | `/corn-mode` |

</details>

## 路由與使用範例

多數工程任務從 [`/corn-mode`](./skills/corn-mode/SKILL.md) 開始（Plugin 版為 `/corn-stack:corn-mode`，Codex 為 `$corn-mode`）。它依 [`worker.md`](./skills/corn-mode/worker.md) 採協調者優先模式派工，直接執行可逆的本機 Two-Way Door，並在 One-Way Door（`git push`、任何 PR、受保護合併、破壞性刪除與覆寫外部設定）前附上確定性 diff 與回滾路徑暫停確認。

所有技能皆設定 `disable-model-invocation: true` 並嚴守單向依賴（`Mode -> Playbooks -> Skills -> Principles`）。[`/lexicon`](./skills/lexicon/SKILL.md) 與 [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) 與 `corn-mode` 保持解耦，獨立服務領域探索與知識學習。

### Playbooks

四個 Playbooks 位於 `skills/corn-mode/playbooks/`，統一由 `/corn-mode` 路由呼叫：

| Playbook | 範圍與常用選項 |
|---|---|
| [`build`](./skills/corn-mode/playbooks/build.md) | 端對端功能開發，涵蓋範圍規劃、Canary Batch 小樣預檢、設計檢核、獨立驗證與條件式 Explain-Back Gate。 |
| [`bugfix`](./skills/corn-mode/playbooks/bugfix.md) | 失敗重現、根因修復、Sibling Audit、Defect Guard 與外科式 Revert Proof。支援 `--guard-only` 與 `--from-history`。 |
| [`triage`](./skills/corn-mode/playbooks/triage.md) | 將混合 Bug、Feature 與改善項目拆成獨立 Work Item 並依序交付。支援 `--plan-only` 與 `--stop-on-fail`。 |
| [`handoff`](./skills/corn-mode/playbooks/handoff.md) | 依據即時 git、PR 與 CI 狀態建立交接帳本，支援暫停、續跑與具確認閘門的分支或 worktree 清理。 |

### 獨立 Skills

需要單一專項流程而不啟動完整 `/corn-mode` 編排時，直接呼叫對應技能：

| Skill | 功能 |
|---|---|
| [`/verify`](./skills/verify/SKILL.md) | 發佈前驗證閘門，整合 Pre-Ship Parity、靜態測試灌水稽核（`--test-audit`）、零信任黑箱對抗 QA（`--adversarial`）與腳本化實機 Dogfooding（`--dogfood`），輸出 `APPROVED` 或 `REJECTED`。 |
| [`/linus-review`](./skills/linus-review/SKILL.md) | 嚴格唯讀的第一性原理程式碼、Diff、PR 與設計審查（`--design-only`、`--strict-diff`），附可達性證明與單一主 Review Verdict。 |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | 跨語言靜態架構診斷（Phase 3 結束前僅讀 S1 至 S6）、`git log` 熱點排序、邊界遷移計畫，以及核准後的 S7 重構與 S8 CI 護欄。 |
| [`/structural-guard`](./skills/structural-guard/SKILL.md) | 工具自適應 Rule Ratchet，先盤點 repo 原生 linter，再於需要時落回 `ast-grep`，並強制配對 `valid` 與 `invalid` 測試及單向 `ignores:` 基線。 |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | 依原始碼靜態盤點產出 Mermaid 圖表（`arch`、`deps`、`flow`、`seq`、`erd`、`state`、`class`、`suite`），支援本機 CLI 選用輸出 `--render svg|png` 與獨立視覺複核。 |
| [`/doc-write`](./skills/doc-write/SKILL.md) | 查證原始碼撰寫文件、README、RFC、PR 說明與 commit 訊息，套用 Diataxis 結構與去 AI 套話規則，支援 `--drift-audit`、`--unslop-only` 與 `--review-only`。 |
| [`/lexicon`](./skills/lexicon/SKILL.md) | 唯讀領域轉譯、問題架構與 Prompt 強化引擎，查證專有名詞、口語轉專業表達對照（Phrasing Bridge）與認知鏡片，產出精簡工程、學習或研究 Prompt 與草稿升級。 |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | 使用者主導的點線面程式碼或技術主題探索，同步維護 Living Concept Doc 與 `GLOSSARY.md`（`--doc`、`--no-write`）。 |
| [`/forge`](./skills/forge/SKILL.md) | 依量測基線執行 `speed`、`memory`、`prune`、`props`、`prove` 或 `all` 工程強化。 |
| [`/reflect`](./skills/reflect/SKILL.md) | 唯讀經驗沉澱迴圈，以 `evals/` 執行 A/B Context-File Ablation 清除零增益規則，並將重複失效的文字規則升級為機械檢查。 |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | 互動式設定各角色子代理的模型與推理 effort，寫入 `corn-stack-models.md`。 |
| [`/corn-help`](./skills/corn-help/SKILL.md) | 唯讀安裝檢查、技能與 Playbook 選用對照、提問指南與排錯參考。 |

### 範例指令

直接用自然語言描述目標、範圍與可觀測驗收條件：

```text
/corn-mode 幫 src/auth 實作 refresh token 輪換。驗收條件：過期 refresh token 的重用測試必須失敗。先不要 commit。
/corn-mode 修復 src/billing 重複 webhook 重試問題。先做最小重現，修根因與同類點，補上 Defect Guard 與 Revert Proof。
/linus-review --strict-diff HEAD~3..HEAD
/verify --test-audit tests/
/arch-audit src/
/lexicon 幫我整理分散式快取一致性與 cache stampede 防護的業界術語，並提煉成研究 prompt
```

## 元件目錄

展開下方清單可檢視所有底層 Principle 與角色化子代理。

<details>
<summary>底層 Principles 與 Subagents（預設無版本號 inherit）</summary>

| Principle | 規範 |
|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | 最終編輯後的結論須附指令輸出、退出碼或 diff。僅閱讀程式碼視為 `UNVERIFIED`。 |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | 以全新唯讀 `corn-checker` 或 Breaker 分離實作與驗證責任。 |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | 測試須符合 Two-Edit Bar，破壞外部行為必敗、內部重構維持通過，且不 mock 受測系統。 |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | 修補或重構前先追蹤根因並盤點模組邊界。 |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | 優化速度、記憶體或精簡程式碼前先取得可重現基線。 |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | 結論、符號、圖表與詞彙必須查證原始碼、現行設定或官方文件。 |
| [`/principle-first-principles`](./skills/principle-first-principles/SKILL.md) | 將假設區分為公理、慣例與未驗證看法，僅由公理推導解法。 |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | 直接執行本機 Two-Way Door，並在 One-Way Door 前附上確定性 diff 與回滾路徑確認。 |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | 拆解複雜工作前先鎖定頂層目標與邊界，進度更新採 BLUF 結論先行。 |
| [`/principle-design-around-data`](./skills/principle-design-around-data/SKILL.md) | 先調整資料結構與模組邊界，讓特例自然消失在一般路徑中，避免疊加分支或布林旗標陷阱。 |
| [`/principle-earn-every-abstraction`](./skills/principle-earn-every-abstraction/SKILL.md) | 預設拒絕新抽象、設定開關、平行路徑與晦澀寫法，除非有真實複數呼叫端或量測收益自證其值。 |
| [`/principle-preserve-external-contracts`](./skills/principle-preserve-external-contracts/SKILL.md) | 嚴守所有可觀測外部契約（公開 API、CLI 旗標、輸出與檔案格式、預設值與文件承諾），內部實作則可自由重構。 |

子代理預設使用 `inherit` 且不鎖死版本號模型名稱。執行 [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) 可依角色自訂分層，Claude Code 會寫入 `~/.claude/rules/corn-stack-models.md`，Antigravity CLI 與 Codex 則寫入 `~/.agents/corn-stack-models.md`。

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

## 儲存庫結構與修改流程

此儲存庫將可編輯來源檔與自動產生的目標套件分開管理：

| 路徑 | 用途 |
|---|---|
| [`plugin.json`](./plugin.json) | Antigravity CLI Plugin 清單與單一版本號來源。 |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | 指向 `./targets/claude` 的 Claude Code Marketplace 目錄。 |
| [`GLOSSARY.md`](./GLOSSARY.md) | Mode、Playbook、Skill 與驗證閘門的核心領域詞彙表。 |
| [`docs/adr/`](./docs/adr/) | 架構決策紀錄（[ADR 0001](./docs/adr/0001-layered-skill-boundaries.md) 至 [ADR 0005](./docs/adr/0005-zero-python-lean-core.md)）。 |
| `agents/` | 子代理來源定義（`corn-*.md`）。 |
| `skills/` | Agent Skills 來源，包含 Mode、Playbooks、獨立 Skills 與底層 Principles。 |
| `evals/` | 按需執行的文字技能配對評估案例（不打包進 `targets/`）。 |
| `targets/` | 自動產生的 Claude Code 與 Codex 套件。勿手動編輯。 |
| [`build.ps1`](./build.ps1) | 由 `agents/`、`skills/` 與 `plugin.json` 重新產生 `targets/`（支援 `-OutDir`）。 |
| [`check.ps1`](./check.ps1) | 唯讀驗證腳本，檢查清單、`openai.yaml`、分層邊界、連結、LF 換行與目標輸出一致性。 |

修改來源檔後依序執行以下步驟：

1. 編輯 `agents/`、`skills/` 或 `plugin.json`（更新版本或 Marketplace 中繼資料時同步修改 `.claude-plugin/marketplace.json`）。
2. 執行 `powershell -ExecutionPolicy Bypass -File .\build.ps1`。
3. 當能力、旗標或路由異動時，同步更新 `README.md` 與 `README.zh-TW.md`。
4. 執行 `powershell -ExecutionPolicy Bypass -File .\check.ps1` 確認輸出 `PASS` 後，將 `targets/` 與來源檔一併 commit。

## 授權

[MIT](./LICENSE)
