[English](README.md) | **繁體中文**

# corn-stack `v0.5.0`

`corn-stack` 為 Antigravity CLI（`agy`）、Claude Code 與 Codex 提供 7 個 subagent 與 28 個 skill。技能依單向四層架構組織：Mode、Playbooks、Skills、Principles（詞彙定義見 [GLOSSARY.md](GLOSSARY.md) 與 `docs/adr/`）。

只修改 `agents/` 與 `skills/` 中的來源檔。執行 [`build.ps1`](./build.ps1) 會產生 `targets/` 下的 Claude Code 與 Codex 版本。

## 快速開始

依你使用的 CLI 工具選擇下列其中一種方式。每台機器只安裝一種方式，同時安裝 Plugin 與手動副本會造成 skill 重複載入。安裝或更新完成後重新啟動 CLI。

### Antigravity CLI（`agy`）

安裝 [`plugin.json`](./plugin.json) 封裝包：

```powershell
agy plugin install https://github.com/YuMingCorn/CornStack
```

更新至最新版本：

```powershell
agy plugin uninstall corn-stack
agy plugin install https://github.com/YuMingCorn/CornStack
```

執行 `agy plugin list` 確認安裝狀態，接著即可使用：

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode 幫我完整驗證 src/auth 的改動再發佈
/corn-stack:dogfood 為這個專案建立含幾何量測、時間窗與真實量級懸崖探針的 verify-<app> 實機驗證技能並實跑證明
```

### Claude Code

在 Claude Code 對話中註冊 [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) 並安裝 `targets/claude` 封裝包：

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

在 Claude Code 對話中更新至最新版本：

```text
/plugin marketplace update corn-stack-marketplace
/plugin update corn-stack@corn-stack-marketplace
```

也可在終端機執行 `claude plugin update --scope user` 更新。完成後即可使用：

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode 幫我完整驗證 src/auth 的改動再發佈
/corn-stack:dogfood 為這個專案建立含幾何量測、時間窗與真實量級懸崖探針的 verify-<app> 實機驗證技能並實跑證明
```

### Codex

複製本 repo 並將預編譯的 `targets/codex` 檔案複製到家目錄。

Windows（PowerShell）：

```powershell
git clone https://github.com/YuMingCorn/CornStack.git
cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"
Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

macOS 與 Linux（Bash）：

```bash
git clone https://github.com/YuMingCorn/CornStack.git
cd CornStack
mkdir -p ~/.codex/agents ~/.agents/skills
cp -R targets/codex/agents/* ~/.codex/agents/
cp -R targets/codex/skills/* ~/.agents/skills/
```

更新 Codex 版本時，在本機 repo 目錄執行 `git pull` 後重新執行上述複製指令即可。完成後即可使用：

```text
$setup-corn-stack
$corn-mode 幫我完整驗證 src/auth 的改動再發佈
```

<details>
<summary>Antigravity CLI 與 Claude Code 的手動獨立安裝方式</summary>

如果不使用 Plugin 安裝，複製 repo 後依下表複製檔案：

| 工具 | 來源 | 目標路徑 |
|---|---|---|
| Antigravity CLI（手動） | `agents/*`、`skills/*` | `~/.gemini/config/agents/`、`~/.agents/skills/` |
| Claude Code（手動） | `targets/claude/agents/*`、`targets/claude/skills/*` | `~/.claude/agents/`、`~/.claude/skills/` |

手動安裝的更新方式為執行 `git pull` 後重新複製。獨立安裝呼叫方式為 `/corn-mode`，不含 `corn-stack:` 前綴。

</details>

## Playbook 與路由規則

直接輸入 [`/corn-stack:corn-mode`](./skills/corn-mode/SKILL.md)（獨立安裝為 `/corn-mode`，Codex 為 `$corn-mode`）並用自然語言描述需求即可。所有參數皆為選填。零參數呼叫會觸發自動偵測或簡短互動引導。面對非瑣碎任務時，`/corn-stack:corn-mode` 預設採協調者優先模式：主對話專注規劃、注入 [`worker.md`](./skills/corn-mode/worker.md) 派發子代理、審查 diff 與證據並彙整摘要，避免大量原始輸出污染主上下文；當你要求端到端或無人值守執行時，會在可逆的 Two-Way Door 本機步驟自動推進，僅於 One-Way Door 關卡（`git push`、開啟或更新任何 PR 含 Draft PR、合併受保護分支、發版標籤、破壞性刪除或覆寫外部設定）暫停確認。

| 任務類型 | 路由目標 | 產出 |
|---|---|---|
| 將反覆踩坑轉成檢查或原則、執行 A/B Context-File Ablation 清除零增益 Sediment，或將反覆無效文字升級為機械檢查 | [`/reflect`](./skills/reflect/SKILL.md) | 脫敏提案與消融判定（`LIFT` / `SEDIMENT` / `ESCALATE`，預設唯讀） |
| 透過互動選項（保留推薦預設 `small`、`medium`、`large` 或自訂）設定 7 個子代理的模型與推理 effort | [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | 使用者層級模型與 effort 設定檔（`corn-stack-models.md`） |
| 分析底層原理或檢驗設計前提 | [`/first-principle`](./skills/first-principle/SKILL.md) | 公理清單、重建解法與風險對照 |
| 靜態稽核測試集是否 mock 灌水或永真斷言 | [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | 掃描報告、雙改條件分類與重寫清單 |
| 完整程式碼驗證與黑箱對抗壓測 | [`playbooks/verify.md`](./skills/corn-mode/playbooks/verify.md)、[`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) 與 [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | 實測證據紀錄與二元裁決（`APPROVED` 或 `REJECTED`） |
| 建立、執行或維護專案常駐實機 Scripted Dogfooding 驗證（Silent Degradation、時間窗、幾何量測＋截圖、跨層狀態鏈、Scale Cliffs） | [`/dogfood`](./skills/dogfood/SKILL.md) | 專案本地 `verify-<app>/` 技能＋Feature Map＋常駐腳本、實機裁決（`PASS` / `DEGRADED` / `BLOCKED`）與維護分類（`CLEAN` / `CHANGED` / `BLOCKED`） |
| 語言無關靜態程式碼架構健檢、熱點分析、邊界設計與 CI 守護 | [`playbooks/arch-audit.md`](./skills/corn-mode/playbooks/arch-audit.md) 與 [`/arch-audit`](./skills/arch-audit/SKILL.md) | 唯讀 S1 至 S5 診斷、熱點排序、S6 遷移計畫與可選 S7 至 S8 安全重構 |
| 導入或演進 `ast-grep` 結構規則、YAML Meta-Rule、配對測試、Ratchet 基線與 `AGENTS.md` Rule Ratchet | [`/ast-grep-guard`](./skills/ast-grep-guard/SKILL.md) | `sgconfig.yml`、`rules/{meta,portable,project}/`、配對 `rule-tests/`、實跑驗證的 `ast-grep test` + `scan`、本機檢查整合與精簡 `AGENTS.md` 指引 |
| 稽核 LLM Agent Harness（KV 快取前綴穩定度、冷前綴與常駐規則 Token 成本、Prompt／子代理引導一致性與評分器／Eval 增益失真） | [`/harness-audit`](./skills/harness-audit/SKILL.md) | 唯讀 Phase 1 至 4 診斷、冷啟動 Turn-1 `(system + context_files + tools)` 指標、`[F1..F6]` 盤點表、Eval 增益異常與可選 Phase 5 守護檢查 |
| 合併前以白話重述複雜或繞彎改動的資料流、不變量、取捨與脆弱點，暴露 Comprehension Debt | [`/explain-back`](./skills/explain-back/SKILL.md) | 唯讀五段式白話重述（附 `path:line`）與二元裁決（`CLEAR` 或 `GAPS FOUND`） |
| 高費用、高耗時或大規模批次任務放量前先跑 2–3 筆代表性 Canary Batch 小樣與預覽 | [`/canary-pilot`](./skills/canary-pilot/SKILL.md) | 單頁檢視預覽、全量成本／時間預估、強制 HITL 簽核與附熔斷器的 Bounded Fan-Out |
| 透過視覺化架構圖、依賴圖、流程圖、時序圖、ERD、狀態機或類別圖理解程式碼與設計 | [`/create-diagram`](./skills/create-diagram/SKILL.md) | 自適應多 Subagent 靜態盤點（亦支援概念/提案圖）、無損 SVG 與 4K PNG、防迷失離線 HTML Diagram Viewer（焦點隔離、下鑽、篩選、導覽）、Markdown Diagram Guide、Mermaid 一等公民類型與獨立視覺複核 |
| 查證陌生領域專有名詞並產出深入研究或需求 Prompt | [`/lexicon`](./skills/lexicon/SKILL.md) | 經查證的機制級詞彙地圖、掛鉤詞彙的方向提問與去模板化的深入研究或需求 Prompt |
| 由使用者主導從點→線→面擴展理解並同步維護活文件 | [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | 查證來源的回答、動態 Concept Map 與 Knowledge Frontier、Living Concept Doc（`docs/drill/<topic>.md`）與即時 `GLOSSARY.md` 同步 |
| 撰寫、重構或精簡技術文件、README、RFC、PR 說明與 commit 訊息 | [`/doc-write`](./skills/doc-write/SKILL.md) | 查證原始碼、去除 AI 套話並套用 Diataxis 模式或場景化 README 架構藍圖的文件 |
| 批次整理、定契並逐項執行多個 Bug、Feature 或改善項目 | [`/triage`](./skills/triage/SKILL.md) | 依相依排序的 Batch Plan、各類型 Work Item 契約、Sibling Audit、Gate check 與逐項驗證報告 |
| 實作明確範圍的功能 | [`playbooks/build.md`](./skills/corn-mode/playbooks/build.md) | 計畫、程式碼、測試與獨立檢查結果 |
| 重現並修復程式錯誤 | [`playbooks/bugfix.md`](./skills/corn-mode/playbooks/bugfix.md) | 失敗重現、根因修正與通過驗證的回歸測試 |
| 修好當前或過往錯誤、加上確定性 Defect Guard 並執行 Revert Proof 驗證紅燈後再恢復 | [`/fix-and-guard`](./skills/fix-and-guard/SKILL.md) | 根因修復、可執行 Defect Guard、暫撤行為片段後的原始紅燈 Revert Proof，以及恢復後的綠燈驗證 |
| 跨對話暫停、接續、回報進度與清理已合併分支或 worktree | [`playbooks/handoff.md`](./skills/corn-mode/playbooks/handoff.md) | 依即時 VCS／PR／CI 狀態整理的四段式進度帳本、寫入重疊警示與單一步驟接續指令 |
| 效能優化、降低記憶體、精簡程式碼、性質測試或形式證明 | [`/forge`](./skills/forge/SKILL.md) | 基線與修改後的實測數據與驗證 diff |

### 指令範例

直接用自然語言描述需求即可。在 Codex 中將 `/corn-stack:` 改為 `$`：

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode 幫我完整驗證 src/auth 的改動再發佈
/corn-stack:dogfood 為這個專案建立含幾何量測、時間窗與真實量級懸崖探針的 verify-<app> 實機驗證技能並實跑證明
/corn-stack:corn-mode 檢查 tests/ 裡面有沒有假綠或 mock 灌水測試
/corn-stack:corn-mode 幫我做 src/ 的架構健檢與熱點分析
/corn-stack:ast-grep-guard 為這個專案導入 ast-grep、建立 YAML Meta-Rule、從 git 歷史提煉邊界規則與配對測試並補進 AGENTS.md
/corn-stack:harness-audit 稽核這個 Agent 專案的 KV 快取前綴穩定度、工具 schema 膨脹與基準測試評分器失真
/corn-stack:explain-back 用白話重述這次重試佇列改動的資料流與核心不變量，並標出潛在脆弱點
/corn-stack:canary-pilot --plan-only 先挑 3 份具代表性的舊設定檔跑小樣預覽，確認無誤再批次遷移全部 85 份
/corn-stack:corn-mode 畫一張 src/runtime 的時序圖
/corn-stack:lexicon 我想讓系統在快塞爆前先拒絕不重要的請求，不要整台掛掉
/corn-stack:drill-with-docs 為什麼這個 worker 用 channel 而不是 queue？
/corn-stack:doc-write 依 CLI 專案情境重寫 README.md 並去除 AI 味
/corn-stack:doc-write --drift-audit 比對 docs/ 與現行程式碼和最新 ADR，找出矛盾與過時檔案
/corn-stack:triage --plan-only 修掉空設定檔崩潰、新增 --format json 旗標，並整合重複的路徑正規化函式
/corn-stack:corn-mode 回報上次進度總結，並檢查哪些已合併分支與 worktree 可以清理
/corn-stack:corn-mode 從第一性原理分析快取失效發生競態條件的原因
/corn-stack:corn-mode 修一下 Windows 下標準輸入為空時 CLI 會卡住的 bug
/corn-stack:fix-and-guard 修好設定檔漏鍵錯誤、加一道自動檢查，先暫時拿掉修復證明真的會報錯再恢復
/corn-stack:corn-mode 幫匯出器加上 dry-run 差異預覽功能
/corn-stack:corn-mode 幫我精簡 src/parser 的多餘程式碼但不能破壞行為
```

## 執行規範

`/corn-stack:corn-mode` 與 [`worker.md`](./skills/corn-mode/worker.md) 強制執行九項規範，並封裝為 9 個可複用的 `principle-*` skill：

1. 所有通過、修復或加速結論都必須附指令輸出、退出碼或 diff。僅閱讀程式碼視為 `UNVERIFIED`。
2. 實作與驗證分離。修改程式碼或撰寫圖表規格的 agent 不得自行核准，必須派發全新的 `corn-checker` 或 Breaker 子代理檢查。
3. 進行優化或重構前先取得可重現的量測基線，改完後以相同方式重測。
4. 追蹤錯誤至狀態第一次偏離預期的位置並先盤點邊界，再做最小幅度修正。
5. 測試必須滿足雙改條件：破壞外部行為時測試失敗，僅重構內部實作時測試維持通過。
6. 結論、符號、圖表與領域詞彙必須查證原始碼、現行設定或一手文件，不憑記憶推論。
7. 撰寫或審查系統 Prompt、子代理指令與工具說明時依任務規模調整引導，不把專案特定路徑或重複樣板塞進共用前綴。
8. 可逆的本機 Two-Way Door 操作直接執行；面對 One-Way Door（`git push`、開啟或更新任何 PR 含 Draft PR、合併受保護分支、刪除資料、對外發訊或覆寫外部設定）必須附確定性 diff 與補償／回滾路徑並取得確認。
9. 複雜任務動手前先由上而下鎖定頂層目標、原則與邊界再拆解，進度與結案報告採 BLUF 結論先行（結論 -> 已做、剩餘、下一步）。

## Skills

全部 28 個 skill 均為手動觸發。每份來源 `SKILL.md` 皆設有 `disable-model-invocation: true` 並在描述中寫明 `"Use only when ..."`。Codex 版本另附 `agents/openai.yaml`。

呼叫方式為在 Antigravity 或 Claude Code Plugin 安裝輸入 `/corn-stack:<名稱>`，獨立安裝輸入 `/名稱`，在 Codex 輸入 `$名稱`。四層架構嚴格限制依賴只能單向向下，由 Mode（`/corn-mode`）指向 Playbooks（5 個 playbook，位於 `skills/corn-mode/playbooks/*.md`），再指向 Skills（18 個獨立 skill），最後指向 Principles（9 個可複用原則）。標準 Skill 與 Principle 皆不可反向依賴 `/corn-mode`，也不得橫向依賴同層 Skill。

<details>
<summary>全部 28 個 skill（依四層架構分組）</summary>

### Mode（1）

| Skill | 支援工具 | 功能 |
|---|---|---|
| [`/corn-mode`](./skills/corn-mode/SKILL.md) | Antigravity CLI、Claude Code、Codex | 統一入口路由器（Plugin 模式為 `/corn-stack:corn-mode`），管理 `playbooks/`（`build`、`bugfix`、`verify`、`arch-audit`、`handoff`），落實協調者優先派工與無人值守關卡，並協調各 Skill、Principle 與子代理。 |

### Skills（18）

| Skill | 支援工具 | 功能 |
|---|---|---|
| [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Antigravity CLI、Claude Code、Codex | 語言無關零信任 QA 關卡，涵蓋對抗探針測試、零錯誤觸發 Hell-Mode 第二輪與上限 2 輪的可選回歸防禦閉環，輸出二元 `APPROVED` 或 `REJECTED`。 |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | Antigravity CLI、Claude Code、Codex | 語言無關架構健檢（S1 至 S8），涵蓋自然語言路由、確定性 Hotspot 評分、統一信心等級、S5 顯式型別逃生門與壓制債務清查、ADR 觸發規則、Ratchet 基線、限期 Waiver 與治理節奏分類。內建零依賴 [`git_hotspots.py`](./skills/arch-audit/scripts/git_hotspots.py)（支援 `--exclude`、`--boundary-map`、`--since-ref`、`--git-timeout`、跨 commit 改名合併、未截斷總數、`--strict-compare`、`--fail-on-regression` 與嚴格參數與基線驗證），無 Python 時降級原生 `git log`。 |
| [`/ast-grep-guard`](./skills/ast-grep-guard/SKILL.md) | Antigravity CLI、Claude Code、Codex | 跨語言 `ast-grep` 導入與 **Rule Ratchet** skill（依 `sgconfig.yml` 自動切換 Bootstrap 與 Evolve 模式）。初始化 `sgconfig.yml`、`rules/{meta,portable,project}/` 與 `rule-tests/`，以原生 YAML **Meta-Rule** 強制 `message` 具原因與出處、`ignores:` 必附 `# Reason:`、阻斷規則明寫 `severity: error` 並在本地 CLI 實地檢查 AST（見 [`meta-rules-and-ast.md`](./skills/ast-grep-guard/references/meta-rules-and-ast.md)），結合專案分層與 git 歷史提煉零誤報規則、以 **Ratchet** 基線凍結存量（改動業務碼與敏感 CI 前先確認）、接入統一檢查指令並在 `AGENTS.md` 補充精簡 **Rule Ratchet** 指引（見 [`rule-discovery-and-integration.md`](./skills/ast-grep-guard/references/rule-discovery-and-integration.md)）。 |
| [`/canary-pilot`](./skills/canary-pilot/SKILL.md) | Antigravity CLI、Claude Code、Codex | 高費用、高耗時或大規模批次任務（媒體生成、批次評測、多檔遷移、批次轉換）的 **Canary Batch** 先導閘門：挑選 2–3 筆具代表性樣本（一般／困難邊界／變體）於隔離路徑執行並產出單頁檢視預覽與全量預估，強制經 HITL 簽核後才進行附熔斷器的 Bounded Fan-Out（支援 `--plan-only`）。 |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | Antigravity CLI、Claude Code、Codex | 統一軟體工程繪圖入口，涵蓋原生視覺類型（`arch`、`deps`、`flow`、`seq`、`suite`）與 Mermaid 一等公民類型（`erd`、`state`、`class`、`mermaid`），同時支援程式碼唯讀靜態盤點（`corn-explore`、並行 `corn-search`、`--type deps` 與大型 Suite 渲染前 `corn-audit`、相對路徑 `path:line` 與 `--strict` 隱私／徽章與連線幾何／`--repo-root` 錨點檢查）與無程式碼概念/提案圖。透過 [`render_diagram.py`](./skills/create-diagram/scripts/render_diagram.py) 產出統一 LF 換行的亮暗色無損 SVG、4K PNG、離線 HTML Diagram Viewer（鄰域依賴 Focus Mode、跨分頁 `drilldown` 與麵包屑、線型與分區篩選、Guided Tour、Fan-in 與 Fan-out、自動循環依賴偵測、強化 JSON 跳脫與 `vscode://` URL 編碼）、Markdown Diagram Guide、可版本控管的 spec 持久化（`--save-spec`）與唯讀 HTML 驗證（`--verify-html`），搭配 [`diagram-types.md`](./skills/create-diagram/references/diagram-types.md) 設計指南，並由全新 `corn-checker` 依 [`review-checklist.md`](./skills/create-diagram/references/review-checklist.md) 獨立複核。 |
| [`/doc-write`](./skills/doc-write/SKILL.md) | Antigravity CLI、Claude Code、Codex | 依原始碼事實撰寫、重寫或精簡技術文件、README、RFC、PR 說明與 commit 訊息，並支援 `--drift-audit` 比對程式碼與最新 ADR 以盤點文件矛盾與過時檔案。結合 Diataxis 模式分流、簡明句構規則、AI 套話清除清單（[`unslop-rules.md`](./skills/doc-write/references/unslop-rules.md)）與 6 種專案情境的 README 架構藍圖（[`readme-blueprints.md`](./skills/doc-write/references/readme-blueprints.md)）。 |
| [`/dogfood`](./skills/dogfood/SKILL.md) | Antigravity CLI、Claude Code、Codex | 建立（`--init`）、實機執行（`--run`）並定期維護（`--maintain`）專案本地 **Scripted Dogfooding** 驗證技能（`<project-skills>/verify-<app>/`），整合使用者視角 **Feature Map**、可執行常駐腳本與五大 **Silent Degradation** 盲區探針（**User-Intent Oracle**、時間窗等待／TTL、程式化幾何量測＋全新 `corn-checker` 視覺檢核、跨層狀態陷阱鏈、真實 **Scale Cliffs**），詳見 [`blind-spot-matrix.md`](./skills/dogfood/references/blind-spot-matrix.md)、[`bootstrap-template.md`](./skills/dogfood/references/bootstrap-template.md) 與 [`maintain-and-run.md`](./skills/dogfood/references/maintain-and-run.md)，全程嚴守零產品碼修改紅線。 |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | Antigravity CLI、Claude Code、Codex | 使用者主導的「點→線→面」由下而上探索與活文件建構（與由上而下收斂訪談互為對偶）。透過 `corn-explore`、`corn-search` 或 `corn-web-research` 查證事實、即時糾正錯誤前提、持續更新 **Concept Map** 與 **Knowledge Frontier**，支援 `--doc` 跨對話接續模式與 `--no-write` 唯讀模式，並依 [`doc-template.md`](./skills/drill-with-docs/references/doc-template.md) 同步維護 **Living Concept Doc** 與 `GLOSSARY.md`。 |
| [`/explain-back`](./skills/explain-back/SKILL.md) | Antigravity CLI、Claude Code、Codex | 針對複雜或繞彎改動的嚴格唯讀合併前 **Explain-Back Gate**：禁用術語堆砌，以白話搭配 `path:line` 重述資料流、核心不變量、設計取捨、邊界案例與無法順暢解釋的脆弱點，輸出 `CLEAR` 或 `GAPS FOUND` 以暴露 **Comprehension Debt**。 |
| [`/first-principle`](./skills/first-principle/SKILL.md) | Antigravity CLI、Claude Code、Codex | 將假設分類為公理、慣例與未驗證看法，再僅由公理推導解法。 |
| [`/fix-and-guard`](./skills/fix-and-guard/SKILL.md) | Antigravity CLI、Claude Code、Codex | 落實三步錯誤閉環（支援當前錯誤、`--guard-only` 或 `--from-history` 過往錯誤）：修好根因與 Sibling Audit 同類點、加上最早可執行的確定性 Defect Guard（無法機械化時誠實回報 `UNVERIFIED / NO MECHANICAL GUARD`）、以單點行為片段暫撤或隔離 worktree 執行 Revert Proof 並排除假紅假綠，最後乾淨恢復並確認 `GREEN`。 |
| [`/forge`](./skills/forge/SKILL.md) | Antigravity CLI、Claude Code、Codex | 依據量測基線執行 `speed`、`memory`、`prune`、`props`、`prove` 或 `all` 工程任務。 |
| [`/harness-audit`](./skills/harness-audit/SKILL.md) | Antigravity CLI、Claude Code、Codex | 針對 LLM Agent Harness 執行期邊界（程式碼、推論引擎、Prompt／工具、常駐規則檔與評分器之間）的唯讀稽核手冊（預設止於 Phase 4），涵蓋跨工作區 Turn-1 KV 快取前綴比對、冷前綴 `(system + context_files + active_tools)` Token 成本、內建 Prompt／子代理 `[F1..F6]` 一致性、真實資料集離線評分器掃描、Eval 增益／消融異常與可選 Phase 5 確定性守護檢查，與 `/arch-audit` 的靜態程式碼架構健檢互補。 |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Antigravity CLI、Claude Code、Codex | 預設查證的兩段式領域轉譯器（唯讀）。先攤開 6 至 15 個通過 Search-Hit Test 的機制級分群詞彙，再以掛鉤詞彙的方向提問收斂，最後產出去模板化的深入研究或需求 Prompt。 |
| [`/reflect`](./skills/reflect/SKILL.md) | Antigravity CLI、Claude Code、Codex | 唯讀經驗沉澱迴圈，依嚴格門檻（`>= 2` 次或高代價錯誤）將開發摩擦轉成脫敏提案，透過 A/B **Context-File Ablation** 對照 `evals/` 清除零增益 **Sediment**，並將反覆無效的文字規則強制升級為 Tier-1 機械執行（**Defect Guard**），僅於 `corn-stack` 內且經核准才寫入。 |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | Antigravity CLI、Claude Code、Codex | 偵測當前環境可用模型、層級與 effort 等級，並以互動選項提供推薦預設（`small`、`medium`、`large`）或依群組與單一角色自訂模型與 effort。寫入含 `# defaults: 1` 版號的 `~/.claude/rules/corn-stack-models.md` 或 `~/.agents/corn-stack-models.md`，不支援獨立 effort 或已內嵌於模型名稱時省略 `effort=`。 |
| [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Antigravity CLI、Claude Code、Codex | 執行 [`audit_test_slop.py`](./skills/test-slop-audit/scripts/audit_test_slop.py) 靜態掃描測試集，並依 [`slop-test-audit.md`](./skills/test-slop-audit/references/slop-test-audit.md) 的雙改條件分類違規。空測試目錄回傳 `UNVERIFIED`，支援別名 Python mock、吞例外、JS/TS 區塊註解略過與變數永真與空 `catch`，並標記 Go 與 Rust 的部分正則覆蓋。 |
| [`/triage`](./skills/triage/SKILL.md) | Antigravity CLI、Claude Code、Codex | 將零散的 Bug、Feature 與改善清單拆解為依相依排序的 Work Item，並依 [`work-item-contracts.md`](./skills/triage/references/work-item-contracts.md) 強制套用各類型工程契約（Bug 必經先重現、根因修正、Sibling Audit、回歸測試與 Gate check）。支援 `--plan-only` 與 `--stop-on-fail`，核准後逐項序列執行與獨立驗證，絕不未經核准就 commit、push 或 tag。 |

### Principles（9）

| Skill | 支援工具 | 功能 |
|---|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | Antigravity CLI、Claude Code、Codex | 所有結論皆須附指令輸出、退出碼或 diff，包含本機鏡像執行 CI 快速閘門、推前執行受影響整合／E2E 測試與併發測試快取隔離。僅憑檢視程式碼視為 `UNVERIFIED`。 |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | Antigravity CLI、Claude Code、Codex | 透過全新唯讀 `corn-checker` 或 Breaker 落實實作與驗證分離。 |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | Antigravity CLI、Claude Code、Codex | 在進行速度、記憶體或精簡改動前，必須先取得可重現的量測基線（延遲目標須量測端到端就緒時間）。 |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | Antigravity CLI、Claude Code、Codex | 修補或重構前，必須先完成根因追蹤或唯讀結構診斷。 |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | Antigravity CLI、Claude Code、Codex | 落實雙改條件測試：破壞外部行為必敗、內部重構維持通過，且不 mock 受測系統本體。 |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | Antigravity CLI、Claude Code、Codex | 結論、符號、圖表與領域詞彙必須查證原始碼、現行設定或一手文件，不憑記憶推論。 |
| [`/principle-proportional-agent-steering`](./skills/principle-proportional-agent-steering/SKILL.md) | Antigravity CLI、Claude Code、Codex | 依任務規模調整 Agent 引導、避免將專案特定路徑寫死於核心 Prompt、僅透過探索機制引用延遲工具，並消除跨介面重複前綴。 |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | Antigravity CLI、Claude Code、Codex | 可逆本機 **Two-Way Door** 操作按推薦直接執行；面對 **One-Way Door**（`git push`、任何 PR 含 Draft PR、受保護合併、刪除資料、外部寫入或覆寫外部設定）強制 HITL 確認並附確定性 diff 與補償路徑。 |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | Antigravity CLI、Claude Code、Codex | 複雜任務動手前先由上而下鎖定頂層目標、原則與邊界再拆解，進度與結案報告採 BLUF 結論先行（結論 -> 已做、剩餘、下一步）。 |

</details>

## Subagent 與模型設定

設定檔不固定任何帶版本號的模型名稱。所有 subagent 預設繼承目前對話使用的模型。當任務需要較快或較深層的推論時，`/corn-stack:corn-mode` 會優先讀取由 [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) 產生的 `~/.claude/rules/corn-stack-models.md` 或 `~/.agents/corn-stack-models.md`。若設定檔不存在，則退回無版本號別名（Antigravity 使用 `flash` 或 `pro`，Claude Code 使用 `haiku`、`sonnet` 或 `opus`，Codex 使用對話預設值）。

<details>
<summary>全部 7 個 subagent</summary>

| Agent | Antigravity 工具 | Claude Code 工具 | 職責 |
|---|---|---|---|
| [`corn-explore`](./agents/corn-explore.md) | `read_file`、`run_command` | `Read, Grep, Glob` | 已知目標的本機唯讀查找，回傳 `path:line`。 |
| [`corn-search`](./agents/corn-search.md) | `read_file`、`run_command` | `Read, Grep, Glob` | 需要判斷的本機唯讀搜尋，用於跨檔追蹤與根因定位。 |
| [`corn-web-research`](./agents/corn-web-research.md) | `search_web` | `WebSearch, WebFetch` | 查詢一手文件與規格，每項結論附網址與日期。 |
| [`corn-audit`](./agents/corn-audit.md) | `read_file`、`run_command` | `Read, Grep, Glob` | 依明確清單檢查多份檔案，僅回報違規項目。 |
| [`corn-worker`](./agents/corn-worker.md) | 完整工具清單 | 完整工具清單 | 可機械驗證的批次重複編輯，不撰寫程式邏輯。 |
| [`corn-builder`](./agents/corn-builder.md) | 完整工具清單 | 完整工具清單 | 依規格實作程式碼與檔案變更。 |
| [`corn-checker`](./agents/corn-checker.md) | `read_file`、`run_command`、`manage_task` | `Read, Grep, Glob, Bash`（`disallowedTools: Write, Edit, NotebookEdit`） | 獨立唯讀驗證成果，回報 `PASS` 或 `FAIL`。 |

各工具差異：

- Antigravity CLI 直接讀取 `agents/*.md`，以說明約束唯讀角色。
- Claude Code 讀取 `targets/claude/agents/*.md`，附帶原生 `tools` 與 `disallowedTools` 欄位，不設定 `model` 欄位。
- Codex 讀取 `targets/codex/agents/*.toml`，不設定 `model` 欄位，以說明約束工具權限。

</details>

## Repo 結構

| 路徑 | 內容 |
|---|---|
| [`plugin.json`](./plugin.json) | `corn-stack` 的 Antigravity Plugin 清單檔。 |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | 指向 `./targets/claude` 的 Claude Code Marketplace 清單檔。 |
| [`GLOSSARY.md`](./GLOSSARY.md) | 編排、圖表視覺化、領域翻譯、概念深鑽、架構健檢與對抗驗證的核心領域詞彙表。 |
| `agents/` | 7 個 subagent，Antigravity CLI 格式。來源檔。 |
| `skills/` | 28 個 skill，Agent Skills 格式。來源檔。 |
| `evals/` | 純文字 skill 的輕量配對評估案例（`evals/<skill>.md`），供按需驗證且不打包進 `targets/`。 |
| [`docs/roadmap.md`](./docs/roadmap.md) | 7 大主題能力地圖、演進波次與事件驅動修剪觸發條件（見 [ADR 0004](./docs/adr/0004-distillation-meta-loop.md)）。 |
| `targets/` | 自動產生的 Claude Code（`targets/claude/`）與 Codex（`targets/codex/`）版本，勿手動編輯。 |
| `tests/` | 內建 Python 腳本、`ast-grep` YAML Meta-Rule 與 `check.ps1` 一致性規則的零 mock `unittest` CLI 驗證測試集（由 `check.ps1` 自動執行與自檢）。 |
| [`build.ps1`](./build.ps1) | 透過同磁碟暫存目錄原子置換重新產生 `targets/`（支援 `-OutDir` 與二進位安全複製）。 |
| [`check.ps1`](./check.ps1) | 非破壞性驗證 agents、skills、雙語 README 同步、清單與雙語 README 分層計數一致、description 長度預算與反列舉、`Principles Index` 區段標題一致、`targets/`、遞迴純 ASCII `.ps1`、清單檔、Claude `argument-hint`、Codex `openai.yaml`、連結、分層邊界、`corn-mode` 路由覆蓋、`docs/diagrams/skills-arch.{md,html}`（`--verify-html`）、`docs/roadmap.md` 覆蓋、`evals/` ratchet、Python 語法、`tests/`、`audit_test_slop.py --strict` 與 VCS ignore 檢查。 |

<details>
<summary>修改流程</summary>

1. 編輯 `agents/` 或 `skills/` 中的檔案。
2. 執行 `powershell -ExecutionPolicy Bypass -File .\build.ps1`。
3. 同步更新 `README.md` 與 `README.zh-TW.md`。
4. 執行 `powershell -ExecutionPolicy Bypass -File .\check.ps1`，確認輸出 `PASS`。
5. 將 `targets/` 與來源檔一併 commit。腳本需 Windows PowerShell 5.1，`.ps1` 檔維持純 ASCII，換行固定為 LF（`.gitattributes`）。

</details>

## 授權

[MIT](./LICENSE)
