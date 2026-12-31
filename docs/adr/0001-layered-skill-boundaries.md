# ADR 0001: Layered Skill Boundaries (`Mode -> Playbook -> Skill -> Principle`)

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

As `corn-stack` grew, skills began accumulating nested mini-architectures and cross-references:

- `skills/corn-mode/` acts as the unified router and references `playbooks/` as well as sibling skills.
- `skills/adversarial-qa/` evolved internal subdirectories (`guardrails/`, `playbooks/`, `skills/`, `references/`) that duplicate top-level layer concepts inside a single skill folder.
- Without mechanical enforcement, skills can introduce lateral coupling (referencing sibling `/slash` skills), upward coupling (referencing `corn-mode` or `playbooks/`), or broken internal paths.

## Decision

1. **Enforce a strict one-way four-layer dependency hierarchy:**
   - **Mode** (`skills/corn-mode/SKILL.md`): intent router and global dispatch contract. May reference Playbooks, Skills, and Principles.
   - **Playbook** (`skills/corn-mode/playbooks/*.md`): multi-step orchestration workflows. May reference Skills and Principles; must not route back to Mode.
   - **Skill** (`skills/<name>/SKILL.md`, excluding `corn-mode` and `principle-*`): self-contained domain capability with local `references/` and `scripts/` only. Must not reference `corn-mode`, `playbooks/`, or sibling skills.
   - **Principle** (`skills/principle-*/SKILL.md`): pure leaf engineering axioms. Must not reference `corn-mode`, `playbooks/`, or any other skill.
2. **Flatten `skills/adversarial-qa/` into `references/`:** Move its internal `guardrails/`, `playbooks/`, and `skills/` content under `skills/adversarial-qa/references/` (and `scripts/` where executable) so `adversarial-qa` conforms cleanly to the Skill layer.
3. **Enforce boundaries automatically in `check.ps1`:** Fail validation whenever a Skill or Principle contains forbidden upward or lateral references (`corn-mode`, `playbooks/`, `../`, or sibling `/slash` skill invocations) or broken internal links.

## Why

- **Predictable context loading:** One-way dependencies prevent circular prompt loading and keep standalone `/skill` invocations usable outside `corn-mode`.
- **Clean composition:** Playbooks compose independent Skills and Principles without hidden side effects between sibling skills.
- **Zero-drift guardrails:** Automated checks in `check.ps1` catch boundary violations before `build.ps1` or release.

## Considered Options

- **Keep ad-hoc cross-skill references and document conventions in prose:** Rejected; prose rules silently erode as new skills are added.
- **Merge all skills into `corn-mode`:** Rejected; destroys standalone slash-skill usability and bloats a single prompt context.

## Consequences

- **Positive:** Clear ownership per layer, smaller standalone skill contexts, and mechanical verification of layer hygiene in `check.ps1`.
- **Negative / Trade-offs:** Any shared workflow that coordinates two skills must live in `corn-mode/playbooks/` rather than inside a skill, and `adversarial-qa` internal pointers must be updated to `references/`.

## Amendments

- **2026-12-29 ([ADR 0005](0005-zero-python-lean-core.md)):** Consolidated `skills/adversarial-qa/` into `skills/verify/`, tightened non-`corn-mode` skill directories to allow only a `references/` subdirectory (removing `scripts/` and forbidding `.py` files under `skills/`), and exempted `skills/corn-help/` from the sibling-skill link ban so it can act as a read-only navigation guide.
