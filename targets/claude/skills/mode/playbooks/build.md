# Playbook: Build Feature (Spec -> Code -> Verified)

Use when implementing a new feature or structured change end to end.

## Steps

1. **Clarify before coding.**
   - If the request challenges core design assumptions or asks why a system should work a certain way, read and run `../../first-principle/SKILL.md`.
   - If requirements or constraints are ambiguous, read and run `../../reframe/SKILL.md` first.
   - If the user wants a rewritten, top-tier execution prompt with primary sources and acceptance checks, read and run `../../sharpen/SKILL.md`.
   - Map affected files and invariants with `search` (`inherit`).
2. **Lock plan and acceptance bar.** Present the smallest coherent plan and the concrete observable acceptance checks (tests or commands that prove the behavior). Pause if product trade-offs or irreversible changes need user approval.
3. **Implement.** Dispatch `builder` (`inherit`) with `worker.md`, the approved brief, and the required zero-mock tests (two-edit bar).
4. **Independent verification.** Run [`verify.md`](verify.md): at minimum a fresh `checker`, and full `adversarial-qa` when the change touches persistence, concurrency, parsing, auth, or public CLI/API boundaries.
5. **Commit (only on explicit user request).** Never commit or push on your own; stage only task files when the user asks to commit.

## Done when

Implementation matches the brief, tests satisfy the two-edit bar, and a fresh `checker` or Breaker returns `PASS` / `APPROVED`.
