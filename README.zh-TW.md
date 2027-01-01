[English](README.md) | **繁體中文**

# corn-stack `v0.6.0`

`corn-stack` 是給 Antigravity CLI（`agy`）、Claude Code 與 Codex 使用的 Zero-Python 純自然語言 agent stack，包含角色化 subagent 與可重複使用的 skill。整體依嚴格單向的四層架構（`Mode -> Playbooks -> Skills -> Principles`）組織，共用專有名詞定義在 [GLOSSARY.md](./GLOSSARY.md)，公開納入標準與刻意排除邊界記錄在 [SCOPE.md](./SCOPE.md)。

## 快速開始

每台機器只選一種安裝方式，避免混用 plugin 與手動副本造成 skill 重複載入。安裝完成後重新啟動 CLI。

- **Antigravity CLI（`agy`）。** 執行 `agy plugin install https://github.com/YuMingCorn/CornStack` 安裝 [`plugin.json`](./plugin.json)。更新時先執行 `agy plugin uninstall corn-stack` 再重新安裝。安裝後執行 `/corn-stack:corn-help`、`/corn-stack:setup-corn-stack` 或 `/corn-stack:corn-mode` 確認生效。
- **Claude Code。** 在對話中註冊 [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) 並安裝 `targets/claude`：

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

更新時在 Claude Code 內依序執行 `/plugin marketplace update corn-stack-marketplace` 與 `/plugin update corn-stack@corn-stack-marketplace`，或在終端機執行 `claude plugin update --scope user`。安裝後執行 `/corn-stack:corn-help`、`/corn-stack:setup-corn-stack` 或 `/corn-stack:corn-mode` 確認生效。

- **Codex。** Clone 此 repo 並將 `targets/codex` 複製到家目錄：

```powershell
# PowerShell（Bash: mkdir -p ~/.codex/agents ~/.agents/skills && cp -R targets/codex/agents/* ~/.codex/agents/ && cp -R targets/codex/skills/* ~/.agents/skills/）
git clone https://github.com/YuMingCorn/CornStack.git; cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"; Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

更新時執行 `git pull` 後重複複製指令。安裝後執行 `$corn-help`、`$setup-corn-stack` 或 `$corn-mode` 確認生效。

<details>
<summary>Antigravity CLI 與 Claude Code 的手動安裝路徑</summary>

| CLI 工具 | 來源 | 目標路徑 | 呼叫方式 |
|---|---|---|---|
| Antigravity CLI（手動） | `agents/*`、`skills/*` | `~/.gemini/config/agents/`、`~/.agents/skills/` | `/corn-mode` |
| Claude Code（手動） | `targets/claude/agents/*`、`targets/claude/skills/*` | `~/.claude/agents/`、`~/.claude/skills/` | `/corn-mode` |

</details>

## 架構

`corn-stack` 在四層之間維持嚴格的單向依賴，讓每個獨立 skill 都能單獨使用，並由 Playbook 乾淨地串接：

```mermaid
flowchart TD
    Mode["Mode (/corn-mode)"]
    Playbooks["Playbooks (build, bugfix, triage, handoff)"]
    Skills["Standalone Skills (skills/*/SKILL.md)"]
    Principles["Leaf Principles (skills/principle-*/SKILL.md)"]
    Subagents["7 Role Subagents (agents/corn-*.md)"]

    Mode --> Playbooks
    Mode --> Skills
    Mode --> Principles
    Mode -.->|"worker.md dispatch"| Subagents
    Playbooks --> Skills
    Playbooks --> Principles
    Playbooks -.->|"inherit default"| Subagents
    Skills --> Principles
```

| 層級 | 位置 | 依賴規則 |
|---|---|---|
| **Mode** | `skills/corn-mode/SKILL.md` | 單一入口的 intent router 與 subagent 分派中心，可呼叫 Playbooks、Skills 與 Principles。 |
| **Playbooks** | `skills/corn-mode/playbooks/*.md` | 隸屬 Mode 的多階段工程流程（`build`、`bugfix`、`triage`、`handoff`），可引用 Skills 與 Principles，不可反向引用 Mode。 |
| **Skills** | `skills/<name>/SKILL.md` | 獨立專項流程，目錄下只允許選用的 `references/`，不可向上或跨 skill 互相引用（僅 `corn-help` 為唯讀導覽例外）。 |
| **Principles** | `skills/principle-*/SKILL.md` | 純葉節點工程原則，不含任何子目錄，也不可引用其他 skill。 |

整個 repo 遵循三項核心邊界：

- **Zero-Python skill 核心。** `skills/` 內不含任何 `.py` 檔或內建執行腳本，技能直接運用本機 shell、`git`、Mermaid 與目標專案既有的工具。repo 根目錄的 `build.ps1` 與 `check.ps1` 則維持確定性的 PowerShell 維護腳本。
- **明確呼叫與角色隔離。** 所有 skill 皆設為 `disable-model-invocation: true`（Codex 亦設 `allow_implicit_invocation: false`），不會在一般對話中自動觸發。跨層路由依 [`skills/corn-mode/references/harness-adapter.md`](./skills/corn-mode/references/harness-adapter.md) 直接讀取目標檔（禁止透過 `Skill` tool 互呼），7 個 `corn-*` subagent 落實唯讀與寫入隔離、Non-Forked Fresh Context 及無版本號的 `inherit`。
- **單一實作依據。** 修改來源一律在 `agents/`、`skills/` 與 `plugin.json`，由 `build.ps1` 產生 `targets/claude` 與 `targets/codex`，並以 `check.ps1`（含 `-SelfTest`、`-CheckLocalPlugin` 與 `.github/workflows/check.yml`）驗證分層邊界、目標包連結、體積 Ratchet、YAML 安全、`evals/` 覆蓋與 manifest 一致性。

## 路由與使用範例

多數工程任務從 [`/corn-mode`](./skills/corn-mode/SKILL.md) 開始（plugin 版為 `/corn-stack:corn-mode`，Codex 為 `$corn-mode`）。它依 [`worker.md`](./skills/corn-mode/worker.md) 分派 subagent，直接執行可逆的本機 Two-Way Door，遇到 One-Way Door（`git push`、任何 PR、protected branch merge、破壞性刪除與覆寫外部設定）則附上確定性 diff 與 rollback 路徑暫停確認。

[`/lexicon`](./skills/lexicon/SKILL.md) 與 [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) 與 `corn-mode` 保持分離，可單獨用於領域探索與學習。

### Playbooks

四個 Playbooks 位於 `skills/corn-mode/playbooks/`，統一由 `/corn-mode` 路由呼叫：

| Playbook | 範圍與常用選項 |
|---|---|
| [`build`](./skills/corn-mode/playbooks/build.md) | 端對端功能開發，包含指標式平行探索、4 行 Throughput Checkpoint、Canary Batch 預檢、設計檢核、非 fork 獨立驗證與條件式 Explain-Back Gate。 |
| [`bugfix`](./skills/corn-mode/playbooks/bugfix.md) | 最小 repro、root cause 修復、Sibling Audit、Defect Guard、精準 Revert Proof 與全新非 fork 驗證。支援 `--guard-only` 與 `--from-history`。 |
| [`triage`](./skills/corn-mode/playbooks/triage.md) | 將混合的 bug、feature 與改善項目拆成獨立 Work Item，以平行唯讀查證並採逐項重置上下文依序交付。支援 `--plan-only` 與 `--stop-on-fail`。 |
| [`handoff`](./skills/corn-mode/playbooks/handoff.md) | 套用 5 選 1 Phase-Boundary Hygiene 決策樹、輸出遮蔽機密的 OS 暫存跨環境交接檔、落實續跑反重做紀律，並在確認後清理 branch 或 worktree。 |

### 獨立 Skills

只需要單一專項流程、不想啟動完整 `/corn-mode` 流程時，直接呼叫對應 skill：

| Skill | 功能 |
|---|---|
| [`/verify`](./skills/verify/SKILL.md) | Release gate，涵蓋 Pre-Ship Parity、靜態 test-slop 稽核（`--test-audit`）、支援平行隔離 Breaker 的 zero-trust 黑箱對抗 QA（`--adversarial`）與 Scripted Dogfooding（`--dogfood`），輸出 `APPROVED` 或 `REJECTED`。 |
| [`/linus-review`](./skills/linus-review/SKILL.md) | 嚴格唯讀的第一性原理程式碼、diff、PR 與設計審查（`--design-only`、`--strict-diff`），大型或含規格 PR 採雙軸平行審查與 5 級 Blast-Radius 證據階梯，附 reachability proof 與單一 Review Verdict。 |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | 跨語言架構健檢（Phase 3 結束前僅唯讀 S1 至 S6）、`git log` hotspot 排序、邊界 migration 計畫，以及核准後的 S7 重構與 S8 CI guardrails。 |
| [`/structural-guard`](./skills/structural-guard/SKILL.md) | Tool-adaptive Rule Ratchet，優先採用 repo 原生 linter，必要時改用 `ast-grep`，並強制配對 `valid` 與 `invalid` 測試及單向 `ignores:` baseline。 |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | 以 Static Grounding 產出 Mermaid 圖表（`arch`、`deps`、`flow`、`seq`、`erd`、`state`、`class`、`suite`），支援本機 CLI 選用輸出 `--render svg|png` 與 Independent Visual Check。 |
| [`/doc-write`](./skills/doc-write/SKILL.md) | 查證原始碼撰寫文件、README、RFC、PR 說明與 commit message，套用 Diataxis 結構與 unslop 規則，支援 `--drift-audit`、`--unslop-only` 與 `--review-only`。 |
| [`/lexicon`](./skills/lexicon/SKILL.md) | 唯讀領域術語對照、問題架構與 prompt 改寫工具，查證業界專有名詞、Phrasing Bridge 與 cognitive lenses，產出精簡的工程、學習或研究 prompt 與草稿強化。 |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | 由使用者主導的 point-to-line-to-plane 程式碼或技術主題探索，同步維護 Living Concept Doc 與 `GLOSSARY.md`（`--doc`、`--no-write`）。 |
| [`/forge`](./skills/forge/SKILL.md) | 先量測 baseline 再執行 `speed`、`memory`、`prune`、`props`、`prove` 或 `all` 工程最佳化。 |
| [`/reflect`](./skills/reflect/SKILL.md) | 唯讀經驗整理流程，優先機械化升級、套用 `SCOPE.md` 排除邊界，並對 `evals/` 執行盲測位置交換 A/B Context-File Ablation 記錄於 `evals/SCORECARD.md`。 |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | 互動式設定各角色 subagent 的 model 與 reasoning effort，寫入 `corn-stack-models.md`。 |
| [`/corn-help`](./skills/corn-help/SKILL.md) | 唯讀安裝檢查、skill 與 Playbook 選用對照、提問指南與排錯參考。 |

### 範例指令

直接用自然語言描述目標、範圍與可觀測驗收條件：

```text
/corn-mode 為 src/auth 實作 refresh token rotation。驗收條件：過期 refresh token 的重用測試必須失敗。先不要 commit。
/corn-mode 修復 src/billing 重複 webhook 重試問題。先做最小 repro，修 root cause 與同類問題，補上 Defect Guard 與 Revert Proof。
/linus-review --strict-diff HEAD~3..HEAD
/verify --test-audit tests/
/arch-audit src/
/lexicon 幫我整理分散式快取一致性與 cache stampede 防護的業界術語，並提煉成研究 prompt
```

## 元件目錄

展開下方清單可檢視所有底層 Principle 與角色化 subagent。

<details>
<summary>底層 Principles 與 Subagents（預設無版本號 inherit）</summary>

| Principle | 規範 |
|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | 最終編輯後的結論須附指令輸出、exit code 或 diff。僅閱讀程式碼視為 `UNVERIFIED`。 |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | 以全新唯讀 `corn-checker` 或 Breaker 分離實作與驗證責任。 |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | 測試須通過 Two-Edit Bar，破壞外部行為必敗、內部重構維持通過，且不 mock SUT。 |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | 修補或重構前先追出 root cause 並釐清模組邊界。 |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | 最佳化速度、記憶體或精簡程式碼前，先建立可重現的 baseline。 |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | 結論、符號、圖表與詞彙必須查證原始碼、現行設定或官方文件。 |
| [`/principle-first-principles`](./skills/principle-first-principles/SKILL.md) | 將假設區分為公理、慣例與未驗證看法，僅由公理推導解法。 |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | 直接執行本機 Two-Way Door，遇到 One-Way Door 先附上確定性 diff 與 rollback 路徑確認。 |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | 拆解複雜工作前先鎖定頂層目標與邊界，進度更新採 BLUF 結論先行。 |
| [`/principle-design-around-data`](./skills/principle-design-around-data/SKILL.md) | 先調整資料結構與模組邊界，讓特例自然消失在一般路徑中，避免疊加分支或 boolean flag 陷阱。 |
| [`/principle-earn-every-abstraction`](./skills/principle-earn-every-abstraction/SKILL.md) | 預設拒絕新抽象、設定開關、平行路徑與晦澀寫法，除非有多個實際呼叫端或實測效益支持。 |
| [`/principle-preserve-external-contracts`](./skills/principle-preserve-external-contracts/SKILL.md) | 保護所有可觀測的 External Contract（公開 API、CLI flag、輸出與檔案格式、預設值與文件承諾），內部實作則可自由重構。 |

Subagent 預設使用 `inherit`，不寫死含版本號的 model slug。執行 [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) 可依角色自訂分層，Claude Code 會寫入 `~/.claude/rules/corn-stack-models.md`，Antigravity CLI 與 Codex 則寫入 `~/.agents/corn-stack-models.md`。

| Agent | 職責 |
|---|---|
| [`corn-explore`](./agents/corn-explore.md) | 已知目標的本機唯讀查找（回傳 `path:line`）。 |
| [`corn-search`](./agents/corn-search.md) | 跨檔案唯讀搜尋，負責追蹤呼叫路徑與找出 root cause。 |
| [`corn-web-research`](./agents/corn-web-research.md) | 查詢官方一手文件與規格並附網址與日期。 |
| [`corn-audit`](./agents/corn-audit.md) | 依明確清單檢查多份檔案，僅回報不符合規則的項目。 |
| [`corn-worker`](./agents/corn-worker.md) | 搭配自動化檢查執行批次重複編輯，不撰寫程式邏輯。 |
| [`corn-builder`](./agents/corn-builder.md) | 依 brief 實作程式碼與檔案變更。 |
| [`corn-checker`](./agents/corn-checker.md) | 全新唯讀驗證者，回報 `PASS` 或 `FAIL`。 |

</details>

## Repo 結構與開發流程

此 repo 將可編輯的來源檔與自動產生的目標輸出分開管理：

| 路徑 | 用途 |
|---|---|
| [`plugin.json`](./plugin.json) | Antigravity CLI plugin manifest 與版本號單一來源。 |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Claude Code marketplace 清單，指向 `./targets/claude`。 |
| [`GLOSSARY.md`](./GLOSSARY.md) | Mode、Playbook、Skill 與驗證機制的共用專有名詞表。 |
| [`SCOPE.md`](./SCOPE.md) | 公開版納入標準（Intake Bar）與刻意排除邊界（Explicit Negative Scope）。 |
| `agents/` | Subagent 來源定義（`corn-*.md`）。 |
| `skills/` | Agent Skills 來源，包含 Mode、Playbooks、獨立 Skills 與底層 Principles。 |
| `evals/` | 100% 覆蓋 skill 與 playbook 的 paired eval 測試案例與 [`SCORECARD.md`](./evals/SCORECARD.md)（不打包進 `targets/`）。 |
| `targets/` | 自動產生的 Claude Code 與 Codex 輸出。勿手動編輯。 |
| [`build.ps1`](./build.ps1) | 跨平台 PowerShell 建置腳本，由 `agents/`、`skills/` 與 `plugin.json` 產生 `targets/`（支援 `-OutDir` 與 `-Quiet`）。 |
| [`check.ps1`](./check.ps1) | 跨平台唯讀架構健檢腳本（`-SelfTest` 驗證負向 RED -> CAUGHT 攔截；`-CheckLocalPlugin` 比對本機已安裝 plugin 同步狀態；CI 位於 [`.github/workflows/check.yml`](./.github/workflows/check.yml)）。 |

修改來源檔後依序執行以下步驟：

1. 編輯 `agents/`、`skills/` 或 `plugin.json`（更新版本或 marketplace metadata 時同步修改 `.claude-plugin/marketplace.json`）。
2. 執行 `powershell -ExecutionPolicy Bypass -File .\build.ps1`。
3. 功能、flag 或路由變動時，同步更新 `README.md` 與 `README.zh-TW.md`。
4. 執行 `powershell -ExecutionPolicy Bypass -File .\check.ps1`（改動驗證規則時加跑 `-SelfTest`）確認輸出 `PASS` 後，將 `targets/` 與來源檔一併 commit。

## 授權

[MIT](./LICENSE)
