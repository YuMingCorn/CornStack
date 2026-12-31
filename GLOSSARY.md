# Corn Stack

Personal agent workflows and visualization practices for understanding, building, and verifying software.

## Language

### Orchestration

**Mode**:
A single-entry orchestrator that routes user intent to **Playbooks**, **Skills**, and agents while enforcing cross-cutting **Principles**.
_Avoid_: Mega-skill, wrapper, main prompt

**Playbook**:
An end-to-end, multi-stage engineering lifecycle owned by a **Mode** that sequences existing **Skills**, **Principles**, and subagents without housing standalone tooling or 1:1 thin wrappers around a single **Skill**.
_Avoid_: Script, sub-skill, checklist dump

**Skill**:
A standalone, user-invocable specialist capability with its own distinct methodology or output contract, free of nested playbooks or lateral sibling coupling.
_Avoid_: Tool, prompt file, bundle

**Principle**:
A compact, reusable leaf behavioral rule applied across **Modes**, **Playbooks**, and **Skills** to govern engineering judgment and execution discipline.
_Avoid_: Guideline, tip, reminder

### Software diagramming

**Diagram Spec**:
A declarative text definition of a diagram's elements, relationships, and semantic styles.
_Avoid_: Source file, raw diagram, draft config

**Diagram Artifact**:
A rendered visual deliverable produced from a **Diagram Spec** for human reading.
_Avoid_: Image file, output file, export

**Diagram Suite**:
A coordinated set of complementary **Diagram Artifacts** covering the same system across distinct structural and behavioral views.
_Avoid_: Diagram pack, multi-chart bundle

**Static Grounding**:
Read-only inspection of source files, dependencies, and call paths used to verify every element in a **Diagram Spec** without executing the target software.
_Avoid_: Static scan, SAST, code guessing

**Independent Visual Check**:
A post-render review performed by a fresh reviewer against both the rendered **Diagram Artifact** and source truth to catch layout defects or unverified claims.
_Avoid_: Self-check, quick glance

### Domain translation

**Domain Lexicon**:
A focused, high-signal set of verified specialist terms that anchors a fuzzy intent or subject to an established domain's real concepts and boundaries.
_Avoid_: Glossary dump, word list, dictionary

**Phrasing Bridge**:
A compact human-facing comparison placed outside the elevated prompt that pairs lay or novice wording with concise practitioner phrasing and exact mechanism terms.
_Avoid_: Translation table, prompt padding, synonym list

**Prompt Elevation**:
Turning a user's fuzzy intent or rough prompt into a concise, high-precision research, engineering, or learning prompt anchored in a verified **Domain Lexicon**, sound problem or cognitive framing, and explicit constraints.
_Avoid_: Prompt polishing, rewording, template fill

### Architecture health

**Module**:
Any bounded unit of software, such as a file, folder, package, namespace, or service, that exposes a contract and hides internal details.
_Avoid_: Folder, file dump, layer

**Dependency**:
A relationship where one **Module** requires another to compile, execute, or be understood, covering both explicit imports and implicit shared state or conventions.
_Avoid_: Import only, reference

**Entry Point**:
An external trigger where execution enters the software, including main programs, tests, scheduled jobs, APIs, and external consumers.
_Avoid_: Main file, entrypoint guess

**Hotspot**:
A prioritized **Module** ranked by the product of structural problem severity and historical change frequency, rather than static complexity alone.
_Avoid_: Ugly file, largest file

**Safety Net**:
Executable, behavior-preserving checks, such as zero-mock tests or comparable golden outputs, verified before refactoring any **Module**.
_Avoid_: Coverage percentage, manual spot-check

**Architecture Fitness Function**:
An automated, repeatable check in continuous integration that enforces architectural boundaries, **Dependency** directions, or complexity ceilings.
_Avoid_: Wiki rule, tribal convention

**Architectural Drift**:
The gradual divergence of a codebase's actual structure and **Dependencies** from its intended **Module** boundaries over successive changes.
_Avoid_: Bad style, messy code

**Evolutionary Coupling**:
The tendency of files or **Modules** to change together across version history, which reveals hidden **Dependencies** or misplaced boundaries.
_Avoid_: Static coupling, import graph

**Ratchet**:
A one-way baseline freeze that lets enforcement start immediately on existing violations by blocking any new ones while allowing the ceiling only to move downward.
_Avoid_: Ignore-all, disabled lint

**Rule Ratchet**:
A continuous enforcement discipline where each newly discovered, mechanically checkable boundary breach or escape hatch adds or tightens an automated rule and paired tests in the same change, while frozen **Ratchet** baselines only shrink.
_Avoid_: Lint backlog, rule wishlist, one-off cleanup

**Waiver**:
A time-boxed, owner-attributed exception to a single **Architecture Fitness Function** rule that expires automatically unless resolved or explicitly renewed.
_Avoid_: Permanent disable, silent skip

### Adversarial verification

**Breaker**:
An independent, read-only adversarial verifier with zero shared implementation context that attacks a real built artifact through its public boundary and produces verbatim proof.
_Avoid_: QA tester, self-reviewer, code reviewer

**Builder**:
An implementation role that fixes verified root-cause defects and adds zero-mock regression tests during a **Regression Defense Loop**, without ever approving its own work.
_Avoid_: Developer, fixer, self-approver

**Two-Edit Bar**:
The test-quality criterion requiring a test to turn red when observable behavior breaks and stay green when internals are refactored without changing behavior.
_Avoid_: Coverage check, mock test, unit test rule

**Pre-Ship Parity**:
The local pre-release verification discipline that mirrors fast CI gates verbatim, runs affected integration and E2E suites without stale caches, and verifies VCS ignore hygiene before shipping.
_Avoid_: Local smoke check, quick build check

**Evidence Contract**:
The mandatory structured proof record combining probe identifier, exact executed command or action, unmodified raw output, and **Probe Status**, required before any verification claim is accepted.
_Avoid_: Test log, summary note, verbal confirmation

**Probe Status**:
The outcome of a single live adversarial probe (`PASS`, `FAIL`, or `UNVERIFIED`), where `UNVERIFIED` is treated identically to `FAIL` at the gate.
_Avoid_: Check result, soft pass

**Gate Verdict**:
The binary release decision produced by the Zero-Trust E2E Gate: `APPROVED` (strict pass with zero `FAIL`, zero `UNVERIFIED`, and Hell-Mode passed) or `REJECTED` (strict fail on any defect or unverified claim).
_Avoid_: Partial pass, conditional approval, warning

**Boundary Hardening**:
Defensive invariants and verification checks protecting trust, authorization, filesystem isolation, and crash-recovery boundaries against hostile escape or corruption.
_Avoid_: Security defense, hardening checklist

**Regression Defense Loop**:
An isolated attack-fix-reverify cycle in which a **Breaker** exposes defects with minimal reproduction proof, a **Builder** fixes the root cause with a zero-mock regression test, and a fresh **Breaker** re-verifies until approved.
_Avoid_: Fix loop, test-and-fix cycle

### Scripted dogfooding

**Scripted Dogfooding**:
The practice of driving a real built artifact under authentic user goals, realistic data scales, and human timing rhythms, while codifying high-value checks into reusable project-local verification scripts.
_Avoid_: Manual clicking, smoke test, ad-hoc QA

**Silent Degradation**:
A defect in which the system raises no exception and returns structurally valid responses or markup, yet harms user outcomes through truncated content, leaked internal prompts, stale indicators, lost state, or clipped layouts.
_Avoid_: Cosmetic bug, minor glitch, UX quirk

**User-Intent Oracle**:
A pass or fail criterion defined by whether a real user can complete their intended goal and observe accurate, legible feedback, instead of only checking for the absence of crashes or error codes.
_Avoid_: Happy path, vibes check, manual judgment

**Scale Cliff**:
A threshold failure that remains invisible on minimal test fixtures and emerges only under realistic content lengths, item counts, viewport widths, wait windows, or asymmetric backend latencies.
_Avoid_: Load test, stress test, edge case

**Feature Map**:
A maintained, user-perspective index of an application's workflows, entry points, driving recipes, blind-spot probes, and known gotchas stored inside a project-local verification skill.
_Avoid_: Test plan, route list, QA checklist

### Distillation and meta-loop

**Distillation Meta-Loop**:
The recurring cycle of capturing real engineering friction, filtering it through an **Intake Bar**, promoting enduring lessons into structural checks or reusable **Principles**, **Playbooks**, and **Skills**, and pruning rules that no longer earn their keep.
_Avoid_: Prompt tuning, retrospective notes, lesson dump

**Intake Bar**:
The promotion threshold requiring a lesson to have either recurred multiple times or caused a high-cost failure before entering the library.
_Avoid_: Best practice, nice-to-have rule, ad-hoc reminder

**Paired Eval**:
A lightweight comparison case pairing a concrete failure prompt with observable pass or fail criteria to measure whether a **Principle**, **Playbook**, or **Skill** improves on baseline behavior.
_Avoid_: Benchmark suite, unit test, vibe check

**Sediment**:
Accumulated prose rules that stay silent, duplicate stronger checks, or add no measurable lift over baseline behavior and are therefore candidates for compression or removal.
_Avoid_: Tech debt, old docs, legacy prompt

**Context-File Ablation**:
An A/B removal test that strips a suspect instruction or rule from context and re-runs **Paired Evals** to measure marginal lift, flagging zero-lift prose as **Sediment** and persistent prose failures for promotion to a **Defect Guard**.
_Avoid_: Prompt cleanup, gut-feel deletion, manual skim

### Change delivery

**Work Item**:
A single bounded bug, feature, or improvement scoped with its own acceptance criteria, evidence, and verification boundary inside a multi-item batch.
_Avoid_: Ticket dump, vague task, mega-PR

**Sibling Audit**:
A repository-wide search for other occurrences of the same root-cause anti-pattern after isolating a defect, so every matching site is fixed instead of patching only the reported symptom.
_Avoid_: Spot fix, local patch

**Defect Guard**:
The earliest executable, deterministic check, such as a type or schema constraint, static guardrail, or zero-mock behavioral test, added after a defect so future recurrences fail before a human sees them.
_Avoid_: Safeguard, lint note, prose reminder

**Revert Proof**:
The verification step of temporarily removing only the behavioral fix hunk to capture verbatim failing output proving a **Defect Guard** catches the exact defect before restoring the fix cleanly.
_Avoid_: Red check, rollback test, mutation hack

**One-Way Door**:
An irreversible or high-blast-radius action, such as pushing commits, merging to protected branches, deleting data, or overwriting external configs, that requires explicit human confirmation with a deterministic diff and compensation path before execution.
_Avoid_: Risky command, major edit, external write

**Two-Way Door**:
A reversible, workspace-scoped action, such as read-only inspection, local tests, or scoped local edits, that an agent executes directly without confirmation.
_Avoid_: Safe command, minor tweak, auto-approved edit

**Explain-Back Gate**:
A read-only pre-merge check requiring a plain-language restatement of data flow, core invariants, trade-offs, edge cases, and fragility points to expose **Comprehension Debt** before approving complex changes.
_Avoid_: Code walkthrough, PR summary, rubber stamp

**Comprehension Debt**:
Unexamined complexity merged into a codebase faster than reviewers can explain its invariants and failure modes in plain language.
_Avoid_: Review lag, complex diff, unclear code

**Canary Batch**:
A representative sample of 2 to 3 items, including at least one edge case, verified with a concise preview and human sign-off before scaling a high-cost or multi-target operation.
_Avoid_: Tracer bullet, smoke batch, trial run

### Concept drilling

**Concept Map**:
A structured mental-model overview built incrementally from individual questions, tracking explored concepts, their connecting relationships, and the remaining **Knowledge Frontier**.
_Avoid_: Notes dump, chat summary, outline

**Knowledge Frontier**:
The unexplored neighboring mechanisms, upstream or downstream links, and system-level invariants adjacent to what has already been understood.
_Avoid_: TODO list, random follow-ups, backlog

**Living Concept Doc**:
A continuously updated Markdown document maintained alongside a drill session to synthesize the evolving **Concept Map**, verified source evidence, and open gaps without duplicating raw chat transcripts.
_Avoid_: Chat log, Q&A dump, scratchpad

### Design review

**Design Taste**:
A structural property of a **Module** whose data representation and ownership boundary eliminate special cases into the normal path instead of compensating with extra branches or flag parameters.
_Avoid_: Code style, aesthetics, personal preference

**External Contract**:
Any observable interface or behavior that outside consumers or scripts can depend on, including public APIs, CLI flags, output or file formats, defaults, and documented behavior, in contrast to internal details that may be rewritten freely.
_Avoid_: Internal API, implementation detail, private contract

**Review Verdict**:
The single lead decision of a read-only design or diff review (`REJECT`, `REQUEST CHANGES`, `DISCUSSION`, `APPROVE`, or `NITPICK`), distinct from the binary release **Gate Verdict**.
_Avoid_: Gate Verdict, LGTM, code score
