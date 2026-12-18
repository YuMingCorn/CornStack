#!/usr/bin/env python3
"""Language-agnostic Git evolutionary coupling & hotspot scanner (S4).

Uses only Python 3.10+ standard library and `git` to compute:
- File churn frequency (excluding bulk formatting / mass-rename commits)
- Temporal coupling (co-changing file pairs with >= min_cochange and >= min_coupling)
- Change dispersion (average distinct modules touched per commit)
- Optional JSON baseline export and Phase 6 `--compare` diff against a prior baseline

Usage:
    uv run --no-project python -I git_hotspots.py <repo_path> [--days 180] [--max-commits 500]
        [--max-files-per-commit 30] [--min-cochange 3] [--min-coupling 0.30]
        [--module-depth 2] [--top 20] [--scope <subdir>] [--json <out.json>] [--compare <base.json>]
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RENAME_BRACE_RE = re.compile(r"\{[^{}]*?\s*=>\s*([^{}]*?)\}")


def normalize_git_path(raw: str) -> str:
    """Normalize git numstat path, resolving rename notation to the new path."""
    path = raw.strip()
    if " => " in path:
        if "{" in path and "}" in path:
            path = RENAME_BRACE_RE.sub(r"\1", path)
            path = path.replace("//", "/")
        else:
            path = path.split(" => ")[-1].strip()
    return path.replace("\\", "/").lstrip("./")


def module_key(path: str, depth: int) -> str:
    parts = [p for p in path.split("/") if p]
    if not parts:
        return "."
    if len(parts) == 1:
        return parts[0]
    return "/".join(parts[: min(depth, len(parts) - 1)])


def run_git_log(repo: Path, days: int, max_commits: int, scope: str | None) -> list[dict[str, Any]]:
    check = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check.returncode != 0 or check.stdout.strip().lower() != "true":
        raise RuntimeError(f"Not a Git working tree: {repo}")

    cmd = [
        "git",
        "-C",
        str(repo),
        "-c",
        "core.quotePath=false",
        "log",
        f"--since={days} days ago",
        f"-n",
        str(max_commits),
        "--no-merges",
        "--numstat",
        "--format=@@COMMIT@@ %H %cs",
    ]
    if scope:
        cmd.extend(["--", scope])

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git log failed (exit {proc.returncode})")

    commits: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for line in proc.stdout.splitlines():
        if line.startswith("@@COMMIT@@ "):
            parts = line.split(" ", 2)
            current = {
                "hash": parts[1] if len(parts) > 1 else "",
                "date": parts[2] if len(parts) > 2 else "",
                "files": [],
                "churn": {},
            }
            commits.append(current)
            continue
        if current is None or not line.strip():
            continue
        cols = line.split("\t", 2)
        if len(cols) != 3:
            continue
        add_s, del_s, raw_path = cols
        fpath = normalize_git_path(raw_path)
        if not fpath:
            continue
        added = int(add_s) if add_s.isdigit() else 0
        deleted = int(del_s) if del_s.isdigit() else 0
        if fpath not in current["churn"]:
            current["files"].append(fpath)
            current["churn"][fpath] = added + deleted
        else:
            current["churn"][fpath] += added + deleted

    return [c for c in commits if c["files"]]


def analyze_commits(
    commits: list[dict[str, Any]],
    *,
    max_files_per_commit: int,
    min_cochange: int,
    min_coupling: float,
    module_depth: int,
    top_n: int,
) -> dict[str, Any]:
    excluded_bulk: list[dict[str, Any]] = []
    kept: list[dict[str, Any]] = []

    for c in commits:
        n_files = len(c["files"])
        if max_files_per_commit > 0 and n_files > max_files_per_commit:
            excluded_bulk.append({"hash": c["hash"][:10], "date": c["date"], "files": n_files})
        else:
            kept.append(c)

    file_freq: Counter[str] = Counter()
    file_lines: Counter[str] = Counter()
    pair_counts: Counter[tuple[str, str]] = Counter()
    module_freq: Counter[str] = Counter()
    commit_module_counts: list[int] = []
    commit_file_counts: list[int] = []

    for c in kept:
        files = sorted(set(c["files"]))
        commit_file_counts.append(len(files))
        mods = {module_key(f, module_depth) for f in files}
        commit_module_counts.append(len(mods))
        for m in mods:
            module_freq[m] += 1
        for f in files:
            file_freq[f] += 1
            file_lines[f] += c["churn"].get(f, 0)
        for a, b in itertools.combinations(files, 2):
            pair_counts[(a, b)] += 1

    hot_files = [
        {
            "file": f,
            "module": module_key(f, module_depth),
            "commits": count,
            "lines_changed": file_lines[f],
        }
        for f, count in file_freq.most_common(top_n)
    ]

    hot_modules = [
        {"module": m, "commits": count}
        for m, count in module_freq.most_common(top_n)
    ]

    coupled_pairs: list[dict[str, Any]] = []
    for (a, b), co in pair_counts.items():
        if co < min_cochange:
            continue
        denom = min(file_freq[a], file_freq[b])
        if denom <= 0:
            continue
        ratio = co / denom
        if ratio < min_coupling:
            continue
        mod_a = module_key(a, module_depth)
        mod_b = module_key(b, module_depth)
        coupled_pairs.append(
            {
                "file_a": a,
                "file_b": b,
                "co_changes": co,
                "coupling": round(ratio, 3),
                "cross_module": mod_a != mod_b,
                "module_a": mod_a,
                "module_b": mod_b,
            }
        )

    coupled_pairs.sort(key=lambda x: (-x["cross_module"], -x["co_changes"], -x["coupling"], x["file_a"]))
    coupled_pairs = coupled_pairs[:top_n]

    avg_files = round(sum(commit_file_counts) / len(commit_file_counts), 2) if commit_file_counts else 0.0
    avg_modules = round(sum(commit_module_counts) / len(commit_module_counts), 2) if commit_module_counts else 0.0
    multi_mod_commits = sum(1 for n in commit_module_counts if n > 1)
    multi_mod_pct = round(100.0 * multi_mod_commits / len(commit_module_counts), 1) if commit_module_counts else 0.0
    cross_mod_pairs = sum(1 for p in coupled_pairs if p["cross_module"])

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "summary": {
            "total_commits_scanned": len(commits),
            "analyzed_commits": len(kept),
            "excluded_bulk_commits": len(excluded_bulk),
            "unique_files_changed": len(file_freq),
            "avg_files_per_commit": avg_files,
            "avg_modules_per_commit": avg_modules,
            "multi_module_commit_pct": multi_mod_pct,
            "cross_module_coupled_pairs": cross_mod_pairs,
        },
        "excluded_bulk_samples": excluded_bulk[:10],
        "top_files": hot_files,
        "top_modules": hot_modules,
        "temporal_coupling": coupled_pairs,
    }


def compare_with_baseline(current: dict[str, Any], base: dict[str, Any]) -> dict[str, Any]:
    cur_s = current["summary"]
    base_s = base.get("summary", {})
    keys = [
        "avg_files_per_commit",
        "avg_modules_per_commit",
        "multi_module_commit_pct",
        "cross_module_coupled_pairs",
    ]
    deltas: dict[str, Any] = {}
    for k in keys:
        b_val = float(base_s.get(k, 0.0))
        c_val = float(cur_s.get(k, 0.0))
        deltas[k] = {
            "baseline": b_val,
            "current": c_val,
            "delta": round(c_val - b_val, 2),
        }
    return deltas


def format_text(report: dict[str, Any], comparison: dict[str, Any] | None) -> str:
    s = report["summary"]
    lines = [
        "=== Evolutionary Coupling & Hotspot Report (S4) ===",
        f"Commits scanned: {s['total_commits_scanned']} | Analyzed: {s['analyzed_commits']} | Excluded bulk (>{report['config']['max_files_per_commit']} files): {s['excluded_bulk_commits']}",
        f"Change dispersion: avg {s['avg_files_per_commit']} files/commit, avg {s['avg_modules_per_commit']} modules/commit ({s['multi_module_commit_pct']}% multi-module)",
        "",
        "Top Changed Files (Churn):",
    ]
    if not report["top_files"]:
        lines.append("  (none)")
    for row in report["top_files"][:12]:
        lines.append(f"  {row['commits']:>4} commits | {row['lines_changed']:>6} lines | {row['file']}")

    lines.append("")
    lines.append("Temporal Coupling Pairs (co-changes >= min, sorted cross-module first):")
    if not report["temporal_coupling"]:
        lines.append("  (none above threshold)")
    for p in report["temporal_coupling"][:12]:
        tag = "CROSS-MOD" if p["cross_module"] else "same-mod "
        lines.append(
            f"  [{tag}] {p['co_changes']:>3}x ({p['coupling']*100:>5.1f}%) | {p['file_a']} <-> {p['file_b']}"
        )

    if comparison:
        lines.append("")
        lines.append("Baseline Comparison (Phase 6 vs Phase 0):")
        for k, v in comparison.items():
            sign = "+" if v["delta"] > 0 else ""
            lines.append(f"  {k}: {v['baseline']} -> {v['current']} ({sign}{v['delta']})")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Language-agnostic Git evolutionary coupling & hotspot scanner (S4).")
    parser.add_argument("repo", type=Path, help="Path to Git repository.")
    parser.add_argument("--days", type=int, default=180, help="Lookback window in days (default: 180).")
    parser.add_argument("--max-commits", type=int, default=500, help="Max non-merge commits to inspect (default: 500).")
    parser.add_argument("--max-files-per-commit", type=int, default=30, help="Exclude bulk commits touching more than N files (default: 30; 0 disables).")
    parser.add_argument("--min-cochange", type=int, default=3, help="Minimum co-change count for temporal coupling (default: 3).")
    parser.add_argument("--min-coupling", type=float, default=0.30, help="Minimum coupling ratio co_changes/min(freqA,freqB) (default: 0.30).")
    parser.add_argument("--module-depth", type=int, default=2, help="Directory depth used to group files into modules (default: 2).")
    parser.add_argument("--top", type=int, default=20, help="Max entries per ranking table (default: 20).")
    parser.add_argument("--scope", type=str, default=None, help="Optional subdirectory path filter within repo.")
    parser.add_argument("--json", dest="json_out", type=Path, default=None, help="Write full JSON report to path.")
    parser.add_argument("--compare", type=Path, default=None, help="Compare against a prior baseline JSON report.")
    args = parser.parse_args()

    repo = args.repo.resolve()
    if not repo.exists():
        print(f"Error: path does not exist: {repo}", file=sys.stderr)
        return 2

    try:
        commits = run_git_log(repo, args.days, args.max_commits, args.scope)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    report = analyze_commits(
        commits,
        max_files_per_commit=args.max_files_per_commit,
        min_cochange=args.min_cochange,
        min_coupling=args.min_coupling,
        module_depth=args.module_depth,
        top_n=args.top,
    )
    report["config"] = {
        "repo": str(repo),
        "scope": args.scope,
        "days": args.days,
        "max_commits": args.max_commits,
        "max_files_per_commit": args.max_files_per_commit,
        "min_cochange": args.min_cochange,
        "min_coupling": args.min_coupling,
        "module_depth": args.module_depth,
    }

    comparison = None
    if args.compare:
        if not args.compare.is_file():
            print(f"Error: baseline JSON not found: {args.compare}", file=sys.stderr)
            return 2
        base_data = json.loads(args.compare.read_text(encoding="utf-8"))
        comparison = compare_with_baseline(report, base_data)
        report["comparison"] = comparison

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(format_text(report, comparison))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
