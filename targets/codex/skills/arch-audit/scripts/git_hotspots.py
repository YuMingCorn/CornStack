#!/usr/bin/env python3
"""Language-agnostic Git evolutionary coupling & hotspot scanner (S4).

Uses only Python 3.10+ standard library and `git` to compute:
- File churn frequency (excluding bulk formatting / mass-rename commits and optional globs)
- Cross-commit rename unification and current working-tree existence flags
- Temporal coupling (co-changing file pairs with >= min_cochange and >= min_coupling)
- Full (untruncated) cross-module coupled pair counts alongside top-N display lists
- Change dispersion (average distinct modules touched per commit)
- Optional custom logical module boundary mapping (`--boundary-map <json>`)
- Optional JSON baseline export, config-checked `--compare`, `--since-ref`, and CI exit codes

Usage:
    uv run --no-project python -I git_hotspots.py <repo_path> [--days 180] [--since-ref <ref>]
        [--max-commits 500] [--max-files-per-commit 30] [--min-cochange 3] [--min-coupling 0.30]
        [--module-depth 2] [--boundary-map <map.json>] [--exclude <glob> ...] [--top 20]
        [--scope <subdir>] [--json <out.json>] [--compare <base.json>]
        [--strict-compare] [--fail-on-regression] [--regression-tolerance 0.0]

Exit codes:
    0  Success (and no threshold regression when --fail-on-regression is set)
    1  Baseline regression detected (--fail-on-regression)
    2  Invalid input, Git error, or mismatched compare config (--strict-compare)
"""

from __future__ import annotations

import argparse
import fnmatch
import itertools
import json
import math
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

MAX_UNBOUNDED_PAIR_FILES = 200

RENAME_BRACE_RE = re.compile(r"\{[^{}]*?\s*=>\s*([^{}]*?)\}")
RENAME_BRACE_SRC_RE = re.compile(r"\{([^{}]*?)\s*=>\s*[^{}]*?\}")

COMPARABLE_CONFIG_KEYS = (
    "scope",
    "days",
    "since_ref",
    "max_commits",
    "max_files_per_commit",
    "min_cochange",
    "min_coupling",
    "module_depth",
    "exclude",
    "boundary_map",
)


def _clean_path(raw: str) -> str:
    path = raw.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return re.sub(r"/{2,}", "/", path).strip("/")


def parse_git_numstat_path(raw: str) -> tuple[str | None, str]:
    """Return (old_path_or_none, new_path) from a git --numstat path field."""
    text = raw.strip()
    if " => " not in text:
        return None, _clean_path(text)
    if "{" in text and "}" in text:
        old_p = _clean_path(RENAME_BRACE_SRC_RE.sub(r"\1", text))
        new_p = _clean_path(RENAME_BRACE_RE.sub(r"\1", text))
    else:
        left, right = text.split(" => ", 1)
        old_p = _clean_path(left)
        new_p = _clean_path(right)
    if old_p == new_p:
        return None, new_p
    return old_p, new_p


def normalize_git_path(raw: str) -> str:
    """Normalize git numstat path, resolving rename notation to the new path."""
    _, new_p = parse_git_numstat_path(raw)
    return new_p


def load_boundary_map(path: Path) -> dict[str, str]:
    """Load prefix -> logical module name mapping from JSON.

    Accepts either `{"prefix": "module_name", ...}` or `{"modules": {"prefix": "module_name", ...}}`.
    """
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("boundary map JSON must be an object")
    raw_map = data["modules"] if "modules" in data and isinstance(data["modules"], dict) else data
    cleaned: dict[str, str] = {}
    for k, v in raw_map.items():
        if not isinstance(k, str) or not isinstance(v, str):
            raise ValueError(f"boundary map entries must be string->string (got {k!r}: {v!r})")
        prefix = _clean_path(k)
        mod_name = v.strip()
        if not prefix or not mod_name:
            raise ValueError(f"boundary map prefix and module name must be non-empty (got {k!r}: {v!r})")
        cleaned[prefix] = mod_name
    return dict(sorted(cleaned.items(), key=lambda kv: (-len(kv[0]), kv[0])))


def module_key(path: str, depth: int, boundary_map: dict[str, str] | None = None) -> str:
    norm = _clean_path(path)
    if boundary_map:
        for prefix, mod_name in boundary_map.items():
            if norm == prefix or norm.startswith(prefix + "/"):
                return mod_name
    parts = [p for p in norm.split("/") if p]
    if not parts:
        return "."
    if len(parts) == 1:
        return parts[0]
    safe_depth = max(1, depth)
    return "/".join(parts[: min(safe_depth, len(parts) - 1)])


def is_excluded(path: str, patterns: list[str]) -> bool:
    if not patterns:
        return False
    norm = _clean_path(path)
    pure = PurePosixPath(norm)
    for pat in patterns:
        pat_norm = pat.strip().replace("\\", "/")
        if not pat_norm:
            continue
        while pat_norm.startswith("./"):
            pat_norm = pat_norm[2:]
        if pat_norm.endswith("/"):
            dir_prefix = pat_norm.rstrip("/")
            if norm == dir_prefix or norm.startswith(dir_prefix + "/"):
                return True
            continue
        # Support `**/dir/**` style matching including top-level paths
        if fnmatch.fnmatchcase(norm, pat_norm):
            return True
        if pat_norm.startswith("**/") and fnmatch.fnmatchcase(norm, pat_norm[3:]):
            return True
        if "/**/" in pat_norm:
            collapsed = pat_norm.replace("/**/", "/")
            if fnmatch.fnmatchcase(norm, collapsed):
                return True
        # Match basename when pattern has no slash (e.g. `*.md`, `package-lock.json`)
        if "/" not in pat_norm and fnmatch.fnmatchcase(pure.name, pat_norm):
            return True
    return False


def run_git_log(
    repo: Path,
    days: int,
    max_commits: int,
    scope: str | None,
    since_ref: str | None,
    timeout_sec: float = 60.0,
) -> list[dict[str, Any]]:
    def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"git command timed out after {timeout_sec}s: {' '.join(cmd[:5])}...") from exc

    check = _run(["git", "-C", str(repo), "rev-parse", "--is-inside-work-tree"])
    if check.returncode != 0 or check.stdout.strip().lower() != "true":
        raise RuntimeError(f"Not a Git working tree: {repo}")

    if since_ref:
        if since_ref.startswith("-"):
            raise RuntimeError(f"Invalid --since-ref (must not start with '-'): {since_ref}")
        ref_check = _run(["git", "-C", str(repo), "rev-parse", "--verify", since_ref])
        if ref_check.returncode != 0:
            raise RuntimeError(f"Git ref not found for --since-ref: {since_ref}")

    cmd = [
        "git",
        "-C",
        str(repo),
        "-c",
        "core.quotePath=false",
        "log",
        "-M",
        "-n",
        str(max_commits),
        "--no-merges",
        "--numstat",
        "--format=@@COMMIT@@ %H %cs",
    ]
    if since_ref:
        cmd.append(f"{since_ref}..HEAD")
    else:
        cmd.append(f"--since={days} days ago")
    if scope:
        cmd.extend(["--", scope])

    proc = _run(cmd)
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
                "renames": [],
            }
            commits.append(current)
            continue
        if current is None or not line.strip():
            continue
        cols = line.split("\t", 2)
        if len(cols) != 3:
            continue
        add_s, del_s, raw_path = cols
        old_p, fpath = parse_git_numstat_path(raw_path)
        if not fpath:
            continue
        if old_p:
            current["renames"].append((old_p, fpath))
        added = int(add_s) if add_s.isdigit() else 0
        deleted = int(del_s) if del_s.isdigit() else 0
        if fpath not in current["churn"]:
            current["files"].append(fpath)
            current["churn"][fpath] = added + deleted
        else:
            current["churn"][fpath] += added + deleted

    return [c for c in commits if c["files"]]


def resolve_renames_across_commits(commits: list[dict[str, Any]]) -> dict[str, str]:
    """Walk commits newest-to-oldest and map historical paths to their latest known path."""
    alias: dict[str, str] = {}

    def resolve(path: str) -> str:
        cur = path
        seen: set[str] = set()
        while cur in alias and cur not in seen:
            seen.add(cur)
            cur = alias[cur]
        return cur

    for c in commits:
        # Resolve file paths in this commit using renames learned from *newer* commits
        resolved_churn: dict[str, int] = {}
        resolved_files: list[str] = []
        for f in c["files"]:
            rf = resolve(f)
            if rf not in resolved_churn:
                resolved_files.append(rf)
                resolved_churn[rf] = c["churn"].get(f, 0)
            else:
                resolved_churn[rf] += c["churn"].get(f, 0)
        c["files"] = resolved_files
        c["churn"] = resolved_churn

        # Record this commit's renames for *older* commits
        for old_p, new_p in c.get("renames", []):
            target = resolve(new_p)
            if old_p != target:
                alias[old_p] = target

    return alias


def analyze_commits(
    commits: list[dict[str, Any]],
    *,
    repo: Path | None = None,
    max_files_per_commit: int,
    min_cochange: int,
    min_coupling: float,
    module_depth: int,
    boundary_map: dict[str, str] | None = None,
    exclude_patterns: list[str] | None = None,
    top_n: int,
) -> dict[str, Any]:
    excludes = [p for p in (exclude_patterns or []) if p.strip()]
    # Clone commit lists minimally before rename unification
    working = [
        {
            "hash": c["hash"],
            "date": c["date"],
            "files": list(c["files"]),
            "churn": dict(c["churn"]),
            "renames": list(c.get("renames", [])),
        }
        for c in commits
    ]
    rename_map = resolve_renames_across_commits(working)

    excluded_file_hits = 0
    excluded_empty_commits = 0
    excluded_bulk: list[dict[str, Any]] = []
    kept: list[dict[str, Any]] = []

    for c in working:
        if excludes:
            filtered = [f for f in c["files"] if not is_excluded(f, excludes)]
            excluded_file_hits += len(c["files"]) - len(filtered)
        else:
            filtered = c["files"]
        if not filtered:
            excluded_empty_commits += 1
            continue
        n_files = len(filtered)
        if max_files_per_commit > 0 and n_files > max_files_per_commit:
            excluded_bulk.append({"hash": c["hash"][:10], "date": c["date"], "files": n_files})
        else:
            kept.append({"hash": c["hash"], "date": c["date"], "files": filtered, "churn": c["churn"]})

    file_freq: Counter[str] = Counter()
    file_lines: Counter[str] = Counter()
    pair_counts: Counter[tuple[str, str]] = Counter()
    module_freq: Counter[str] = Counter()
    commit_module_counts: list[int] = []
    commit_file_counts: list[int] = []
    skipped_pair_commits = 0

    for c in kept:
        files = sorted(set(c["files"]))
        commit_file_counts.append(len(files))
        mods = {module_key(f, module_depth, boundary_map) for f in files}
        commit_module_counts.append(len(mods))
        for m in mods:
            module_freq[m] += 1
        for f in files:
            file_freq[f] += 1
            file_lines[f] += c["churn"].get(f, 0)
        if max_files_per_commit == 0 and len(files) > MAX_UNBOUNDED_PAIR_FILES:
            skipped_pair_commits += 1
            continue
        for a, b in itertools.combinations(files, 2):
            pair_counts[(a, b)] += 1

    exists_cache: dict[str, bool] = {}

    def file_exists(rel: str) -> bool:
        if repo is None:
            return True
        if rel not in exists_cache:
            exists_cache[rel] = (repo / rel).exists()
        return exists_cache[rel]

    hot_files = [
        {
            "file": f,
            "module": module_key(f, module_depth, boundary_map),
            "commits": count,
            "lines_changed": file_lines[f],
            "exists": file_exists(f),
        }
        for f, count in file_freq.most_common(top_n)
    ]

    hot_modules = [
        {"module": m, "commits": count}
        for m, count in module_freq.most_common(top_n)
    ]

    all_coupled_pairs: list[dict[str, Any]] = []
    for (a, b), co in pair_counts.items():
        if co < min_cochange:
            continue
        denom = min(file_freq[a], file_freq[b])
        if denom <= 0:
            continue
        ratio = co / denom
        if ratio < min_coupling:
            continue
        mod_a = module_key(a, module_depth, boundary_map)
        mod_b = module_key(b, module_depth, boundary_map)
        all_coupled_pairs.append(
            {
                "file_a": a,
                "file_b": b,
                "co_changes": co,
                "coupling": round(ratio, 3),
                "cross_module": mod_a != mod_b,
                "module_a": mod_a,
                "module_b": mod_b,
                "exists_a": file_exists(a),
                "exists_b": file_exists(b),
            }
        )

    all_coupled_pairs.sort(key=lambda x: (-x["cross_module"], -x["co_changes"], -x["coupling"], x["file_a"], x["file_b"]))

    # Compute summary totals BEFORE truncating to top_n (fixes truncation bug).
    total_coupled_pairs = len(all_coupled_pairs)
    cross_mod_pairs = sum(1 for p in all_coupled_pairs if p["cross_module"])
    coupled_pairs = all_coupled_pairs[:top_n]

    avg_files = round(sum(commit_file_counts) / len(commit_file_counts), 2) if commit_file_counts else 0.0
    avg_modules = round(sum(commit_module_counts) / len(commit_module_counts), 2) if commit_module_counts else 0.0
    multi_mod_commits = sum(1 for n in commit_module_counts if n > 1)
    multi_mod_pct = round(100.0 * multi_mod_commits / len(commit_module_counts), 1) if commit_module_counts else 0.0

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "summary": {
            "total_commits_scanned": len(commits),
            "analyzed_commits": len(kept),
            "excluded_bulk_commits": len(excluded_bulk),
            "excluded_empty_commits": excluded_empty_commits,
            "excluded_file_hits": excluded_file_hits,
            "unified_rename_aliases": len(rename_map),
            "unique_files_changed": len(file_freq),
            "avg_files_per_commit": avg_files,
            "avg_modules_per_commit": avg_modules,
            "multi_module_commit_pct": multi_mod_pct,
            "total_coupled_pairs": total_coupled_pairs,
            "cross_module_coupled_pairs": cross_mod_pairs,
            "temporal_coupling_truncated": total_coupled_pairs > len(coupled_pairs),
            "skipped_pair_explosion_commits": skipped_pair_commits,
        },
        "excluded_bulk_samples": excluded_bulk[:10],
        "top_files": hot_files,
        "top_modules": hot_modules,
        "temporal_coupling": coupled_pairs,
    }


def _norm_config_value(key: str, val: Any) -> Any:
    if key == "exclude":
        return sorted(str(x).strip() for x in (val or []))
    if key == "boundary_map":
        return dict(sorted((val or {}).items())) if isinstance(val, dict) else {}
    return val


def find_config_mismatches(current_cfg: dict[str, Any], base_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    mismatches: list[dict[str, Any]] = []
    for k in COMPARABLE_CONFIG_KEYS:
        if k not in base_cfg:
            # Older baseline JSONs may omit newly added keys; only flag if current uses non-default values.
            cur_v = _norm_config_value(k, current_cfg.get(k))
            if k in ("exclude", "boundary_map") and not cur_v:
                continue
            if k == "since_ref" and cur_v is None:
                continue
            mismatches.append({"key": k, "baseline": None, "current": cur_v})
            continue
        b_val = _norm_config_value(k, base_cfg.get(k))
        c_val = _norm_config_value(k, current_cfg.get(k))
        if b_val != c_val:
            mismatches.append({"key": k, "baseline": b_val, "current": c_val})
    return mismatches


def compare_with_baseline(
    current: dict[str, Any],
    base: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if not isinstance(base, dict):
        raise ValueError("baseline JSON must be an object")
    base_s = base.get("summary")
    if not isinstance(base_s, dict):
        raise ValueError("baseline JSON must contain a 'summary' object")
    cur_s = current["summary"]
    keys = [
        "avg_files_per_commit",
        "avg_modules_per_commit",
        "multi_module_commit_pct",
        "cross_module_coupled_pairs",
    ]
    deltas: dict[str, Any] = {}
    for k in keys:
        raw_b = base_s.get(k, 0.0)
        if isinstance(raw_b, bool) or not isinstance(raw_b, (int, float)) or not math.isfinite(float(raw_b)):
            raise ValueError(f"baseline summary.{k} must be a finite number (got {raw_b!r})")
        b_val = float(raw_b)
        c_val = float(cur_s.get(k, 0.0))
        deltas[k] = {
            "baseline": b_val,
            "current": c_val,
            "delta": round(c_val - b_val, 2),
        }
    base_cfg = base.get("config", {})
    if not isinstance(base_cfg, dict):
        raise ValueError("baseline JSON 'config' field must be an object when present")
    mismatches = find_config_mismatches(current.get("config", {}), base_cfg)
    return deltas, mismatches


def detect_regressions(comparison: dict[str, Any], tolerance: float) -> list[str]:
    findings: list[str] = []
    for metric in ("avg_modules_per_commit", "cross_module_coupled_pairs"):
        row = comparison.get(metric)
        if not row:
            continue
        if float(row["delta"]) > tolerance:
            findings.append(
                f"{metric} regressed: {row['baseline']} -> {row['current']} (+{row['delta']}, tolerance {tolerance})"
            )
    return findings


def format_text(
    report: dict[str, Any],
    comparison: dict[str, Any] | None,
    mismatches: list[dict[str, Any]] | None,
    regressions: list[str] | None,
) -> str:
    s = report["summary"]
    cfg = report["config"]
    window = f"--since-ref {cfg['since_ref']}" if cfg.get("since_ref") else f"last {cfg['days']}d"
    lines = [
        "=== Evolutionary Coupling & Hotspot Report (S4) ===",
        f"Window: {window} | Commits scanned: {s['total_commits_scanned']} | Analyzed: {s['analyzed_commits']} | Excluded bulk (>{cfg['max_files_per_commit']} files): {s['excluded_bulk_commits']}",
    ]
    if cfg.get("exclude"):
        lines.append(
            f"Excluded globs: {', '.join(cfg['exclude'])} ({s['excluded_file_hits']} file hits, {s['excluded_empty_commits']} empty commits skipped)"
        )
    if s.get("unified_rename_aliases"):
        lines.append(f"Unified cross-commit rename aliases: {s['unified_rename_aliases']}")
    if s.get("skipped_pair_explosion_commits"):
        lines.append(
            f"[WARNING] Skipped pairwise coupling on {s['skipped_pair_explosion_commits']} commit(s) touching >{MAX_UNBOUNDED_PAIR_FILES} files (--max-files-per-commit 0 guard)"
        )
    lines.append(
        f"Change dispersion: avg {s['avg_files_per_commit']} files/commit, avg {s['avg_modules_per_commit']} modules/commit ({s['multi_module_commit_pct']}% multi-module)"
    )
    lines.append(
        f"Coupled pairs: {s['total_coupled_pairs']} total ({s['cross_module_coupled_pairs']} cross-module)"
    )
    lines.append("")
    lines.append("Top Changed Files (Churn):")
    if not report["top_files"]:
        lines.append("  (none)")
    for row in report["top_files"][:12]:
        tag = "" if row.get("exists", True) else " [deleted]"
        lines.append(f"  {row['commits']:>4} commits | {row['lines_changed']:>6} lines | {row['file']}{tag}")

    lines.append("")
    trunc = " (display truncated to --top)" if s.get("temporal_coupling_truncated") else ""
    lines.append(f"Temporal Coupling Pairs (co-changes >= min, sorted cross-module first){trunc}:")
    if not report["temporal_coupling"]:
        lines.append("  (none above threshold)")
    for p in report["temporal_coupling"][:12]:
        tag = "CROSS-MOD" if p["cross_module"] else "same-mod "
        del_a = " [deleted]" if not p.get("exists_a", True) else ""
        del_b = " [deleted]" if not p.get("exists_b", True) else ""
        lines.append(
            f"  [{tag}] {p['co_changes']:>3}x ({p['coupling']*100:>5.1f}%) | {p['file_a']}{del_a} <-> {p['file_b']}{del_b}"
        )

    if comparison:
        lines.append("")
        lines.append("Baseline Comparison (current vs baseline):")
        for k, v in comparison.items():
            sign = "+" if v["delta"] > 0 else ""
            lines.append(f"  {k}: {v['baseline']} -> {v['current']} ({sign}{v['delta']})")
        if mismatches:
            lines.append("")
            lines.append("[WARNING] Compare config mismatch (deltas may not be apples-to-apples):")
            for m in mismatches:
                lines.append(f"  - {m['key']}: baseline={m['baseline']!r} vs current={m['current']!r}")
        if regressions:
            lines.append("")
            lines.append("[REGRESSION] Governance threshold exceeded:")
            for r in regressions:
                lines.append(f"  - {r}")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Language-agnostic Git evolutionary coupling & hotspot scanner (S4).")
    parser.add_argument("repo", type=Path, help="Path to Git repository.")
    parser.add_argument("--days", type=int, default=180, help="Lookback window in days (default: 180; ignored when --since-ref is set).")
    parser.add_argument("--since-ref", type=str, default=None, help="Scan commits strictly after <git-ref> (<ref>..HEAD), e.g. post-refactor baseline tag.")
    parser.add_argument("--max-commits", type=int, default=500, help="Max non-merge commits to inspect (default: 500).")
    parser.add_argument("--max-files-per-commit", type=int, default=30, help="Exclude bulk commits touching more than N analyzed files (default: 30; 0 disables).")
    parser.add_argument("--min-cochange", type=int, default=3, help="Minimum co-change count for temporal coupling (default: 3).")
    parser.add_argument("--min-coupling", type=float, default=0.30, help="Minimum coupling ratio co_changes/min(freqA,freqB) (default: 0.30).")
    parser.add_argument("--module-depth", type=int, default=2, help="Fallback directory depth used to group files into modules (default: 2).")
    parser.add_argument("--boundary-map", type=Path, default=None, help="Optional JSON mapping path prefixes to logical module names.")
    parser.add_argument("--exclude", action="append", default=[], help="Glob pattern to exclude from analysis (repeatable, e.g. --exclude '**/tests/**' --exclude '*.md').")
    parser.add_argument("--top", type=int, default=20, help="Max entries per display ranking table (summary totals remain untruncated; default: 20).")
    parser.add_argument("--scope", type=str, default=None, help="Optional subdirectory path filter within repo.")
    parser.add_argument("--json", dest="json_out", type=Path, default=None, help="Write full JSON report to path.")
    parser.add_argument("--compare", type=Path, default=None, help="Compare against a prior baseline JSON report.")
    parser.add_argument("--strict-compare", action="store_true", help="Exit 2 when --compare detects config mismatches with baseline.")
    parser.add_argument("--fail-on-regression", action="store_true", help="Exit 1 when --compare detects dispersion or cross-module coupling regression.")
    parser.add_argument("--regression-tolerance", type=float, default=0.0, help="Allowed upward delta before --fail-on-regression triggers (default: 0.0).")
    parser.add_argument("--git-timeout", type=float, default=60.0, help="Timeout in seconds for each git command (default: 60).")
    args = parser.parse_args()

    if not args.since_ref and args.days <= 0:
        print(f"Error: --days must be >= 1 (got {args.days})", file=sys.stderr)
        return 2
    if args.max_commits <= 0:
        print(f"Error: --max-commits must be >= 1 (got {args.max_commits})", file=sys.stderr)
        return 2
    if args.max_files_per_commit < 0:
        print(f"Error: --max-files-per-commit must be >= 0 (got {args.max_files_per_commit})", file=sys.stderr)
        return 2
    if args.min_cochange < 1:
        print(f"Error: --min-cochange must be >= 1 (got {args.min_cochange})", file=sys.stderr)
        return 2
    if not math.isfinite(args.min_coupling) or not (0.0 <= args.min_coupling <= 1.0):
        print(f"Error: --min-coupling must be in [0.0, 1.0] (got {args.min_coupling!r})", file=sys.stderr)
        return 2
    if args.module_depth < 1:
        print(f"Error: --module-depth must be >= 1 (got {args.module_depth})", file=sys.stderr)
        return 2
    if args.top < 1:
        print(f"Error: --top must be >= 1 (got {args.top})", file=sys.stderr)
        return 2
    if not math.isfinite(args.regression_tolerance) or args.regression_tolerance < 0.0:
        print(f"Error: --regression-tolerance must be a finite number >= 0 (got {args.regression_tolerance!r})", file=sys.stderr)
        return 2
    if not math.isfinite(args.git_timeout) or args.git_timeout <= 0.0:
        print(f"Error: --git-timeout must be a finite number > 0 (got {args.git_timeout!r})", file=sys.stderr)
        return 2
    if args.fail_on_regression and not args.compare:
        print("Error: --fail-on-regression requires --compare <baseline.json>", file=sys.stderr)
        return 2
    if args.strict_compare and not args.compare:
        print("Error: --strict-compare requires --compare <baseline.json>", file=sys.stderr)
        return 2

    repo = args.repo.resolve()
    if not repo.exists():
        print(f"Error: path does not exist: {repo}", file=sys.stderr)
        return 2

    boundary_map: dict[str, str] = {}
    if args.boundary_map:
        if not args.boundary_map.is_file():
            print(f"Error: boundary map JSON not found: {args.boundary_map}", file=sys.stderr)
            return 2
        try:
            boundary_map = load_boundary_map(args.boundary_map)
        except (ValueError, json.JSONDecodeError) as exc:
            print(f"Error: invalid boundary map: {exc}", file=sys.stderr)
            return 2

    try:
        commits = run_git_log(repo, args.days, args.max_commits, args.scope, args.since_ref, timeout_sec=args.git_timeout)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    excludes = sorted(set(p.strip() for p in args.exclude if p.strip()))
    report = analyze_commits(
        commits,
        repo=repo,
        max_files_per_commit=args.max_files_per_commit,
        min_cochange=args.min_cochange,
        min_coupling=args.min_coupling,
        module_depth=args.module_depth,
        boundary_map=boundary_map or None,
        exclude_patterns=excludes,
        top_n=args.top,
    )
    report["config"] = {
        "repo": str(repo),
        "scope": args.scope,
        "days": args.days,
        "since_ref": args.since_ref,
        "max_commits": args.max_commits,
        "max_files_per_commit": args.max_files_per_commit,
        "min_cochange": args.min_cochange,
        "min_coupling": args.min_coupling,
        "module_depth": args.module_depth,
        "exclude": excludes,
        "boundary_map": boundary_map,
    }

    comparison = None
    mismatches: list[dict[str, Any]] | None = None
    regressions: list[str] | None = None
    exit_code = 0

    if args.compare:
        if not args.compare.is_file():
            print(f"Error: baseline JSON not found: {args.compare}", file=sys.stderr)
            return 2
        try:
            base_data = json.loads(args.compare.read_text(encoding="utf-8"))
            comparison, mismatches = compare_with_baseline(report, base_data)
        except (ValueError, json.JSONDecodeError, OSError) as exc:
            print(f"Error: invalid baseline JSON: {exc}", file=sys.stderr)
            return 2
        report["comparison"] = comparison
        report["config_mismatches"] = mismatches
        report["comparison_valid"] = len(mismatches) == 0
        if args.strict_compare and mismatches:
            exit_code = 2
        elif args.fail_on_regression:
            regressions = detect_regressions(comparison, args.regression_tolerance)
            report["regressions"] = regressions
            if regressions:
                exit_code = 1

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(format_text(report, comparison, mismatches, regressions))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
