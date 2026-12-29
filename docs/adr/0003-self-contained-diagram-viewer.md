# ADR 0003: Self-Contained HTML Diagram Viewer and Markdown Diagram Guide

- **Status:** Superseded by [ADR 0005](0005-zero-python-lean-core.md)
- **Date:** 2026-12-19 (skill renamed from `/arch-diagram` to `/create-diagram` on 2026-12-22)

## Context

`/create-diagram` (formerly `/arch-diagram`) previously produced only static `.svg` and `.png` **Diagram Artifacts**. While static PNGs are ideal for `Independent Visual Check` and slide decks, and SVGs are ideal for crisp embedding, reviewing dense system diagrams in a static image still has friction:

1. **Limited exploration:** Humans cannot pan/zoom smoothly, search for a specific module, or click a node to inspect its verified `path:line` **Static Grounding** evidence and caveats (`? / runtime-bound`).
2. **Suite navigation gap:** Multi-diagram **Diagram Suites** lacked a unified entry point for switching across structural and behavioral views.
3. **Deployment and privacy constraints:** Generated diagrams are frequently committed into public repositories or shared directly with teammates. Any review experience that requires a build toolchain, external CDN, running local HTTP server, or hardcoded local filesystem paths breaks offline use or leaks private machine paths.

## Decision

1. **Emit a zero-dependency, single-file HTML Diagram Viewer by default alongside `.svg` and `.png`:** Every single diagram produces `<name>.svg`, `<name>.png`, and `<name>.html` (and multi-diagram suites additionally produce a tabbed `index.html`). All HTML, CSS, SVG, and vanilla JS are inlined so the file opens directly via `file://` completely offline.
2. **Pair multi-diagram suites (and optional single diagrams) with a Markdown Diagram Guide:** Suites emit `README.md` (and single diagrams can optionally emit `<name>.md`) containing inline SVG previews, links to the **Diagram Viewer**, and a structured table of grounded `source` (`path:line`) evidence and notes for direct reading in GitHub, IDEs, and PRs.
3. **Keep `source` paths repo-relative by default:** Output HTML never embeds local machine absolute paths. The Inspector Drawer provides one-click copying of relative `path:line` references and lets a local reviewer optionally save their own repo root in browser `localStorage` to enable `vscode://file/...` deep links.

## Why

- **Zero runtime or build burden:** Python stdlib remains the only script dependency; no Node.js, bundler, React runtime, or persistent `localhost` server is introduced into `skills/create-diagram/`.
- **Offline and shareable:** A single `.html` file works identically when double-clicked locally, attached to a ticket, or viewed from a cloned repo.
- **Safe for public repositories:** Repo-relative `source` metadata avoids leaking local user directories while still enabling IDE jump-to-file for local reviewers.

## Considered Options

- **Introduce a Node/React viewer app or local dev server:** Rejected; adds heavy dependencies, requires keeping a background process running, and breaks double-click offline sharing.
- **Replace PNG with HTML as the sole visual output:** Rejected; `Independent Visual Check` relies on rasterized PNG quadrant inspection by a fresh `checker` subagent, and PNGs remain essential for docs and slides.
- **Embed hardcoded `vscode://file/<absolute-path>` links at render time:** Rejected; leaks personal filesystem paths into committed or shared artifacts and breaks for every other teammate.

## Consequences

- **Positive:** Every `/create-diagram` run delivers both machine-checkable visual artifacts (`.svg`, `.png`) and an interactive offline **Diagram Viewer** (`.html`), with optional/suite **Diagram Guide** (`.md`) for Git/PR workflows.
- **Negative / Trade-offs:** `scripts/render_diagram.py` grows in complexity to generate interactive HTML/JS and Markdown guides, and single-diagram output directories contain three files (`.svg`, `.png`, `.html`) instead of two.
