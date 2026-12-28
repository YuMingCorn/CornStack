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
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ABS_LOCAL_PATH_RE = re.compile(
    r"^(?:[A-Za-z]:[\\/]|\\\\[^\\/]+[\\/]|/(?:Users|home|root|private/var|tmp)/)"
)


def _lint_source_privacy(meta: list[dict[str, Any]]) -> list[str]:
    warnings: list[str] = []
    for el in meta:
        el_id = str(el.get("id") or el.get("title") or "element")
        for src in el.get("source") or []:
            if isinstance(src, str) and ABS_LOCAL_PATH_RE.match(src.strip()):
                warnings.append(
                    f"Element '{el_id}' source embeds local absolute path '{src}' (use repo-relative path:line)"
                )
    return warnings


SOURCE_ANCHOR_RE = re.compile(r"^(?P<path>[^:\s][^:]*?)(?::(?P<start>\d+)(?:-(?P<end>\d+))?)?$")
LONE_DELIMITERS = {"{", "}", "(", ")", "[", "]", ";"}


def _lint_source_anchors(meta: list[dict[str, Any]], repo_root: Path) -> list[str]:
    warnings: list[str] = []
    root_resolved = repo_root.resolve()
    line_cache: dict[Path, list[str]] = {}
    for el in meta:
        el_id = str(el.get("id") or el.get("title") or "element")
        for src in el.get("source") or []:
            if not isinstance(src, str):
                continue
            raw = src.strip()
            if not raw or ABS_LOCAL_PATH_RE.match(raw):
                continue
            low = raw.lower()
            if low.startswith(("http://", "https://")) or "runtime-bound" in low or "proposed" in low:
                continue
            m = SOURCE_ANCHOR_RE.match(raw)
            if not m:
                warnings.append(f"Element '{el_id}' source '{src}' is not a valid repo-relative path[:line[-end]] anchor.")
                continue
            rel = m.group("path").replace("\\", "/").lstrip("./")
            target = (root_resolved / rel).resolve()
            try:
                target.relative_to(root_resolved)
            except ValueError:
                warnings.append(f"Element '{el_id}' source '{src}' escapes repo root.")
                continue
            if not target.exists():
                warnings.append(f"Element '{el_id}' source path '{src}' does not exist under repo root.")
                continue
            start_s = m.group("start")
            if start_s is None:
                continue
            if not target.is_file():
                warnings.append(f"Element '{el_id}' source anchor '{src}' specifies a line number on a non-file path.")
                continue
            lines = line_cache.get(target)
            if lines is None:
                lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
                line_cache[target] = lines
            start_i = int(start_s)
            end_i = int(m.group("end")) if m.group("end") else start_i
            if start_i < 1 or start_i > len(lines) or end_i < start_i or end_i > len(lines):
                warnings.append(
                    f"Element '{el_id}' source anchor '{src}' line out of bounds (file has {len(lines)} lines)."
                )
                continue
            anchor_line = lines[start_i - 1].strip()
            if not anchor_line or anchor_line in LONE_DELIMITERS:
                warnings.append(
                    f"Element '{el_id}' source anchor '{src}' points to a blank or lone-delimiter line."
                )
    return warnings


def _point_to_rect_dist(px: float, py: float, rect: tuple[float, float, float, float]) -> float:
    x1, y1, x2, y2 = rect
    dx = max(x1 - px, 0.0, px - x2)
    dy = max(y1 - py, 0.0, py - y2)
    return (dx * dx + dy * dy) ** 0.5


def _safe_script_json(payload: Any) -> str:
    return (
        json.dumps(payload, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("<script", "<\\u0073cript")
        .replace("<SCRIPT", "<\\u0053CRIPT")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )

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
    "cycle": dict(color="#DB2777", dash="8,3,2,3", label="循環依賴／邊界違規"),
}

DARK_LINE_STYLES: dict[str, dict[str, str]] = {
    "sync": dict(color="#CBD5E1", dash="", label="Sync API / Read-Write"),
    "async": dict(color="#FB923C", dash="6,4", label="Async Stream / Lazy Load"),
    "infer": dict(color="#60A5FA", dash="", label="Core Routing / Inference"),
    "dispatch": dict(color="#34D399", dash="6,4", label="Dispatch / Subagent Call"),
    "artifact": dict(color="#F87171", dash="", label="Error / Reject / Artifact"),
    "return": dict(color="#94A3B8", dash="5,4", label="Return / Event Stream"),
    "cycle": dict(color="#F472B6", dash="8,3,2,3", label="Cycle / Boundary Violation"),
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

DARK_FLOWCHART_LEGEND = [
    dict(text="起訖", fill="#2563EB", stroke="#60A5FA", text_color="#FFFFFF", desc="入口／終止節點"),
    dict(text="判斷", fill="#261E10", stroke="#FBBF24", text_color="#FDE68A", desc="條件分支菱形"),
    dict(text="處理", fill="#1E293B", stroke="#60A5FA", text_color="#F1F5F9", desc="處理步驟／子模組"),
    dict(text="儲存", fill="#122328", stroke="#2DD4BF", text_color="#99F6E4", desc="持久化／外部狀態"),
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

DARK_FRAME_COLORS: dict[str, tuple[str, str, str, str]] = {
    # kind -> (tag_fill, border_stroke, bg_tint, label_color)
    "loop": ("#4F46E5", "#818CF8", "#171B2E", "#A5B4FC"),
    "par": ("#0F766E", "#2DD4BF", "#122328", "#5EEAD4"),
    "alt": ("#B45309", "#FBBF24", "#261E10", "#FDE68A"),
    "opt": ("#0369A1", "#38BDF8", "#122230", "#7DD3FC"),
    "critical": ("#B91C1C", "#F87171", "#28161A", "#FCA5A5"),
    "break": ("#C2410C", "#FB923C", "#241A15", "#FDBA74"),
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


def estimate_font_width(text: str, font_size: float) -> float:
    """Estimate rendered pixel width of a single line at font_size."""
    return estimate_text_width(text, cjk_px=font_size * 0.96, ascii_px=font_size * 0.56)


def _item_title(item: dict[str, Any]) -> str:
    val = item.get("title")
    if val is None or val == "":
        val = item.get("label", "")
    return str(val or "")


def _resolve_el_id(item: dict[str, Any], prefix: str, idx: int) -> str:
    raw = item.get("id")
    return str(raw) if raw not in (None, "") else f"{prefix}-{idx}"


def _normalize_sources(raw_src: Any) -> list[str]:
    if not raw_src:
        return []
    if isinstance(raw_src, list):
        return [str(s).strip() for s in raw_src if str(s).strip()]
    s = str(raw_src).strip()
    return [s] if s else []


def _stacked_text_layout(
    box_y: float,
    box_h: float,
    title_lines: list[str],
    sub_lines: list[str],
    *,
    t_fs: float,
    t_lh: float,
    s_fs: float,
    s_lh: float,
    gap: float = 5.0,
) -> tuple[float, float, float]:
    """Return (title_top_y, sub_top_y, total_text_h) centered inside [box_y, box_y + box_h]."""
    n_t = max(1, len(title_lines))
    t_h = t_fs + (n_t - 1) * t_lh
    has_sub = bool(sub_lines and any(sub_lines))
    s_h = (s_fs + (len(sub_lines) - 1) * s_lh) if has_sub else 0.0
    total_h = t_h + (gap + s_h if has_sub else 0.0)
    t_top = box_y + (box_h - total_h) / 2.0
    s_top = t_top + t_h + gap
    return t_top, s_top, total_h


def render_text_lines(
    x: float,
    top_y: float,
    lines: list[str],
    *,
    font_size: float,
    line_height: float,
    fill: str,
    font_weight: int | str = 700,
    anchor: str = "",
) -> str:
    """Render 1+ lines starting with top_y as the top edge of the first line."""
    anchor_attr = f' text-anchor="{anchor}"' if anchor else ""
    y0 = top_y + font_size * 0.85
    return "".join(
        f'<text x="{x:.1f}" y="{y0 + i * line_height:.1f}"{anchor_attr} '
        f'font-size="{font_size}" font-weight="{font_weight}" fill="{fill}">{html.escape(ln)}</text>'
        for i, ln in enumerate(lines)
    )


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
    line_keys = list(legend.get("lines", default_line_keys or ["sync", "async", "infer", "dispatch", "artifact"]))
    if "lines" not in legend and "cycle" not in line_keys and "cycle" in line_styles:
        used_styles = {
            str(item.get("style", ""))
            for key_name in ("connectors", "edges", "steps")
            for item in spec.get(key_name, [])
            if isinstance(item, dict)
        }
        if "cycle" in used_styles:
            line_keys.append("cycle")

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
    for idx, raw in enumerate(spec.get("zones", [])):
        merged = resolve_preset(raw, default_preset="platform", dark=dark)
        zid = _resolve_el_id(merged, "zone", idx)
        merged["id"] = zid
        zones[zid] = merged
    return zones


def lint_architecture(spec: dict[str, Any], zones: dict[str, dict[str, Any]], w_max: int, h_max: int) -> list[str]:
    warnings: list[str] = []
    dark = is_dark_theme(spec)
    cards = spec.get("cards", [])

    # Zone header title vs. right-aligned subtitle collision check + header bboxes
    zt_fs = 16.0 if dark else 14.5
    zs_fs = 12.0 if dark else 11.0
    zone_header_boxes: dict[str, list[tuple[str, tuple[float, float, float, float]]]] = {}
    for zid, z in zones.items():
        z_title = str(z.get("title") or "")
        z_sub = str(z.get("subtitle") or "")
        hboxes: list[tuple[str, tuple[float, float, float, float]]] = []
        if z_title:
            est_tw = estimate_font_width(z_title, zt_fs)
            if z.get("title_align") == "center":
                tx1 = z["x"] + (z["w"] - est_tw) / 2.0
            else:
                tx1 = float(z["x"] + 20)
            hboxes.append(("title", (tx1, float(z["y"] + 10), tx1 + est_tw, float(z["y"] + 32))))
        if z_sub:
            est_sw = estimate_font_width(z_sub, zs_fs)
            sx2 = float(z["x"] + z["w"] - 18)
            hboxes.append(("subtitle", (sx2 - est_sw, float(z["y"] + 14), sx2, float(z["y"] + 31))))
        zone_header_boxes[zid] = hboxes
        if z_title and z_sub and z.get("title_align") != "center":
            avail_zw = z["w"] - 40
            est_tw = estimate_font_width(z_title, zt_fs)
            est_sw = estimate_font_width(z_sub, zs_fs)
            if est_tw + est_sw + 16 > avail_zw:
                warnings.append(
                    f"Zone '{zid}' title and subtitle ({est_tw:.0f}px + {est_sw:.0f}px + 16px) exceed header width ({avail_zw}px)."
                )

    badge_boxes: list[tuple[str, str, tuple[float, float, float, float]]] = []
    for idx, c in enumerate(cards):
        cid = _resolve_el_id(c, "card", idx)
        z = zones.get(c["zone"])
        if not z:
            warnings.append(f"Card '{cid}' references unknown zone '{c['zone']}'.")
            continue
        if (
            c["x"] < z["x"]
            or c["y"] < z["y"] + 34
            or c["x"] + c["w"] > z["x"] + z["w"]
            or c["y"] + c["h"] > z["y"] + z["h"]
        ):
            warnings.append(f"Card '{cid}' overflows zone '{c['zone']}' bounds.")

        # Text-overflow & multiline height checks
        title = _item_title(c)
        sub = str(c.get("sub") or "")
        title_lines = title.split("\n") if title else [""]
        sub_lines = sub.split("\n") if sub else []
        t_fs = 15.2 if dark else 13.2
        t_lh = 18.0 if dark else 16.0
        s_fs = 12.4 if dark else 10.6
        s_lh = 15.0 if dark else 13.5

        tx_offset = (16 if dark else 12) + 44
        right_pad = 12
        badge = c.get("badge", "自建")
        b_text = badge["text"] if isinstance(badge, dict) else str(badge or "")
        pill_w = max(46, int(estimate_text_width(b_text, 10.8, 6.8) + 18)) if b_text else 0
        avail_title_w = c["w"] - tx_offset - (pill_w + 14 if b_text else right_pad)
        avail_sub_w = c["w"] - tx_offset - right_pad

        if b_text:
            px1 = float(c["x"] + c["w"] - pill_w - 10)
            py1 = float(c["y"] - 10)
            px2 = px1 + pill_w
            py2 = float(c["y"] + 10)
            badge_boxes.append((cid, c["zone"], (px1, py1, px2, py2)))
            for label, (hx1, hy1, hx2, hy2) in zone_header_boxes.get(c["zone"], []):
                if px1 < hx2 + 4 and px2 > hx1 - 4 and py1 < hy2 + 4 and py2 > hy1 - 4:
                    warnings.append(
                        f"Card '{cid}' protruding badge pill collides with or crowds zone '{c['zone']}' {label}."
                    )

        for ln in title_lines:
            est_w = estimate_font_width(ln, t_fs)
            if est_w > avail_title_w:
                warnings.append(
                    f"Card '{cid}' title line '{ln}' estimated width ({est_w:.1f}px) exceeds inner width ({avail_title_w:.1f}px)."
                )
        for ln in sub_lines:
            est_w = estimate_font_width(ln, s_fs)
            if est_w > avail_sub_w:
                warnings.append(
                    f"Card '{cid}' sub line '{ln}' estimated width ({est_w:.1f}px) exceeds inner width ({avail_sub_w:.1f}px)."
                )
        _, _, total_h = _stacked_text_layout(
            c["y"], c["h"], title_lines, sub_lines, t_fs=t_fs, t_lh=t_lh, s_fs=s_fs, s_lh=s_lh
        )
        if total_h > c["h"] - 10:
            warnings.append(
                f"Card '{cid}' multiline text height ({total_h:.1f}px) exceeds card height ({c['h']}px)."
            )

    for i, a in enumerate(cards):
        aid = _resolve_el_id(a, "card", i)
        for j, b in enumerate(cards[i + 1 :], start=i + 1):
            bid = _resolve_el_id(b, "card", j)
            if (
                a["x"] < b["x"] + b["w"]
                and a["x"] + a["w"] > b["x"]
                and a["y"] < b["y"] + b["h"]
                and a["y"] + a["h"] > b["y"]
            ):
                warnings.append(f"Cards '{aid}' and '{bid}' overlap.")

    # Protruding badge pill vs. sibling cards (vertical gutter >= 6px)
    card_rects = [
        (_resolve_el_id(c, "card", i), (float(c["x"]), float(c["y"]), float(c["x"] + c["w"]), float(c["y"] + c["h"])))
        for i, c in enumerate(cards)
    ]
    for cid, _, (px1, py1, px2, py2) in badge_boxes:
        for oid, (bx1, by1, bx2, by2) in card_rects:
            if oid == cid:
                continue
            if px1 < bx2 and px2 > bx1 and py1 < by2 + 6 and py2 > by1:
                warnings.append(
                    f"Card '{cid}' protruding badge pill overlaps or has <6px vertical clearance from card '{oid}'."
                )

    element_boxes: dict[str, tuple[float, float, float, float]] = {
        zid: (float(z["x"]), float(z["y"]), float(z["x"] + z["w"]), float(z["y"] + z["h"]))
        for zid, z in zones.items()
    }
    for cid, rect in card_rects:
        element_boxes[cid] = rect
    known_targets = set(element_boxes.keys())
    for idx, conn in enumerate(spec.get("connectors", [])):
        pts = conn["points"]
        for ep_key, pt in (("from", pts[0] if pts else None), ("to", pts[-1] if pts else None)):
            ep_val = str(conn.get(ep_key) or "").strip()
            if not ep_val:
                continue
            if ep_val not in known_targets:
                warnings.append(f"Connector #{idx} '{ep_key}' references unknown element '{ep_val}'.")
            elif pt is not None:
                dist = _point_to_rect_dist(float(pt[0]), float(pt[1]), element_boxes[ep_val])
                if dist > 12.0:
                    warnings.append(
                        f"Connector #{idx} '{ep_key}' endpoint ({pt[0]},{pt[1]}) is {dist:.1f}px from element '{ep_val}' bounds (max 12px)."
                    )
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 != x2 and y1 != y2:
                warnings.append(f"Connector #{idx} has non-orthogonal segment ({x1},{y1})->({x2},{y2}).")
                continue
            sx1, sx2 = min(x1, x2), max(x1, x2)
            sy1, sy2 = min(y1, y2), max(y1, y2)
            for c_idx, c in enumerate(cards):
                cid = _resolve_el_id(c, "card", c_idx)
                cx1, cy1, cx2, cy2 = c["x"] + 2, c["y"] + 2, c["x"] + c["w"] - 2, c["y"] + c["h"] - 2
                if x1 == x2:
                    if cx1 < x1 < cx2 and sy1 < cy2 and sy2 > cy1:
                        warnings.append(
                            f"Connector #{idx} vertical segment x={x1} [{sy1}..{sy2}] crosses card '{cid}'."
                        )
                    badge = c.get("badge", "自建")
                    if badge:
                        b_text = badge["text"] if isinstance(badge, dict) else str(badge)
                        pill_w = max(42, int(estimate_text_width(b_text, 10.6, 6.2) + 18))
                        px1 = c["x"] + c["w"] - pill_w - 10
                        px2 = px1 + pill_w
                        if px1 - 2 <= x1 <= px2 + 2 and sy1 < c["y"] + 10 and sy2 >= c["y"] - 10:
                            warnings.append(
                                f"Connector #{idx} vertical segment x={x1} collides with card '{cid}' top-right badge."
                            )
                else:
                    if cy1 < y1 < cy2 and sx1 < cx2 and sx2 > cx1:
                        warnings.append(
                            f"Connector #{idx} horizontal segment y={y1} [{sx1}..{sx2}] crosses card '{cid}'."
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
        eid = html.escape(k)
        parts.append(
            f'<g id="zone-{eid}" class="diagram-el" data-el-id="{eid}">'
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
    for idx, c in enumerate(spec.get("cards", [])):
        cid = _resolve_el_id(c, "card", idx)
        z = zones.get(c["zone"])
        if not z:
            continue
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
        title = _item_title(c)
        sub = str(c.get("sub") or "")
        title_lines = title.split("\n") if title else [""]
        sub_lines = sub.split("\n") if sub else []
        t_fs = 15.2 if dark else 13.2
        t_lh = 18.0 if dark else 16.0
        s_fs = 12.4 if dark else 10.6
        s_lh = 15.0 if dark else 13.5
        t_top, s_top, _ = _stacked_text_layout(
            c["y"], c["h"], title_lines, sub_lines, t_fs=t_fs, t_lh=t_lh, s_fs=s_fs, s_lh=s_lh
        )
        title_el = render_text_lines(
            tx, t_top, title_lines, font_size=t_fs, line_height=t_lh, fill=title_col, font_weight=700
        )
        sub_el = (
            render_text_lines(
                tx, s_top, sub_lines, font_size=s_fs, line_height=s_lh, fill=sub_col, font_weight=(600 if dark else 500)
            )
            if sub_lines
            else ""
        )

        drill_el = ""
        if str(c.get("drilldown") or "").strip():
            dx = c["x"] + c["w"] - 22
            dy = c["y"] + c["h"] - 20
            d_bg = "#172554" if dark else "#EFF6FF"
            d_col = "#60A5FA" if dark else "#2563EB"
            drill_el = (
                f'<rect x="{dx}" y="{dy}" width="16" height="14" rx="4" fill="{d_bg}" stroke="{d_col}" stroke-width="1"/>'
                f'<text x="{dx + 8}" y="{dy + 10.5}" text-anchor="middle" font-size="9.5" font-weight="800" fill="{d_col}">&#8599;</text>'
            )

        eid = html.escape(cid)
        parts.append(
            f'<g id="card-{eid}" class="diagram-el" data-el-id="{eid}">'
            f'<rect x="{c["x"]}" y="{c["y"]}" width="{c["w"]}" height="{c["h"]}" rx="12" '
            f'fill="{card_fill}" stroke="{card_stroke}" stroke-width="{card_sw}"{card_dash}{card_filter}/>'
            f'{accent_el}'
            f'<rect x="{ix}" y="{iy}" width="36" height="36" rx="9" fill="{icon_bg}"/>'
            f'<g transform="translate({ix + 6},{iy + 6})">{icon_svg(c.get("icon", "box"), icon_col)}</g>'
            f'{title_el}{sub_el}{badge_el}{drill_el}'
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
    conn_parts = []
    for idx, c in enumerate(spec.get("connectors", [])):
        cid = html.escape(_resolve_el_id(c, "conn", idx))
        inner = render_connector_svg(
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
        conn_parts.append(f'<g id="conn-{cid}" class="diagram-el" data-el-id="{cid}">{inner}</g>')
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
    src = node_map.get(edge.get("from", ""))
    dst = node_map.get(edge.get("to", ""))
    if not src or not dst:
        return []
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
        nid = n["id"]
        if lane_id := n.get("lane"):
            ln = lanes.get(lane_id)
            if not ln:
                warnings.append(f"Node '{nid}' references unknown lane '{lane_id}'.")
            else:
                top_pad = 36 if ln.get("title") else 8
                if (
                    n["x"] < ln["x"]
                    or n["y"] < ln["y"] + top_pad
                    or n["x"] + n["w"] > ln["x"] + ln["w"]
                    or n["y"] + n["h"] > ln["y"] + ln["h"]
                ):
                    warnings.append(f"Node '{nid}' overflows lane '{lane_id}' bounds.")

        # Text-overflow & multiline height checks
        shape = n.get("shape", "process")
        title = _item_title(n)
        sub = str(n.get("sub") or "")
        icon = n.get("icon", "")
        nw, nh = int(n["w"]), int(n["h"])
        title_lines = title.split("\n") if title else [""]
        sub_lines = sub.split("\n") if sub else []

        if shape in ("start", "end"):
            t_fs, t_lh, s_fs, s_lh = 13.2, 16.0, 10.4, 13.5
            box_y, box_h = float(n["y"]), float(nh)
            avail_w = nw - (52 if icon else 28)
        elif shape == "decision":
            t_fs, t_lh, s_fs, s_lh = 12.2, 15.0, 10.0, 13.0
            box_y, box_h = n["y"] + nh * 0.16, nh * 0.68
            avail_w = nw * 0.72
        elif shape in ("database", "data"):
            t_fs, t_lh, s_fs, s_lh = 12.8, 15.5, 10.4, 13.5
            box_y, box_h = float(n["y"] + 22), float(max(20, nh - 26))
            avail_w = nw - 20
        elif shape == "subroutine":
            t_fs, t_lh, s_fs, s_lh = 12.8, 15.5, 10.4, 13.5
            box_y, box_h = float(n["y"]), float(nh)
            avail_w = nw - (80 if icon else 40)
        else:  # process or note
            t_fs, t_lh, s_fs, s_lh = 13.0, 16.0, 10.4, 13.5
            box_y, box_h = float(n["y"]), float(nh)
            avail_w = nw - (66 if icon else 24)

        t_top, s_top, total_h = _stacked_text_layout(
            box_y, box_h, title_lines, sub_lines, t_fs=t_fs, t_lh=t_lh, s_fs=s_fs, s_lh=s_lh, gap=4.0
        )
        if total_h > box_h - 4:
            warnings.append(
                f"Node '{nid}' ({shape}) multiline text height ({total_h:.1f}px) exceeds inner height ({box_h:.1f}px)."
            )

        cy = n["y"] + nh / 2.0
        for i, ln in enumerate(title_lines):
            est_w = estimate_font_width(ln, t_fs)
            if shape == "decision":
                line_cy = t_top + i * t_lh + t_fs * 0.5
                line_avail = max(20.0, nw * max(0.25, 1.0 - 2.0 * abs(line_cy - cy) / max(1, nh)) - 16.0)
            else:
                line_avail = avail_w
            if est_w > line_avail:
                warnings.append(
                    f"Node '{nid}' title line '{ln}' estimated width ({est_w:.1f}px) exceeds inner width ({line_avail:.1f}px)."
                )
        for i, ln in enumerate(sub_lines):
            est_w = estimate_font_width(ln, s_fs)
            if shape == "decision":
                line_cy = s_top + i * s_lh + s_fs * 0.5
                line_avail = max(20.0, nw * max(0.25, 1.0 - 2.0 * abs(line_cy - cy) / max(1, nh)) - 16.0)
            else:
                line_avail = avail_w
            if est_w > line_avail:
                warnings.append(
                    f"Node '{nid}' sub line '{ln}' estimated width ({est_w:.1f}px) exceeds inner width ({line_avail:.1f}px)."
                )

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


def build_flowchart_lanes(lanes: dict[str, dict[str, Any]], *, dark: bool = False) -> str:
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
            sub_col = "#CBD5E1" if dark else ln["theme"]
            sub_op = "0.92" if dark else "0.82"
            sub_el = (
                f'<text x="{ln["x"] + ln["w"] - 18}" y="{ln["y"] + 26}" text-anchor="end" font-size="11" '
                f'font-weight="600" fill="{sub_col}" opacity="{sub_op}">{html.escape(ln["subtitle"])}</text>'
            )
        eid = html.escape(k)
        parts.append(
            f'<g id="lane-{eid}" class="diagram-el" data-el-id="{eid}">'
            f'<rect x="{ln["x"]}" y="{ln["y"]}" width="{ln["w"]}" height="{ln["h"]}" rx="18" '
            f'fill="{ln["fill"]}" stroke="{ln["stroke"]}" stroke-width="{sw}"{dash}/>'
            f'{accent}{title_el}{sub_el}'
            f'</g>'
        )
    return "  " + "\n  ".join(parts)


def build_flowchart_nodes(spec: dict[str, Any], lanes: dict[str, dict[str, Any]], *, nodes: list[dict[str, Any]] | None = None) -> str:
    dark = is_dark_theme(spec)
    parts = []
    node_list = nodes if nodes is not None else spec.get("nodes", [])
    for idx, n in enumerate(node_list):
        nid = _resolve_el_id(n, "node", idx)
        shape = n.get("shape", "process")
        lane = lanes.get(n.get("lane", ""), {})
        if shape == "decision":
            preset_name = n.get("preset") or "decision"
        else:
            preset_name = n.get("preset") or lane.get("preset") or "platform"
        pr = resolve_preset({"preset": preset_name}, dark=dark)
        theme = n.get("color") or pr["theme"]
        x, y, w, h = int(n["x"]), int(n["y"]), int(n["w"]), int(n["h"])
        cx, cy = x + w / 2, y + h / 2
        title = _item_title(n)
        sub = str(n.get("sub") or "")
        title_lines = title.split("\n") if title else [""]
        sub_lines = sub.split("\n") if sub else []
        icon = n.get("icon", "")
        gid = html.escape(nid)

        if shape in ("start", "end"):
            solid = shape == "start" or n.get("solid", False)
            solid_fill = n.get("color") or (pr["stroke"] if dark else theme)
            default_fill = "#1E293B" if dark else "#EFF6FF"
            r_fill = solid_fill if solid else (n.get("fill") or default_fill)
            t_col = "#FFFFFF" if solid else ("#F1F5F9" if dark else "#0F172A")
            s_col = "#DBEAFE" if solid else ("#94A3B8" if dark else "#64748B")
            rx = h / 2
            icon_el = ""
            tx = cx
            if icon:
                ix = x + 16
                iy = y + (h - 28) // 2
                icon_el = (
                    f'<g transform="translate({ix + 2},{iy + 2})">{icon_svg(icon, "#FFFFFF" if solid else theme)}</g>'
                )
                tx = cx + 10
            t_top, s_top, _ = _stacked_text_layout(
                y, h, title_lines, sub_lines, t_fs=13.2, t_lh=16.0, s_fs=10.4, s_lh=13.5, gap=4.0
            )
            title_el = render_text_lines(tx, t_top, title_lines, font_size=13.2, line_height=16.0, fill=t_col, font_weight=800, anchor="middle")
            sub_el = (
                render_text_lines(tx, s_top, sub_lines, font_size=10.4, line_height=13.5, fill=s_col, font_weight=500, anchor="middle")
                if sub_lines
                else ""
            )
            parts.append(
                f'<g id="node-{gid}" class="diagram-el" data-el-id="{gid}">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx:.1f}" '
                f'fill="{r_fill}" stroke="{theme}" stroke-width="2" filter="url(#card-shadow)"/>'
                f'{icon_el}{title_el}{sub_el}</g>'
            )

        elif shape == "decision":
            fill = n.get("fill") or ("#261E10" if dark else "#FFFBEB")
            t_col = "#FEF3C7" if dark else "#78350F"
            s_col = "#FCD34D" if dark else "#92400E"
            pts_str = f"{cx:.1f},{y} {x + w},{cy:.1f} {cx:.1f},{y + h} {x},{cy:.1f}"
            t_fs = 12.6 if len(title_lines) == 1 else 12.2
            t_top, s_top, _ = _stacked_text_layout(
                y + h * 0.16, h * 0.68, title_lines, sub_lines, t_fs=t_fs, t_lh=15.0, s_fs=10.0, s_lh=13.0, gap=4.0
            )
            t_svg = render_text_lines(cx, t_top, title_lines, font_size=t_fs, line_height=15.0, fill=t_col, font_weight=800, anchor="middle")
            sub_el = (
                render_text_lines(cx, s_top, sub_lines, font_size=10.0, line_height=13.0, fill=s_col, font_weight=600, anchor="middle")
                if sub_lines
                else ""
            )
            parts.append(
                f'<g id="node-{gid}" class="diagram-el" data-el-id="{gid}">'
                f'<polygon points="{pts_str}" fill="{fill}" stroke="{theme}" stroke-width="2.1" stroke-linejoin="round" filter="url(#card-shadow)"/>'
                f'{t_svg}{sub_el}</g>'
            )

        elif shape in ("database", "data"):
            ry = 11
            body_fill = n.get("fill") or ("#122328" if dark else "#ECFDF5")
            top_fill = "#164E63" if dark else "#D1FAE5"
            t_col = "#F1F5F9" if dark else "#0F172A"
            s_col = "#94A3B8" if dark else "#475569"
            body_d = (
                f"M {x},{y + ry} L {x},{y + h - ry} "
                f"A {w / 2:.1f},{ry} 0 0 0 {x + w},{y + h - ry} "
                f"L {x + w},{y + ry} Z"
            )
            t_top, s_top, _ = _stacked_text_layout(
                y + 2 * ry, max(20, h - 2 * ry - 4), title_lines, sub_lines, t_fs=12.8, t_lh=15.5, s_fs=10.4, s_lh=13.5, gap=4.0
            )
            title_el = render_text_lines(cx, t_top, title_lines, font_size=12.8, line_height=15.5, fill=t_col, font_weight=800, anchor="middle")
            sub_el = (
                render_text_lines(cx, s_top, sub_lines, font_size=10.4, line_height=13.5, fill=s_col, font_weight=500, anchor="middle")
                if sub_lines
                else ""
            )
            parts.append(
                f'<g id="node-{gid}" class="diagram-el" data-el-id="{gid}">'
                f'<path d="{body_d}" fill="{body_fill}" stroke="{theme}" stroke-width="2" filter="url(#card-shadow)"/>'
                f'<ellipse cx="{cx:.1f}" cy="{y + ry}" rx="{w / 2:.1f}" ry="{ry}" fill="{top_fill}" stroke="{theme}" stroke-width="2"/>'
                f'{title_el}{sub_el}</g>'
            )

        elif shape == "subroutine":
            inset = 12
            bg = n.get("fill") or ("#161E2E" if dark else "#FFFFFF")
            icon_bg = "#0F172A" if dark else pr["fill"]
            t_col = "#F1F5F9" if dark else "#0F172A"
            s_col = "#94A3B8" if dark else "#64748B"
            ix = x + inset + 8
            iy = y + (h - 32) // 2
            tx = (ix + 38) if icon else cx
            anchor = "" if icon else "middle"
            icon_el = (
                f'<rect x="{ix}" y="{iy}" width="32" height="32" rx="8" fill="{icon_bg}"/>'
                f'<g transform="translate({ix + 4},{iy + 4})">{icon_svg(icon, theme)}</g>'
                if icon
                else ""
            )
            t_top, s_top, _ = _stacked_text_layout(
                y, h, title_lines, sub_lines, t_fs=12.8, t_lh=15.5, s_fs=10.4, s_lh=13.5, gap=4.0
            )
            title_el = render_text_lines(tx, t_top, title_lines, font_size=12.8, line_height=15.5, fill=t_col, font_weight=700, anchor=anchor)
            sub_el = (
                render_text_lines(tx, s_top, sub_lines, font_size=10.4, line_height=13.5, fill=s_col, font_weight=500, anchor=anchor)
                if sub_lines
                else ""
            )
            parts.append(
                f'<g id="node-{gid}" class="diagram-el" data-el-id="{gid}">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{bg}" stroke="{theme}" stroke-width="2" filter="url(#card-shadow)"/>'
                f'<line x1="{x + inset}" y1="{y}" x2="{x + inset}" y2="{y + h}" stroke="{theme}" stroke-width="1.6"/>'
                f'<line x1="{x + w - inset}" y1="{y}" x2="{x + w - inset}" y2="{y + h}" stroke="{theme}" stroke-width="1.6"/>'
                f'{icon_el}{title_el}{sub_el}</g>'
            )

        else:  # process or note
            is_note = shape == "note"
            dash = ' stroke-dasharray="5,3.5"' if is_note else ""
            bg = n.get("fill") or (("#161E2E" if is_note else "#1E293B") if dark else ("#F8FAFC" if is_note else "#FFFFFF"))
            stroke = n.get("color") or ("#334155" if (dark and is_note and not n.get("preset")) else theme)
            icon_bg = "#0F172A" if dark else pr["fill"]
            t_col = "#F1F5F9" if dark else "#0F172A"
            s_col = "#94A3B8" if dark else "#64748B"
            ix = x + 12
            iy = y + (h - 34) // 2
            tx = (ix + 42) if icon else cx
            anchor = "" if icon else "middle"
            icon_el = (
                f'<rect x="{ix}" y="{iy}" width="34" height="34" rx="8" fill="{icon_bg}"/>'
                f'<g transform="translate({ix + 5},{iy + 5})">{icon_svg(icon, theme)}</g>'
                if icon
                else ""
            )
            t_top, s_top, _ = _stacked_text_layout(
                y, h, title_lines, sub_lines, t_fs=13.0, t_lh=16.0, s_fs=10.4, s_lh=13.5, gap=4.0
            )
            title_el = render_text_lines(tx, t_top, title_lines, font_size=13.0, line_height=16.0, fill=t_col, font_weight=700, anchor=anchor)
            sub_el = (
                render_text_lines(tx, s_top, sub_lines, font_size=10.4, line_height=13.5, fill=s_col, font_weight=500, anchor=anchor)
                if sub_lines
                else ""
            )
            badge_el = ""
            if b_text := n.get("badge"):
                pw = max(40, int(estimate_text_width(str(b_text), 10.2, 6.0) + 16))
                px = x + w - pw - 10
                py = y - 10
                b_fill = pr["stroke"] if dark else theme
                badge_el = (
                    f'<rect x="{px}" y="{py}" width="{pw}" height="20" rx="10" fill="{b_fill}" stroke="{theme}" stroke-width="1"/>'
                    f'<text x="{px + pw / 2:.1f}" y="{py + 13.8}" text-anchor="middle" font-size="10" font-weight="700" fill="#FFFFFF">{html.escape(str(b_text))}</text>'
                )
            parts.append(
                f'<g id="node-{gid}" class="diagram-el" data-el-id="{gid}">'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{bg}" stroke="{stroke}" '
                f'stroke-width="{1.5 if is_note else 2}"{dash} filter="url(#card-shadow)"/>'
                f'{icon_el}{title_el}{sub_el}{badge_el}</g>'
            )
    return "  " + "\n  ".join(parts)


def build_flowchart_svg(spec: dict[str, Any], line_styles: dict[str, dict[str, str]]) -> tuple[str, list[str], int, int]:
    dark = is_dark_theme(spec)
    canvas = spec.get("canvas", {})
    w = int(canvas.get("width", 1920))
    lanes: dict[str, dict[str, Any]] = {}
    for idx, raw in enumerate(spec.get("lanes", [])):
        merged = resolve_preset(raw, default_preset="platform", dark=dark)
        lid = _resolve_el_id(merged, "lane", idx)
        merged["id"] = lid
        lanes[lid] = merged

    node_map: dict[str, dict[str, Any]] = {}
    for idx, n in enumerate(spec.get("nodes", [])):
        nid = _resolve_el_id(n, "node", idx)
        node_copy = {**n, "id": nid}
        node_map[nid] = node_copy

    raw_h = canvas.get("height", "auto")
    if raw_h == "auto":
        max_lane = max((ln["y"] + ln["h"] for ln in lanes.values()), default=0)
        max_node = max((n["y"] + n["h"] for n in node_map.values()), default=920)
        h = max(1080, int(max(max_lane, max_node)) + 104)
    else:
        h = int(raw_h)

    resolved_edges = [(e, resolve_flowchart_edge_points(e, node_map)) for e in spec.get("edges", [])]
    warnings = lint_flowchart(spec, lanes, node_map, resolved_edges, w, h)
    for idx, (e, pts) in enumerate(resolved_edges):
        if not pts:
            eid = _resolve_el_id(e, "edge", idx)
            warnings.append(
                f"Edge '{eid}' references unknown endpoint(s): from='{e.get('from', '')}', to='{e.get('to', '')}'."
            )

    edge_parts = []
    for idx, (e, pts) in enumerate(resolved_edges):
        if len(pts) < 2:
            continue
        eid = html.escape(_resolve_el_id(e, "edge", idx))
        style = e.get("style", "sync")
        lbl = e.get("label", "")
        lp = e.get("label_pos") or (_default_edge_label_pos(pts) if lbl else None)
        pill_bg = e.get("pill_bg")
        pill_stroke = e.get("pill_stroke")
        if lbl and not pill_bg:
            if dark:
                if style == "dispatch":
                    pill_bg, pill_stroke = "#064E3B", "#34D399"
                elif style == "artifact":
                    pill_bg, pill_stroke = "#450A0A", "#F87171"
                elif style == "infer":
                    pill_bg, pill_stroke = "#172554", "#60A5FA"
                elif style == "async":
                    pill_bg, pill_stroke = "#431407", "#FB923C"
                else:
                    pill_bg, pill_stroke = "#161E2E", "#334155"
            else:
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
        inner = render_connector_svg(
            pts,
            style,
            line_styles,
            label=lbl,
            label_pos=lp,
            bidir=bool(e.get("bidir", False)),
            arrow_end=bool(e.get("arrow_end", True)),
            pill_bg=pill_bg,
            pill_stroke=pill_stroke,
            pill_text_color=("#F1F5F9" if dark else None),
            stroke_width=2.2 if dark else 1.9,
        )
        edge_parts.append(f'<g id="edge-{eid}" class="diagram-el" data-el-id="{eid}">{inner}</g>')

    lanes_svg = build_flowchart_lanes(lanes, dark=dark) if lanes else ""
    edges_svg = "  " + "\n  ".join(edge_parts) if edge_parts else ""
    nodes_svg = build_flowchart_nodes(spec, lanes, nodes=list(node_map.values()))
    legend_svg = build_footer_legend(
        spec,
        line_styles,
        w,
        h,
        default_badges=DARK_FLOWCHART_LEGEND if dark else DEFAULT_FLOWCHART_LEGEND,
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
    dark = is_dark_theme(spec)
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
    max_p_title_lines = 1
    for i, raw in enumerate(participants):
        pr = resolve_preset(raw, default_preset="platform", dark=dark)
        pid = _resolve_el_id(raw, "part", i)
        pr["id"] = pid
        pr["title"] = _item_title(raw)
        px = int(round(margin_x + i * span))
        pr["x"] = px
        pr["w"] = card_w
        pr["cx"] = px + card_w // 2
        pr["idx"] = i
        p_map[pid] = pr

        # Participant box text-overflow & multiline height lint
        t_lines = pr["title"].split("\n") if pr["title"] else [""]
        max_p_title_lines = max(max_p_title_lines, len(t_lines))
        s_str = str(pr.get("sub") or "")
        s_lines = s_str.split("\n") if s_str else []
        avail_w = card_w - 66
        for ln in t_lines:
            est_w = estimate_font_width(ln, 13.2)
            if est_w > avail_w:
                warnings.append(
                    f"Participant '{pid}' title line '{ln}' estimated width ({est_w:.1f}px) exceeds box inner width ({avail_w:.1f}px)."
                )
        for ln in s_lines:
            est_w = estimate_font_width(ln, 10.4)
            if est_w > avail_w:
                warnings.append(
                    f"Participant '{pid}' sub line '{ln}' estimated width ({est_w:.1f}px) exceeds box inner width ({avail_w:.1f}px)."
                )
        _, _, total_h = _stacked_text_layout(
            p_top_y, p_h, t_lines, s_lines, t_fs=13.2, t_lh=16.0, s_fs=10.4, s_lh=13.5, gap=4.0
        )
        if total_h > p_h - 8:
            warnings.append(
                f"Participant '{pid}' multiline text height ({total_h:.1f}px) exceeds box height ({p_h}px)."
            )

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

    # Compute step Y coordinates dynamically (accounting for multiline message labels/subs)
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
            lines = str(st.get("text") or "").split("\n")
            nh = 26 + 15 * len(lines)
            step_ys.append(cur_y + nh // 2)
            cur_y += nh + 18
        else:
            is_self = st.get("from") == st.get("to")
            lbl_str = str(st.get("label") or "")
            sub_str = str(st.get("sub") or "")
            lbl_extra = max(0, len(lbl_str.split("\n")) - 1) * 14
            sub_extra = max(0, len(sub_str.split("\n")) - 1) * 13
            if is_self:
                step_ys.append(cur_y + 12)
                cur_y += row_gap + 14 + lbl_extra + (10 + sub_extra if sub_str else 0)
            else:
                step_ys.append(cur_y + 12 + lbl_extra)
                cur_y += row_gap + lbl_extra + (10 + sub_extra if sub_str else 0)
        if idx in ends_at:
            cur_y += 18 * ends_at[idx]

    footer_p_y = cur_y + 18
    footer_p_h = max(34, 14 + 14 * max_p_title_lines)
    raw_h = canvas.get("height", "auto")
    if raw_h == "auto":
        h = max(1080, footer_p_y + footer_p_h + 14 + 94)
    else:
        h = int(raw_h)
        if footer_p_y + footer_p_h + 14 > h - 84:
            warnings.append(f"Sequence content bottom ({footer_p_y + footer_p_h + 14}) overflows fixed canvas height ({h}).")

    # 1. Lifelines
    lifeline_col = "#334155" if dark else "#CBD5E1"
    lifeline_parts = []
    for p in p_map.values():
        lifeline_parts.append(
            f'<line x1="{p["cx"]}" y1="{p_top_y + p_h}" x2="{p["cx"]}" y2="{footer_p_y}" '
            f'stroke="{lifeline_col}" stroke-width="1.8" stroke-dasharray="6,5"/>'
        )

    # 2. Combined Frames
    frame_order = sorted(
        enumerate(frames),
        key=lambda item: (int(item[1]["to_step"]) - int(item[1]["from_step"])),
        reverse=True,
    )
    frame_bounds: dict[int, tuple[int, int, int, int]] = {}
    frame_bg_parts: list[str] = []
    frame_fg_parts: list[str] = []
    pill_bg_def = "#1E293B" if dark else "#FFFFFF"
    pill_border_attr = ' stroke="#334155" stroke-width="1"' if dark else ""
    for depth_rank, (f_idx, fr) in enumerate(frame_order):
        if not step_ys:
            continue
        fs, fe = max(0, int(fr["from_step"])), min(len(steps) - 1, int(fr["to_step"]))
        if fs >= len(step_ys) or fe < 0 or fs > fe:
            continue
        pids = [pid for pid in fr.get("participants", []) if pid in p_map]
        if not pids:
            pids = list(p_map.keys())
        min_cx = min(p_map[pid]["cx"] for pid in pids)
        max_cx = max(p_map[pid]["cx"] for pid in pids)
        inset = int(fr.get("inset", 0))
        pad_x = max(24, 68 - inset * 14)
        fx1 = max(36, min_cx - pad_x)
        fx2 = min(w - 36, max_cx + pad_x)
        fs_lbl_extra = max(0, len(str(steps[fs].get("label") or "").split("\n")) - 1) * 14 if steps else 0
        fe_sub_extra = max(0, len(str(steps[fe].get("sub") or "").split("\n")) - 1) * 13 if steps else 0
        fy1 = step_ys[fs] - 48 - fs_lbl_extra - inset * 4
        fy2 = step_ys[fe] + 30 + fe_sub_extra + (16 if steps[fe].get("from") == steps[fe].get("to") else 0) + inset * 4
        frame_bounds[id(fr)] = (fx1, fy1, fx2, fy2)

        kind = fr.get("kind", "loop").lower()
        if dark:
            tag_fill, border_col, bg_tint, lbl_col = DARK_FRAME_COLORS.get(kind, ("#4F46E5", "#818CF8", "#171B2E", "#A5B4FC"))
        else:
            tag_fill, border_col, bg_tint = FRAME_COLORS.get(kind, ("#4F46E5", "#818CF8", "#EEF2FF"))
            lbl_col = tag_fill
        if custom_col := fr.get("color"):
            tag_fill = custom_col
            border_col = custom_col
            lbl_col = custom_col
        tag_text_raw = kind.upper()
        tag_text = html.escape(tag_text_raw)
        tag_w = max(54, int(estimate_text_width(tag_text_raw, 10.6, 7.2) + 20))
        raw_lbl = fr.get("label", "")
        lbl = html.escape(raw_lbl)
        lbl_pill_w = max(60, int(estimate_text_width(raw_lbl, 11.6, 6.8) + 18)) if raw_lbl else 0
        frame_bg_parts.append(
            f'<g id="frame-bg-{f_idx}">'
            f'<rect x="{fx1}" y="{fy1}" width="{fx2 - fx1}" height="{fy2 - fy1}" rx="14" '
            f'fill="{bg_tint}" fill-opacity="{"0.65" if dark else "0.48"}" stroke="{border_col}" stroke-width="1.6"/>'
            f'</g>'
        )
        lbl_el = (
            f'<rect x="{fx1 + tag_w + 10}" y="{fy1 + 3}" width="{lbl_pill_w}" height="20" rx="6" '
            f'fill="{pill_bg_def}" fill-opacity="0.95"{pill_border_attr}/>'
            f'<text x="{fx1 + tag_w + 18}" y="{fy1 + 16.5}" font-size="11.4" font-weight="700" '
            f'fill="{lbl_col}">{lbl}</text>'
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
        if dark:
            tag_fill, border_col, _, lbl_col = DARK_FRAME_COLORS.get(kind, ("#B45309", "#FBBF24", "#261E10", "#FDE68A"))
        else:
            tag_fill, border_col, _ = FRAME_COLORS.get(kind, ("#D97706", "#FBBF24", "#FFFBEB"))
            lbl_col = tag_fill
        if custom_col := fr.get("color"):
            lbl_col = custom_col
            border_col = custom_col
        dlbl = html.escape(div.get("label", ""))
        pw = max(60, int(estimate_text_width(div.get("label", ""), 11.2, 6.5) + 20))
        frame_fg_parts.append(
            f'<line x1="{fx1 + 2}" y1="{dy}" x2="{fx2 - 2}" y2="{dy}" '
            f'stroke="{border_col}" stroke-width="1.4" stroke-dasharray="6,4"/>'
            f'<rect x="{fx1 + 14}" y="{dy + 4}" width="{pw}" height="20" rx="6" fill="{pill_bg_def}" fill-opacity="0.96"{pill_border_attr}/>'
            f'<text x="{fx1 + 22}" y="{dy + 17.5}" font-size="10.8" font-weight="700" fill="{lbl_col}">{dlbl}</text>'
        )

    # 3. Activation Bars
    act_parts = []
    for a_idx, act in enumerate(activations):
        pid = act["participant"]
        if pid not in p_map:
            warnings.append(f"Activation #{a_idx} references unknown participant '{pid}'.")
            continue
        if not step_ys:
            continue
        fs, fe = max(0, int(act["from_step"])), min(len(steps) - 1, int(act["to_step"]))
        if fs >= len(step_ys) or fe < 0 or fs > fe:
            continue
        p = p_map[pid]
        col = act.get("color") or p["theme"]
        ay1 = step_ys[fs] - 8
        ay2 = step_ys[fe] + 12
        act_parts.append(
            f'<rect x="{p["cx"] - 6}" y="{ay1}" width="12" height="{max(16, ay2 - ay1)}" rx="4" '
            f'fill="{p["fill"]}" stroke="{col}" stroke-width="1.8"/>'
        )

    # 4. Participant Headers & Footers
    p_card_bg = "#1E293B" if dark else "#FFFFFF"
    p_title_col = "#F1F5F9" if dark else "#0F172A"
    p_sub_col = "#94A3B8" if dark else "#64748B"
    p_parts = []
    for p in p_map.values():
        gid = html.escape(p["id"])
        ix = p["x"] + 12
        iy = p_top_y + (p_h - 34) // 2
        tx = ix + 42
        t_lines = p["title"].split("\n") if p["title"] else [""]
        sub = str(p.get("sub") or "")
        s_lines = sub.split("\n") if sub else []
        t_top, s_top, _ = _stacked_text_layout(
            p_top_y, p_h, t_lines, s_lines, t_fs=13.2, t_lh=16.0, s_fs=10.4, s_lh=13.5, gap=4.0
        )
        title_el = render_text_lines(tx, t_top, t_lines, font_size=13.2, line_height=16.0, fill=p_title_col, font_weight=800)
        sub_el = (
            render_text_lines(tx, s_top, s_lines, font_size=10.4, line_height=13.5, fill=p_sub_col, font_weight=500)
            if s_lines
            else ""
        )
        ft_top, _, _ = _stacked_text_layout(footer_p_y, footer_p_h, t_lines, [], t_fs=12.0, t_lh=14.0, s_fs=10.0, s_lh=12.0)
        footer_title_el = render_text_lines(
            p["cx"], ft_top, t_lines, font_size=12.0, line_height=14.0, fill=p["title_color"], font_weight=700, anchor="middle"
        )
        p_parts.append(
            f'<g id="participant-{gid}" class="diagram-el" data-el-id="{gid}">'
            f'<rect x="{p["x"]}" y="{p_top_y}" width="{p["w"]}" height="{p_h}" rx="14" '
            f'fill="{p_card_bg}" stroke="{p["theme"]}" stroke-width="2" filter="url(#card-shadow)"/>'
            f'<rect x="{ix}" y="{iy}" width="34" height="34" rx="9" fill="{p["fill"]}"/>'
            f'<g transform="translate({ix + 5},{iy + 5})">{icon_svg(p.get("icon", "box"), p["theme"])}</g>'
            f'{title_el}{sub_el}'
            f'<rect x="{p["x"] + 14}" y="{footer_p_y}" width="{p["w"] - 28}" height="{footer_p_h}" rx="10" '
            f'fill="{p["fill"]}" stroke="{p["stroke"]}" stroke-width="1.4"/>'
            f'{footer_title_el}'
            f'</g>'
        )

    # 5. Sequence Steps (Messages, Self-calls, Notes, Phases)
    msg_pill_bg = "#161E2E" if dark else "#FFFFFF"
    self_pill_bg = "#1E293B" if dark else "#FFFFFF"
    msg_title_col = "#F1F5F9" if dark else "#0F172A"
    msg_sub_col = "#94A3B8" if dark else "#64748B"
    note_bg = "#161E2E" if dark else "#F8FAFC"
    note_text_col = "#F1F5F9" if dark else "#0F172A"

    step_parts = []
    for idx, st in enumerate(steps):
        sid = html.escape(_resolve_el_id(st, "step", idx))
        sy = step_ys[idx]
        kind = st.get("kind", "message")
        if kind == "phase":
            col = st.get("color", "#6366F1" if dark else "#4F46E5")
            lbl = html.escape(st.get("label", ""))
            pw = max(160, int(estimate_text_width(st.get("label", ""), 12.2, 7.0) + 32))
            step_parts.append(
                f'<g id="step-{sid}" class="diagram-el" data-el-id="{sid}">'
                f'<line x1="44" y1="{sy}" x2="{w - 44}" y2="{sy}" stroke="{col}" stroke-width="1.2" stroke-dasharray="4,4" opacity="0.5"/>'
                f'<rect x="{(w - pw) / 2:.1f}" y="{sy - 13}" width="{pw}" height="26" rx="13" fill="{col}"/>'
                f'<text x="{w / 2:.1f}" y="{sy + 4.2}" text-anchor="middle" font-size="11.8" font-weight="800" fill="#FFFFFF">{lbl}</text>'
                f'</g>'
            )
            continue

        if kind == "note":
            pids = [pid for pid in st.get("participants", []) if pid in p_map]
            if not pids:
                warnings.append(f"Note step #{idx} has no valid participants.")
                continue
            col = st.get("color", "#2DD4BF" if dark else "#0F766E")
            lines = str(st.get("text") or "").split("\n")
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
                f'font-size="11" font-weight="600" fill="{note_text_col}">{html.escape(ln)}</text>'
                for li, ln in enumerate(lines)
            )
            step_parts.append(
                f'<g id="step-{sid}" class="diagram-el" data-el-id="{sid}">'
                f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="10" '
                f'fill="{note_bg}" stroke="{col}" stroke-width="1.3" stroke-dasharray="5,3"/>'
                f'{t_els}</g>'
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
        lbl = str(st.get("label") or "")
        sub = str(st.get("sub") or "")
        lbl_lines = lbl.split("\n") if lbl else [""]
        sub_lines = sub.split("\n") if sub else []

        if src_id == dst_id:
            loop_w = 50
            loop_h = 26
            max_lbl_w = max((estimate_text_width(ln, 11.4, 6.6) for ln in lbl_lines), default=0)
            max_sub_w = max((estimate_text_width(ln, 10.4, 6.0) for ln in sub_lines), default=0)
            pill_w = max(80, int(max(max_lbl_w, max_sub_w) + (38 if num else 18)))
            pill_h = 8 + 14 * len(lbl_lines) + (4 + 13 * len(sub_lines) if sub_lines else 0)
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
            lbl_el = render_text_lines(tx, sy + 1.0, lbl_lines, font_size=11.4, line_height=14.0, fill=msg_title_col, font_weight=700)
            sub_top = sy + 1.0 + 14.0 * len(lbl_lines) + 2.0
            sub_el = (
                render_text_lines(tx, sub_top, sub_lines, font_size=10.2, line_height=13.0, fill=msg_sub_col, font_weight=500)
                if sub_lines
                else ""
            )
            step_parts.append(
                f'<g id="step-{sid}" class="diagram-el" data-el-id="{sid}">'
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"{dash} marker-end="url(#arr-{style})"/>'
                f'<rect x="{box_x}" y="{sy - 4}" width="{pill_w}" height="{pill_h}" rx="6" fill="{self_pill_bg}" fill-opacity="0.96"{pill_border_attr}/>'
                f'{num_el}{lbl_el}{sub_el}</g>'
            )
        else:
            going_right = dst_p["cx"] > src_p["cx"]
            x1 = src_p["cx"] + (6 if going_right else -6)
            x2 = dst_p["cx"] + (-8 if going_right else 8)
            mid_x = (x1 + x2) / 2
            ms = f' marker-start="url(#arr-{style})"' if st.get("bidir") else ""
            max_lbl_w = max((estimate_text_width(ln, 11.5, 6.6) for ln in lbl_lines), default=0)
            max_sub_w = max((estimate_text_width(ln, 10.4, 6.0) for ln in sub_lines), default=0)
            lbl_w = int(max_lbl_w) + (26 if num else 0) + 14
            sub_w = int(max_sub_w) + 14 if sub_lines else 0
            box_w = max(60, lbl_w, sub_w)
            lbl_h = 6 + 14 * len(lbl_lines)
            lbl_box_y = sy - 4 - lbl_h
            num_el = ""
            lbl_x = mid_x
            if num:
                badge_cx = mid_x - (lbl_w - 14) / 2 + 9
                badge_cy = lbl_box_y + lbl_h / 2
                num_el = (
                    f'<circle cx="{badge_cx:.1f}" cy="{badge_cy:.1f}" r="9.2" fill="{col}"/>'
                    f'<text x="{badge_cx:.1f}" y="{badge_cy + 3.5:.1f}" text-anchor="middle" font-size="9.6" font-weight="800" fill="#FFFFFF">{html.escape(num)}</text>'
                )
                lbl_x = mid_x + 11
            lbl_el = render_text_lines(
                lbl_x, lbl_box_y + 3.0, lbl_lines, font_size=11.4, line_height=14.0, fill=msg_title_col, font_weight=700, anchor="middle"
            )
            sub_el = ""
            if sub_lines:
                sub_h = 3 + 13 * len(sub_lines)
                sub_el = (
                    f'<rect x="{mid_x - sub_w / 2:.1f}" y="{sy + 4}" width="{sub_w}" height="{sub_h}" rx="4" fill="{msg_pill_bg}" fill-opacity="0.92"{pill_border_attr}/>'
                    + render_text_lines(
                        mid_x, sy + 6.0, sub_lines, font_size=10.2, line_height=13.0, fill=msg_sub_col, font_weight=500, anchor="middle"
                    )
                )
            step_parts.append(
                f'<g id="step-{sid}" class="diagram-el" data-el-id="{sid}">'
                f'<line x1="{x1}" y1="{sy}" x2="{x2}" y2="{sy}" stroke="{col}" stroke-width="2"{dash}{ms} marker-end="url(#arr-{style})"/>'
                f'<rect x="{mid_x - box_w / 2:.1f}" y="{lbl_box_y}" width="{box_w}" height="{lbl_h}" rx="6" fill="{msg_pill_bg}" fill-opacity="0.95"{pill_border_attr}/>'
                f'{num_el}{lbl_el}{sub_el}</g>'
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
# Metadata Extraction (Grounding Sources, Notes, Connections)
# ---------------------------------------------------------------------------
def _hit_card_id(pt: list[int] | tuple[int, int], cards: list[tuple[str, dict[str, Any]]]) -> str:
    px, py = float(pt[0]), float(pt[1])
    best_id = ""
    best_dist = 1e9
    for cid, c in cards:
        x1, y1 = float(c["x"]), float(c["y"])
        x2, y2 = x1 + float(c["w"]), y1 + float(c["h"])
        if x1 - 10 <= px <= x2 + 10 and y1 - 10 <= py <= y2 + 10:
            dx = max(x1 - px, 0.0, px - x2)
            dy = max(y1 - py, 0.0, py - y2)
            d = dx + dy
            if d < best_dist:
                best_dist = d
                best_id = cid
    return best_id


def extract_diagram_metadata(spec: dict[str, Any]) -> list[dict[str, Any]]:
    dtype = str(spec.get("diagram_type", "architecture")).strip().lower()
    items: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}

    def _add_item(
        eid: str,
        kind: str,
        raw: dict[str, Any],
        *,
        subkind: str = "",
        title: str = "",
        sub: str = "",
        badge: str = "",
        parent: str = "",
    ) -> dict[str, Any]:
        rec: dict[str, Any] = {
            "id": eid,
            "kind": kind,
            "subkind": subkind,
            "title": title,
            "sub": sub,
            "badge": badge,
            "parent": parent,
            "drilldown": str(raw.get("drilldown") or "").strip(),
            "source": _normalize_sources(raw.get("source")),
            "notes": str(raw.get("notes") or ""),
            "connections": {"in": [], "out": []},
            "metrics": {"fan_in": 0, "fan_out": 0},
            "in_cycle": False,
        }
        items.append(rec)
        if eid not in by_id:
            by_id[eid] = rec
        return rec

    def _link(src_id: str, dst_id: str, label: str, via_id: str, *, bidir: bool = False) -> None:
        if src_id and dst_id:
            if src_id in by_id:
                by_id[src_id]["connections"]["out"].append({"id": dst_id, "label": label, "via": via_id})
            if dst_id in by_id:
                by_id[dst_id]["connections"]["in"].append({"id": src_id, "label": label, "via": via_id})
            if bidir:
                if dst_id in by_id:
                    by_id[dst_id]["connections"]["out"].append({"id": src_id, "label": label, "via": via_id})
                if src_id in by_id:
                    by_id[src_id]["connections"]["in"].append({"id": dst_id, "label": label, "via": via_id})

    if dtype == "flowchart":
        for idx, ln in enumerate(spec.get("lanes", [])):
            lid = _resolve_el_id(ln, "lane", idx)
            _add_item(lid, "lane", ln, title=_item_title(ln), sub=str(ln.get("subtitle") or ""))
        for idx, n in enumerate(spec.get("nodes", [])):
            nid = _resolve_el_id(n, "node", idx)
            _add_item(
                nid,
                "node",
                n,
                subkind=str(n.get("shape", "process")),
                title=_item_title(n),
                sub=str(n.get("sub") or ""),
                badge=str(n.get("badge") or ""),
                parent=str(n.get("lane") or ""),
            )
        for idx, e in enumerate(spec.get("edges", [])):
            eid = _resolve_el_id(e, "edge", idx)
            src_id = str(e.get("from") or "")
            dst_id = str(e.get("to") or "")
            lbl = str(e.get("label") or "")
            style = str(e.get("style", "sync"))
            rec = _add_item(
                eid,
                "edge",
                e,
                subkind=style,
                title=lbl or (f"{src_id} -> {dst_id}" if src_id and dst_id else eid),
                sub=str(e.get("sub") or style),
            )
            if src_id:
                rec["connections"]["in"].append({"id": src_id, "label": "from", "via": eid})
            if dst_id:
                rec["connections"]["out"].append({"id": dst_id, "label": "to", "via": eid})
            _link(src_id, dst_id, lbl or style, eid, bidir=bool(e.get("bidir", False)))

    elif dtype == "sequence":
        for idx, p in enumerate(spec.get("participants", [])):
            pid = _resolve_el_id(p, "part", idx)
            _add_item(pid, "participant", p, title=_item_title(p), sub=str(p.get("sub") or ""))
        for idx, st in enumerate(spec.get("steps", [])):
            sid = _resolve_el_id(st, "step", idx)
            sk = str(st.get("kind", "message"))
            if sk == "phase":
                _add_item(sid, "step", st, subkind="phase", title=str(st.get("label") or sid), sub="phase")
            elif sk == "note":
                pids = [str(x) for x in st.get("participants", [])]
                rec = _add_item(sid, "step", st, subkind="note", title=str(st.get("text") or "Note"), sub="note")
                for pid in pids:
                    rec["connections"]["in"].append({"id": pid, "label": "note", "via": sid})
            else:
                src_id = str(st.get("from") or "")
                dst_id = str(st.get("to") or "")
                num = str(st.get("num") or "")
                lbl = str(st.get("label") or "")
                style = str(st.get("style", "sync"))
                title = f"#{num} {lbl}".strip() if num else (lbl or f"{src_id} -> {dst_id}")
                rec = _add_item(
                    sid,
                    "step",
                    st,
                    subkind=style,
                    title=title,
                    sub=str(st.get("sub") or ""),
                    badge=style,
                )
                if src_id:
                    rec["connections"]["in"].append({"id": src_id, "label": "from", "via": sid})
                if dst_id:
                    rec["connections"]["out"].append({"id": dst_id, "label": "to", "via": sid})
                _link(src_id, dst_id, title, sid, bidir=bool(st.get("bidir", False)))

    else:  # architecture
        for idx, z in enumerate(spec.get("zones", [])):
            zid = _resolve_el_id(z, "zone", idx)
            _add_item(zid, "zone", z, title=_item_title(z), sub=str(z.get("subtitle") or ""))
        card_pairs: list[tuple[str, dict[str, Any]]] = []
        for idx, c in enumerate(spec.get("cards", [])):
            cid = _resolve_el_id(c, "card", idx)
            badge = c.get("badge", "自建")
            b_text = badge["text"] if isinstance(badge, dict) else str(badge or "")
            _add_item(
                cid,
                "card",
                c,
                title=_item_title(c),
                sub=str(c.get("sub") or ""),
                badge=b_text,
                parent=str(c.get("zone") or ""),
            )
            card_pairs.append((cid, c))
        for idx, conn in enumerate(spec.get("connectors", [])):
            cid = _resolve_el_id(conn, "conn", idx)
            pts = conn.get("points", [])
            src_id = str(conn.get("from") or (_hit_card_id(pts[0], card_pairs) if len(pts) >= 2 else ""))
            dst_id = str(conn.get("to") or (_hit_card_id(pts[-1], card_pairs) if len(pts) >= 2 else ""))
            lbl = str(conn.get("label") or "")
            style = str(conn.get("style", "sync"))
            rec = _add_item(
                cid,
                "connector",
                conn,
                subkind=style,
                title=lbl or (f"{src_id} -> {dst_id}" if src_id and dst_id else cid),
                sub=str(conn.get("sub") or style),
            )
            if src_id:
                rec["connections"]["in"].append({"id": src_id, "label": "from", "via": cid})
            if dst_id:
                rec["connections"]["out"].append({"id": dst_id, "label": "to", "via": cid})
            _link(src_id, dst_id, lbl or style, cid, bidir=bool(conn.get("bidir", False)))

    _annotate_dependency_metrics_and_cycles(items, by_id, dtype=dtype)
    return items


def _annotate_dependency_metrics_and_cycles(
    items: list[dict[str, Any]],
    by_id: dict[str, dict[str, Any]],
    *,
    dtype: str,
) -> None:
    edge_kinds = {"connector", "edge", "step"}
    node_ids = [el["id"] for el in items if el["kind"] not in edge_kinds]
    adj: dict[str, set[str]] = {nid: set() for nid in node_ids}
    self_loops: set[str] = set()

    for el in items:
        if el["kind"] in edge_kinds:
            continue
        in_conns = el["connections"]["in"]
        out_conns = el["connections"]["out"]
        el["metrics"] = {"fan_in": len(in_conns), "fan_out": len(out_conns)}
        for c in out_conns:
            target = c.get("id", "")
            if target in adj:
                if target == el["id"]:
                    self_loops.add(el["id"])
                else:
                    adj[el["id"]].add(target)

    # Tarjan's Strongly Connected Components for cycle detection
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cycle_sccs: list[set[str]] = []

    def strongconnect(v: str) -> None:
        nonlocal index_counter
        indices[v] = index_counter
        lowlink[v] = index_counter
        index_counter += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj.get(v, ()):
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            comp: set[str] = set()
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.add(w)
                if w == v:
                    break
            if len(comp) >= 2:
                cycle_sccs.append(comp)
            elif dtype == "architecture" and v in self_loops:
                cycle_sccs.append(comp)

    for nid in node_ids:
        if nid not in indices:
            strongconnect(nid)

    node_to_scc: dict[str, int] = {}
    for scc_idx, comp in enumerate(cycle_sccs):
        for nid in comp:
            node_to_scc[nid] = scc_idx
            if nid in by_id:
                by_id[nid]["in_cycle"] = True

    for el in items:
        if el["kind"] not in edge_kinds:
            continue
        if el.get("subkind") == "cycle":
            el["in_cycle"] = True
            for ep in (*el["connections"]["in"], *el["connections"]["out"]):
                ep_id = ep.get("id", "")
                if ep_id in by_id:
                    by_id[ep_id]["in_cycle"] = True
            continue
        src_ids = [c["id"] for c in el["connections"]["in"] if c.get("id") in node_to_scc]
        dst_ids = [c["id"] for c in el["connections"]["out"] if c.get("id") in node_to_scc]
        if any(node_to_scc[s] == node_to_scc[d] for s in src_ids for d in dst_ids):
            el["in_cycle"] = True


def _extract_tour(spec: dict[str, Any]) -> list[dict[str, str]]:
    raw_tour = spec.get("tour")
    if not isinstance(raw_tour, list):
        return []
    out: list[dict[str, str]] = []
    for idx, step in enumerate(raw_tour):
        if not isinstance(step, dict):
            continue
        target = str(step.get("target") or "").strip()
        if not target:
            continue
        focus = str(step.get("focus") or "both").strip().lower()
        if focus not in ("both", "in", "out", "none"):
            focus = "both"
        out.append(
            {
                "target": target,
                "title": str(step.get("title") or f"Step {idx + 1}"),
                "body": str(step.get("body") or ""),
                "focus": focus,
            }
        )
    return out


def _lint_tour(tour: list[dict[str, str]], meta: list[dict[str, Any]]) -> list[str]:
    known_ids = {el["id"] for el in meta}
    warnings: list[str] = []
    for idx, step in enumerate(tour):
        if step["target"] not in known_ids:
            warnings.append(f"Tour step #{idx + 1} references unknown target '{step['target']}'.")
    return warnings


def _lint_suite_drilldowns(tab_bundles: list[dict[str, Any]]) -> list[str]:
    valid_targets = {t["slug"] for t in tab_bundles} | {t["id"] for t in tab_bundles}
    warnings: list[str] = []
    for t in tab_bundles:
        for el in t.get("meta", []):
            dd = str(el.get("drilldown") or "").strip()
            if dd and dd not in valid_targets:
                warnings.append(f"[{t['slug']}] Element '{el['id']}' drilldown references unknown tab '{dd}'.")
    return warnings


# ---------------------------------------------------------------------------
# Self-Contained Interactive HTML Viewer (Zero External Dependencies)
# ---------------------------------------------------------------------------
def build_interactive_html(tabs: list[dict[str, Any]], *, page_title: str) -> str:
    """Build a 100% offline, single-file interactive HTML diagram viewer (single or suite)."""
    initial_theme = tabs[0]["default_theme"] if tabs else "light"
    meta_payload = [
        {
            "id": t["id"],
            "tabLabel": t["tab_label"],
            "title": t["title"],
            "subtitle": t["subtitle"],
            "diagramType": t["diagram_type"],
            "defaultTheme": t["default_theme"],
            "w": t["w"],
            "h": t["h"],
            "slug": t["slug"],
            "elements": t["meta"],
            "tour": t.get("tour", []),
        }
        for t in tabs
    ]
    safe_meta_json = _safe_script_json(meta_payload)

    tpl_parts: list[str] = []
    for i, t in enumerate(tabs):
        tpl_parts.append(f'<template id="tpl-{i}-light">{t["svg_light"]}</template>')
        tpl_parts.append(f'<template id="tpl-{i}-dark">{t["svg_dark"]}</template>')
    templates_html = "\n".join(tpl_parts)

    tab_bar_html = ""
    if len(tabs) > 1:
        btns = "".join(
            f'<button type="button" class="tab-btn{" is-active" if i == 0 else ""}" data-tab-idx="{i}">'
            f'{html.escape(t["tab_label"])}</button>'
            for i, t in enumerate(tabs)
        )
        tab_bar_html = f'<nav id="tab-bar" class="tab-bar" role="tablist">{btns}</nav>'

    return f"""<!DOCTYPE html>
<html lang="zh-Hant" data-theme="{html.escape(initial_theme)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<style>
  :root {{
    --bg: #f1f5f9;
    --canvas-dot: #cbd5e1;
    --panel: #ffffff;
    --panel-alt: #f8fafc;
    --border: #e2e8f0;
    --text: #0f172a;
    --muted: #64748b;
    --accent: #2563eb;
    --accent-soft: #eff6ff;
    --chip-bg: #f1f5f9;
    --shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
    --font-sans: 'Inter', 'Noto Sans TC', 'Microsoft JhengHei', 'PingFang TC', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }}
  html[data-theme="dark"] {{
    --bg: #0b0f14;
    --canvas-dot: #1e293b;
    --panel: #111827;
    --panel-alt: #161e2e;
    --border: #263244;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #60a5fa;
    --accent-soft: #172554;
    --chip-bg: #1e293b;
    --shadow: 0 12px 32px rgba(2, 6, 23, 0.55);
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
    font-family: var(--font-sans); background: var(--bg); color: var(--text);
  }}
  .app {{ display: flex; flex-direction: column; width: 100%; height: 100%; }}
  .toolbar {{
    display: flex; align-items: center; gap: 12px; padding: 10px 16px;
    background: var(--panel); border-bottom: 1px solid var(--border);
    z-index: 30; flex-wrap: wrap;
  }}
  .brand {{ display: flex; flex-direction: column; min-width: 180px; max-width: 360px; }}
  .brand-title {{ font-size: 14px; font-weight: 800; line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .brand-sub {{ font-size: 11px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .search-wrap {{ position: relative; flex: 1; min-width: 210px; max-width: 420px; }}
  .search-input {{
    width: 100%; padding: 7px 64px 7px 11px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--panel-alt); color: var(--text);
    font-size: 13px; outline: none; font-family: var(--font-sans);
  }}
  .search-input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.22); }}
  .search-count {{
    position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
    font-size: 11px; color: var(--muted); pointer-events: none;
  }}
  .search-dropdown {{
    position: absolute; top: calc(100% + 6px); left: 0; right: 0;
    max-height: 320px; overflow-y: auto; background: var(--panel);
    border: 1px solid var(--border); border-radius: 10px; box-shadow: var(--shadow);
    z-index: 60; display: none;
  }}
  .search-dropdown.is-open {{ display: block; }}
  .search-item {{
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 8px 12px; cursor: pointer; border-bottom: 1px solid var(--border);
    font-size: 12.5px;
  }}
  .search-item:last-child {{ border-bottom: none; }}
  .search-item:hover {{ background: var(--accent-soft); }}
  .search-item-title {{ font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .search-item-kind {{
    font-size: 10.5px; padding: 2px 7px; border-radius: 999px;
    background: var(--chip-bg); color: var(--muted); flex-shrink: 0;
  }}
  .controls {{ display: flex; align-items: center; gap: 6px; margin-left: auto; flex-wrap: wrap; }}
  .btn {{
    padding: 6px 10px; border-radius: 7px; border: 1px solid var(--border);
    background: var(--panel-alt); color: var(--text); font-size: 12px; font-weight: 600;
    cursor: pointer; font-family: var(--font-sans); transition: background 0.12s, border-color 0.12s;
  }}
  .btn:hover {{ border-color: var(--accent); background: var(--accent-soft); }}
  .btn.is-active {{ border-color: var(--accent); background: var(--accent-soft); color: var(--accent); }}
  .zoom-label {{ font-size: 12px; font-weight: 700; min-width: 44px; text-align: center; color: var(--muted); }}
  .tab-bar {{
    display: flex; align-items: center; gap: 6px; padding: 6px 16px;
    background: var(--panel-alt); border-bottom: 1px solid var(--border);
    overflow-x: auto; z-index: 25;
  }}
  .tab-btn {{
    padding: 6px 12px; border-radius: 8px; border: 1px solid transparent;
    background: transparent; color: var(--muted); font-size: 12.5px; font-weight: 700;
    cursor: pointer; white-space: nowrap; font-family: var(--font-sans);
  }}
  .tab-btn:hover {{ color: var(--text); background: var(--chip-bg); }}
  .tab-btn.is-active {{
    background: var(--panel); color: var(--accent); border-color: var(--border);
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  }}
  .sub-bar {{
    display: none; align-items: center; gap: 8px; padding: 6px 16px;
    background: var(--panel); border-bottom: 1px solid var(--border);
    flex-wrap: wrap; z-index: 24; font-size: 12px;
  }}
  .sub-bar.is-open {{ display: flex; }}
  .crumb-btn {{
    border: none; background: none; color: var(--accent); font-size: 12px; font-weight: 700;
    cursor: pointer; padding: 2px 4px; border-radius: 5px; font-family: var(--font-sans);
  }}
  .crumb-btn:hover {{ background: var(--accent-soft); text-decoration: underline; }}
  .crumb-sep {{ color: var(--muted); }}
  .crumb-cur {{ font-weight: 700; color: var(--text); }}
  .filter-group {{ display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }}
  .filter-label {{ font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); margin-right: 2px; }}
  .chip {{
    padding: 3px 9px; border-radius: 999px; border: 1px solid var(--border);
    background: var(--panel-alt); color: var(--text); font-size: 11.5px; font-weight: 600;
    cursor: pointer; font-family: var(--font-sans); transition: opacity 0.12s, border-color 0.12s;
  }}
  .chip.is-off {{ opacity: 0.42; text-decoration: line-through; }}
  .chip.is-danger {{ border-color: #db2777; color: #db2777; }}
  .chip.is-danger.is-on {{ background: #db2777; color: #ffffff; }}
  .workspace {{ display: flex; flex: 1; min-height: 0; position: relative; }}
  .viewport {{
    flex: 1; position: relative; overflow: hidden; cursor: grab; user-select: none;
    background-color: var(--bg);
    background-image: radial-gradient(var(--canvas-dot) 1px, transparent 1px);
    background-size: 20px 20px;
  }}
  .viewport.is-dragging {{ cursor: grabbing; }}
  .panzoom-world {{
    position: absolute; top: 0; left: 0; transform-origin: 0 0;
    will-change: transform;
  }}
  .panzoom-world svg {{ display: block; box-shadow: var(--shadow); border-radius: 12px; }}
  .diagram-el {{ cursor: pointer; transition: opacity 0.15s ease, filter 0.15s ease; }}
  .diagram-el:hover {{ filter: drop-shadow(0 0 6px rgba(59, 130, 246, 0.6)); }}
  .diagram-el.is-selected {{ filter: drop-shadow(0 0 10px rgba(37, 99, 235, 0.95)); }}
  .diagram-el.is-focus-neighbor {{ filter: drop-shadow(0 0 6px rgba(16, 185, 129, 0.72)); }}
  .diagram-el.is-match {{ filter: drop-shadow(0 0 10px rgba(245, 158, 11, 0.95)); }}
  .diagram-el.is-dimmed {{ opacity: 0.14; }}
  .diagram-el.is-hidden {{ opacity: 0.05; pointer-events: none; }}

  .tour-panel {{
    position: absolute; bottom: 44px; left: 50%; transform: translateX(-50%);
    width: min(520px, calc(100% - 32px)); background: var(--panel);
    border: 1px solid var(--accent); border-radius: 12px; box-shadow: var(--shadow);
    padding: 12px 14px; z-index: 35; display: none; flex-direction: column; gap: 8px;
  }}
  .tour-panel.is-open {{ display: flex; }}
  .tour-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .tour-step-badge {{
    font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent);
  }}
  .tour-title {{ font-size: 14px; font-weight: 800; margin: 0; }}
  .tour-body {{ font-size: 12.5px; color: var(--muted); line-height: 1.5; white-space: pre-wrap; }}
  .tour-actions {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 2px; }}
  .pill.warn {{ background: #fce7f3; color: #be185d; }}
  html[data-theme="dark"] .pill.warn {{ background: #4c0519; color: #f9a8d4; }}
  .drill-cta {{
    width: 100%; padding: 8px 11px; border-radius: 8px; border: 1px solid var(--accent);
    background: var(--accent-soft); color: var(--accent); font-size: 12.5px; font-weight: 800;
    cursor: pointer; text-align: left; font-family: var(--font-sans);
    display: flex; align-items: center; justify-content: space-between;
  }}
  .drill-cta:hover {{ filter: brightness(0.96); }}
  .focus-seg {{ display: flex; gap: 4px; flex-wrap: wrap; }}
  .focus-seg .btn {{ padding: 4px 8px; font-size: 11px; }}

  .inspector {{
    width: 370px; max-width: 92vw; background: var(--panel); border-left: 1px solid var(--border);
    display: flex; flex-direction: column; z-index: 40;
    transition: margin-right 0.18s ease;
  }}
  .inspector.is-closed {{ display: none; }}
  .insp-head {{
    display: flex; align-items: flex-start; justify-content: space-between; gap: 10px;
    padding: 14px 16px; border-bottom: 1px solid var(--border);
  }}
  .insp-pills {{ display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 6px; }}
  .pill {{
    font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px;
    background: var(--chip-bg); color: var(--muted);
  }}
  .pill.accent {{ background: var(--accent-soft); color: var(--accent); }}
  .insp-title {{ font-size: 15px; font-weight: 800; line-height: 1.35; white-space: pre-wrap; margin: 0; }}
  .insp-sub {{ font-size: 12.5px; color: var(--muted); white-space: pre-wrap; margin-top: 4px; }}
  .insp-body {{ flex: 1; overflow-y: auto; padding: 14px 16px; display: flex; flex-direction: column; gap: 14px; }}
  .sec-label {{ font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); margin-bottom: 6px; }}
  .conn-list {{ display: flex; flex-direction: column; gap: 5px; }}
  .conn-btn {{
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    width: 100%; text-align: left; padding: 6px 9px; border-radius: 7px;
    border: 1px solid var(--border); background: var(--panel-alt); color: var(--text);
    font-size: 12px; cursor: pointer; font-family: var(--font-sans);
  }}
  .conn-btn:hover {{ border-color: var(--accent); background: var(--accent-soft); }}
  .conn-meta {{ font-size: 11px; color: var(--muted); flex-shrink: 0; }}
  .src-list {{ display: flex; flex-direction: column; gap: 6px; }}
  .src-card {{
    display: flex; flex-direction: column; gap: 6px; padding: 8px 10px;
    border-radius: 8px; border: 1px solid var(--border); background: var(--panel-alt);
  }}
  .src-path {{ font-family: var(--font-mono); font-size: 11.5px; word-break: break-all; }}
  .src-actions {{ display: flex; align-items: center; gap: 8px; }}
  .link-btn {{
    font-size: 11px; font-weight: 700; color: var(--accent); background: none;
    border: none; padding: 0; cursor: pointer; text-decoration: none; font-family: var(--font-sans);
  }}
  .link-btn:hover {{ text-decoration: underline; }}
  .notes-box {{
    padding: 9px 11px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--panel-alt); font-size: 12.5px; line-height: 1.5; white-space: pre-wrap;
  }}
  .insp-foot {{
    padding: 10px 16px; border-top: 1px solid var(--border); background: var(--panel-alt);
    display: flex; flex-direction: column; gap: 5px;
  }}
  .insp-foot label {{ font-size: 11px; font-weight: 700; color: var(--muted); }}
  .root-input {{
    width: 100%; padding: 6px 8px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--panel); color: var(--text); font-family: var(--font-mono); font-size: 11.5px;
  }}
  .hint-bar {{
    position: absolute; bottom: 12px; left: 12px; padding: 5px 10px; border-radius: 8px;
    background: var(--panel); border: 1px solid var(--border); color: var(--muted);
    font-size: 11px; opacity: 0.9; pointer-events: none;
  }}
</style>
</head>
<body>
<div class="app">
  <header class="toolbar">
    <div class="brand">
      <div id="brand-title" class="brand-title">{html.escape(tabs[0]["title"] if tabs else page_title)}</div>
      <div id="brand-sub" class="brand-sub">{html.escape(tabs[0]["subtitle"] if tabs else "")}</div>
    </div>
    <div class="search-wrap">
      <input id="search-input" class="search-input" type="search" placeholder="Search elements, sources, notes... (/)" autocomplete="off">
      <span id="search-count" class="search-count"></span>
      <div id="search-dropdown" class="search-dropdown"></div>
    </div>
    <div class="controls">
      <button type="button" id="btn-focus" class="btn is-active" title="Cycle dependency focus mode">Focus: Both</button>
      <button type="button" id="btn-filters" class="btn" title="Toggle edge &amp; zone filters">Filters</button>
      <button type="button" id="btn-tour" class="btn" style="display:none;" title="Start guided architecture tour">Tour</button>
      <button type="button" id="btn-fit" class="btn" title="Fit diagram (0)">Fit</button>
      <button type="button" id="btn-100" class="btn" title="100% zoom">100%</button>
      <button type="button" id="btn-zoom-out" class="btn" title="Zoom out (-)">-</button>
      <span id="zoom-label" class="zoom-label">100%</span>
      <button type="button" id="btn-zoom-in" class="btn" title="Zoom in (+)">+</button>
      <button type="button" id="btn-theme" class="btn" title="Toggle Light/Dark theme"></button>
      <button type="button" id="btn-dl-svg" class="btn">Download SVG</button>
      <button type="button" id="btn-dl-png" class="btn">Download PNG</button>
    </div>
  </header>
  {tab_bar_html}
  <div id="breadcrumb-bar" class="sub-bar" aria-label="Drill-down navigation"></div>
  <div id="filter-bar" class="sub-bar" aria-label="Diagram filters"></div>
  <main class="workspace">
    <div id="viewport" class="viewport">
      <div id="panzoom-world" class="panzoom-world"></div>
      <div id="tour-panel" class="tour-panel" role="dialog" aria-label="Guided Tour">
        <div class="tour-head">
          <span id="tour-step-badge" class="tour-step-badge">1 / 1</span>
          <button type="button" id="tour-exit" class="btn">Exit Tour</button>
        </div>
        <h3 id="tour-title" class="tour-title"></h3>
        <div id="tour-body" class="tour-body"></div>
        <div class="tour-actions">
          <button type="button" id="tour-prev" class="btn">← Prev</button>
          <button type="button" id="tour-next" class="btn">Next →</button>
        </div>
      </div>
      <div class="hint-bar">Scroll: zoom · Drag: pan · Click: focus &amp; inspect · Double-click ↗: drill down · / search · 0 fit · Esc clear</div>
    </div>
    <aside id="inspector" class="inspector is-closed">
      <div class="insp-head">
        <div style="min-width:0;flex:1;">
          <div id="insp-pills" class="insp-pills"></div>
          <h2 id="insp-title" class="insp-title"></h2>
          <div id="insp-sub" class="insp-sub"></div>
        </div>
        <button type="button" id="insp-close" class="btn" aria-label="Close">×</button>
      </div>
      <div id="insp-body" class="insp-body"></div>
      <div class="insp-foot">
        <label for="repo-root-input">Local repo root for VS Code links (stored in browser only)</label>
        <input id="repo-root-input" class="root-input" type="text" placeholder="e.g. D:/Projects/my-repo or /Users/me/repo">
      </div>
    </aside>
  </main>
</div>

{templates_html}
<script id="suite-meta" type="application/json">{safe_meta_json}</script>
<script>
(function() {{
  const TABS = JSON.parse(document.getElementById('suite-meta').textContent || '[]');
  const htmlEl = document.documentElement;
  const viewport = document.getElementById('viewport');
  const world = document.getElementById('panzoom-world');
  const brandTitle = document.getElementById('brand-title');
  const brandSub = document.getElementById('brand-sub');
  const zoomLabel = document.getElementById('zoom-label');
  const searchInput = document.getElementById('search-input');
  const searchCount = document.getElementById('search-count');
  const searchDropdown = document.getElementById('search-dropdown');
  const btnTheme = document.getElementById('btn-theme');
  const btnFocus = document.getElementById('btn-focus');
  const btnFilters = document.getElementById('btn-filters');
  const btnTour = document.getElementById('btn-tour');
  const breadcrumbBar = document.getElementById('breadcrumb-bar');
  const filterBar = document.getElementById('filter-bar');
  const tourPanel = document.getElementById('tour-panel');
  const tourStepBadge = document.getElementById('tour-step-badge');
  const tourTitle = document.getElementById('tour-title');
  const tourBody = document.getElementById('tour-body');
  const tourPrev = document.getElementById('tour-prev');
  const tourNext = document.getElementById('tour-next');
  const tourExit = document.getElementById('tour-exit');
  const inspector = document.getElementById('inspector');
  const inspPills = document.getElementById('insp-pills');
  const inspTitle = document.getElementById('insp-title');
  const inspSub = document.getElementById('insp-sub');
  const inspBody = document.getElementById('insp-body');
  const repoRootInput = document.getElementById('repo-root-input');

  const STORAGE_KEY = 'arch_diagram_repo_root';
  const FOCUS_MODES = ['both', 'in', 'out', 'none'];
  const FOCUS_LABELS = {{ both: 'Focus: Both', in: 'Focus: Upstream', out: 'Focus: Downstream', none: 'Focus: Off' }};
  const EDGE_KINDS = new Set(['connector', 'edge', 'step']);
  const GROUP_KINDS = new Set(['zone', 'lane']);

  let activeIdx = 0;
  let theme = htmlEl.getAttribute('data-theme') || 'light';
  let navStack = [];
  let filterBarOpen = false;
  const tabStates = TABS.map(() => ({{
    tx: 0, ty: 0, scale: 1, fitted: false, selectedId: null, query: '',
    focusMode: 'both', hiddenStyles: new Set(), hiddenGroups: new Set(), cyclesOnly: false,
    tourIdx: -1
  }}));

  function readRepoRoot() {{
    try {{ return localStorage.getItem(STORAGE_KEY) || ''; }} catch (_) {{ return ''; }}
  }}
  function writeRepoRoot(val) {{
    try {{ localStorage.setItem(STORAGE_KEY, val); }} catch (_) {{}}
  }}
  repoRootInput.value = readRepoRoot();
  repoRootInput.addEventListener('input', () => {{
    writeRepoRoot(repoRootInput.value.trim());
    const st = tabStates[activeIdx];
    if (st && st.selectedId) renderInspector(st.selectedId);
  }});

  function currentTab() {{ return TABS[activeIdx]; }}
  function currentState() {{ return tabStates[activeIdx]; }}
  function currentMetaMap() {{
    const map = new Map();
    for (const el of currentTab().elements || []) {{
      if (!map.has(el.id)) map.set(el.id, el);
    }}
    return map;
  }}

  function applyTransform() {{
    const st = currentState();
    world.style.transform = `translate(${{st.tx}}px, ${{st.ty}}px) scale(${{st.scale}})`;
    zoomLabel.textContent = Math.round(st.scale * 100) + '%';
  }}

  function fitView() {{
    const t = currentTab();
    const st = currentState();
    const vw = viewport.clientWidth || 1200;
    const vh = viewport.clientHeight || 800;
    const pad = 32;
    const s = Math.min((vw - pad) / t.w, (vh - pad) / t.h, 1.5);
    st.scale = Math.max(0.1, s);
    st.tx = (vw - t.w * st.scale) / 2;
    st.ty = (vh - t.h * st.scale) / 2;
    st.fitted = true;
    applyTransform();
  }}

  function zoomAt(factor, clientX, clientY) {{
    const st = currentState();
    const rect = viewport.getBoundingClientRect();
    const mx = (clientX ?? (rect.left + rect.width / 2)) - rect.left;
    const my = (clientY ?? (rect.top + rect.height / 2)) - rect.top;
    const wx = (mx - st.tx) / st.scale;
    const wy = (my - st.ty) / st.scale;
    const next = Math.min(8, Math.max(0.1, st.scale * factor));
    st.tx = mx - wx * next;
    st.ty = my - wy * next;
    st.scale = next;
    applyTransform();
  }}

  function zoomTo100() {{
    const t = currentTab();
    const st = currentState();
    const vw = viewport.clientWidth || 1200;
    const vh = viewport.clientHeight || 800;
    st.scale = 1;
    st.tx = (vw - t.w) / 2;
    st.ty = (vh - t.h) / 2;
    applyTransform();
  }}

  function findTabIndexByTarget(target) {{
    if (!target) return -1;
    return TABS.findIndex((t) => t.slug === target || t.id === target);
  }}

  function renderBreadcrumbs() {{
    breadcrumbBar.innerHTML = '';
    if (!navStack.length) {{
      breadcrumbBar.classList.remove('is-open');
      return;
    }}
    breadcrumbBar.classList.add('is-open');
    navStack.forEach((entry, i) => {{
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'crumb-btn';
      btn.textContent = TABS[entry.tabIdx].tabLabel;
      btn.addEventListener('click', () => {{
        const targetEntry = navStack[i];
        navStack = navStack.slice(0, i);
        switchTab(targetEntry.tabIdx, {{ fromNav: true }});
      }});
      breadcrumbBar.appendChild(btn);
      const sep = document.createElement('span');
      sep.className = 'crumb-sep';
      sep.textContent = '›';
      breadcrumbBar.appendChild(sep);
    }});
    const cur = document.createElement('span');
    cur.className = 'crumb-cur';
    cur.textContent = currentTab().tabLabel;
    breadcrumbBar.appendChild(cur);
  }}

  function drillDownTo(targetSlug) {{
    const nextIdx = findTabIndexByTarget(targetSlug);
    if (nextIdx === -1 || nextIdx === activeIdx) return;
    navStack.push({{ tabIdx: activeIdx }});
    switchTab(nextIdx, {{ fromNav: true }});
  }}

  function updateFocusButton() {{
    const mode = currentState().focusMode || 'both';
    btnFocus.textContent = FOCUS_LABELS[mode] || 'Focus: Both';
    btnFocus.classList.toggle('is-active', mode !== 'none');
  }}

  function updateFilterButtonBadge() {{
    const st = currentState();
    const activeCount = st.hiddenStyles.size + st.hiddenGroups.size + (st.cyclesOnly ? 1 : 0);
    btnFilters.textContent = activeCount > 0 ? `Filters (${{activeCount}})` : 'Filters';
    btnFilters.classList.toggle('is-active', filterBarOpen || activeCount > 0);
  }}

  function renderFilterBar() {{
    filterBar.innerHTML = '';
    filterBar.classList.toggle('is-open', filterBarOpen);
    updateFilterButtonBadge();
    if (!filterBarOpen) return;

    const els = currentTab().elements || [];
    const st = currentState();
    const styles = Array.from(new Set(els.filter((e) => EDGE_KINDS.has(e.kind) && e.subkind).map((e) => e.subkind)));
    const groups = els.filter((e) => GROUP_KINDS.has(e.kind));
    const hasCycles = els.some((e) => e.in_cycle);

    if (styles.length) {{
      const grp = document.createElement('div');
      grp.className = 'filter-group';
      const lbl = document.createElement('span');
      lbl.className = 'filter-label';
      lbl.textContent = 'Edges:';
      grp.appendChild(lbl);
      for (const s of styles) {{
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'chip' + (st.hiddenStyles.has(s) ? ' is-off' : '') + (s === 'cycle' ? ' is-danger' : '');
        chip.textContent = s;
        chip.addEventListener('click', () => {{
          if (st.hiddenStyles.has(s)) st.hiddenStyles.delete(s);
          else st.hiddenStyles.add(s);
          renderFilterBar();
          applyVisualState();
        }});
        grp.appendChild(chip);
      }}
      filterBar.appendChild(grp);
    }}

    if (groups.length) {{
      const grp = document.createElement('div');
      grp.className = 'filter-group';
      const lbl = document.createElement('span');
      lbl.className = 'filter-label';
      lbl.textContent = 'Groups:';
      grp.appendChild(lbl);
      for (const g of groups) {{
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'chip' + (st.hiddenGroups.has(g.id) ? ' is-off' : '');
        chip.textContent = (g.title || g.id).replace(/\\n/g, ' ');
        chip.addEventListener('click', () => {{
          if (st.hiddenGroups.has(g.id)) st.hiddenGroups.delete(g.id);
          else st.hiddenGroups.add(g.id);
          renderFilterBar();
          applyVisualState();
        }});
        grp.appendChild(chip);
      }}
      filterBar.appendChild(grp);
    }}

    if (hasCycles) {{
      const cycBtn = document.createElement('button');
      cycBtn.type = 'button';
      cycBtn.className = 'chip is-danger' + (st.cyclesOnly ? ' is-on' : '');
      cycBtn.textContent = '⚠ Cycles Only';
      cycBtn.addEventListener('click', () => {{
        st.cyclesOnly = !st.cyclesOnly;
        renderFilterBar();
        applyVisualState();
      }});
      filterBar.appendChild(cycBtn);
    }}

    if (st.hiddenStyles.size || st.hiddenGroups.size || st.cyclesOnly) {{
      const resetBtn = document.createElement('button');
      resetBtn.type = 'button';
      resetBtn.className = 'btn';
      resetBtn.textContent = 'Reset Filters';
      resetBtn.addEventListener('click', () => {{
        st.hiddenStyles.clear();
        st.hiddenGroups.clear();
        st.cyclesOnly = false;
        renderFilterBar();
        applyVisualState();
      }});
      filterBar.appendChild(resetBtn);
    }}
  }}

  function updateTourControls() {{
    const tour = currentTab().tour || [];
    const st = currentState();
    btnTour.style.display = tour.length ? '' : 'none';
    if (tour.length) {{
      btnTour.textContent = st.tourIdx >= 0 ? `Tour (${{st.tourIdx + 1}}/${{tour.length}})` : `Tour (${{tour.length}})`;
      btnTour.classList.toggle('is-active', st.tourIdx >= 0);
    }}
    if (st.tourIdx < 0 || !tour.length) {{
      tourPanel.classList.remove('is-open');
      return;
    }}
    const step = tour[st.tourIdx];
    tourPanel.classList.add('is-open');
    tourStepBadge.textContent = `Step ${{st.tourIdx + 1}} / ${{tour.length}}`;
    tourTitle.textContent = step.title || '';
    tourBody.textContent = step.body || '';
    tourPrev.disabled = st.tourIdx <= 0;
    tourNext.disabled = st.tourIdx >= tour.length - 1;
  }}

  function goToTourStep(idx) {{
    const tour = currentTab().tour || [];
    if (!tour.length) return;
    const clamped = Math.max(0, Math.min(tour.length - 1, idx));
    const st = currentState();
    st.tourIdx = clamped;
    const step = tour[clamped];
    if (step.focus) {{
      st.focusMode = step.focus;
      updateFocusButton();
    }}
    updateTourControls();
    focusElement(step.target);
  }}

  function exitTour() {{
    const st = currentState();
    st.tourIdx = -1;
    updateTourControls();
  }}

  function mountSvg() {{
    const tpl = document.getElementById(`tpl-${{activeIdx}}-${{theme}}`);
    world.innerHTML = '';
    if (tpl) world.appendChild(tpl.content.cloneNode(true));
    updateThemeButton();
    applyVisualState();
  }}

  function updateThemeButton() {{
    htmlEl.setAttribute('data-theme', theme);
    btnTheme.textContent = theme === 'dark' ? 'Light Mode' : 'Dark Mode';
  }}

  function switchTab(idx, opts = {{}}) {{
    if (idx < 0 || idx >= TABS.length) return;
    if (!opts.fromNav) navStack = [];
    activeIdx = idx;
    document.querySelectorAll('.tab-btn').forEach((b, i) => b.classList.toggle('is-active', i === idx));
    const t = currentTab();
    const st = currentState();
    brandTitle.textContent = t.title;
    brandSub.textContent = t.subtitle || '';
    searchInput.value = st.query || '';
    updateFocusButton();
    renderBreadcrumbs();
    renderFilterBar();
    updateTourControls();
    mountSvg();
    if (!st.fitted) fitView();
    else applyTransform();
    if (st.selectedId) renderInspector(st.selectedId);
    else closeInspector(false);
    updateSearchDropdown();
  }}

  function computeFocusNeighborhood(elId, mode, map) {{
    const keep = new Set([elId]);
    const el = map.get(elId);
    if (!el) return keep;

    if (GROUP_KINDS.has(el.kind)) {{
      const children = [];
      for (const item of map.values()) {{
        if (item.parent === elId) {{
          keep.add(item.id);
          children.push(item);
        }}
      }}
      for (const ch of children) {{
        if (mode === 'both' || mode === 'in') {{
          for (const c of (ch.connections && ch.connections.in) || []) {{
            keep.add(c.id);
            if (c.via) keep.add(c.via);
          }}
        }}
        if (mode === 'both' || mode === 'out') {{
          for (const c of (ch.connections && ch.connections.out) || []) {{
            keep.add(c.id);
            if (c.via) keep.add(c.via);
          }}
        }}
      }}
      return keep;
    }}

    if (el.parent) keep.add(el.parent);
    if (EDGE_KINDS.has(el.kind)) {{
      for (const c of (el.connections && el.connections.in) || []) {{
        keep.add(c.id);
        const ep = map.get(c.id);
        if (ep && ep.parent) keep.add(ep.parent);
      }}
      for (const c of (el.connections && el.connections.out) || []) {{
        keep.add(c.id);
        const ep = map.get(c.id);
        if (ep && ep.parent) keep.add(ep.parent);
      }}
      return keep;
    }}

    if (mode === 'both' || mode === 'in') {{
      for (const c of (el.connections && el.connections.in) || []) {{
        keep.add(c.id);
        if (c.via) keep.add(c.via);
        const nb = map.get(c.id);
        if (nb && nb.parent) keep.add(nb.parent);
      }}
    }}
    if (mode === 'both' || mode === 'out') {{
      for (const c of (el.connections && el.connections.out) || []) {{
        keep.add(c.id);
        if (c.via) keep.add(c.via);
        const nb = map.get(c.id);
        if (nb && nb.parent) keep.add(nb.parent);
      }}
    }}
    return keep;
  }}

  function matchesQuery(el, q) {{
    if (!q) return true;
    const hay = [
      el.id, el.kind, el.subkind, el.title, el.sub, el.badge, el.notes, el.drilldown, ...(el.source || [])
    ].join('\\n').toLowerCase();
    return hay.includes(q);
  }}

  function applyVisualState() {{
    const st = currentState();
    const map = currentMetaMap();
    const q = (st.query || '').trim().toLowerCase();
    const els = world.querySelectorAll('.diagram-el');

    const matchedIds = new Set();
    if (q) {{
      for (const el of currentTab().elements || []) {{
        if (matchesQuery(el, q)) matchedIds.add(el.id);
      }}
      searchCount.textContent = matchedIds.size + ' match' + (matchedIds.size === 1 ? '' : 'es');
    }} else {{
      searchCount.textContent = '';
    }}

    const focusSet = (st.selectedId && st.focusMode !== 'none')
      ? computeFocusNeighborhood(st.selectedId, st.focusMode, map)
      : null;

    els.forEach((g) => {{
      const id = g.getAttribute('data-el-id');
      const el = map.get(id);
      const isSelected = st.selectedId !== null && id === st.selectedId;
      const isMatch = q ? matchedIds.has(id) : false;

      let isFilteredOut = false;
      if (el) {{
        if (EDGE_KINDS.has(el.kind) && el.subkind && st.hiddenStyles.has(el.subkind)) isFilteredOut = true;
        if (GROUP_KINDS.has(el.kind) && st.hiddenGroups.has(el.id)) isFilteredOut = true;
        if (el.parent && st.hiddenGroups.has(el.parent)) isFilteredOut = true;
        if (st.cyclesOnly && !el.in_cycle) isFilteredOut = true;
      }}

      let isDimmed = false;
      let isFocusNeighbor = false;
      if (q && !isMatch) {{
        isDimmed = true;
      }}
      if (focusSet) {{
        if (!focusSet.has(id)) {{
          isDimmed = true;
        }} else if (!isSelected && el && !GROUP_KINDS.has(el.kind)) {{
          isFocusNeighbor = true;
        }}
      }}

      g.classList.toggle('is-selected', isSelected);
      g.classList.toggle('is-focus-neighbor', isFocusNeighbor && !isFilteredOut);
      g.classList.toggle('is-match', isMatch);
      g.classList.toggle('is-hidden', isFilteredOut);
      g.classList.toggle('is-dimmed', !isFilteredOut && isDimmed);
    }});
  }}

  function applySelectionHighlight() {{ applyVisualState(); }}
  function applySearchHighlight() {{ applyVisualState(); }}

  function updateSearchDropdown() {{
    const q = (currentState().query || '').trim().toLowerCase();
    searchDropdown.innerHTML = '';
    if (!q) {{
      searchDropdown.classList.remove('is-open');
      return;
    }}
    const matches = (currentTab().elements || []).filter((el) => matchesQuery(el, q)).slice(0, 40);
    if (!matches.length) {{
      const empty = document.createElement('div');
      empty.className = 'search-item';
      empty.innerHTML = '<span style="color:var(--muted)">No matching elements</span>';
      searchDropdown.appendChild(empty);
      searchDropdown.classList.add('is-open');
      return;
    }}
    for (const el of matches) {{
      const row = document.createElement('div');
      row.className = 'search-item';
      const titleSpan = document.createElement('span');
      titleSpan.className = 'search-item-title';
      titleSpan.textContent = (el.title || el.id).replace(/\\n/g, ' ');
      const kindSpan = document.createElement('span');
      kindSpan.className = 'search-item-kind';
      kindSpan.textContent = el.badge ? `${{el.kind}} · ${{el.badge}}` : el.kind;
      row.appendChild(titleSpan);
      row.appendChild(kindSpan);
      row.addEventListener('mousedown', (e) => {{
        e.preventDefault();
        focusElement(el.id);
        searchDropdown.classList.remove('is-open');
      }});
      searchDropdown.appendChild(row);
    }}
    searchDropdown.classList.add('is-open');
  }}

  function focusElement(elId) {{
    selectElement(elId);
    const g = Array.from(world.querySelectorAll('.diagram-el')).find((n) => n.getAttribute('data-el-id') === elId);
    if (!g || typeof g.getBBox !== 'function') return;
    const bbox = g.getBBox();
    if (!bbox || (bbox.width === 0 && bbox.height === 0)) return;
    const st = currentState();
    const vw = viewport.clientWidth || 1200;
    const vh = viewport.clientHeight || 800;
    let targetScale = Math.max(st.scale, 0.9);
    if (bbox.width * targetScale > vw * 0.78 || bbox.height * targetScale > vh * 0.78) {{
      targetScale = Math.min((vw * 0.72) / bbox.width, (vh * 0.72) / bbox.height);
    }}
    st.scale = Math.min(4, Math.max(0.15, targetScale));
    const cx = bbox.x + bbox.width / 2;
    const cy = bbox.y + bbox.height / 2;
    st.tx = vw / 2 - cx * st.scale;
    st.ty = vh / 2 - cy * st.scale;
    applyTransform();
  }}

  function selectElement(elId) {{
    currentState().selectedId = elId;
    applySelectionHighlight();
    renderInspector(elId);
  }}

  function closeInspector(clearSel = true) {{
    inspector.classList.add('is-closed');
    if (clearSel) {{
      currentState().selectedId = null;
      applySelectionHighlight();
    }}
  }}

  function copyText(text, btn) {{
    const done = () => {{
      const prev = btn.textContent;
      btn.textContent = 'Copied!';
      setTimeout(() => {{ btn.textContent = prev; }}, 1100);
    }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    }} else {{
      fallbackCopy(text, done);
    }}
  }}

  function fallbackCopy(text, done) {{
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {{ document.execCommand('copy'); done(); }} catch (_) {{}}
    ta.remove();
  }}

  function vscodeHref(root, relSource) {{
    const cleanRoot = root.replace(/\\\\/g, '/').replace(/\\/+$/, '');
    const m = relSource.match(/^(.+?):(\\d+)(?:-\\d+)?$/);
    const relPath = (m ? m[1] : relSource).replace(/\\\\/g, '/').replace(/^\\/+/, '');
    const line = m ? ':' + m[2] : '';
    const encRoot = cleanRoot.split('/').map((seg, idx) => (idx === 0 && /^[A-Za-z]:$/.test(seg)) ? seg : encodeURIComponent(seg)).join('/');
    const encRel = relPath.split('/').map((seg) => encodeURIComponent(seg)).join('/');
    const prefix = cleanRoot.startsWith('/') ? 'vscode://file' : 'vscode://file/';
    return `${{prefix}}${{encRoot}}/${{encRel}}${{line}}`;
  }}

  function renderInspector(elId) {{
    const map = currentMetaMap();
    const el = map.get(elId);
    if (!el) {{ closeInspector(false); return; }}
    inspector.classList.remove('is-closed');
    inspPills.innerHTML = '';
    const kindPill = document.createElement('span');
    kindPill.className = 'pill accent';
    kindPill.textContent = el.subkind ? `${{el.kind}} · ${{el.subkind}}` : el.kind;
    inspPills.appendChild(kindPill);
    if (el.badge) {{
      const bPill = document.createElement('span');
      bPill.className = 'pill';
      bPill.textContent = el.badge;
      inspPills.appendChild(bPill);
    }}
    const idPill = document.createElement('span');
    idPill.className = 'pill';
    idPill.textContent = '#' + el.id;
    inspPills.appendChild(idPill);
    if (!EDGE_KINDS.has(el.kind) && el.metrics && (el.metrics.fan_in > 0 || el.metrics.fan_out > 0)) {{
      const mPill = document.createElement('span');
      mPill.className = 'pill';
      mPill.textContent = `In: ${{el.metrics.fan_in}} · Out: ${{el.metrics.fan_out}}`;
      inspPills.appendChild(mPill);
    }}
    if (el.in_cycle) {{
      const cPill = document.createElement('span');
      cPill.className = 'pill warn';
      cPill.textContent = '⚠ Cycle';
      inspPills.appendChild(cPill);
    }}

    inspTitle.textContent = el.title || el.id;
    inspSub.textContent = el.sub || '';
    inspSub.style.display = el.sub ? 'block' : 'none';
    inspBody.innerHTML = '';

    if (el.drilldown) {{
      const ddIdx = findTabIndexByTarget(el.drilldown);
      if (ddIdx !== -1 && ddIdx !== activeIdx) {{
        const ddBtn = document.createElement('button');
        ddBtn.type = 'button';
        ddBtn.className = 'drill-cta';
        ddBtn.innerHTML = `<span>Drill down: ${{escapeHtml(TABS[ddIdx].tabLabel)}}</span><span>↗</span>`;
        ddBtn.addEventListener('click', () => drillDownTo(el.drilldown));
        inspBody.appendChild(ddBtn);
      }}
    }}

    const focusSec = document.createElement('div');
    focusSec.innerHTML = '<div class="sec-label">Dependency Focus</div>';
    const seg = document.createElement('div');
    seg.className = 'focus-seg';
    for (const fm of FOCUS_MODES) {{
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'btn' + (currentState().focusMode === fm ? ' is-active' : '');
      b.textContent = fm === 'both' ? 'Both' : (fm === 'in' ? 'Upstream' : (fm === 'out' ? 'Downstream' : 'Off'));
      b.addEventListener('click', () => {{
        currentState().focusMode = fm;
        updateFocusButton();
        applyVisualState();
        renderInspector(elId);
      }});
      seg.appendChild(b);
    }}
    focusSec.appendChild(seg);
    inspBody.appendChild(focusSec);

    if (el.parent && map.has(el.parent)) {{
      const sec = document.createElement('div');
      sec.innerHTML = '<div class="sec-label">Container</div>';
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'conn-btn';
      btn.innerHTML = `<span>${{escapeHtml(map.get(el.parent).title || el.parent)}}</span><span class="conn-meta">${{escapeHtml(map.get(el.parent).kind)}}</span>`;
      btn.addEventListener('click', () => focusElement(el.parent));
      sec.appendChild(btn);
      inspBody.appendChild(sec);
    }}

    const renderConnGroup = (label, list, arrow) => {{
      if (!list || !list.length) return;
      const sec = document.createElement('div');
      const h = document.createElement('div');
      h.className = 'sec-label';
      h.textContent = label;
      sec.appendChild(h);
      const wrap = document.createElement('div');
      wrap.className = 'conn-list';
      for (const c of list) {{
        const target = map.get(c.id);
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'conn-btn';
        const tLabel = target ? (target.title || target.id).replace(/\\n/g, ' ') : c.id;
        btn.innerHTML = `<span>${{arrow}} ${{escapeHtml(tLabel)}}</span><span class="conn-meta">${{escapeHtml(c.label || '')}}</span>`;
        if (target) btn.addEventListener('click', () => focusElement(c.id));
        wrap.appendChild(btn);
      }}
      sec.appendChild(wrap);
      inspBody.appendChild(sec);
    }};
    renderConnGroup('Incoming', el.connections && el.connections.in, '←');
    renderConnGroup('Outgoing', el.connections && el.connections.out, '→');

    const srcSec = document.createElement('div');
    srcSec.innerHTML = '<div class="sec-label">Static Grounding Source</div>';
    if (el.source && el.source.length) {{
      const list = document.createElement('div');
      list.className = 'src-list';
      const root = repoRootInput.value.trim();
      for (const s of el.source) {{
        const card = document.createElement('div');
        card.className = 'src-card';
        const pathEl = document.createElement('div');
        pathEl.className = 'src-path';
        pathEl.textContent = s;
        const acts = document.createElement('div');
        acts.className = 'src-actions';
        const copyBtn = document.createElement('button');
        copyBtn.type = 'button';
        copyBtn.className = 'link-btn';
        copyBtn.textContent = 'Copy path';
        copyBtn.addEventListener('click', () => copyText(s, copyBtn));
        acts.appendChild(copyBtn);
        if (root) {{
          const vsLink = document.createElement('a');
          vsLink.className = 'link-btn';
          vsLink.href = vscodeHref(root, s);
          vsLink.textContent = 'Open in VS Code';
          acts.appendChild(vsLink);
        }}
        card.appendChild(pathEl);
        card.appendChild(acts);
        list.appendChild(card);
      }}
      srcSec.appendChild(list);
    }} else {{
      const empty = document.createElement('div');
      empty.style.cssText = 'font-size:12px;color:var(--muted);';
      empty.textContent = 'No source path attached.';
      srcSec.appendChild(empty);
    }}
    inspBody.appendChild(srcSec);

    const noteSec = document.createElement('div');
    noteSec.innerHTML = '<div class="sec-label">Notes</div>';
    const noteBox = document.createElement('div');
    noteBox.className = 'notes-box';
    noteBox.textContent = el.notes || 'No grounding notes.';
    if (!el.notes) noteBox.style.color = 'var(--muted)';
    noteSec.appendChild(noteBox);
    inspBody.appendChild(noteSec);
  }}

  function escapeHtml(str) {{
    return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }}

  // Pan & Drag vs Click selection
  let dragging = false;
  let moved = false;
  let startX = 0, startY = 0, startTx = 0, startTy = 0;

  viewport.addEventListener('pointerdown', (e) => {{
    if (e.button !== 0) return;
    dragging = true;
    moved = false;
    startX = e.clientX;
    startY = e.clientY;
    const st = currentState();
    startTx = st.tx;
    startTy = st.ty;
    viewport.classList.add('is-dragging');
  }});

  window.addEventListener('pointermove', (e) => {{
    if (!dragging) return;
    const dx = e.clientX - startX;
    const dy = e.clientY - startY;
    if (Math.abs(dx) > 4 || Math.abs(dy) > 4) moved = true;
    if (moved) {{
      const st = currentState();
      st.tx = startTx + dx;
      st.ty = startTy + dy;
      applyTransform();
    }}
  }});

  window.addEventListener('pointerup', (e) => {{
    if (!dragging) return;
    dragging = false;
    viewport.classList.remove('is-dragging');
    if (!moved) {{
      const target = e.target.closest('.diagram-el');
      if (target) {{
        const eid = target.getAttribute('data-el-id');
        if (eid) selectElement(eid);
      }} else if (viewport.contains(e.target)) {{
        closeInspector(true);
      }}
    }}
  }});

  viewport.addEventListener('wheel', (e) => {{
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.12 : 1 / 1.12;
    zoomAt(factor, e.clientX, e.clientY);
  }}, {{ passive: false }});

  // Search events
  searchInput.addEventListener('input', () => {{
    currentState().query = searchInput.value;
    applySearchHighlight();
    updateSearchDropdown();
  }});
  searchInput.addEventListener('focus', () => updateSearchDropdown());
  document.addEventListener('click', (e) => {{
    if (!e.target.closest('.search-wrap')) searchDropdown.classList.remove('is-open');
  }});

  viewport.addEventListener('dblclick', (e) => {{
    const target = e.target.closest('.diagram-el');
    if (!target) return;
    const eid = target.getAttribute('data-el-id');
    const el = currentMetaMap().get(eid);
    if (el && el.drilldown) drillDownTo(el.drilldown);
  }});

  // Toolbar & Tabs
  btnFocus.addEventListener('click', () => {{
    const st = currentState();
    const nextIdx = (FOCUS_MODES.indexOf(st.focusMode) + 1) % FOCUS_MODES.length;
    st.focusMode = FOCUS_MODES[nextIdx];
    updateFocusButton();
    applyVisualState();
    if (st.selectedId) renderInspector(st.selectedId);
  }});
  btnFilters.addEventListener('click', () => {{
    filterBarOpen = !filterBarOpen;
    renderFilterBar();
  }});
  btnTour.addEventListener('click', () => {{
    const st = currentState();
    if (st.tourIdx >= 0) exitTour();
    else goToTourStep(0);
  }});
  tourPrev.addEventListener('click', () => goToTourStep(currentState().tourIdx - 1));
  tourNext.addEventListener('click', () => goToTourStep(currentState().tourIdx + 1));
  tourExit.addEventListener('click', exitTour);

  document.getElementById('btn-fit').addEventListener('click', fitView);
  document.getElementById('btn-100').addEventListener('click', zoomTo100);
  document.getElementById('btn-zoom-in').addEventListener('click', () => zoomAt(1.2));
  document.getElementById('btn-zoom-out').addEventListener('click', () => zoomAt(1 / 1.2));
  document.getElementById('insp-close').addEventListener('click', () => closeInspector(true));
  btnTheme.addEventListener('click', () => {{
    theme = theme === 'dark' ? 'light' : 'dark';
    mountSvg();
  }});

  document.querySelectorAll('.tab-btn').forEach((btn) => {{
    btn.addEventListener('click', () => switchTab(Number(btn.getAttribute('data-tab-idx'))));
  }});

  // Exports
  function cleanSvgString() {{
    const svg = world.querySelector('svg');
    if (!svg) return '';
    const clone = svg.cloneNode(true);
    clone.querySelectorAll('.diagram-el').forEach((g) => g.classList.remove('is-selected', 'is-focus-neighbor', 'is-match', 'is-dimmed', 'is-hidden'));
    return new XMLSerializer().serializeToString(clone);
  }}

  function triggerDownload(url, filename) {{
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }}

  document.getElementById('btn-dl-svg').addEventListener('click', () => {{
    const xml = cleanSvgString();
    if (!xml) return;
    const blob = new Blob([xml], {{ type: 'image/svg+xml;charset=utf-8' }});
    const url = URL.createObjectURL(blob);
    triggerDownload(url, `${{currentTab().slug}}-${{theme}}.svg`);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }});

  document.getElementById('btn-dl-png').addEventListener('click', () => {{
    const xml = cleanSvgString();
    if (!xml) return;
    const t = currentTab();
    const scale = 2;
    const canvas = document.createElement('canvas');
    canvas.width = t.w * scale;
    canvas.height = t.h * scale;
    const ctx = canvas.getContext('2d');
    const img = new Image();
    img.onload = () => {{
      ctx.fillStyle = theme === 'dark' ? '#0F1419' : '#FFFFFF';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      canvas.toBlob((blob) => {{
        if (blob) {{
          const url = URL.createObjectURL(blob);
          triggerDownload(url, `${{t.slug}}-${{theme}}.png`);
          setTimeout(() => URL.revokeObjectURL(url), 1000);
        }} else {{
          triggerDownload(canvas.toDataURL('image/png'), `${{t.slug}}-${{theme}}.png`);
        }}
      }}, 'image/png');
    }};
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(xml);
  }});

  // Keyboard shortcuts
  window.addEventListener('keydown', (e) => {{
    const inInput = document.activeElement && (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA');
    if (e.key === 'Escape') {{
      if (currentState().tourIdx >= 0) {{
        exitTour();
      }} else if (searchInput.value || document.activeElement === searchInput) {{
        searchInput.value = '';
        currentState().query = '';
        applySearchHighlight();
        searchDropdown.classList.remove('is-open');
        searchInput.blur();
      }} else {{
        closeInspector(true);
      }}
      return;
    }}
    if (inInput) return;
    if (currentState().tourIdx >= 0 && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {{
      e.preventDefault();
      goToTourStep(currentState().tourIdx + (e.key === 'ArrowRight' ? 1 : -1));
      return;
    }}
    if (e.key === '/') {{
      e.preventDefault();
      searchInput.focus();
      searchInput.select();
    }} else if (e.key === '0') {{
      fitView();
    }} else if (e.key === '+' || e.key === '=') {{
      zoomAt(1.2);
    }} else if (e.key === '-') {{
      zoomAt(1 / 1.2);
    }}
  }});

  window.addEventListener('resize', () => {{
    if (currentState().fitted) fitView();
  }});

  switchTab(0);
}})();
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Markdown Diagram Guide Generators
# ---------------------------------------------------------------------------
def _md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\r\n", "\n").replace("\n", "<br>").strip()


def _grounding_table_md(meta: list[dict[str, Any]]) -> str:
    rows = [el for el in meta if el.get("source") or el.get("notes") or el.get("badge")]
    if not rows:
        return "_No static grounding annotations (`source`, `notes`, or `badge`) attached._\n"
    lines = [
        "| Element | Kind / Badge | Source | Notes |",
        "| --- | --- | --- | --- |",
    ]
    for el in rows:
        name = _md_cell(el["title"] or el["id"])
        kb = el["kind"] + (f" ({el['badge']})" if el.get("badge") else "")
        srcs = "<br>".join(f"`{_md_cell(s)}`" for s in el.get("source", [])) or "—"
        notes = _md_cell(el.get("notes") or "") or "—"
        lines.append(f"| **{name}** | {_md_cell(kb)} | {srcs} | {notes} |")
    return "\n".join(lines) + "\n"


def _rel_link(target: Path, base_dir: Path) -> str:
    return Path(os.path.relpath(target.resolve(), start=base_dir.resolve())).as_posix()


def _dependency_summary_md(meta: list[dict[str, Any]]) -> str:
    edge_kinds = {"connector", "edge", "step"}
    nodes = [
        el
        for el in meta
        if el["kind"] not in edge_kinds
        and (el.get("metrics", {}).get("fan_in", 0) > 0 or el.get("metrics", {}).get("fan_out", 0) > 0 or el.get("in_cycle"))
    ]
    if not nodes:
        return ""
    nodes_sorted = sorted(
        nodes,
        key=lambda e: (-(e["metrics"]["fan_in"] + e["metrics"]["fan_out"]), -e["metrics"]["fan_in"], e["id"]),
    )
    lines = [
        "| Element | Fan-in | Fan-out | Cycle |",
        "| --- | ---: | ---: | --- |",
    ]
    for el in nodes_sorted:
        name = _md_cell(el["title"] or el["id"])
        m = el["metrics"]
        cyc = "Yes" if el.get("in_cycle") else "—"
        lines.append(f"| **{name}** | {m['fan_in']} | {m['fan_out']} | {cyc} |")
    return "\n".join(lines) + "\n"


def build_markdown_guide(
    spec: dict[str, Any],
    meta: list[dict[str, Any]],
    *,
    md_path: Path,
    svg_path: Path,
    html_path: Path | None = None,
    png_path: Path | None = None,
) -> str:
    title = spec.get("title", svg_path.stem)
    subtitle = spec.get("subtitle", "")
    base_dir = md_path.parent
    rel_svg = _rel_link(svg_path, base_dir)

    out = [f"# {title}\n"]
    if subtitle:
        out.append(f"> {subtitle}\n")

    links = [f"- **SVG**: [{svg_path.name}]({rel_svg})"]
    if html_path is not None:
        links.append(f"- **Interactive Diagram Viewer**: [{html_path.name}]({_rel_link(html_path, base_dir)})")
    if png_path is not None:
        links.append(f"- **PNG (4K)**: [{png_path.name}]({_rel_link(png_path, base_dir)})")
    out.append("\n".join(links) + "\n")
    out.append(f"![{title}]({rel_svg})\n")
    dep_md = _dependency_summary_md(meta)
    if dep_md:
        out.append("## Dependency Summary\n")
        out.append(dep_md)
    out.append("## Static Grounding Evidence\n")
    out.append(_grounding_table_md(meta))
    return "\n".join(out)


def build_suite_readme(entries: list[dict[str, Any]], *, has_png: bool) -> str:
    out = [
        "# Diagram Suite Guide\n",
        "- **Interactive Suite Viewer**: [index.html](index.html)\n",
        "## Diagrams\n",
        "| Diagram | Type | Interactive Viewer | SVG |" + (" PNG |" if has_png else ""),
        "| --- | --- | --- | --- |" + (" --- |" if has_png else ""),
    ]
    for e in entries:
        slug = e["slug"]
        row = (
            f"| [{_md_cell(e['title'])}](#{slug}) | `{e['diagram_type']}` | "
            f"[{slug}.html]({slug}.html) | [{slug}.svg]({slug}.svg) |"
        )
        if has_png:
            row += f" [{slug}.png]({slug}.png) |"
        out.append(row)
    out.append("")

    for e in entries:
        slug = e["slug"]
        out.append(f'<a id="{slug}"></a>')
        out.append(f"## {e['title']}\n")
        if e["subtitle"]:
            out.append(f"> {e['subtitle']}\n")
        links = f"[Interactive HTML]({slug}.html) · [SVG]({slug}.svg)"
        if has_png:
            links += f" · [PNG]({slug}.png)"
        out.append(links + "\n")
        out.append(f"![{e['title']}]({slug}.svg)\n")
        dep_md = _dependency_summary_md(e["meta"])
        if dep_md:
            out.append("### Dependency Summary\n")
            out.append(dep_md)
        out.append("### Static Grounding Evidence\n")
        out.append(_grounding_table_md(e["meta"]))
    return "\n".join(out)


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


def _build_tab_bundle(spec: dict[str, Any], *, slug: str, tab_id: str, primary_svg: str, w: int, h: int) -> dict[str, Any]:
    native_dark = is_dark_theme(spec)
    if native_dark:
        svg_dark = primary_svg
        svg_light, alt_warnings, _, _ = build_svg({**spec, "theme": "light"})
    else:
        svg_light = primary_svg
        svg_dark, alt_warnings, _, _ = build_svg({**spec, "theme": "dark"})
    alt_label = "light" if native_dark else "dark"
    for w_msg in alt_warnings:
        print(f"[LINT WARNING] ({alt_label} preview): {w_msg}", file=sys.stderr)
    title = str(spec.get("title") or slug)
    return {
        "id": tab_id,
        "tab_label": str(spec.get("tab_label") or title),
        "title": title,
        "subtitle": str(spec.get("subtitle") or ""),
        "diagram_type": str(spec.get("diagram_type", "architecture")).strip().lower(),
        "default_theme": "dark" if native_dark else "light",
        "w": w,
        "h": h,
        "svg_light": svg_light,
        "svg_dark": svg_dark,
        "meta": extract_diagram_metadata(spec),
        "tour": _extract_tour(spec),
        "slug": slug,
    }


def find_browser() -> Path | None:
    env_bin = os.environ.get("CREATE_DIAGRAM_BROWSER") or os.environ.get("ARCH_DIAGRAM_BROWSER")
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
            "Set CREATE_DIAGRAM_BROWSER (or ARCH_DIAGRAM_BROWSER) or pass --no-png to emit SVG only."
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
    with tempfile.TemporaryDirectory(prefix="create_diagram_") as td:
        td_path = Path(td)
        html_path = td_path / "diagram.html"
        udir = td_path / "browser_profile"
        html_path.write_text(html_doc, encoding="utf-8", newline="\n")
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
        try:
            proc = subprocess.run(
                cmd,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                timeout=60,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"Browser PNG render timed out after 60s ({browser})") from exc
        if proc.returncode != 0:
            err = proc.stderr.decode("utf-8", errors="replace").strip()
            snippet = err[:400] if err else f"exit code {proc.returncode}"
            raise RuntimeError(f"Browser PNG render failed ({browser}): {snippet}")
        if not out_png.is_file() or out_png.stat().st_size == 0:
            raise RuntimeError(f"Browser exited 0 but did not write a non-empty PNG: {out_png}")


SUITE_META_RE = re.compile(
    r'<script\s+id="suite-meta"\s+type="application/json">(.*?)</script>',
    re.DOTALL,
)
TPL_RE = re.compile(
    r'<template\s+id="tpl-(\d+)-(light|dark)">(.*?)</template>',
    re.DOTALL,
)
DATA_EL_ID_RE = re.compile(r'data-el-id="([^"]+)"')


def _write_saved_spec(spec: dict[str, Any], dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def verify_html_viewer(html_path: Path, *, repo_root: Path | None = None) -> tuple[dict[str, Any], int]:
    warnings: list[str] = []
    if not html_path.is_file():
        summary = {"html": str(html_path), "tabs": 0, "elements": 0, "warnings": [f"HTML file not found: {html_path}"], "ok": False}
        return summary, 2
    text = html_path.read_text(encoding="utf-8", errors="replace")
    m = SUITE_META_RE.search(text)
    if not m:
        summary = {
            "html": str(html_path),
            "tabs": 0,
            "elements": 0,
            "warnings": ['Missing <script id="suite-meta" type="application/json"> block.'],
            "ok": False,
        }
        return summary, 2
    raw_json = m.group(1).replace("<\\/", "</").replace("<\\!--", "<!--")
    try:
        tabs = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        summary = {
            "html": str(html_path),
            "tabs": 0,
            "elements": 0,
            "warnings": [f"Invalid JSON in #suite-meta: {exc}"],
            "ok": False,
        }
        return summary, 2
    if not isinstance(tabs, list) or not tabs:
        summary = {
            "html": str(html_path),
            "tabs": 0,
            "elements": 0,
            "warnings": ["#suite-meta must be a non-empty JSON array of tabs."],
            "ok": False,
        }
        return summary, 2

    tpl_map: dict[tuple[int, str], str] = {}
    for tm in TPL_RE.finditer(text):
        tpl_map[(int(tm.group(1)), tm.group(2))] = tm.group(3)

    total_elements = 0
    tab_bundles: list[dict[str, Any]] = []
    for idx, tab in enumerate(tabs):
        if not isinstance(tab, dict):
            warnings.append(f"Tab #{idx} is not a JSON object.")
            continue
        slug = str(tab.get("slug") or tab.get("id") or f"tab-{idx}")
        elements = tab.get("elements") if isinstance(tab.get("elements"), list) else []
        tour = tab.get("tour") if isinstance(tab.get("tour"), list) else []
        total_elements += len(elements)
        tab_bundles.append({"id": str(tab.get("id") or slug), "slug": slug, "meta": elements})

        for theme in ("light", "dark"):
            svg_body = tpl_map.get((idx, theme))
            if not svg_body or "<svg" not in svg_body:
                warnings.append(f"[{slug}] Missing or empty <template id=\"tpl-{idx}-{theme}\"> SVG.")
                continue
            svg_ids = {html.unescape(eid) for eid in DATA_EL_ID_RE.findall(svg_body)}
            for el in elements:
                eid = str(el.get("id") or "")
                if eid and eid not in svg_ids:
                    warnings.append(f"[{slug}] Element '{eid}' missing data-el-id in {theme} template SVG.")

        for w in _lint_source_privacy(elements):
            warnings.append(f"[{slug}] {w}")
        for w in _lint_tour(tour, elements):
            warnings.append(f"[{slug}] {w}")
        if repo_root is not None:
            for w in _lint_source_anchors(elements, repo_root):
                warnings.append(f"[{slug}] {w}")

    warnings.extend(_lint_suite_drilldowns(tab_bundles))
    ok = len(warnings) == 0
    summary = {
        "html": str(html_path),
        "tabs": len(tabs),
        "elements": total_elements,
        "warnings": warnings,
        "ok": ok,
    }
    return summary, (0 if ok else 2)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Render Clean SaaS technical diagrams (Architecture, Flowchart, Sequence) as SVG + 4K PNG + Interactive HTML.")
    parser.add_argument("spec", nargs="?", type=Path, help="Input JSON diagram spec file (single mode).")
    parser.add_argument("--svg", type=Path, help="Output SVG file path (single mode).")
    parser.add_argument("--png", type=Path, help="Output PNG file path (single mode).")
    parser.add_argument("--html", type=Path, help="Output self-contained interactive HTML viewer path (single mode).")
    parser.add_argument("--md", type=Path, help="Output Markdown diagram guide path (single mode).")
    parser.add_argument("--suite", nargs="+", type=Path, help="Suite mode: render multiple JSON specs into --out-dir.")
    parser.add_argument("--out-dir", type=Path, help="Output directory for --suite mode.")
    parser.add_argument("--save-spec", nargs="?", const="__AUTO__", default=None, help="Persist normalized JSON spec (default: <out>/specs/<slug>.json).")
    parser.add_argument("--repo-root", type=Path, default=None, help="Verify repo-relative source path:line anchors against this directory.")
    parser.add_argument("--verify-html", type=Path, default=None, help="Read-only verification of an existing interactive HTML diagram viewer.")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor for PNG (2 = 3840x2160+ UHD).")
    parser.add_argument("--font-wait-ms", type=int, default=5000, help="Virtual time budget (ms) for web fonts.")
    parser.add_argument("--no-png", action="store_true", help="Skip PNG rasterization.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if geometry linter reports warnings.")
    args = parser.parse_args()

    if args.verify_html is not None:
        summary, rc = verify_html_viewer(args.verify_html, repo_root=args.repo_root)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return rc

    if args.scale < 1:
        print(f"Error: --scale must be >= 1 (got {args.scale})", file=sys.stderr)
        return 2
    if args.font_wait_ms < 0:
        print(f"Error: --font-wait-ms must be >= 0 (got {args.font_wait_ms})", file=sys.stderr)
        return 2

    def _load_spec(path: Path) -> dict[str, Any]:
        if not path.is_file():
            raise ValueError(f"spec file not found: {path}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid JSON spec '{path}': {exc}") from exc
        if not isinstance(data, dict):
            raise ValueError(f"spec '{path}' must be a JSON object")
        return data

    if args.suite:
        if not args.out_dir:
            parser.error("--out-dir is required when using --suite.")
        out_dir: Path = args.out_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        all_warnings: list[str] = []
        tab_bundles: list[dict[str, Any]] = []
        used_slugs: set[str] = set()

        for spec_path in args.suite:
            stem = spec_path.stem
            slug = stem
            suffix = 2
            while slug in used_slugs:
                slug = f"{stem}-{suffix}"
                suffix += 1
            used_slugs.add(slug)

            try:
                spec = _load_spec(spec_path)
            except ValueError as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 2
            svg_text, warnings, w, h = build_svg(spec)
            bundle = _build_tab_bundle(spec, slug=slug, tab_id=slug, primary_svg=svg_text, w=w, h=h)
            warnings.extend(_lint_source_privacy(bundle["meta"]))
            warnings.extend(_lint_tour(bundle["tour"], bundle["meta"]))
            if args.repo_root is not None:
                warnings.extend(_lint_source_anchors(bundle["meta"], args.repo_root))
            for warn in warnings:
                msg = f"[{slug}] {warn}"
                print(f"[LINT WARNING] {msg}", file=sys.stderr)
                all_warnings.append(msg)

            svg_out = out_dir / f"{slug}.svg"
            svg_out.write_text(svg_text, encoding="utf-8", newline="\n")
            print(f"SVG written: {svg_out} ({svg_out.stat().st_size} bytes, {w}x{h})")

            if args.save_spec is not None:
                spec_dir = (out_dir / "specs") if args.save_spec == "__AUTO__" else Path(args.save_spec)
                spec_dest = spec_dir / f"{slug}.json"
                _write_saved_spec(spec, spec_dest)
                print(f"Spec saved: {spec_dest} ({spec_dest.stat().st_size} bytes)")

            if not args.no_png:
                png_out = out_dir / f"{slug}.png"
                bg_color = "#0F1419" if is_dark_theme(spec) else "#FFFFFF"
                try:
                    render_png(svg_text, png_out, w, h, args.scale, args.font_wait_ms, bg_color=bg_color)
                except RuntimeError as exc:
                    print(f"Error: {exc}", file=sys.stderr)
                    return 2
                print(f"PNG written: {png_out} ({png_out.stat().st_size} bytes, {w * args.scale}x{h * args.scale})")

            tab_bundles.append(bundle)

            single_html_out = out_dir / f"{slug}.html"
            single_html_out.write_text(
                build_interactive_html([bundle], page_title=bundle["title"]),
                encoding="utf-8",
                newline="\n",
            )
            print(f"HTML written: {single_html_out} ({single_html_out.stat().st_size} bytes)")

        for dd_warn in _lint_suite_drilldowns(tab_bundles):
            print(f"[LINT WARNING] {dd_warn}", file=sys.stderr)
            all_warnings.append(dd_warn)

        index_out = out_dir / "index.html"
        index_out.write_text(
            build_interactive_html(tab_bundles, page_title="Diagram Suite Viewer"),
            encoding="utf-8",
            newline="\n",
        )
        print(f"Suite index written: {index_out} ({index_out.stat().st_size} bytes)")

        readme_out = out_dir / "README.md"
        readme_out.write_text(build_suite_readme(tab_bundles, has_png=not args.no_png), encoding="utf-8", newline="\n")
        print(f"Suite guide written: {readme_out} ({readme_out.stat().st_size} bytes)")

        if args.strict and all_warnings:
            return 2
        return 0

    if not args.spec or not args.svg:
        parser.error("spec and --svg are required in single-diagram mode (or pass --suite ... --out-dir ..., or --verify-html ...).")

    try:
        spec = _load_spec(args.spec)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    svg_text, warnings, w, h = build_svg(spec)
    bundle = _build_tab_bundle(spec, slug=args.svg.stem, tab_id=args.svg.stem, primary_svg=svg_text, w=w, h=h)
    warnings.extend(_lint_source_privacy(bundle["meta"]))
    warnings.extend(_lint_tour(bundle["tour"], bundle["meta"]))
    if args.repo_root is not None:
        warnings.extend(_lint_source_anchors(bundle["meta"], args.repo_root))
    for warn in warnings:
        print(f"[LINT WARNING] {warn}", file=sys.stderr)

    args.svg.parent.mkdir(parents=True, exist_ok=True)
    args.svg.write_text(svg_text, encoding="utf-8", newline="\n")
    print(f"SVG written: {args.svg} ({args.svg.stat().st_size} bytes, {w}x{h})")

    if args.save_spec is not None:
        if args.save_spec == "__AUTO__":
            spec_dest = args.svg.parent / "specs" / f"{args.svg.stem}.json"
        else:
            raw_dest = Path(args.save_spec)
            spec_dest = (raw_dest / f"{args.svg.stem}.json") if raw_dest.is_dir() else raw_dest
        _write_saved_spec(spec, spec_dest)
        print(f"Spec saved: {spec_dest} ({spec_dest.stat().st_size} bytes)")

    rendered_png: Path | None = None
    if not args.no_png and args.png:
        bg_color = "#0F1419" if is_dark_theme(spec) else "#FFFFFF"
        try:
            render_png(svg_text, args.png, w, h, args.scale, args.font_wait_ms, bg_color=bg_color)
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
        rendered_png = args.png
        print(f"PNG written: {args.png} ({args.png.stat().st_size} bytes, {w * args.scale}x{h * args.scale})")

    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(
            build_interactive_html([bundle], page_title=bundle["title"]),
            encoding="utf-8",
            newline="\n",
        )
        print(f"HTML written: {args.html} ({args.html.stat().st_size} bytes)")

    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        md_text = build_markdown_guide(
            spec,
            bundle["meta"],
            md_path=args.md,
            svg_path=args.svg,
            html_path=args.html,
            png_path=rendered_png,
        )
        args.md.write_text(md_text, encoding="utf-8", newline="\n")
        print(f"Markdown written: {args.md} ({args.md.stat().st_size} bytes)")

    if args.strict and warnings:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
