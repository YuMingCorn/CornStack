# corn-stack v0.5.0 — 四層技能架構與驗證總覽

> Mode → Playbooks → Skills → Principles 單向分層 · 27 個技能（1 Mode / 17 Skills / 9 Principles）· 5 Playbooks · 7 Subagents · 零循環依賴

- **SVG**: [skills-arch.svg](skills-arch.svg)
- **Interactive Diagram Viewer**: [skills-arch.html](skills-arch.html)
- **PNG (4K)**: [skills-arch.png](skills-arch.png)

![corn-stack v0.5.0 — 四層技能架構與驗證總覽](skills-arch.svg)

## Dependency Summary

| Element | Fan-in | Fan-out | Cycle |
| --- | ---: | ---: | --- |
| **Layer 3 — Standalone Skills 獨立能力層** | 1 | 2 | — |
| **arch-audit.md — 架構體檢** | 1 | 1 | — |
| **build.md — 功能建置** | 1 | 1 | — |
| **架構、AST 護欄與視覺化 (4)** | 1 | 1 | — |
| **corn-mode 入口路由器 (SKILL.md)** | 0 | 2 | — |
| **結構拆解、可逆閘門與適度引導 (3)** | 1 | 0 | — |
| **實證、獨立審查與行為測試 (3)** | 1 | 0 | — |
| **批次交付、先導小樣與文件 (3)** | 1 | 0 | — |
| **品質驗證與理解閘門 (4)** | 1 | 0 | — |
| **宿主 Harness 與 7 種 corn-* 子代理** | 1 | 0 | — |
| **內建 Python 腳本 (3 支純 stdlib)** | 1 | 0 | — |
| **verify.md — 雙層驗證** | 0 | 1 | — |
| **建置打包與 Tier-1 機械護欄 (build/check.ps1)** | 0 | 1 | — |
| **Worker 執行契約 (worker.md)** | 0 | 1 | — |

## Static Grounding Evidence

| Element | Kind / Badge | Source | Notes |
| --- | --- | --- | --- |
| **Layer 1 — Mode 入口層** | zone | `skills/corn-mode/SKILL.md:17` | 唯一允許向下引用 Playbooks、Skills 與 Principles 的入口層（ADR 0001）。 |
| **Layer 2 — Playbooks 工作流層** | zone | `skills/corn-mode/playbooks/build.md:1` | 僅編排既有的 Skills、Principles 與子代理，不得回指 Mode。 |
| **Layer 3 — Standalone Skills 獨立能力層** | zone | `build.ps1:31` | 每支獨立技能皆設 disable-model-invocation: true 與 Claude argument-hint，禁止引用 corn-mode、playbooks/ 或同層技能。 |
| **Layer 4 — Principles 葉節點原則層** | zone | `skills/corn-mode/SKILL.md:45` | 純葉節點規則（零出線、無子目錄、無 ../ 或跨技能引用），由 check.ps1 強制驗證 ## Principles Index 標題一致。 |
| **支撐與驗證層 — 腳本 · 子代理 · 打包與機械護欄** | zone | `check.ps1:392`<br>`check.ps1:488`<br>`check.ps1:542` | 提供跨平台打包（targets/claude, targets/codex）、7 角色 versionless 子代理與 Tier-1 機械檢查。 |
| **corn-mode 入口路由器 (SKILL.md)** | card (自建) | `skills/corn-mode/SKILL.md:17`<br>`skills/corn-mode/SKILL.md:45`<br>`skills/corn-mode/SKILL.md:73` | 協調者優先分派；將 /harness-audit 零增益異常銜接至 /reflect 消融流程（僅存在於 Mode 層）。 |
| **Worker 執行契約 (worker.md)** | card (自建) | `skills/corn-mode/worker.md:1`<br>`skills/corn-mode/worker.md:8` | 子代理不可自行問人或跨寫共享暫存檔；遇不可逆操作回報 BLOCKED。 |
| **build.md — 功能建置** | card (自建) | `skills/corn-mode/playbooks/build.md:1`<br>`skills/corn-mode/playbooks/build.md:10`<br>`skills/corn-mode/playbooks/build.md:11` | 批次遷移掛載 /canary-pilot；複雜或繞彎改動掛載 /explain-back。 |
| **bugfix.md — 缺陷修復** | card (自建) | `skills/corn-mode/playbooks/bugfix.md:1` | 兩輪同前提修不好即升級 /first-principle 挑戰假設。 |
| **verify.md — 雙層驗證** | card (自建) | `skills/corn-mode/playbooks/verify.md:1`<br>`skills/corn-mode/playbooks/verify.md:13`<br>`skills/corn-mode/playbooks/verify.md:18` | 分 Tier 1–3 風險分級；複雜或繞彎 diff 條件觸發 /explain-back。 |
| **arch-audit.md — 架構體檢** | card (自建) | `skills/corn-mode/playbooks/arch-audit.md:1`<br>`skills/corn-mode/playbooks/arch-audit.md:3`<br>`skills/corn-mode/playbooks/arch-audit.md:14` | 大型專案自動拆 3 條唯讀平行通道；重構前先掃安全網並使用 worker.md。 |
| **handoff.md — 跨對話交接** | card (自建) | `skills/corn-mode/playbooks/handoff.md:1`<br>`skills/corn-mode/playbooks/handoff.md:8`<br>`skills/corn-mode/playbooks/handoff.md:13` | 依即時 git/PR/CI 產出四段式帳本並隔離並發寫入範圍。 |
| **批次交付、先導小樣與文件 (3)** | card (自建) | `skills/triage/SKILL.md:1`<br>`skills/canary-pilot/SKILL.md:1`<br>`skills/doc-write/SKILL.md:1` | canary-pilot 強制先跑代表性小樣與單頁預覽，HITL 簽核後才 Bounded Fan-Out。 |
| **品質驗證與理解閘門 (4)** | card (自建) | `skills/adversarial-qa/SKILL.md:1`<br>`skills/test-slop-audit/SKILL.md:1`<br>`skills/explain-back/SKILL.md:1`<br>`skills/fix-and-guard/SKILL.md:1` | 零信任黑箱壓測、假綠掃描、白話理解債務閘門與 Defect Guard Revert Proof。 |
| **架構、AST 護欄與視覺化 (4)** | card (自建) | `skills/arch-audit/SKILL.md:1`<br>`skills/ast-grep-guard/SKILL.md:1`<br>`skills/harness-audit/SKILL.md:1`<br>`skills/create-diagram/SKILL.md:1` | arch-audit 管靜態架構診斷；ast-grep-guard 管跨語言 AST Rule Ratchet 與 YAML Meta-Rule；harness-audit 管推論前綴與評分器。 |
| **問題拆解與領域深鑽 (3)** | card (自建) | `skills/first-principle/SKILL.md:1`<br>`skills/lexicon/SKILL.md:1`<br>`skills/drill-with-docs/SKILL.md:1` | 先校準前提、術語邊界與概念地圖，再進入實作。 |
| **高槓桿量測優化 (1)** | card (自建) | `skills/forge/SKILL.md:1` | 先抓可重現基線，再進行效能、記憶體、刪減 LOC、性質測試或形式驗證。 |
| **蒸餾消融與模型設定 (2)** | card (自建) | `skills/reflect/SKILL.md:1`<br>`skills/setup-corn-stack/SKILL.md:1` | reflect 預設唯讀脫敏；setup-corn-stack 寫入使用者層級 corn-stack-models.md。 |
| **實證、獨立審查與行為測試 (3)** | card (自建) | `skills/corn-mode/SKILL.md:51`<br>`skills/corn-mode/SKILL.md:52`<br>`skills/corn-mode/SKILL.md:55` | 強制原始輸出證據、作者不自審與雙改條件測試。 |
| **診斷、量測與一手溯源 (3)** | card (自建) | `skills/corn-mode/SKILL.md:53`<br>`skills/corn-mode/SKILL.md:54`<br>`skills/corn-mode/SKILL.md:56` | 先追根因與基線，所有主張錨定原始碼與一手文件。 |
| **結構拆解、可逆閘門與適度引導 (3)** | card (自建) | `skills/corn-mode/SKILL.md:57`<br>`skills/corn-mode/SKILL.md:58`<br>`skills/corn-mode/SKILL.md:59` | 頂層鎖定＋BLUF、One-Way/Two-Way Door 分流、依任務規模縮放指令。 |
| **內建 Python 腳本 (3 支純 stdlib)** | card (自建) | `skills/arch-audit/scripts/git_hotspots.py:1`<br>`skills/create-diagram/scripts/render_diagram.py:1`<br>`skills/test-slop-audit/scripts/audit_test_slop.py:1` | 零第三方套件依賴，全數納入 check.ps1 ast.parse 與零 mock CLI 測試。 |
| **宿主 Harness 與 7 種 corn-* 子代理** | card (外部) | `agents/corn-explore.md:1`<br>`agents/corn-builder.md:1`<br>`agents/corn-checker.md:1` | 跨 Antigravity CLI、Claude Code 與 Codex 統一運作，不寫死帶版本號模型名稱。 |
| **建置打包與 Tier-1 機械護欄 (build/check.ps1)** | card (自建) | `build.ps1:14`<br>`check.ps1:236`<br>`check.ps1:392`<br>`check.ps1:488`<br>`check.ps1:542`<br>`tests/test_check_parity.py:1` | 包含非破壞性 targets/ 比對、ADR-0001 單向邊界、Principles Index 標題與 VCS ignore 衛生。 |
| **意圖路由 (? / runtime-bound)** | connector | `skills/corn-mode/SKILL.md:17` | 依自然語言意圖路由至 5 支 Playbooks 或 17 支 Skills（? / runtime-bound）。 |
| **強制派工契約 (build / bugfix / verify / arch)** | connector | `skills/corn-mode/worker.md:1`<br>`skills/corn-mode/SKILL.md:73` | 委派 builder / worker / checker / Breaker 時注入 worker.md（不適用於純交接 handoff.md）。 |
| **Canary 先導與 Explain-Back** | connector | `skills/corn-mode/playbooks/build.md:11`<br>`skills/corn-mode/playbooks/build.md:14` | build.md 於批次改動調度 canary-pilot，於高複雜改動調度 verify.md 與 explain-back。 |
| **test-slop / adversarial-qa / explain-back** | connector | `skills/corn-mode/playbooks/verify.md:13`<br>`skills/corn-mode/playbooks/verify.md:18` | verify.md 依風險分級調度 test-slop-audit、adversarial-qa 與條件式 explain-back。 |
| **arch-audit / create-diagram / forge** | connector | `skills/corn-mode/playbooks/arch-audit.md:3`<br>`skills/corn-mode/playbooks/arch-audit.md:13` | arch-audit.md 調度 arch-audit、可選 create-diagram 與重構階段 forge prune。 |
| **實證、獨立審查與診斷溯源** | connector | `skills/corn-mode/SKILL.md:51`<br>`skills/corn-mode/SKILL.md:52`<br>`skills/corn-mode/SKILL.md:55` | 按需載入實證、獨立審查、行為測試、診斷與量測公理（單向向下）。 |
| **頂層結構、可逆閘門與適度引導** | connector | `skills/corn-mode/SKILL.md:57`<br>`skills/corn-mode/SKILL.md:58`<br>`skills/corn-mode/SKILL.md:59` | 按需載入結構拆解、One-Way Door 與適度引導公理（Layer 4 零出線）。 |
| **3 支 stdlib 腳本** | connector | `skills/create-diagram/scripts/render_diagram.py:1` | arch-audit、create-diagram 與 test-slop-audit 直接呼叫本地 stdlib Python 腳本。 |
| **7 子代理 (? / runtime-bound)** | connector | `skills/corn-mode/SKILL.md:73` | Mode 與 Playbooks 依宿主工具動態委派 7 種 corn-* 子代理（? / runtime-bound）。 |
| **check.ps1 單向邊界與索引守衛** | connector | `check.ps1:392`<br>`check.ps1:488`<br>`check.ps1:542` | check.ps1 機械驗證四層單向依賴、Principles Index 標題、分層計數與 targets/* 同步。 |
