# Diagram JSON Spec Reference

Used by `scripts/render_diagram.py`. Logical canvas width defaults to `1920`; `--scale 2` outputs crisp UHD (`3840x2160+`) PNG on pure `#FFFFFF` background.

Select the diagram kind with top-level `"diagram_type"`:
- `"architecture"` (default if omitted — 100% backward compatible)
- `"flowchart"` (swimlanes, start/end pills, decision diamonds, database drums, subroutine boxes, anchor-routed edges)
- `"sequence"` (lifelines, activation bars, numbered sync/async/return/self messages, `loop`/`par`/`alt`/`opt` frames, notes, phase banners)

---

## Shared Top-Level Keys

```json
{
  "diagram_type": "architecture | flowchart | sequence",
  "theme": "light | dark",
  "title": "系統名稱 — 圖表標題",
  "subtitle": "核心定位・關鍵特性・版本號",
  "emblem": "layers",
  "canvas": {"width": 1920, "height": "auto"},
  "flow_steps": [
    {"num": "1", "label": "步驟名稱", "color": "#2563EB"}
  ],
  "tour": [
    {"target": "card_id", "title": "1. 閱讀起點", "body": "說明此核心模組的角色與主要依賴方向。", "focus": "both"}
  ],
  "legend": {}
}
```

- `canvas.height`: integer (e.g. `1080`) or `"auto"`. Defaults to `1080` for `architecture`, `"auto"` for `flowchart` and `sequence`.
- `theme`: `"light"` (default) or `"dark"`. `theme: "dark"` is fully supported across all three modes (`architecture`, `flowchart`, `sequence`) and powers the live Light/Dark toggle in the offline HTML **Diagram Viewer**.
- `tour`: optional ordered array of guided walkthrough steps (`target`, `title`, `body`, optional `focus`: `"both" | "in" | "out" | "none"`). Enables the **Guided Tour** (`Tour`) panel in the HTML **Diagram Viewer**; `--strict` validates that every `target` matches a real element ID.
- `legend`: omit for automatic mode-appropriate legend (auto-includes `cycle` when any connector/edge uses `"style": "cycle"`), set `false` to hide, or pass `{"badge_heading", "line_heading", "badges", "lines"}`.

### Evidence (`source` & `notes`) and Multiline Text

- **Optional `source` and `notes` fields**: Supported on `zone`, `card`, `connector` (`architecture`), `lane`, `node`, `edge` (`flowchart`), and `participant`, `step` (`sequence`):
  - `source`: string or list of **repo-relative** `path:line` strings (e.g., `"src/auth/guard.py:42"` or `["src/a.py:10", "src/b.py:25"]`). **Never** embed local machine absolute paths (`C:\`, `D:\`, `/Users/`, etc.).
  - `notes`: string capturing behavioral nuances, static-grounding caveats (such as `? / runtime-bound`), or design rationale.
  - Both fields populate the HTML **Diagram Viewer** Inspector Drawer and the Markdown **Diagram Guide**.
- **Multiline `\n` text & strict overflow linting**: Architecture cards (`title` / `sub`), flowchart nodes (`title` / `label` / `sub`), and sequence labels (`label` / `sub` / `text`) support explicit `\n` line breaks. Running with `--strict` lints text-width and height overflow against bounding boxes so wrapped or multiline labels never clip.

---

## 1. Architecture Mode (`diagram_type: "architecture"`)

Supports **any custom coordinate topology** — do not feel locked to a single grid!

### Recommended Topologies (1920 × 1080 canvas; content area `x: 32..1888`, `y: 102..986`)

1. **Layered Hub (分層＋核心焦點)** — Best when one central engine orchestrates surrounding subsystems:
   - Top Entry Bar (`y: 112..242`, full width or split): external actors + CLI/API/SDK entrypoints.
   - Middle Row (`y: 274..614`): Left Wing (`x: 32..596`), **Highlighted Center Core (`x: 636..1284`, `"emphasis": "hub"`)**, Right Wing (`x: 1324..1888`).
   - Lower Row (`y: 646..840`): 2 or 3 evenly spaced capability zones (`Permission`, `Tools`, `Task/Subagent`).
   - Bottom Foundation Strip (`y: 868..986`): Storage/WAL on left + CI/Verification/Release on right.
2. **Layered Tiers (自上而下分層)** — 4 horizontal full-width tier bands (`y: 118..290`, `322..502`, `534..714`, `746..982`) separated by `32px` horizontal highways.
3. **Left-to-Right Pipeline (水平管線)** — 4–5 vertical stage columns (`w ≈ 340..420`, `40px` vertical gutters) flowing strictly left-to-right.
4. **Asymmetric Bento (非對稱 Bento)** — Zones sized proportionally to each subsystem's actual card count (e.g. `w=360` for a 2-card zone next to `w=640` for a 6-card zone), with `40–52px` gutters between zones.
5. **Classic 1+3×2 Bento** — Left `actors` (`x: 32, w: 214, h: 848`) + 3 upper zones (`y: 134, h: 440`) + 3 lower zones (`y: 646, h: 336`).

### Zone & Card Enhancements
- Zone keys: `id`, `preset`, `title`, `subtitle` (optional right-aligned tag), `title_align` (`"left"` | `"center"`), `emphasis` (`"hub"` adds elevated shadow & bold stroke), `x`, `y`, `w`, `h`, plus optional `drilldown` (target tab slug in a **Diagram Suite**), `source`, and `notes`.
- Card keys: `id`, `zone`, `x`, `y`, `w`, `h`, `title` (supports `\n`), `sub` (supports `\n`), `badge` (`"自建"` | `"外部服務"` | `"開源"` | `"外部"` | `false` | custom dict), `icon`, `emphasis` (`"primary"` adds soft tint + bold border), plus optional `drilldown` (renders a subtle `↗` cue and jumps to that tab in Suite mode; validated by `--strict`), `source`, and `notes`.
- Connectors: `{"from": "src_id", "to": "dst_id", "points": [[x1,y1], ...], "style": "sync|async|infer|dispatch|artifact|return|cycle", "label": "...", "label_pos": [x,y], "bidir": false, "arrow_end": true, "source": "...", "notes": "..."}`.
  - **`from` / `to` (strongly recommended for `--type deps`)**: Explicitly declares the directed dependency endpoints (falls back to coordinate proximity when omitted). Enables exact **Fan-in / Fan-out** counts, automatic **Cycle detection** (Tarjan SCC) in the **Diagram Viewer** & **Diagram Guide**, and Focus Mode (`Both` / `Upstream` / `Downstream`). `--strict` verifies that explicit `from` / `to` IDs exist.

---

## 2. Flowchart Mode (`diagram_type: "flowchart"`)

```json
{
  "diagram_type": "flowchart",
  "title": "...",
  "canvas": {"width": 1920, "height": "auto"},
  "lanes": [
    {"id": "L1", "title": "泳道名稱", "subtitle": "補充說明", "preset": "platform", "x": 32, "y": 110, "w": 1856, "h": 260}
  ],
  "nodes": [
    {"id": "N1", "lane": "L1", "shape": "start", "x": 64, "y": 170, "w": 180, "h": 64, "title": "觸發入口", "sub": "ToolCall", "icon": "zap"},
    {"id": "D1", "lane": "L1", "shape": "decision", "x": 300, "y": 152, "w": 200, "h": 100, "title": "命中硬拒絕\n清單？"},
    {"id": "P1", "lane": "L1", "shape": "process", "x": 560, "y": 164, "w": 210, "h": 76, "title": "執行規則查核", "sub": "deny＞ask＞allow", "icon": "shield"},
    {"id": "S1", "lane": "L1", "shape": "database", "x": 830, "y": 164, "w": 190, "h": 76, "title": "Session WAL", "sub": "JSONL 持久化"},
    {"id": "E1", "lane": "L1", "shape": "end", "solid": true, "preset": "danger", "x": 1080, "y": 170, "w": 160, "h": 64, "title": "拒絕執行", "icon": "x"}
  ],
  "edges": [
    {"from": "N1", "to": "D1", "from_side": "right", "to_side": "left", "style": "sync"},
    {"from": "D1", "to": "E1", "from_side": "bottom", "to_side": "bottom", "elbow_y": 310, "style": "artifact", "label": "Yes（拒絕）", "label_pos": [680, 310]},
    {"from": "D1", "to": "P1", "from_side": "right", "to_side": "left", "style": "dispatch", "label": "No"}
  ]
}
```

- **Node `shape` values**: `"start"` (solid stadium pill), `"end"` (tinted or solid stadium pill), `"decision"` (amber diamond, supports `\n`), `"process"` (rounded card), `"subroutine"` (double-bar module call box), `"database"` / `"data"` (cylinder drum), `"note"` (dashed callout). Node text (`title` / `label` / `sub`) supports `\n` line breaks.
- **Edge routing**: either explicit `"points": [[x,y], ...]` OR anchor-based `"from"`, `"to"`, `"from_side"`, `"to_side"` (`"top"|"bottom"|"left"|"right"`) with optional `"from_offset"`, `"to_offset"`, `"elbow_x"`, `"elbow_y"`, or `"via": [[x,y], ...]`.
- **Evidence**: `lane`, `node`, and `edge` all accept optional `source` (repo-relative `path:line` string or list) and `notes` (string).

---

## 3. Sequence Mode (`diagram_type: "sequence"`)

```json
{
  "diagram_type": "sequence",
  "title": "...",
  "canvas": {"width": 1920, "height": "auto"},
  "row_gap": 56,
  "participants": [
    {"id": "cli", "title": "CLI / TUI", "sub": "screen・render", "preset": "platform", "icon": "terminal"},
    {"id": "loop", "title": "TurnRunner", "sub": "runtime/loop.py", "preset": "context", "icon": "loop"}
  ],
  "activations": [
    {"participant": "loop", "from_step": 0, "to_step": 5}
  ],
  "frames": [
    {
      "kind": "loop",
      "label": "while NextTurn（多輪執行直到終止）",
      "from_step": 1,
      "to_step": 4,
      "participants": ["loop", "model", "exec"],
      "dividers": [{"before_step": 3, "label": "[else Answered — 結束回覆]"}]
    }
  ],
  "steps": [
    {"kind": "phase", "label": "階段一：啟動與前置準備", "color": "#2563EB"},
    {"from": "cli", "to": "loop", "num": "1", "label": "query(prompt, agent)", "sub": "開啟事件流生成器", "style": "sync"},
    {"from": "loop", "to": "loop", "num": "2", "label": "evaluate_termination()", "sub": "決定 NextTurn 或 Stop", "style": "dispatch"},
    {"kind": "note", "participants": ["cli", "loop"], "text": "所有輸出皆透過 Typed Event 串流至 TUI／-p 模式", "color": "#0F766E"}
  ]
}
```

- **Step `kind`**: `"message"` (default; supports self-call when `from == to`), `"phase"` (full-width milestone banner), `"note"` (dashed callout across 1+ lifelines). Step labels support `\n` line breaks.
- **Frame `kind`**: `"loop"`, `"par"`, `"alt"`, `"opt"`, `"critical"`, `"break"`. Use `"inset": 1` on nested inner frames for clean layered margins.
- **Evidence**: `participant` and `step` accept optional `source` (repo-relative `path:line` string or list) and `notes` (string).

---

## Shared Palettes, Line Styles & Icons

### Presets
`actors` (`#64748B`), `platform` (`#2563EB`), `context` (`#4F46E5`), `llm` (`#7C3AED`), `data` (`#0F766E`), `tools` (`#C2410C`), `ci` (`#0369A1`), `decision` (`#D97706`), `danger` (`#DC2626`).

### Semantic Line Styles
| Style | Color | Pattern | Semantics |
|---|---|---|---|
| `sync` | `#64748B` | solid | 同步 API 呼叫、讀寫、人工操作 |
| `async` | `#EA580C` | dashed `6,4` | 非同步資料流、萃取、事件推播 |
| `infer` | `#2563EB` | solid | 即時推論、核心串流與輸出 |
| `dispatch` | `#059669` | dashed `6,4` | 任務派工、放行、快照與部署 |
| `artifact` | `#B91C1C` | solid | 拒絕、錯誤、中斷或建置交付 |
| `return` | `#475569` | dashed `5,4` | 時序圖回傳結果與事件流 |
| `cycle` | `#DB2777` | dash-dot `8,3,2,3` | 循環依賴或跨層邊界違規 |

### Built-In Icons
`user`, `user_code`, `user_doc`, `sdk`, `repo`, `terminal`, `queue`, `shield`, `loop`, `hook`, `zap`, `book`, `puzzle`, `brain`, `compress`, `agents`, `branch`, `router`, `globe`, `filter`, `eye`, `server`, `cloud`, `database`, `rewind`, `key`, `hash`, `wrench`, `sheet`, `browser`, `plug`, `flask`, `prism`, `box`, `rocket`, `cpu`, `layers`, `chart`, `lock`, `bell`, `search`, `spark`, `check`, `x`, `quill` (emblem only).
