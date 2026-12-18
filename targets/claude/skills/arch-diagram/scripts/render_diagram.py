#!/usr/bin/env python3
"""Render Clean SaaS Technical Diagrams (Architecture, Flowchart, Sequence) as lossless SVG + 4K PNG from JSON.

Usage:
    python render_diagram.py spec.json --svg out.svg --png out.png [--scale 2] [--no-png] [--strict]
"""
from __future__ import annotations

import argparse
import html
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Presets (Clean SaaS palette shared across Architecture, Flowchart & Sequence)
# ---------------------------------------------------------------------------
ZONE_PRESETS: dict[str, dict[str, Any]] = {
    "actors": dict(fill="#F8FAFC", stroke="#94A3B8", dashed=True, title_color="#475569", theme="#64748B"),
    "platform": dict(fill="#F3F7FF", stroke="#93C5FD", dashed=False, title_color="#1E40AF", theme="#2563EB"),
    "context": dict(fill="#F5F7FF", stroke="#A5B4FC", dashed=False, title_color="#3730A3", theme="#4F46E5"),
    "llm": dict(fill="#FAF7FF", stroke="#C4B5FD", dashed=False, title_color="#5B21B6", theme="#7C3AED"),
    "data": dict(fill="#ECFDF5", stroke="#0F766E", dashed=True, title_color="#0F766E", theme="#0F766E"),
    "tools": dict(fill="#FFF1E6", stroke="#C2410C", dashed=True, title_color="#9A3412", theme="#C2410C"),
    "ci": dict(fill="#EFF6FF", stroke="#0369A1", dashed=True, title_color="#075985", theme="#0369A1"),
    "decision": dict(fill="#FFFBEB", stroke="#D97706", dashed=False, title_color="#92400E", theme="#D97706"),
    "danger": dict(fill="#FEF2F2", stroke="#DC2626", dashed=False, title_color="#991B1B", theme="#DC2626"),
}

DARK_ZONE_PRESETS: dict[str, dict[str, Any]] = {
    "actors": dict(fill="#161C26", stroke="#475569", dashed=True, title_color="#FFFFFF", theme="#94A3B8"),
    "platform": dict(fill="#142038", stroke="#3B82F6", dashed=False, title_color="#FFFFFF", theme="#60A5FA"),
    "context": dict(fill="#171B2E", stroke="#6366F1", dashed=False, title_color="#FFFFFF", theme="#818CF8"),
    "llm": dict(fill="#1D1830", stroke="#8B5CF6", dashed=False, title_color="#FFFFFF", theme="#A78BFA"),
    "data": dict(fill="#122328", stroke="#14B8A6", dashed=True, title_color="#FFFFFF", theme="#2DD4BF"),
    "tools": dict(fill="#241A15", stroke="#D97706", dashed=True, title_color="#FFFFFF", theme="#F59E0B"),
    "ci": dict(fill="#122230", stroke="#0EA5E9", dashed=True, title_color="#FFFFFF", theme="#38BDF8"),
    "decision": dict(fill="#261E10", stroke="#D97706", dashed=False, title_color="#FFFFFF", theme="#FBBF24"),
    "danger": dict(fill="#28161A", stroke="#EF4444", dashed=False, title_color="#FFFFFF", theme="#F87171"),
}

LINE_STYLES: dict[str, dict[str, str]] = {
    "sync": dict(color="#64748B", dash="", label="同步 API／讀寫／人工操作"),
    "async": dict(color="#EA580C", dash="6,4", label="非同步資料流／萃取傳輸"),
    "infer": dict(color="#2563EB", dash="", label="即時推論／核心輸出結果"),
    "dispatch": dict(color="#059669", dash="6,4", label="任務派工／快照／版本部署"),
    "artifact": dict(color="#B91C1C", dash="", label="拒絕／錯誤／建置交付"),
    "return": dict(color="#475569", dash="5,4", label="回傳結果／事件串流"),
}

DARK_LINE_STYLES: dict[str, dict[str, str]] = {
    "sync": dict(color="#CBD5E1", dash="", label="Sync API / Read-Write"),
    "async": dict(color="#FB923C", dash="6,4", label="Async Stream / Lazy Load"),
    "infer": dict(color="#60A5FA", dash="", label="Core Routing / Inference"),
    "dispatch": dict(color="#34D399", dash="6,4", label="Dispatch / Subagent Call"),
    "artifact": dict(color="#F87171", dash="", label="Error / Reject / Artifact"),
    "return": dict(color="#94A3B8", dash="5,4", label="Return / Event Stream"),
}

DEFAULT_BADGE_LEGEND = [
    dict(text="自建", fill="#2563EB", stroke="#2563EB", text_color="#FFFFFF", desc="自建核心模組"),
    dict(text="外部服務", fill="#0891B2", stroke="#0891B2", text_color="#FFFFFF", desc="雲端／第三方服務"),
    dict(text="開源", fill="#D9DEE4", stroke="#CBD5E1", text_color="#334155", desc="開源套件／引擎"),
    dict(text="外部", fill="#FFFFFF", stroke="#94A3B8", text_color="#64748B", desc="外部角色／資料源"),
]

DEFAULT_FLOWCHART_LEGEND = [
    dict(text="起訖", fill="#2563EB", stroke="#2563EB", text_color="#FFFFFF", desc="入口／終止節點"),
    dict(text="判斷", fill="#FEF3C7", stroke="#D97706", text_color="#92400E", desc="條件分支菱形"),
    dict(text="處理", fill="#FFFFFF", stroke="#2563EB", text_color="#1E40AF", desc="處理步驟／子模組"),
    dict(text="儲存", fill="#ECFDF5", stroke="#0F766E", text_color="#0F766E", desc="持久化／外部狀態"),
]

DEFAULT_SEQUENCE_LEGEND = [
    dict(text="LOOP", fill="#4F46E5", stroke="#4F46E5", text_color="#FFFFFF", desc="多輪迴圈區塊"),
    dict(text="PAR", fill="#0F766E", stroke="#0F766E", text_color="#FFFFFF", desc="並行執行區塊"),
    dict(text="ALT", fill="#D97706", stroke="#D97706", text_color="#FFFFFF", desc="條件分支區塊"),
    dict(text="OPT", fill="#0369A1", stroke="#0369A1", text_color="#FFFFFF", desc="選擇性執行區塊"),
]

FRAME_COLORS: dict[str, tuple[str, str, str]] = {
    # kind -> (tag_fill, border_stroke, bg_tint)
    "loop": ("#4F46E5", "#818CF8", "#EEF2FF"),
    "par": ("#0F766E", "#2DD4BF", "#F0FDFA"),
    "alt": ("#D97706", "#FBBF24", "#FFFBEB"),
    "opt": ("#0369A1", "#38BDF8", "#F0F9FF"),
    "critical": ("#B91C1C", "#F87171", "#FEF2F2"),
    "break": ("#C2410C", "#FB923C", "#FFF7ED"),
}


# ---------------------------------------------------------------------------
# Built-in Flat Vector Icons (24x24 viewBox)
# ---------------------------------------------------------------------------
def icon_svg(name: str, color: str) -> str:
    s = f'stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    icons = {
        "user": f'<circle cx="12" cy="7.5" r="3.5" {s}/><path d="M5 20c0-3.5 3.1-6 7-6s7 2.5 7 6" {s}/>',
        "user_code": f'<circle cx="10" cy="7" r="3.2" {s}/><path d="M4 19c0-3.2 2.7-5.5 6-5.5s6 2.3 6 5.5" {s}/><path d="M17 11l2.5 2-2.5 2" {s}/>',
        "user_doc": f'<path d="M6 3h8l4 4v14H6z" {s}/><path d="M14 3v4h4M9 12h6M9 16h4" {s}/>',
        "sdk": f'<path d="M8 6L4 12l4 6M16 6l4 6-4 6M13.5 5l-3 14" {s}/>',
        "repo": f'<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21z" {s}/><path d="M4 18.5V5.5M9 8h6M9 12h4" {s}/>',
        "terminal": f'<rect x="3" y="4" width="18" height="16" rx="2.5" {s}/><path d="M7.5 10l3 2.5-3 2.5M12.5 15h4" {s}/>',
        "queue": f'<path d="M4 7h11M4 12h16M4 17h11M17 5l3 2-3 2M17 15l3 2-3 2" {s}/>',
        "shield": f'<path d="M12 3l7 3v5c0 4.8-3 8.4-7 10-4-1.6-7-5.2-7-10V6l7-3z" {s}/><path d="M9.5 12l1.8 1.8 3.5-3.8" {s}/>',
        "loop": f'<path d="M20 11a8 8 0 0 0-14.5-4.5L4 8.5M4 13a8 8 0 0 0 14.5 4.5L20 15.5" {s}/><path d="M4 4v4.5h4.5M20 20v-4.5h-4.5" {s}/>',
        "hook": f'<circle cx="12" cy="6" r="2.5" {s}/><path d="M12 8.5V16a3 3 0 1 1-6 0v-1M12 12h6M16 10l2 2-2 2" {s}/>',
        "zap": f'<path d="M13 2L4.5 13.5H12L11 22l8.5-11.5H12L13 2z" {s}/>',
        "book": f'<path d="M4 5a2 2 0 0 1 2-2h5v17H6a2 2 0 0 0-2 2zM20 5a2 2 0 0 0-2-2h-5v17h5a2 2 0 0 1 2 2z" {s}/>',
        "puzzle": f'<path d="M9 4h4v3a1.5 1.5 0 1 0 3 0V4h3v5h-3a1.5 1.5 0 1 0 0 3h3v7H5v-6h3a1.5 1.5 0 1 0 0-3H5V4h4z" {s}/>',
        "brain": f'<path d="M9.5 4a3.5 3.5 0 0 0-3.5 3.5c0 .7.2 1.3.5 1.8A3 3 0 0 0 6 15a3.5 3.5 0 0 0 3.5 3.5h1V4h-1zM14.5 4a3.5 3.5 0 0 1 3.5 3.5c0 .7-.2 1.3-.5 1.8A3 3 0 0 1 18 15a3.5 3.5 0 0 1-3.5 3.5h-1V4h1z" {s}/>',
        "compress": f'<path d="M4 14h6v6M20 10h-6V4M14 10l6-6M10 14l-6 6" {s}/>',
        "agents": f'<circle cx="12" cy="6" r="2.6" {s}/><circle cx="6" cy="18" r="2.4" {s}/><circle cx="18" cy="18" r="2.4" {s}/><path d="M10.8 8.4L7.2 15.6M13.2 8.4l3.6 7.2M8.4 18h7.2" {s}/>',
        "branch": f'<circle cx="7" cy="6" r="2.3" {s}/><circle cx="7" cy="18" r="2.3" {s}/><circle cx="17" cy="10" r="2.3" {s}/><path d="M7 8.3v7.4M17 12.3c0 3-2 4.7-7.7 5.4" {s}/>',
        "router": f'<rect x="3" y="14" width="18" height="6" rx="2" {s}/><path d="M7 17h.01M11 17h.01M17 14V7M13.5 9.5a5 5 0 0 1 7 0M15.2 11.5a2.5 2.5 0 0 1 3.6 0" {s}/>',
        "globe": f'<circle cx="12" cy="12" r="8.5" {s}/><ellipse cx="12" cy="12" rx="3.8" ry="8.5" {s}/><path d="M3.8 9.5h16.4M3.8 14.5h16.4" {s}/>',
        "filter": f'<path d="M4 5h16l-6.2 7.2V19l-3.6-1.8v-5L4 5z" {s}/>',
        "eye": f'<path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z" {s}/><circle cx="12" cy="12" r="2.6" {s}/>',
        "server": f'<rect x="3.5" y="4" width="17" height="6.5" rx="1.8" {s}/><rect x="3.5" y="13.5" width="17" height="6.5" rx="1.8" {s}/><path d="M7 7.2h.01M7 16.8h.01M11 7.2h6M11 16.8h6" {s}/>',
        "cloud": f'<path d="M7 18.5h10.5a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7.6 9.2 3.8 3.8 0 0 0 7 18.5z" {s}/>',
        "database": f'<ellipse cx="12" cy="6" rx="7.5" ry="2.8" {s}/><path d="M4.5 6v12c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8V6M4.5 12c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8" {s}/>',
        "rewind": f'<path d="M4 12a8 8 0 1 0 2.3-5.6L4 8.8M4 4v4.8h4.8M12 8v4.5l3 1.8" {s}/>',
        "key": f'<circle cx="8" cy="14" r="3.8" {s}/><path d="M10.8 11.2L19 3M16.5 5.5l2.5 2.5M14 8l2 2" {s}/>',
        "hash": f'<path d="M12 3l7 3v5c0 4.8-3 8.4-7 10-4-1.6-7-5.2-7-10V6l7-3z" {s}/><path d="M9.5 10.5h5M9.5 13.8h5M11 8.8l-.8 6.5M13.8 8.8l-.8 6.5" {s}/>',
        "wrench": f'<path d="M14.7 6.3a4.2 4.2 0 0 0-5.4 5.4L4 17l3 3 5.3-5.3a4.2 4.2 0 0 0 5.4-5.4l-2.6 2.6-2.8-2.8 2.4-2.8z" {s}/>',
        "sheet": f'<rect x="4" y="3.5" width="16" height="17" rx="2" {s}/><path d="M4 9h16M4 14.5h16M10 9v11.5" {s}/>',
        "browser": f'<rect x="3" y="4" width="18" height="16" rx="2.5" {s}/><path d="M3 8.5h18M7 6.2h.01M10 6.2h.01" {s}/>',
        "plug": f'<path d="M9 3v5M15 3v5M6.5 8h11v3a5.5 5.5 0 0 1-11 0V8zM12 16.5V21" {s}/>',
        "flask": f'<path d="M9.5 3h5M10.5 3v5.5L5.5 18a2 2 0 0 0 1.7 3h9.6a2 2 0 0 0 1.7-3l-5-9.5V3M8 15h8" {s}/>',
        "prism": f'<path d="M12 3L3.5 19.5h17L12 3zM12 3v16.5M7.8 11.5h8.4" {s}/>',
        "box": f'<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3zM12 12l8-4.5M12 12v9M12 12L4 7.5" {s}/>',
        "rocket": f'<path d="M14.5 9.5l-5 5M19 5c-4.5 0-8 1.5-10.5 4.5L6 12l6 6 2.5-2.5C17.5 13 19 9.5 19 5zM6 12l-2.5 1.5L5 16M12 18l-1.5 2.5L8 19" {s}/>',
        "cpu": f'<rect x="6" y="6" width="12" height="12" rx="2" {s}/><rect x="9.5" y="9.5" width="5" height="5" rx="0.8" {s}/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" {s}/>',
        "layers": f'<path d="M12 3L3 8l9 5 9-5-9-5zM3 13l9 5 9-5M3 17.5l9 5 9-5" {s}/>',
        "chart": f'<path d="M4 20h16M7 16v-5M12 16V7M17 16v-8" {s}/>',
        "lock": f'<rect x="5" y="11" width="14" height="9" rx="2" {s}/><path d="M8 11V7.5a4 4 0 0 1 8 0V11" {s}/>',
        "bell": f'<path d="M18 15H6l1.5-2.5V9.5a4.5 4.5 0 0 1 9 0v3L18 15zM10 18a2 2 0 0 0 4 0" {s}/>',
        "search": f'<circle cx="11" cy="11" r="6.5" {s}/><path d="M16 16l4.5 4.5" {s}/>',
        "spark": f'<path d="M12 3l2.2 6.2L20.5 11.5l-6.3 2.3L12 20l-2.2-6.2L3.5 11.5l6.3-2.3L12 3z" {s}/>',
        "check": f'<circle cx="12" cy="12" r="8.5" {s}/><path d="M8.5 12.3l2.3 2.3 4.7-5" {s}/>',
        "x": f'<circle cx="12" cy="12" r="8.5" {s}/><path d="M9 9l6 6M15 9l-6 6" {s}/>',
    }
    return icons.get(name, icons["box"])


def estimate_text_width(text: str, cjk_px: float = 11.4, ascii_px: float = 6.7) -> float:
    return sum(cjk_px if ord(ch) > 127 else ascii_px for ch in text)


def is_dark_theme(spec: dict[str, Any]) -> bool:
    return str(spec.get("theme", "light")).strip().lower() == "dark"


def resolve_preset(raw: dict[str, Any], default_preset: str = "platform", *, dark: bool = False) -> dict[str, Any]:
    palette = DARK_ZONE_PRESETS if dark else ZONE_PRESETS
    preset = palette.get(raw.get("preset", default_preset), palette["platform"])
    merged = {**preset, **raw}
    merged.setdefault("fill", "#111827" if dark else "#F8FAFC")
    merged.setdefault("stroke", "#64748B" if dark else "#94A3B8")
    merged.setdefault("dashed", False)
    merged.setdefault("title_color", "#F1F5F9" if dark else "#0F172A")
    merged.setdefault("theme", "#60A5FA" if dark else "#2563EB")
    return merged


# ---------------------------------------------------------------------------
# Shared SVG Components (Defs, Header, Footer Legend)
# ---------------------------------------------------------------------------
def build_defs(line_styles: dict[str, dict[str, str]], *, dark: bool = False) -> str:
    markers = []
    for key, st in line_styles.items():
        c = st["color"]
        markers.append(
            f'<marker id="arr-{key}" viewBox="0 0 10 10" refX="8.5" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{c}"/></marker>'
        )
    card_shadow_op = "0.42" if dark else "0.06"
    hub_shadow_col = "#3B82F6" if dark else "#2563EB"
    hub_shadow_op = "0.28" if dark else "0.12"
    return f"""  <defs>
    <filter id="card-shadow" x="-8%" y="-8%" width="116%" height="124%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#020617" flood-opacity="{card_shadow_op}"/>
    </filter>
    <filter id="hub-shadow" x="-6%" y="-6%" width="112%" height="116%">
      <feDropShadow dx="0" dy="4" stdDeviation="8" flood-color="{hub_shadow_col}" flood-opacity="{hub_shadow_op}"/>
    </filter>
    {''.join(markers)}
  </defs>"""


def build_header(spec: dict[str, Any], w: int) -> str:
    dark = is_dark_theme(spec)
    title = html.escape(spec.get("title", "系統架構與執行流程圖"))
    subtitle = html.escape(spec.get("subtitle", ""))
    emblem_kind = spec.get("emblem", "layers")
    emblem_bg = "#172554" if dark else "#EFF6FF"
    emblem_stroke = "#60A5FA" if dark else "#BFDBFE"
    emblem_col = "#60A5FA" if dark else "#2563EB"
    title_col = "#F8FAFC" if dark else "#0F172A"
    sub_col = "#CBD5E1" if dark else "#64748B"

    if emblem_kind == "quill":
        emblem_inner = (
            '<g transform="translate(40,32) scale(0.44)">'
            '<g transform="translate(64 0) scale(-1 1)">'
            f'<path d="M56 8C42 10 28 20 20 36l-3 7 6 3 6-4c11-7 19-16 23-24l-7 2 5-6c3-3 5-5 6-6z" fill="{emblem_col}"/>'
            f'<path d="M51 13L21 43" stroke="{emblem_bg}" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M17 43l5 3-3 4-5-3z" fill="#94A3B8"/>'
            '<path d="M14 47l5 3-11 8z" fill="#F59E0B"/>'
            '</g></g>'
        )
    else:
        emblem_inner = f'<g transform="translate(42,34)">{icon_svg(emblem_kind, emblem_col)}</g>'

    emblem = (
        f'<rect x="32" y="24" width="44" height="44" rx="12" fill="{emblem_bg}" stroke="{emblem_stroke}" stroke-width="1.2"/>'
        f'{emblem_inner}'
    )

    flow_svg = ""
    steps = spec.get("flow_steps") or []
    if steps:
        gap = 16
        pad = 16
        raw_widths = [
            int(st.get("width") or max(112, estimate_text_width(st["label"], 12.6, 7.2) + 50))
            for st in steps
        ]
        total_pills = sum(raw_widths)
        total_w = total_pills + gap * (len(steps) - 1) + pad * 2
        box_right = w - 32
        max_box_w = w - 790 - 32
        if total_w > max_box_w:
            scale = (max_box_w - pad * 2 - gap * (len(steps) - 1)) / total_pills
            raw_widths = [max(92, int(pw * scale)) for pw in raw_widths]
            total_w = sum(raw_widths) + gap * (len(steps) - 1) + pad * 2
        box_x = box_right - total_w
        sx = box_x + pad
        strip_fill = "#111827" if dark else "#F8FAFC"
        strip_stroke = "#334155" if dark else "#E2E8F0"
        pill_fill = "#1E293B" if dark else "#FFFFFF"
        pill_text = "#F8FAFC" if dark else "#1E293B"
        arrow_col = "#94A3B8"
        step_parts = [
            f'<rect x="{box_x}" y="18" width="{total_w}" height="62" rx="16" '
            f'fill="{strip_fill}" stroke="{strip_stroke}" stroke-width="1.2"/>'
        ]
        for i, (st, pw) in enumerate(zip(steps, raw_widths)):
            col = st.get("color", "#60A5FA" if dark else "#2563EB")
            num = html.escape(str(st.get("num", i + 1)))
            lbl = html.escape(st["label"])
            num_text_col = st.get("num_color", "#FFFFFF")
            step_parts.append(
                f'<rect x="{sx}" y="30" width="{pw}" height="38" rx="19" fill="{pill_fill}" stroke="{col}" stroke-width="1.5"/>'
                f'<circle cx="{sx + 20}" cy="49" r="11" fill="{col}"/>'
                f'<text x="{sx + 20}" y="53.2" text-anchor="middle" font-size="11.2" font-weight="800" fill="{num_text_col}">{num}</text>'
                f'<text x="{sx + 37}" y="53.3" font-size="12.2" font-weight="700" fill="{pill_text}">{lbl}</text>'
            )
            if i < len(steps) - 1:
                step_parts.append(
                    f'<line x1="{sx + pw + 2}" y1="49" x2="{sx + pw + gap - 3}" y2="49" '
                    f'stroke="{arrow_col}" stroke-width="1.6" marker-end="url(#arr-sync)"/>'
                )
            sx += pw + gap
        flow_svg = "\n    ".join(step_parts)

    return f"""  <g id="header">
    {emblem}
    <text x="90" y="45" font-size="{24 if dark else 22}" font-weight="800" fill="{title_col}">{title}</text>
    <text x="90" y="69" font-size="{13.8 if dark else 12.5}" font-weight="{600 if dark else 500}" fill="{sub_col}">{subtitle}</text>
    {flow_svg}
  </g>"""


def build_footer_legend(
    spec: dict[str, Any],
    line_styles: dict[str, dict[str, str]],
    w: int,
    h: int,
    *,
    default_badges: list[dict[str, str]] | None = None,
    default_badge_heading: str = "元件屬性：",
    default_line_keys: list[str] | None = None,
) -> str:
    legend = spec.get("legend", {})
    if legend is False:
        return ""
    badges = legend.get("badges", default_badges or DEFAULT_BADGE_LEGEND)
    badge_heading = html.escape(legend.get("badge_heading", default_badge_heading))
    line_heading = html.escape(legend.get("line_heading", "連線語意："))
    line_keys = legend.get("lines", default_line_keys or ["sync", "async", "infer", "dispatch", "artifact"])

    dark = is_dark_theme(spec)
    bar_fill = "#161C26" if dark else "#F8FAFC"
    bar_stroke = "#3B4C66" if dark else "#E2E8F0"
    heading_col = "#FFFFFF" if dark else "#0F172A"
    desc_col = "#F1F5F9" if dark else "#475569"
    div_col = "#475569" if dark else "#CBD5E1"
    f_head = "13" if dark else "12"
    f_item = "12.2" if dark else "11.2"

    bar_y = h - 76
    mid_y = bar_y + 27
    b_svg = []
    bx = 136 if dark else 132
    for b in badges:
        pw = max(44, int(estimate_text_width(b["text"], 11.2, 6.8) + 18))
        desc = html.escape(b["desc"])
        b_svg.append(
            f'<rect x="{bx}" y="{bar_y + 16}" width="{pw}" height="22" rx="11" '
            f'fill="{b["fill"]}" stroke="{b["stroke"]}" stroke-width="1.2"/>'
            f'<text x="{bx + pw / 2:.1f}" y="{bar_y + 31}" text-anchor="middle" '
            f'font-size="{10.8 if dark else 10.2}" font-weight="800" fill="{b["text_color"]}">{html.escape(b["text"])}</text>'
            f'<text x="{bx + pw + 8}" y="{bar_y + 31.5}" font-size="{f_item}" font-weight="600" fill="{desc_col}">{desc}</text>'
        )
        bx += pw + 8 + int(estimate_text_width(b["desc"], 12.2, 7.1)) + 20

    div_x = max(bx + 6, 780)
    l_svg = []
    line_heading_w = int(estimate_text_width(legend.get("line_heading", "連線語意："), 13.0 if dark else 12.0, 7.6 if dark else 7.2))
    lx = div_x + 16 + line_heading_w + 14
    remaining = (w - 32 - 16) - lx
    step_x = remaining // max(1, len(line_keys))
    for key in line_keys:
        st = line_styles[key]
        dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
        l_text_col = "#F8FAFC" if dark else st["color"]
        l_svg.append(
            f'<line x1="{lx}" y1="{mid_y}" x2="{lx + 30}" y2="{mid_y}" '
            f'stroke="{st["color"]}" stroke-width="{2.6 if dark else 2.2}"{dash} marker-end="url(#arr-{key})"/>'
            f'<text x="{lx + 38}" y="{bar_y + 31.5}" font-size="{f_item}" font-weight="700" '
            f'fill="{l_text_col}">{html.escape(st["label"])}</text>'
        )
        lx += step_x

    return f"""  <g id="footer-legend">
    <rect x="32" y="{bar_y}" width="{w - 64}" height="54" rx="14" fill="{bar_fill}" stroke="{bar_stroke}" stroke-width="1.2"/>
    <text x="52" y="{bar_y + 31.5}" font-size="{f_head}" font-weight="800" fill="{heading_col}">{badge_heading}</text>
    {''.join(b_svg)}
    <line x1="{div_x}" y1="{bar_y + 12}" x2="{div_x}" y2="{bar_y + 42}" stroke="{div_col}" stroke-width="1.2"/>
    <text x="{div_x + 16}" y="{bar_y + 31.5}" font-size="{f_head}" font-weight="800" fill="{heading_col}">{line_heading}</text>
    {''.join(l_svg)}
  </g>"""


def render_connector_svg(
    pts: list[list[int]] | list[tuple[int, int]],
    style: str,
    line_styles: dict[str, dict[str, str]],
    *,
    label: str = "",
    label_pos: list[int] | tuple[int, int] | None = None,
    bidir: bool = False,
    arrow_end: bool = True,
    pill_bg: str | None = None,
    pill_stroke: str | None = None,
    pill_text_color: str | None = None,
    stroke_width: float = 1.9,
) -> str:
    st = line_styles[style]
    col = st["color"]
    dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
    d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
    me = f' marker-end="url(#arr-{style})"' if arrow_end else ""
    ms = f' marker-start="url(#arr-{style})"' if bidir else ""
    seg = [f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{stroke_width}" stroke-linejoin="round"{dash}{ms}{me}/>']

    if label and label_pos:
        lx, ly = label_pos
        lines = label.split("\n")
        is_dark_pill = pill_text_color is not None
        f1 = 11.8 if is_dark_pill else 10.6
        f2 = 11.2 if is_dark_pill else 10.2
        max_w = max(int(estimate_text_width(ln, 12.2 if is_dark_pill else 11.3, 7.2 if is_dark_pill else 6.6) + 18) for ln in lines)
        w_est = max(44, max_w)
        h_est = (24 if is_dark_pill else 20) if len(lines) == 1 else (36 if is_dark_pill else 33)
        bg = pill_bg or "#FFFFFF"
        b_stroke = f' stroke="{pill_stroke}" stroke-width="1.3"' if pill_stroke else ""
        t_col = pill_text_color or col
        seg.append(
            f'<rect x="{lx - w_est / 2:.1f}" y="{ly - h_est / 2 - 1:.1f}" width="{w_est}" height="{h_est}" '
            f'rx="7" fill="{bg}" fill-opacity="0.98"{b_stroke}/>'
        )
        if len(lines) == 1:
            seg.append(
                f'<text x="{lx}" y="{ly + 3.8}" text-anchor="middle" font-size="{f1}" font-weight="700" '
                f'fill="{t_col}">{html.escape(lines[0])}</text>'
            )
        else:
            seg.append(
                f'<text x="{lx}" y="{ly - 3.2}" text-anchor="middle" font-size="{f2}" font-weight="700" '
                f'fill="{t_col}">{html.escape(lines[0])}</text>'
                f'<text x="{lx}" y="{ly + 11.2}" text-anchor="middle" font-size="{f2}" font-weight="700" '
                f'fill="{t_col}">{html.escape(lines[1])}</text>'
            )
    return "".join(seg)


# ===========================================================================
# MODE 1: ARCHITECTURE DIAGRAM (Multi-Topology: Layered Hub, Tiers, Pipeline, Bento)
# ===========================================================================
def resolve_zones(spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    dark = is_dark_theme(spec)
    zones: dict[str, dict[str, Any]] = {}
    for raw in spec.get("zones", []):
        merged = resolve_preset(raw, default_preset="platform", dark=dark)
        zones[merged["id"]] = merged
    return zones


def lint_architecture(spec: dict[str, Any], zones: dict[str, dict[str, Any]], w_max: int, h_max: int) -> list[str]:
    warnings: list[str] = []
    cards = spec.get("cards", [])

    for c in cards:
        z = zones.get(c["zone"])
        if not z:
            warnings.append(f"Card '{c['id']}' references unknown zone '{c['zone']}'.")
            continue
        if (
            c["x"] < z["x"]
            or c["y"] < z["y"] + 34
            or c["x"] + c["w"] > z["x"] + z["w"]
            or c["y"] + c["h"] > z["y"] + z["h"]
        ):
            warnings.append(f"Card '{c['id']}' overflows zone '{c['zone']}' bounds.")

    for i, a in enumerate(cards):
        for b in cards[i + 1 :]:
            if (
                a["x"] < b["x"] + b["w"]
                and a["x"] + a["w"] > b["x"]
                and a["y"] < b["y"] + b["h"]
                and a["y"] + a["h"] > b["y"]
            ):
                warnings.append(f"Cards '{a['id']}' and '{b['id']}' overlap.")

    for idx, conn in enumerate(spec.get("connectors", [])):
        pts = conn["points"]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 != x2 and y1 != y2:
                warnings.append(f"Connector #{idx} has non-orthogonal segment ({x1},{y1})->({x2},{y2}).")
                continue
            sx1, sx2 = min(x1, x2), max(x1, x2)
            sy1, sy2 = min(y1, y2), max(y1, y2)
            for c in cards:
                cx1, cy1, cx2, cy2 = c["x"] + 2, c["y"] + 2, c["x"] + c["w"] - 2, c["y"] + c["h"] - 2
                if x1 == x2:
                    if cx1 < x1 < cx2 and sy1 < cy2 and sy2 > cy1:
                        warnings.append(
                            f"Connector #{idx} vertical segment x={x1} [{sy1}..{sy2}] crosses card '{c['id']}'."
                        )
                    badge = c.get("badge", "自建")
                    if badge:
                        b_text = badge["text"] if isinstance(badge, dict) else str(badge)
                        pill_w = max(42, int(estimate_text_width(b_text, 10.6, 6.2) + 18))
                        px1 = c["x"] + c["w"] - pill_w - 10
                        px2 = px1 + pill_w
                        if px1 - 2 <= x1 <= px2 + 2 and sy1 < c["y"] + 10 and sy2 >= c["y"] - 10:
                            warnings.append(
                                f"Connector #{idx} vertical segment x={x1} collides with card '{c['id']}' top-right badge."
                            )
                else:
                    if cy1 < y1 < cy2 and sx1 < cx2 and sx2 > cx1:
                        warnings.append(
                            f"Connector #{idx} horizontal segment y={y1} [{sx1}..{sx2}] crosses card '{c['id']}'."
                        )
            if x1 == x2:
                for z in zones.values():
                    title_w = int(estimate_text_width(z["title"], 14.8, 8.6)) + 8
                    if z.get("title_align") == "center":
                        tx1 = z["x"] + (z["w"] - title_w) // 2
                    else:
                        tx1 = z["x"] + 16
                    tx2 = tx1 + title_w
                    ty1, ty2 = z["y"] + 10, z["y"] + 34
                    if tx1 <= x1 <= tx2 and sy1 < ty2 and sy2 > ty1:
                        warnings.append(
                            f"Connector #{idx} vertical segment x={x1} crosses zone '{z['id']}' title."
                        )
        if lp := conn.get("label_pos"):
            lx, ly = lp
            if not (0 < lx < w_max and 0 < ly < h_max):
                warnings.append(f"Connector #{idx} label_pos ({lx},{ly}) out of canvas.")

    return warnings


def build_zones(zones: dict[str, dict[str, Any]], *, dark: bool = False) -> str:
    parts = []
    for k, z in zones.items():
        is_hub = z.get("emphasis") == "hub"
        dash = ' stroke-dasharray="7,5"' if z["dashed"] and not is_hub else ""
        sw = "2.4" if is_hub else ("1.4" if dark else ("1.8" if z["dashed"] else "1.4"))
        filt = ' filter="url(#hub-shadow)"' if is_hub else ""
        if z.get("title_align") == "center":
            tx = z["x"] + z["w"] / 2
            anchor = ' text-anchor="middle"'
        else:
            tx = z["x"] + 20
            anchor = ""
        subtitle = z.get("subtitle", "")
        sub_el = ""
        if subtitle:
            sub_x = z["x"] + z["w"] - 18
            sub_col = "#CBD5E1" if dark else z["theme"]
            sub_op = "0.95" if dark else "0.85"
            sub_el = (
                f'<text x="{sub_x}" y="{z["y"] + 27}" text-anchor="end" font-size="{12.0 if dark else 11}" '
                f'font-weight="600" fill="{sub_col}" opacity="{sub_op}">{html.escape(subtitle)}</text>'
            )
        parts.append(
            f'<g id="zone-{html.escape(k)}">'
            f'<rect x="{z["x"]}" y="{z["y"]}" width="{z["w"]}" height="{z["h"]}" rx="20" '
            f'fill="{z["fill"]}" stroke="{z["stroke"]}" stroke-width="{sw}"{dash}{filt}/>'
            f'<text x="{tx}" y="{z["y"] + 28}"{anchor} font-size="{16.0 if dark else 14.5}" font-weight="800" '
            f'fill="{z["title_color"]}">{html.escape(z["title"])}</text>'
            f'{sub_el}'
            f'</g>'
        )
    return "  " + "\n  ".join(parts)


def build_cards(spec: dict[str, Any], zones: dict[str, dict[str, Any]]) -> str:
    dark = is_dark_theme(spec)
    parts = []
    for c in spec.get("cards", []):
        z = zones[c["zone"]]
        theme = c.get("color") or z["theme"]
        badge = c.get("badge", "自建")
        is_primary = c.get("emphasis") == "primary"

        card_fill = ("#1E3358" if is_primary else "#243044") if dark else ("#EFF6FF" if is_primary else "#FFFFFF")
        title_col = "#FFFFFF" if dark else "#0F172A"
        sub_col = "#E2E8F0" if dark else "#64748B"

        if isinstance(badge, dict):
            b_text = badge["text"]
            pill_fill = badge.get("fill", theme)
            pill_stroke = badge.get("stroke", pill_fill)
            pill_text = badge.get("text_color", "#0F172A" if dark else "#FFFFFF")
            card_stroke = badge.get("card_stroke", "#3B4C66" if dark else pill_stroke)
            card_sw = str(badge.get("card_sw", 2.2 if is_primary else (1.3 if dark else 2)))
            card_dash = ' stroke-dasharray="5,3.5"' if badge.get("card_dashed") else ""
            card_filter = ' filter="url(#card-shadow)"' if badge.get("shadow") else ""
            icon_bg = badge.get("icon_bg", "#131C2B" if dark else z["fill"])
            icon_col = badge.get("icon_col", theme)
        elif badge in ("自建", "Built-in", "Core") or not badge:
            b_text = str(badge or "")
            if dark:
                card_stroke = "#60A5FA" if is_primary else "#3E506B"
                card_sw, card_dash = ("2.2" if is_primary else "1.3"), ""
                card_filter = ' filter="url(#card-shadow)"'
                pill_fill, pill_stroke, pill_text = "#334155", theme, "#F8FAFC"
                icon_bg = "#142647" if is_primary else "#151F30"
                icon_col = theme
            else:
                card_stroke, card_sw, card_dash = theme, ("2.4" if is_primary else "2"), ""
                card_filter = ' filter="url(#card-shadow)"' if is_primary else ""
                pill_fill, pill_stroke, pill_text = theme, theme, "#FFFFFF"
                icon_bg, icon_col = ("#DBEAFE" if is_primary else z["fill"]), theme
        elif badge in ("外部服務", "Cloud"):
            b_text = badge
            c_col = "#22D3EE" if dark else "#0891B2"
            card_stroke, card_sw, card_dash, card_filter = (("#3E506B" if dark else c_col), ("1.3" if dark else "2"), "", (' filter="url(#card-shadow)"' if dark else ""))
            pill_fill, pill_stroke, pill_text = ("#164E63" if dark else c_col), c_col, ("#ECFEFF" if dark else "#FFFFFF")
            icon_bg, icon_col = ("#0E2F3D" if dark else "#ECFEFF"), c_col
        elif badge in ("開源", "OSS", "Mirror"):
            b_text = badge
            if dark:
                card_stroke, card_sw, card_dash, card_filter = "#4B5E7A", "1.3", "", ' filter="url(#card-shadow)"'
                pill_fill, pill_stroke, pill_text = "#1E293B", "#94A3B8", "#F8FAFC"
                icon_bg, icon_col = "#151F30", "#E2E8F0"
            else:
                card_stroke, card_sw, card_dash, card_filter = "#CBD5E1", "1.2", "", ' filter="url(#card-shadow)"'
                pill_fill, pill_stroke, pill_text = "#D9DEE4", "#CBD5E1", "#334155"
                icon_bg, icon_col = "#F1F5F9", "#475569"
        else:  # 外部 / External
            b_text = badge
            if dark:
                card_stroke, card_sw, card_dash, card_filter = "#64748B", "1.4", ' stroke-dasharray="5,3.5"', ' filter="url(#card-shadow)"'
                pill_fill, pill_stroke, pill_text = "#0F172A", "#94A3B8", "#F8FAFC"
                icon_bg, icon_col = "#151F30", "#E2E8F0"
            else:
                card_stroke, card_sw, card_dash, card_filter = "#94A3B8", "1.4", ' stroke-dasharray="5,3.5"', ""
                pill_fill, pill_stroke, pill_text = "#FFFFFF", "#94A3B8", "#64748B"
                icon_bg, icon_col = "#F1F5F9", "#64748B"

        accent_el = ""
        if dark:
            accent_el = (
                f'<rect x="{c["x"] + 1}" y="{c["y"] + 8}" width="4" height="{c["h"] - 16}" '
                f'rx="2" fill="{theme}"/>'
            )

        badge_el = ""
        if b_text:
            pill_w = max(46, int(estimate_text_width(b_text, 10.8, 6.8) + 18))
            px = c["x"] + c["w"] - pill_w - 10
            py = c["y"] - 10
            ph = 20
            badge_el = (
                f'<rect x="{px}" y="{py}" width="{pill_w}" height="{ph}" rx="10" '
                f'fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1.2"/>'
                f'<text x="{px + pill_w / 2:.1f}" y="{py + 14.0}" text-anchor="middle" '
                f'font-size="{10.6 if dark else 10.2}" font-weight="700" fill="{pill_text}">{html.escape(b_text)}</text>'
            )

        ix = c["x"] + (16 if dark else 12)
        iy = c["y"] + (c["h"] - 36) // 2
        tx = ix + 44
        sub = c.get("sub", "")
        ty_title = c["y"] + (c["h"] // 2 - 4 if sub else c["h"] // 2 + 5)
        ty_sub = c["y"] + c["h"] // 2 + (18 if dark else 16)
        sub_el = (
            f'<text x="{tx}" y="{ty_sub}" font-size="{12.4 if dark else 10.6}" font-weight="{600 if dark else 500}" fill="{sub_col}">'
            f'{html.escape(sub)}</text>'
            if sub
            else ""
        )

        parts.append(
            f'<g id="card-{html.escape(c["id"])}">'
            f'<rect x="{c["x"]}" y="{c["y"]}" width="{c["w"]}" height="{c["h"]}" rx="12" '
            f'fill="{card_fill}" stroke="{card_stroke}" stroke-width="{card_sw}"{card_dash}{card_filter}/>'
            f'{accent_el}'
            f'<rect x="{ix}" y="{iy}" width="36" height="36" rx="9" fill="{icon_bg}"/>'
            f'<g transform="translate({ix + 6},{iy + 6})">{icon_svg(c.get("icon", "box"), icon_col)}</g>'
            f'<text x="{tx}" y="{ty_title}" font-size="{15.2 if dark else 13.2}" font-weight="700" fill="{title_col}">'
            f'{html.escape(c["title"])}</text>'
            f'{sub_el}{badge_el}'
            f'</g>'
        )
    return "  " + "\n  ".join(parts)


def build_architecture_svg(spec: dict[str, Any], line_styles: dict[str, dict[str, str]]) -> tuple[str, list[str], int, int]:
    dark = is_dark_theme(spec)
    canvas = spec.get("canvas", {})
    w = int(canvas.get("width", 1920))
    zones = resolve_zones(spec)
    raw_h = canvas.get("height", 1080)
    if raw_h == "auto":
        max_b = max((z["y"] + z["h"] for z in zones.values()), default=980)
        h = max(1080, int(max_b) + 100)
    else:
        h = int(raw_h)
    warnings = lint_architecture(spec, zones, w, h)
    conn_parts = [
        render_connector_svg(
            c["points"],
            c.get("style", "sync"),
            line_styles,
            label=c.get("label", ""),
            label_pos=c.get("label_pos"),
            bidir=bool(c.get("bidir", False)),
            arrow_end=bool(c.get("arrow_end", True)),
            pill_bg=c.get("pill_bg", "#161C26" if dark else "#FFFFFF"),
            pill_stroke=c.get("pill_stroke", line_styles[c.get("style", "sync")]["color"] if dark else None),
            pill_text_color=("#FFFFFF" if dark else None),
            stroke_width=2.3 if dark else 1.9,
        )
        for c in spec.get("connectors", [])
    ]
    connectors_svg = "  " + "\n  ".join(conn_parts) if conn_parts else ""
    body = f"""{build_header(spec, w)}
{build_zones(zones, dark=dark)}
{connectors_svg}
{build_cards(spec, zones)}
{build_footer_legend(spec, line_styles, w, h)}"""
    return body, warnings, w, h


# ===========================================================================
# MODE 2: FLOWCHART DIAGRAM (Swimlanes, Terminators, Decisions, Processes, Data)
# ===========================================================================
def _node_anchor(node: dict[str, Any], side: str, offset: int = 0) -> tuple[int, int]:
    x, y, w, h = int(node["x"]), int(node["y"]), int(node["w"]), int(node["h"])
    cx, cy = x + w // 2, y + h // 2
    if side == "top":
        return (cx + offset, y)
    if side == "bottom":
        return (cx + offset, y + h)
    if side == "left":
        return (x, cy + offset)
    if side == "right":
        return (x + w, cy + offset)
    return (cx, cy)


def resolve_flowchart_edge_points(edge: dict[str, Any], node_map: dict[str, dict[str, Any]]) -> list[tuple[int, int]]:
    if "points" in edge:
        return [(int(x), int(y)) for x, y in edge["points"]]
    src = node_map[edge["from"]]
    dst = node_map[edge["to"]]
    fs = edge.get("from_side", "right")
    ts = edge.get("to_side", "left")
    p1 = _node_anchor(src, fs, int(edge.get("from_offset", 0)))
    p2 = _node_anchor(dst, ts, int(edge.get("to_offset", 0)))

    if via := edge.get("via"):
        return [p1, *[(int(x), int(y)) for x, y in via], p2]

    if p1[0] == p2[0] or p1[1] == p2[1]:
        return [p1, p2]

    if "elbow_x" in edge:
        ex = int(edge["elbow_x"])
        return [p1, (ex, p1[1]), (ex, p2[1]), p2]
    if "elbow_y" in edge:
        ey = int(edge["elbow_y"])
        return [p1, (p1[0], ey), (p2[0], ey), p2]

    if fs in ("left", "right") and ts in ("left", "right"):
        mx = (p1[0] + p2[0]) // 2
        return [p1, (mx, p1[1]), (mx, p2[1]), p2]
    if fs in ("top", "bottom") and ts in ("top", "bottom"):
        my = (p1[1] + p2[1]) // 2
        return [p1, (p1[0], my), (p2[0], my), p2]
    if fs in ("left", "right"):
        return [p1, (p2[0], p1[1]), p2]
    return [p1, (p1[0], p2[1]), p2]


def _default_edge_label_pos(pts: list[tuple[int, int]]) -> tuple[int, int]:
    best_len = -1
    best_mid = pts[0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dist = abs(x2 - x1) + abs(y2 - y1)
        if dist > best_len:
            best_len = dist
            best_mid = ((x1 + x2) // 2, (y1 + y2) // 2)
    return best_mid


def lint_flowchart(
    spec: dict[str, Any],
    lanes: dict[str, dict[str, Any]],
    node_map: dict[str, dict[str, Any]],
    resolved_edges: list[tuple[dict[str, Any], list[tuple[int, int]]]],
    w_max: int,
    h_max: int,
) -> list[str]:
    warnings: list[str] = []
    nodes = list(node_map.values())

    for n in nodes:
        if lane_id := n.get("lane"):
            ln = lanes.get(lane_id)
            if not ln:
                warnings.append(f"Node '{n['id']}' references unknown lane '{lane_id}'.")
            else:
                top_pad = 36 if ln.get("title") else 8
                if (
                    n["x"] < ln["x"]
                    or n["y"] < ln["y"] + top_pad
                    or n["x"] + n["w"] > ln["x"] + ln["w"]
                    or n["y"] + n["h"] > ln["y"] + ln["h"]
                ):
                    warnings.append(f"Node '{n['id']}' overflows lane '{lane_id}' bounds.")

    for i, a in enumerate(nodes):
        for b in nodes[i + 1 :]:
            if (
                a["x"] < b["x"] + b["w"]
                and a["x"] + a["w"] > b["x"]
                and a["y"] < b["y"] + b["h"]
                and a["y"] + a["h"] > b["y"]
            ):
                warnings.append(f"Nodes '{a['id']}' and '{b['id']}' overlap.")

    for idx, (edge, pts) in enumerate(resolved_edges):
        src_id, dst_id = edge.get("from"), edge.get("to")
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 != x2 and y1 != y2:
                warnings.append(f"Edge #{idx} has non-orthogonal segment ({x1},{y1})->({x2},{y2}).")
                continue
            sx1, sx2 = min(x1, x2), max(x1, x2)
            sy1, sy2 = min(y1, y2), max(y1, y2)
            for n in nodes:
                # Endpoints are allowed to touch source/target borders; strictly check interior of other nodes
                pad = 6 if n.get("shape") == "decision" else 3
                nx1, ny1, nx2, ny2 = n["x"] + pad, n["y"] + pad, n["x"] + n["w"] - pad, n["y"] + n["h"] - pad
                if n["id"] in (src_id, dst_id):
                    # Still disallow crossing straight through the center of src/dst
                    nx1, ny1 = n["x"] + n["w"] // 4, n["y"] + n["h"] // 4
                    nx2, ny2 = n["x"] + (3 * n["w"]) // 4, n["y"] + (3 * n["h"]) // 4
                if x1 == x2:
                    if nx1 < x1 < nx2 and sy1 < ny2 and sy2 > ny1:
                        warnings.append(f"Edge #{idx} vertical segment x={x1} [{sy1}..{sy2}] crosses node '{n['id']}'.")
                else:
                    if ny1 < y1 < ny2 and sx1 < nx2 and sx2 > nx1:
                        warnings.append(f"Edge #{idx} horizontal segment y={y1} [{sx1}..{sx2}] crosses node '{n['id']}'.")
        if lp := edge.get("label_pos"):
            lx, ly = lp
            if not (0 < lx < w_max and 0 < ly < h_max):
                warnings.append(f"Edge #{idx} label_pos ({lx},{ly}) out of canvas.")

    return warnings


def build_flowchart_lanes(lanes: dict[str, dict[str, Any]]) -> str:
    parts = []
    for k, ln in lanes.items():
        dash = ' stroke-dasharray="7,5"' if ln["dashed"] else ""
        sw = "1.6" if ln["dashed"] else "1.4"
        accent = (
            f'<rect x="{ln["x"]}" y="{ln["y"]}" width="7" height="{ln["h"]}" rx="3.5" fill="{ln["theme"]}" opacity="0.85"/>'
            if ln.get("accent_bar", True)
            else ""
        )
        title_el = ""
        if ln.get("title"):
            title_el = (
                f'<text x="{ln["x"] + 22}" y="{ln["y"] + 27}" font-size="14" font-weight="800" '
                f'fill="{ln["title_color"]}">{html.escape(ln["title"])}</text>'
            )
        sub_el = ""
        if ln.get("subtitle"):
            sub_el = (
                f'<text x="{ln["x"] + ln["w"] - 18}" y="{ln["y"] + 26}" text-anchor="end" font-size="11" '
                f'font-weight="600" fill="{ln["theme"]}" opacity="0.82">{html.escape(ln["subtitle"])}</text>'
            )
        parts.append(
            f'<g id="lane-{html.escape(k)}">'
            f'<rect x="{ln["x"]}" y="{ln["y"]}" width="{ln["w"]}" height="{ln["h"]}" rx="18" '
            f'fill="{ln["fill"]}" stroke="{ln["stroke"]}" stroke-width="{sw}"{dash}/>'
            f'{accent}{title_el}{sub_el}'
            f'</g>'
        )
    return "  " + "\n  ".join(parts)


def build_flowchart_nodes(spec: dict[str, Any], lanes: dict[str, dict[str, Any]]) -> str:
    parts = []
    for n in spec.get("nodes", []):
        shape = n.get("shape", "process")
        lane = lanes.get(n.get("lane", ""), {})
        if shape == "decision":
            preset_name = n.get("preset") or "decision"
        else:
            preset_name = n.get("preset") or lane.get("preset") or "platform"
        pr = resolve_preset({"preset": preset_name})
        theme = n.get("color") or pr["theme"]
        fill = n.get("fill") or ("#FFFBEB" if shape == "decision" else ("#EFF6FF" if shape in ("start", "end") else "#FFFFFF"))
        x, y, w, h = int(n["x"]), int(n["y"]), int(n["w"]), int(n["h"])
        cx, cy = x + w / 2, y + h / 2
        title = n.get("title", "")
        sub = n.get("sub", "")
        icon = n.get("icon", "")
        gid = html.escape(n["id"])

        if shape in ("start", "end"):
            solid = shape == "start" or n.get("solid", False)
            r_fill = theme if solid else fill
            t_col = "#FFFFFF" if solid else "#0F172A"
            s_col = "#DBEAFE" if solid else "#64748B"
            rx = h / 2
            icon_el = ""
            tx = cx
            anchor = ' text-anchor="middle"'
            if icon:
                ix = x + 16
                iy = y + (h - 28) // 2
                icon_el = (
                    f'<g transform="translate({ix + 2},{iy + 2})">{icon_svg(icon, "#FFFFFF" if solid else theme)}</g>'
                )
                tx = cx + 10
            ty_t = cy + (-4 if sub else 4.5)
            sub_el = (
                f'<text x="{tx}" y="{cy + 14}"{anchor} font-size="10.4" font-weight="500" fill="{s_col}">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            parts.append(
                f'<g id="node-{gid}">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx:.1f}" '
                f'fill="{r_fill}" stroke="{theme}" stroke-width="2" filter="url(#card-shadow)"/>'
                f'{icon_el}'
                f'<text x="{tx}" y="{ty_t}"{anchor} font-size="13.2" font-weight="800" fill="{t_col}">{html.escape(title)}</text>'
                f'{sub_el}</g>'
            )

        elif shape == "decision":
            pts_str = f"{cx:.1f},{y} {x + w},{cy:.1f} {cx:.1f},{y + h} {x},{cy:.1f}"
            lines = title.split("\n")
            if len(lines) == 1:
                ty = cy + (-2 if sub else 4.5)
                t_svg = f'<text x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="12.6" font-weight="800" fill="#78350F">{html.escape(lines[0])}</text>'
                sub_y = cy + 16
            else:
                t_svg = (
                    f'<text x="{cx:.1f}" y="{cy - 4:.1f}" text-anchor="middle" font-size="12.2" font-weight="800" fill="#78350F">{html.escape(lines[0])}</text>'
                    f'<text x="{cx:.1f}" y="{cy + 12:.1f}" text-anchor="middle" font-size="12.2" font-weight="800" fill="#78350F">{html.escape(lines[1])}</text>'
                )
                sub_y = cy + 27
            sub_el = (
                f'<text x="{cx:.1f}" y="{sub_y:.1f}" text-anchor="middle" font-size="10" font-weight="600" fill="#92400E">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            parts.append(
                f'<g id="node-{gid}">'
                f'<polygon points="{pts_str}" fill="{fill}" stroke="{theme}" stroke-width="2.1" stroke-linejoin="round" filter="url(#card-shadow)"/>'
                f'{t_svg}{sub_el}</g>'
            )

        elif shape in ("database", "data"):
            ry = 11
            body_d = (
                f"M {x},{y + ry} L {x},{y + h - ry} "
                f"A {w / 2:.1f},{ry} 0 0 0 {x + w},{y + h - ry} "
                f"L {x + w},{y + ry} Z"
            )
            ty_t = y + ry + (h - 2 * ry) / 2 + (-3 if sub else 4.5)
            sub_el = (
                f'<text x="{cx:.1f}" y="{ty_t + 17:.1f}" text-anchor="middle" font-size="10.4" font-weight="500" fill="#475569">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            parts.append(
                f'<g id="node-{gid}">'
                f'<path d="{body_d}" fill="#ECFDF5" stroke="{theme}" stroke-width="2" filter="url(#card-shadow)"/>'
                f'<ellipse cx="{cx:.1f}" cy="{y + ry}" rx="{w / 2:.1f}" ry="{ry}" fill="#D1FAE5" stroke="{theme}" stroke-width="2"/>'
                f'<text x="{cx:.1f}" y="{ty_t:.1f}" text-anchor="middle" font-size="12.8" font-weight="800" fill="#0F172A">{html.escape(title)}</text>'
                f'{sub_el}</g>'
            )

        elif shape == "subroutine":
            inset = 12
            ix = x + inset + 8
            iy = y + (h - 32) // 2
            tx = (ix + 38) if icon else cx
            anchor = "" if icon else ' text-anchor="middle"'
            icon_el = (
                f'<rect x="{ix}" y="{iy}" width="32" height="32" rx="8" fill="{pr["fill"]}"/>'
                f'<g transform="translate({ix + 4},{iy + 4})">{icon_svg(icon, theme)}</g>'
                if icon
                else ""
            )
            ty_t = cy + (-4 if sub else 4.5)
            sub_el = (
                f'<text x="{tx}" y="{cy + 15}"{anchor} font-size="10.4" font-weight="500" fill="#64748B">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            parts.append(
                f'<g id="node-{gid}">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" stroke="{theme}" stroke-width="2" filter="url(#card-shadow)"/>'
                f'<line x1="{x + inset}" y1="{y}" x2="{x + inset}" y2="{y + h}" stroke="{theme}" stroke-width="1.6"/>'
                f'<line x1="{x + w - inset}" y1="{y}" x2="{x + w - inset}" y2="{y + h}" stroke="{theme}" stroke-width="1.6"/>'
                f'{icon_el}'
                f'<text x="{tx}" y="{ty_t}"{anchor} font-size="12.8" font-weight="700" fill="#0F172A">{html.escape(title)}</text>'
                f'{sub_el}</g>'
            )

        else:  # process or note
            is_note = shape == "note"
            dash = ' stroke-dasharray="5,3.5"' if is_note else ""
            bg = "#F8FAFC" if is_note else fill
            ix = x + 12
            iy = y + (h - 34) // 2
            tx = (ix + 42) if icon else cx
            anchor = "" if icon else ' text-anchor="middle"'
            icon_el = (
                f'<rect x="{ix}" y="{iy}" width="34" height="34" rx="8" fill="{pr["fill"]}"/>'
                f'<g transform="translate({ix + 5},{iy + 5})">{icon_svg(icon, theme)}</g>'
                if icon
                else ""
            )
            ty_t = cy + (-4 if sub else 4.5)
            sub_el = (
                f'<text x="{tx}" y="{cy + 15}"{anchor} font-size="10.4" font-weight="500" fill="#64748B">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            badge_el = ""
            if b_text := n.get("badge"):
                pw = max(40, int(estimate_text_width(str(b_text), 10.2, 6.0) + 16))
                px = x + w - pw - 10
                py = y - 10
                badge_el = (
                    f'<rect x="{px}" y="{py}" width="{pw}" height="20" rx="10" fill="{theme}" stroke="{theme}" stroke-width="1"/>'
                    f'<text x="{px + pw / 2:.1f}" y="{py + 13.8}" text-anchor="middle" font-size="10" font-weight="700" fill="#FFFFFF">{html.escape(str(b_text))}</text>'
                )
            parts.append(
                f'<g id="node-{gid}">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{bg}" stroke="{theme}" '
                f'stroke-width="{1.5 if is_note else 2}"{dash} filter="url(#card-shadow)"/>'
                f'{icon_el}'
                f'<text x="{tx}" y="{ty_t}"{anchor} font-size="13" font-weight="700" fill="#0F172A">{html.escape(title)}</text>'
                f'{sub_el}{badge_el}</g>'
            )
    return "  " + "\n  ".join(parts)


def build_flowchart_svg(spec: dict[str, Any], line_styles: dict[str, dict[str, str]]) -> tuple[str, list[str], int, int]:
    canvas = spec.get("canvas", {})
    w = int(canvas.get("width", 1920))
    lanes = {raw["id"]: resolve_preset(raw, default_preset="platform") for raw in spec.get("lanes", [])}
    node_map = {n["id"]: n for n in spec.get("nodes", [])}

    raw_h = canvas.get("height", "auto")
    if raw_h == "auto":
        max_lane = max((ln["y"] + ln["h"] for ln in lanes.values()), default=0)
        max_node = max((n["y"] + n["h"] for n in node_map.values()), default=920)
        h = max(1080, int(max(max_lane, max_node)) + 104)
    else:
        h = int(raw_h)

    resolved_edges = [(e, resolve_flowchart_edge_points(e, node_map)) for e in spec.get("edges", [])]
    warnings = lint_flowchart(spec, lanes, node_map, resolved_edges, w, h)

    edge_parts = []
    for e, pts in resolved_edges:
        style = e.get("style", "sync")
        lbl = e.get("label", "")
        lp = e.get("label_pos") or (_default_edge_label_pos(pts) if lbl else None)
        pill_bg = e.get("pill_bg")
        pill_stroke = e.get("pill_stroke")
        if lbl and not pill_bg:
            if style == "dispatch":
                pill_bg, pill_stroke = "#ECFDF5", "#059669"
            elif style == "artifact":
                pill_bg, pill_stroke = "#FEF2F2", "#DC2626"
            elif style == "infer":
                pill_bg, pill_stroke = "#EFF6FF", "#2563EB"
            elif style == "async":
                pill_bg, pill_stroke = "#FFF7ED", "#EA580C"
            else:
                pill_bg, pill_stroke = "#FFFFFF", "#CBD5E1"
        edge_parts.append(
            render_connector_svg(
                pts,
                style,
                line_styles,
                label=lbl,
                label_pos=lp,
                bidir=bool(e.get("bidir", False)),
                arrow_end=bool(e.get("arrow_end", True)),
                pill_bg=pill_bg,
                pill_stroke=pill_stroke,
            )
        )

    lanes_svg = build_flowchart_lanes(lanes) if lanes else ""
    edges_svg = "  " + "\n  ".join(edge_parts) if edge_parts else ""
    nodes_svg = build_flowchart_nodes(spec, lanes)
    legend_svg = build_footer_legend(
        spec,
        line_styles,
        w,
        h,
        default_badges=DEFAULT_FLOWCHART_LEGEND,
        default_badge_heading="節點語意：",
    )
    body = f"""{build_header(spec, w)}
{lanes_svg}
{edges_svg}
{nodes_svg}
{legend_svg}"""
    return body, warnings, w, h


# ===========================================================================
# MODE 3: SEQUENCE DIAGRAM (Lifelines, Activations, Frames, Self-Calls, Notes)
# ===========================================================================
def build_sequence_svg(spec: dict[str, Any], line_styles: dict[str, dict[str, str]]) -> tuple[str, list[str], int, int]:
    warnings: list[str] = []
    canvas = spec.get("canvas", {})
    w = int(canvas.get("width", 1920))
    participants = spec.get("participants", [])
    steps = spec.get("steps", [])
    frames = spec.get("frames", [])
    activations = spec.get("activations", [])

    if not participants:
        warnings.append("Sequence diagram has no participants.")
        return build_header(spec, w), warnings, w, 1080

    n_p = len(participants)
    margin_x = int(spec.get("margin_x", 56))
    card_w = min(236, int((w - margin_x * 2 - (n_p - 1) * 28) / max(1, n_p)))
    span = (w - margin_x * 2 - card_w) / max(1, n_p - 1) if n_p > 1 else 0
    p_top_y = 112
    p_h = 68

    p_map: dict[str, dict[str, Any]] = {}
    for i, raw in enumerate(participants):
        pr = resolve_preset(raw, default_preset="platform")
        px = int(round(margin_x + i * span))
        pr["x"] = px
        pr["w"] = card_w
        pr["cx"] = px + card_w // 2
        pr["idx"] = i
        p_map[pr["id"]] = pr

    # Map frame start/end & divider positions to allocate generous vertical breathing room
    starts_at: dict[int, int] = {}
    ends_at: dict[int, int] = {}
    dividers_before: dict[int, list[tuple[dict[str, Any], dict[str, Any]]]] = {}
    for f_idx, fr in enumerate(frames):
        fs, fe = int(fr["from_step"]), int(fr["to_step"])
        if fs > fe or fs < 0 or fe >= len(steps):
            warnings.append(f"Frame #{f_idx} step range [{fs}..{fe}] out of bounds (0..{len(steps) - 1}).")
        starts_at[fs] = starts_at.get(fs, 0) + 1
        ends_at[fe] = ends_at.get(fe, 0) + 1
        for div in fr.get("dividers", []):
            bs = int(div["before_step"])
            dividers_before.setdefault(bs, []).append((fr, div))
        for pid in fr.get("participants", []):
            if pid not in p_map:
                warnings.append(f"Frame #{f_idx} references unknown participant '{pid}'.")

    # Compute step Y coordinates dynamically
    row_gap = int(spec.get("row_gap", 56))
    cur_y = p_top_y + p_h + 34
    step_ys: list[int] = []
    divider_ys: list[tuple[dict[str, Any], dict[str, Any], int]] = []
    for idx, st in enumerate(steps):
        if idx in starts_at:
            cur_y += 42 * starts_at[idx]
        if idx in dividers_before:
            for fr, div in dividers_before[idx]:
                cur_y += 18
                divider_ys.append((fr, div, cur_y))
                cur_y += 32
        kind = st.get("kind", "message")
        if kind == "phase":
            cur_y += 10
            step_ys.append(cur_y)
            cur_y += 42
        elif kind == "note":
            lines = st.get("text", "").split("\n")
            nh = 26 + 15 * len(lines)
            step_ys.append(cur_y + nh // 2)
            cur_y += nh + 18
        else:
            is_self = st.get("from") == st.get("to")
            has_sub = bool(st.get("sub"))
            step_ys.append(cur_y + 12)
            cur_y += (row_gap + (14 if is_self else 0) + (10 if has_sub else 0))
        if idx in ends_at:
            cur_y += 18 * ends_at[idx]

    footer_p_y = cur_y + 18
    raw_h = canvas.get("height", "auto")
    if raw_h == "auto":
        h = max(1080, footer_p_y + 48 + 94)
    else:
        h = int(raw_h)
        if footer_p_y + 48 > h - 84:
            warnings.append(f"Sequence content bottom ({footer_p_y + 48}) overflows fixed canvas height ({h}).")

    # 1. Lifelines
    lifeline_parts = []
    for p in p_map.values():
        lifeline_parts.append(
            f'<line x1="{p["cx"]}" y1="{p_top_y + p_h}" x2="{p["cx"]}" y2="{footer_p_y}" '
            f'stroke="#CBD5E1" stroke-width="1.8" stroke-dasharray="6,5"/>'
        )

    # 2. Combined Frames (split into background box vs foreground tags/dividers so activations never strike text)
    frame_order = sorted(
        enumerate(frames),
        key=lambda item: (int(item[1]["to_step"]) - int(item[1]["from_step"])),
        reverse=True,
    )
    frame_bounds: dict[int, tuple[int, int, int, int]] = {}
    frame_bg_parts: list[str] = []
    frame_fg_parts: list[str] = []
    for depth_rank, (f_idx, fr) in enumerate(frame_order):
        fs, fe = max(0, int(fr["from_step"])), min(len(steps) - 1, int(fr["to_step"]))
        pids = [pid for pid in fr.get("participants", []) if pid in p_map]
        if not pids:
            pids = list(p_map.keys())
        min_cx = min(p_map[pid]["cx"] for pid in pids)
        max_cx = max(p_map[pid]["cx"] for pid in pids)
        inset = int(fr.get("inset", 0))
        pad_x = max(24, 68 - inset * 14)
        fx1 = max(36, min_cx - pad_x)
        fx2 = min(w - 36, max_cx + pad_x)
        fy1 = step_ys[fs] - 48 - inset * 4
        fy2 = step_ys[fe] + 30 + (16 if steps[fe].get("from") == steps[fe].get("to") else 0) + inset * 4
        frame_bounds[id(fr)] = (fx1, fy1, fx2, fy2)

        kind = fr.get("kind", "loop").lower()
        tag_fill, border_col, bg_tint = FRAME_COLORS.get(kind, ("#4F46E5", "#818CF8", "#EEF2FF"))
        if custom_col := fr.get("color"):
            tag_fill = custom_col
            border_col = custom_col
        tag_text = kind.upper()
        tag_w = max(54, int(estimate_text_width(tag_text, 10.6, 7.2) + 20))
        raw_lbl = fr.get("label", "")
        lbl = html.escape(raw_lbl)
        lbl_pill_w = max(60, int(estimate_text_width(raw_lbl, 11.6, 6.8) + 18)) if raw_lbl else 0
        frame_bg_parts.append(
            f'<g id="frame-bg-{f_idx}">'
            f'<rect x="{fx1}" y="{fy1}" width="{fx2 - fx1}" height="{fy2 - fy1}" rx="14" '
            f'fill="{bg_tint}" fill-opacity="0.48" stroke="{border_col}" stroke-width="1.6"/>'
            f'</g>'
        )
        lbl_el = (
            f'<rect x="{fx1 + tag_w + 10}" y="{fy1 + 3}" width="{lbl_pill_w}" height="20" rx="6" '
            f'fill="#FFFFFF" fill-opacity="0.95"/>'
            f'<text x="{fx1 + tag_w + 18}" y="{fy1 + 16.5}" font-size="11.4" font-weight="700" '
            f'fill="{tag_fill}">{lbl}</text>'
            if raw_lbl
            else ""
        )
        frame_fg_parts.append(
            f'<g id="frame-fg-{f_idx}">'
            f'<path d="M {fx1},{fy1 + 14} Q {fx1},{fy1} {fx1 + 14},{fy1} L {fx1 + tag_w + 10},{fy1} '
            f'L {fx1 + tag_w},{fy1 + 24} L {fx1},{fy1 + 24} Z" fill="{tag_fill}"/>'
            f'<text x="{fx1 + tag_w / 2:.1f}" y="{fy1 + 16}" text-anchor="middle" '
            f'font-size="10.8" font-weight="800" fill="#FFFFFF">{tag_text}</text>'
            f'{lbl_el}'
            f'</g>'
        )

    # Frame dividers (e.g., [else ...])
    for fr, div, dy in divider_ys:
        if id(fr) not in frame_bounds:
            continue
        fx1, _, fx2, _ = frame_bounds[id(fr)]
        kind = fr.get("kind", "alt").lower()
        tag_fill, border_col, _ = FRAME_COLORS.get(kind, ("#D97706", "#FBBF24", "#FFFBEB"))
        if custom_col := fr.get("color"):
            tag_fill = custom_col
            border_col = custom_col
        dlbl = html.escape(div.get("label", ""))
        pw = max(60, int(estimate_text_width(div.get("label", ""), 11.2, 6.5) + 20))
        frame_fg_parts.append(
            f'<line x1="{fx1 + 2}" y1="{dy}" x2="{fx2 - 2}" y2="{dy}" '
            f'stroke="{border_col}" stroke-width="1.4" stroke-dasharray="6,4"/>'
            f'<rect x="{fx1 + 14}" y="{dy + 4}" width="{pw}" height="20" rx="6" fill="#FFFFFF" fill-opacity="0.96"/>'
            f'<text x="{fx1 + 22}" y="{dy + 17.5}" font-size="10.8" font-weight="700" fill="{tag_fill}">{dlbl}</text>'
        )

    # 3. Activation Bars
    act_parts = []
    for a_idx, act in enumerate(activations):
        pid = act["participant"]
        if pid not in p_map:
            warnings.append(f"Activation #{a_idx} references unknown participant '{pid}'.")
            continue
        fs, fe = max(0, int(act["from_step"])), min(len(steps) - 1, int(act["to_step"]))
        p = p_map[pid]
        col = act.get("color") or p["theme"]
        ay1 = step_ys[fs] - 8
        ay2 = step_ys[fe] + 12
        act_parts.append(
            f'<rect x="{p["cx"] - 6}" y="{ay1}" width="12" height="{max(16, ay2 - ay1)}" rx="4" '
            f'fill="{p["fill"]}" stroke="{col}" stroke-width="1.8"/>'
        )

    # 4. Participant Headers & Footers
    p_parts = []
    for p in p_map.values():
        ix = p["x"] + 12
        iy = p_top_y + (p_h - 34) // 2
        tx = ix + 42
        sub = p.get("sub", "")
        ty_t = p_top_y + (29 if sub else 39)
        sub_el = (
            f'<text x="{tx}" y="{p_top_y + 49}" font-size="10.4" font-weight="500" fill="#64748B">{html.escape(sub)}</text>'
            if sub
            else ""
        )
        p_parts.append(
            f'<g id="participant-{html.escape(p["id"])}">'
            f'<rect x="{p["x"]}" y="{p_top_y}" width="{p["w"]}" height="{p_h}" rx="14" '
            f'fill="#FFFFFF" stroke="{p["theme"]}" stroke-width="2" filter="url(#card-shadow)"/>'
            f'<rect x="{ix}" y="{iy}" width="34" height="34" rx="9" fill="{p["fill"]}"/>'
            f'<g transform="translate({ix + 5},{iy + 5})">{icon_svg(p.get("icon", "box"), p["theme"])}</g>'
            f'<text x="{tx}" y="{ty_t}" font-size="13.2" font-weight="800" fill="#0F172A">{html.escape(p["title"])}</text>'
            f'{sub_el}'
            f'<rect x="{p["x"] + 14}" y="{footer_p_y}" width="{p["w"] - 28}" height="34" rx="10" '
            f'fill="{p["fill"]}" stroke="{p["stroke"]}" stroke-width="1.4"/>'
            f'<text x="{p["cx"]}" y="{footer_p_y + 21.5}" text-anchor="middle" '
            f'font-size="12" font-weight="700" fill="{p["title_color"]}">{html.escape(p["title"])}</text>'
            f'</g>'
        )

    # 5. Sequence Steps (Messages, Self-calls, Notes, Phases)
    step_parts = []
    for idx, st in enumerate(steps):
        sy = step_ys[idx]
        kind = st.get("kind", "message")
        if kind == "phase":
            col = st.get("color", "#4F46E5")
            lbl = html.escape(st.get("label", ""))
            pw = max(160, int(estimate_text_width(st.get("label", ""), 12.2, 7.0) + 32))
            step_parts.append(
                f'<line x1="44" y1="{sy}" x2="{w - 44}" y2="{sy}" stroke="{col}" stroke-width="1.2" stroke-dasharray="4,4" opacity="0.5"/>'
                f'<rect x="{(w - pw) / 2:.1f}" y="{sy - 13}" width="{pw}" height="26" rx="13" fill="{col}"/>'
                f'<text x="{w / 2:.1f}" y="{sy + 4.2}" text-anchor="middle" font-size="11.8" font-weight="800" fill="#FFFFFF">{lbl}</text>'
            )
            continue

        if kind == "note":
            pids = [pid for pid in st.get("participants", []) if pid in p_map]
            if not pids:
                warnings.append(f"Note step #{idx} has no valid participants.")
                continue
            col = st.get("color", "#0F766E")
            lines = st.get("text", "").split("\n")
            max_tw = max(int(estimate_text_width(ln, 11.2, 6.4)) for ln in lines)
            min_cx = min(p_map[pid]["cx"] for pid in pids)
            max_cx = max(p_map[pid]["cx"] for pid in pids)
            nw = max(max_cx - min_cx + 80, max_tw + 32)
            nx = int((min_cx + max_cx) / 2 - nw / 2)
            nx = max(44, min(w - 44 - nw, nx))
            nh = 20 + 16 * len(lines)
            ny = sy - nh // 2
            t_els = "".join(
                f'<text x="{nx + nw / 2:.1f}" y="{ny + 18 + li * 16}" text-anchor="middle" '
                f'font-size="11" font-weight="600" fill="#0F172A">{html.escape(ln)}</text>'
                for li, ln in enumerate(lines)
            )
            step_parts.append(
                f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="10" '
                f'fill="#F8FAFC" stroke="{col}" stroke-width="1.3" stroke-dasharray="5,3"/>'
                f'{t_els}'
            )
            continue

        src_id, dst_id = st.get("from", ""), st.get("to", "")
        if src_id not in p_map or dst_id not in p_map:
            warnings.append(f"Step #{idx} references unknown participant ({src_id!r} -> {dst_id!r}).")
            continue
        src_p, dst_p = p_map[src_id], p_map[dst_id]
        style = st.get("style", "sync")
        ls = line_styles[style]
        col = ls["color"]
        dash = f' stroke-dasharray="{ls["dash"]}"' if ls["dash"] else ""
        num = str(st.get("num", ""))
        lbl = st.get("label", "")
        sub = st.get("sub", "")

        if src_id == dst_id:
            # Self-call U-loop: place on left side when near right edge so label never clips
            loop_w = 50
            loop_h = 26
            pill_w = max(80, int(max(estimate_text_width(lbl, 11.4, 6.6), estimate_text_width(sub, 10.4, 6.0)) + (38 if num else 18)))
            flip_left = (src_p["cx"] + 6 + loop_w + 10 + pill_w) > (w - 36)
            if flip_left:
                x0 = src_p["cx"] - 6
                d = f"M {x0},{sy} L {x0 - loop_w},{sy} L {x0 - loop_w},{sy + loop_h} L {x0 - 2},{sy + loop_h}"
                box_x = x0 - loop_w - 8 - pill_w
                tx = box_x + 8
            else:
                x0 = src_p["cx"] + 6
                d = f"M {x0},{sy} L {x0 + loop_w},{sy} L {x0 + loop_w},{sy + loop_h} L {x0 + 2},{sy + loop_h}"
                box_x = x0 + loop_w + 6
                tx = box_x + 6
            num_el = ""
            if num:
                num_el = (
                    f'<circle cx="{tx + 9}" cy="{sy + 9}" r="9.5" fill="{col}"/>'
                    f'<text x="{tx + 9}" y="{sy + 12.6}" text-anchor="middle" font-size="9.8" font-weight="800" fill="#FFFFFF">{html.escape(num)}</text>'
                )
                tx += 24
            sub_el = (
                f'<text x="{tx}" y="{sy + 26}" font-size="10.2" font-weight="500" fill="#64748B">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            step_parts.append(
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"{dash} marker-end="url(#arr-{style})"/>'
                f'<rect x="{box_x}" y="{sy - 4}" width="{pill_w}" height="{36 if sub else 22}" rx="6" fill="#FFFFFF" fill-opacity="0.95"/>'
                f'{num_el}'
                f'<text x="{tx}" y="{sy + 12.5}" font-size="11.4" font-weight="700" fill="#0F172A">{html.escape(lbl)}</text>'
                f'{sub_el}'
            )
        else:
            going_right = dst_p["cx"] > src_p["cx"]
            x1 = src_p["cx"] + (6 if going_right else -6)
            x2 = dst_p["cx"] + (-8 if going_right else 8)
            mid_x = (x1 + x2) / 2
            ms = f' marker-start="url(#arr-{style})"' if st.get("bidir") else ""
            lbl_w = int(estimate_text_width(lbl, 11.5, 6.6)) + (26 if num else 0) + 14
            sub_w = int(estimate_text_width(sub, 10.4, 6.0)) + 14 if sub else 0
            box_w = max(60, lbl_w, sub_w)
            num_el = ""
            lbl_x = mid_x
            if num:
                badge_cx = mid_x - (lbl_w - 14) / 2 + 9
                num_el = (
                    f'<circle cx="{badge_cx:.1f}" cy="{sy - 13.5}" r="9.2" fill="{col}"/>'
                    f'<text x="{badge_cx:.1f}" y="{sy - 10.0}" text-anchor="middle" font-size="9.6" font-weight="800" fill="#FFFFFF">{html.escape(num)}</text>'
                )
                lbl_x = mid_x + 11
            sub_el = (
                f'<rect x="{mid_x - sub_w / 2:.1f}" y="{sy + 4}" width="{sub_w}" height="16" rx="4" fill="#FFFFFF" fill-opacity="0.9"/>'
                f'<text x="{mid_x:.1f}" y="{sy + 15.2}" text-anchor="middle" font-size="10.2" font-weight="500" fill="#64748B">{html.escape(sub)}</text>'
                if sub
                else ""
            )
            step_parts.append(
                f'<line x1="{x1}" y1="{sy}" x2="{x2}" y2="{sy}" stroke="{col}" stroke-width="2"{dash}{ms} marker-end="url(#arr-{style})"/>'
                f'<rect x="{mid_x - box_w / 2:.1f}" y="{sy - 24}" width="{box_w}" height="20" rx="6" fill="#FFFFFF" fill-opacity="0.94"/>'
                f'{num_el}'
                f'<text x="{lbl_x:.1f}" y="{sy - 10}" text-anchor="middle" font-size="11.4" font-weight="700" fill="#0F172A">{html.escape(lbl)}</text>'
                f'{sub_el}'
            )

    legend_svg = build_footer_legend(
        spec,
        line_styles,
        w,
        h,
        default_badges=DEFAULT_SEQUENCE_LEGEND,
        default_badge_heading="互動區塊：",
        default_line_keys=["sync", "infer", "dispatch", "async", "return"],
    )

    body = f"""{build_header(spec, w)}
  <g id="frames-bg">{"".join(frame_bg_parts)}</g>
  <g id="lifelines">{"".join(lifeline_parts)}</g>
  <g id="activations">{"".join(act_parts)}</g>
  <g id="frames-fg">{"".join(frame_fg_parts)}</g>
  <g id="participants">{"".join(p_parts)}</g>
  <g id="steps">{"".join(step_parts)}</g>
{legend_svg}"""
    return body, warnings, w, h


# ---------------------------------------------------------------------------
# Unified SVG Assembly & Headless Chromium/Edge Rasterizer
# ---------------------------------------------------------------------------
def build_svg(spec: dict[str, Any]) -> tuple[str, list[str], int, int]:
    dark = is_dark_theme(spec)
    base_lines = DARK_LINE_STYLES if dark else LINE_STYLES
    line_styles = {**base_lines, **(spec.get("line_styles") or {})}
    dtype = str(spec.get("diagram_type", "architecture")).strip().lower()
    bg_color = "#0F1419" if dark else "#FFFFFF"

    if dtype == "flowchart":
        body, warnings, w, h = build_flowchart_svg(spec, line_styles)
    elif dtype == "sequence":
        body, warnings, w, h = build_sequence_svg(spec, line_styles)
    else:
        body, warnings, w, h = build_architecture_svg(spec, line_styles)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <style>
    text {{ font-family: 'Inter', 'Noto Sans TC', 'Microsoft JhengHei', 'PingFang TC', -apple-system, BlinkMacSystemFont, sans-serif; }}
  </style>
{build_defs(line_styles, dark=dark)}
  <rect width="{w}" height="{h}" fill="{bg_color}"/>
{body}
</svg>
"""
    return svg, warnings, w, h


def find_browser() -> Path | None:
    env_bin = os.environ.get("ARCH_DIAGRAM_BROWSER")
    if env_bin and Path(env_bin).is_file():
        return Path(env_bin)

    system = platform.system()
    candidates: list[str] = []
    if system == "Windows":
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
    elif system == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    else:
        candidates = ["google-chrome", "chromium", "chromium-browser", "microsoft-edge"]

    for c in candidates:
        p = Path(c)
        if p.is_file():
            return p
        found = shutil.which(c)
        if found:
            return Path(found)
    return None


def render_png(svg_text: str, out_png: Path, w: int, h: int, scale: int, font_wait_ms: int, *, bg_color: str = "#FFFFFF") -> None:
    browser = find_browser()
    if browser is None:
        raise RuntimeError(
            "No Chromium/Edge/Chrome executable found for PNG rasterization. "
            "Set ARCH_DIAGRAM_BROWSER or pass --no-png to emit SVG only."
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&family=Noto+Sans+TC:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: {bg_color}; }}
  svg {{ display: block; width: {w}px; height: {h}px; }}
</style>
</head>
<body>
{svg_text}
</body>
</html>"""

    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="arch_diagram_") as td:
        td_path = Path(td)
        html_path = td_path / "diagram.html"
        udir = td_path / "browser_profile"
        html_path.write_text(html_doc, encoding="utf-8")
        cmd = [
            str(browser),
            "--headless",
            "--disable-gpu",
            f"--user-data-dir={udir}",
            f"--virtual-time-budget={font_wait_ms}",
            f"--screenshot={out_png.resolve()}",
            f"--window-size={w},{h}",
            f"--force-device-scale-factor={scale}",
            "--hide-scrollbars",
            html_path.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Clean SaaS technical diagrams (Architecture, Flowchart, Sequence) as SVG + 4K PNG.")
    parser.add_argument("spec", type=Path, help="Input JSON diagram spec file.")
    parser.add_argument("--svg", type=Path, required=True, help="Output SVG file path.")
    parser.add_argument("--png", type=Path, help="Output PNG file path.")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor for PNG (2 = 3840x2160+ UHD).")
    parser.add_argument("--font-wait-ms", type=int, default=5000, help="Virtual time budget (ms) for web fonts.")
    parser.add_argument("--no-png", action="store_true", help="Skip PNG rasterization.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if geometry linter reports warnings.")
    args = parser.parse_args()

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    svg_text, warnings, w, h = build_svg(spec)
    for warn in warnings:
        print(f"[LINT WARNING] {warn}", file=sys.stderr)

    args.svg.parent.mkdir(parents=True, exist_ok=True)
    args.svg.write_text(svg_text, encoding="utf-8")
    print(f"SVG written: {args.svg} ({args.svg.stat().st_size} bytes, {w}x{h})")

    if not args.no_png and args.png:
        bg_color = "#0F1419" if is_dark_theme(spec) else "#FFFFFF"
        render_png(svg_text, args.png, w, h, args.scale, args.font_wait_ms, bg_color=bg_color)
        print(f"PNG written: {args.png} ({args.png.stat().st_size} bytes, {w * args.scale}x{h * args.scale})")

    if args.strict and warnings:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
