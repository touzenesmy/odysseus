# Upstream convergence contract

**Status:** governing policy for `ImprovementsDev`, established by the owner on 2026-11-29.

## 1. Objective

Track `upstream/dev` as faithfully as practical while preserving the owner's intentional customizations.

The goal is **functional convergence**, not a zero `ahead/behind` count. Cherry-picks, intent ports, upstream merges, and fork commits naturally leave divergent histories. Success is measured by reviewed behavior and explicit dispositions, not by raw SHA counts.

## 2. Source-of-truth rule

Upstream is the default implementation for shared behavior.

When upstream and the fork have fixed the same defect, **the upstream implementation wins by default**. Remove the redundant fork implementation rather than maintaining two solutions. A fork variant may survive only when it:

1. protects an intentional customization;
2. covers a reproducible case upstream still misses; or
3. preserves a necessary compatibility or security property that upstream lacks.

Every surviving exception must identify the behavior it protects and the tests that prove it.

## 3. Required disposition for every upstream commit

Review every commit in the selected convergence range and assign exactly one disposition:

- **ADOPT-CLEAN:** cherry-pick with `-x`; the patch applies without behavioral adaptation.
- **ADAPT:** port the upstream behavior around registered fork customizations, preserving upstream tests and intent.
- **ALREADY-PRESENT:** the behavior is already equivalent; identify the fork/upstream evidence and any patch-ID comparison.
- **SUPERSEDE-FORK:** adopt upstream and remove the now-redundant fork fix or parallel implementation.
- **DEFER:** needed, but blocked by named unported dependencies, conflicts, or required schema/data work; identify the prerequisite.
- **DECLINE:** intentionally not wanted; record the user-facing or maintenance rationale. A large feature or refactor may be declined without declining its independent correctness fixes.
- **NOT-APPLICABLE:** irrelevant to this deployment or already superseded upstream; record why.

No upstream commit may silently disappear from the inventory. A subject match alone is not proof of equivalence.

## 4. Duplicate-fix procedure

For each overlapping fork/upstream fix:

1. Identify the symptom, fork commits, upstream commits, and affected files.
2. Compare behavior, configuration defaults, failure paths, ownership/security checks, and tests.
3. Prefer upstream's implementation and regression tests.
4. Remove only the redundant fork path. Preserve any separately registered customization and any additional fork regression case that still adds coverage.
5. Run the upstream tests plus the fork's adjacent customization tests.
6. Record what was removed, what remains, and why.

Never delete a fork fix merely because an upstream subject sounds similar. Equivalence requires code and behavioral evidence.

## 5. Customization registry

Intentional fork behavior must be explicit. The initial registry below is a seed, not a claim of completeness; the convergence inventory must expand it from the fork's actual diff and history.

| Area | Behavior to preserve unless the owner retires it |
| --- | --- |
| Branch/deployment model | Separate `Improvements` and `ImprovementsDev`; owner-controlled `deploy.sh`; no agent-initiated production deployment |
| Tool controls | Owner-visible tool-group controls, tick-wins behavior, authority integration, and associated safety floors |
| Local-model operation | Local llama.cpp/model-endpoint compatibility and owner-specific runtime integration |
| Conversation robustness | Streaming, persistence, empty-response, and transcript protections that still cover cases not handled upstream |
| Owner UI/workflow changes | Deliberate fork behavior documented in `commit-map.md` and the relevant specification |

A customization is not an excuse to retain unrelated duplicated code. Keep the smallest fork delta that implements the intended behavior.

## 6. Execution discipline

**External auditor** means the independent reviewer outside both the executing Qwen session and the Odysseus host (currently Kimi). It is not another model or session on the Odysseus box and must not be contacted through Odysseus session-search tools. External review is now optional at the owner's request, not a routine gate.

- Work only in `/home/samy/odysseus-dev` on `ImprovementsDev`; PROD is read-only except for its test interpreter.
- Use small, bounded, dependency-ordered commits. Prefer clean `-x` cherry-picks; use ADAPT only where the fork requires it.
- Do not blind-rebase, bulk-reset, or adopt a large upstream mega-commit merely to reduce the behind count.
- Do not weaken or delete a failing regression test to obtain a green gate. Establish whether a failure is pre-existing by testing the base where necessary.
- Run focused and adjacent suites, import/syntax checks where applicable, and `git diff --check`.
- **Self-audit is the default acceptance gate (owner directive 2026-12-02).** The executor must inspect the real committed diff, reproduce or verify the required gates, check repository state, and record concrete evidence. Narration alone is not acceptance evidence. An external auditor may be requested separately by the owner but is never required for continuation.
- No push, deployment, service restart, or PROD edit without an explicit owner request.
- Keep `ROADMAP.md` and `commit-map.md` current. Record deferred and declined work as decisions, never as completed ports.

## 6.1 Automatic update driver — bounded chunks with self-audit continuation

The owner trigger **"Continue the work on the Odysseus update"** (or "continue the Odysseus update" / "Odysseus update") is authorization to fetch upstream refs and execute **successive bounded convergence chunks locally**, with a self-audit after each, until the actionable queue is exhausted or a real blocker/context handoff is reached. It is not authorization to push, deploy, restart, edit PROD application code, rewrite history, or override an explicit owner `DEFER`/`DECLINE` decision.

1. **Resume, do not restart.** Read `ROADMAP.md`'s Active upstream update queue, `commit-map.md`, and the latest audit result. Verify DEV is on `ImprovementsDev` and its worktree is clean; record live HEAD as the chunk base and confirm it matches the owner/audit handoff when one is supplied. Inspect PROD read-only only when current running state matters.
2. **Discharge an existing audit gate locally.** If the latest chunk is `AWAITING-AUDIT`, self-audit it immediately: inspect its committed diff and verify the recorded gates and artifacts once, rerunning only missing or questionable checks. If clean, mark it `ACCEPTED (self-audit, YYYY-MM-DD)` and continue. If findings exist, correct them in a new focused commit and self-audit again; never amend them away. Do not stop to request an external audit.
3. **Pin and compare upstream.** `git fetch upstream dev`, record the pinned `upstream/dev` SHA, and inventory commits from the last recorded disposition through that head. If upstream history was rewritten or the recorded base no longer matches, stop and reconcile by content; never reset or rebase the fork to make ancestry look clean.
4. **Classify before executing.** Every inventory row receives a priority, disposition, dependency state, and conflict/fork-overlap assessment:
   - **P0 / critical:** security, authentication/authorization, tenant isolation, secret exposure, data loss/corruption, or unsafe code execution.
   - **P1 / correctness:** crashes, regressions, broken core behavior, resource exhaustion, persistence/streaming/runtime defects.
   - **P2 / ordinary:** enhancements, optional features, refactoring, and maintenance. P2 still requires an explicit disposition; it is not an automatic DECLINE.
   Critical fixes normally lead, but never bypass a named dependency or conflict.
5. **Persist the queue.** Record each row in `ROADMAP.md` with ID, upstream SHA and subject, priority, disposition, dependency state, conflict/fork-overlap assessment, validation scope, and status (`READY`, `IN-PROGRESS`, `AWAITING-AUDIT`, `ACCEPTED`, `BLOCKED`, `DEFER`, `DECLINE`, or `NOT-APPLICABLE`). `AWAITING-AUDIT` is a transient executor state, not a request for an external reviewer. No commit may silently disappear.
6. **Bound the chunk.** Default to one upstream commit. Group only inseparable changes that form one behavior and one test gate. A complex ADAPT, schema/data change, or SUPERSEDE-FORK removal is always its own chunk. Do not turn a whole upstream batch into one mega-chunk.
7. **Execute completely.** Apply the classified change, preserve intentional customizations, run focused and adjacent gates plus import/syntax and diff checks, create one focused implementation commit, and update the queue and commit map; use a separate focused documentation commit when needed to keep a clean upstream pick verbatim. Never weaken tests or hide new failures.
8. **Self-audit, checkpoint, and continue.** After every chunk, verify and report: base and result SHAs; upstream → local mapping; priority and disposition; exact changed files; conflicts/adaptations and preserved customizations; test commands with pass/fail/skip counts; pre-existing failures; unresolved findings; clean worktree; and the remaining queue. On success, mark it `ACCEPTED (self-audit, YYYY-MM-DD)`, commit the documentation, and proceed directly to the next actionable bounded chunk. Do not request owner/external-auditor review between chunks.
9. **Stop early on real uncertainty.** Expected-HEAD mismatch, unknown dirty files, ambiguous behavioral conflict, unresolved test failure, missing dependency, or a need for history rewriting produces `BLOCKED`, not improvisation. If a handoff references instructions, corrections, or audit results that are not present in the current session or repository, stop and ask the owner for the exact text. Do not search other sessions to reconstruct them. Self-audit corrections land as new focused commits and receive a fresh self-audit; do not amend them away.
10. **Use a clean context/token handoff.** If compaction or token exhaustion is imminent, finish the current atomic commit and its documentation, record the exact next queue action in `ROADMAP.md`, and stop at that committed checkpoint. After compaction or in a fresh session, resume from the checkpoint without rebuilding settled review work. Never leave an unrecorded half-chunk merely to begin another.
11. **Finish with a cycle self-audit.** When the pinned inventory is exhausted, run a whole-range diff/disposition audit and record acceptance. Only then may the owner choose a separate deployment step. Pin a new upstream head for the next cycle.

## 7. Completion condition

A convergence cycle is complete only when:

1. every upstream commit in the pinned range has a recorded disposition;
2. every needed upstream correctness/security fix is adopted or has a concrete blocker;
3. each overlapping fork fix has been removed, superseded, or explicitly justified;
4. the remaining fork delta maps to the customization registry or a recorded DECLINE/DEFER decision;
5. the agreed regression gates pass and unresolved environment failures are identified honestly; and
6. the roadmap, commit map, and decision records cover the resulting commits.

At that point, repeat the cycle from a new pinned upstream head. Convergence is an ongoing maintenance process, not a one-time rebase.

## 8. Initial decisions carried forward

- The 2026-11-29 13-commit fix batch through `119fe2a3` is accepted and documented.
- Kimi audit 2026-12-01: C5 (result `8acd368b`), C6 (result `b19956ad`), and the local fork-side fix `47ac6080` are approved with no findings — both chunks are `ACCEPTED`. C7 (upstream `1a7fbc4f`) is `ACCEPTED` and `DEPLOYED`: the external auditor completed the owner-approved two-commit ADAPT after Qwen stalled, with results `d55550af` (toast owner) and `e6b123da` (editor session teardown), all focused gates passing. The auto-compaction fixes `9bfcd2e8` and `15da0e52` were also backported to stable `Improvements` as `3413382c` and `8f0310cf`; 275 targeted tests passed before the owner-approved push and stable deployment. C8 (upstream `22f937c5`) is owner-approved `ADOPT-CLEAN` and is now `ACCEPTED (self-audit, 2026-12-02)`: executed as one unpushed pick `23314423` (base `350a6100`), the verbatim five-file patch is patch-ID-identical to upstream `e3d3071a`, the exact upstream subject and cherry-pick trailer are preserved, and the required additive regression tests are integrated in the same commit (8 new focused tests + 6 theme/smoke suites + 221-test editor/frontend gate green, 1 pre-existing Playwright browser-revision failure proven at the pre-C8 baseline). The executor self-audit (2026-12-02) re-verified every recorded gate with no findings, and per the revised §6.1 the external auditor is optional at the owner's request rather than a routine gate. C9 remains deferred pending explicit disposition.
- C10 (upstream `e3d13f40`, fix #7429) is `ACCEPTED (self-audit, 2026-12-02)`: ADAPT onto the fork's monolithic `galleryEditor.js`, result `2db9fa49e2561dae80504d8d5369d4a787f57d3b` (parent `8c60b1a3`), 7 files / 639 ins / 18 del. The pick conflicts on one file (3 hunks in `galleryEditor.js`), resolved in the scratch worktree preserving every fork customization (SAM cancel, `editorDocClickHandlers` sweep, `modalManager.unregister`, persist-flush ordering, `editorSessionToken`); upstream's #7429 behaviors — DOM-based mounted check, load-failure force-close + `gallery-editor-setup-cancelled` re-dispatch, Edit-tab label reset after `editorOpen=false` — all present. Gates: browser guard 15/15; focused e2e 11 passed / 1 skipped (multi-document tab strip requires parent `34d61a61`, not yet adopted) / 1 failed (`core-workflow.spec.js:28` `#ge-layer-tools .ge-true-mask-btn` 90 s timeout, reproduced identically on the clean `8c60b1a3` baseline — pre-existing, not a regression). Self-audit (2026-12-02) re-verified the committed diff, numstat, `node --check`, `closeEditor({force:true})` bypass of the fork's close-refusal guard, and SHA resolution; no push/deploy/restart/history-rewrite; PROD untouched.
- Upstream `34d61a61` (#7425, "move thirty-one editor responsibilities out of galleryEditor.js") is `ACCEPTED (self-audit, 2026-12-05)`: 322-file architecture-reconciliation ADAPT (55385 ins / 10993 del), preserving fork customizations. Gate: 1015 passed / 2 pre-existing failures. Two-evaluate harness adaptation (C10-style disclosure) for 3 Playwright tests; bisect confirmed theme.js + ui.js as transport-breakers. C10's guarded tab-strip teardown now exercises the full upstream decomposition.
- The 2026-12-03 promotion is complete and accepted: the owner's manual trial passed, so tested DEV result `334de64e7defdf6c0051cbf938297e8985dd67ab` was promoted by `--no-ff` merge `3d32acf38f4fdf461ac01aa7492516ed6f4845fc` (parents `be9eb0b707c0d9b8ab2bc00179e633f5a6258cdf` stable + `334de64e` tested) with a result tree byte-identical to the tested commit, pushed fast-forward to `touzenesmy/Improvements`, deployed to PROD, and health-checked (service active, `/` 302 → `/login` 200, llama.cpp `/v1/models` 200). Normal allocation is restored: PROD `Improvements` @ `3d32acf3`, DEV `ImprovementsDev` @ `334de64e`, both matching their remotes. No history rewrite, force-push, or amend. The next convergence cycle resumes from a freshly pinned `upstream/dev`; C9 and upstream `34d61a61` remain deferred pending explicit owner approval.
- The 2026-12-05 promotion is complete and accepted: the owner's manual trial passed, so tested DEV result `6d8dbbd1bdb4945b65d1597dec4ff41b40f1c59a` was promoted by `--no-ff` merge `5fa8e337b9338498e1ad1bd67fda57f063d61703` (parents `3d32acf38f4fdf461ac01aa7492516ed6f4845fc` stable + `6d8dbbd1` tested) with a result tree byte-identical to the tested commit, pushed fast-forward (`3d32acf3..5fa8e337`) to `touzenesmy/Improvements`, deployed to stable via `deploy.sh Improvements` (">> Updated."), and health-checked (`odysseus.service` active, `/login` 200). Normal allocation is restored: PROD `Improvements` @ `5fa8e337`, DEV `ImprovementsDev` @ `6d8dbbd1`, both matching their remotes. No history rewrite, force-push, or amend. Upstream re-pinned after promotion: `upstream/dev` is unchanged at `e3d13f40dadc60c6f717389b26ab9a6de9914919` (no new commits since the cycle-2 pin; the next cycle's inventory is empty). C9 and upstream `34d61a61` remain deferred pending explicit owner approval.
- C9 (upstream `eb40e40b`, #7376 Notes rework) is now `ACCEPTED (self-audit, 2026-12-06)`: executed as ADAPT onto fork base `bb5c9c58` (scratch worktree `/home/samy/.c9scratch`, branch `c7376`, result `390ada3b`), cherry-picked onto `ImprovementsDev` as `ecdf6edf` (262 files, 47375 ins / 4339 del). Five intentional fork customizations preserved (quickAdd.js fork version; text.js event.stopPropagation(); cardInteractions.js closest-guard; sessions.js note-chat upkeep graft; four fork-kept test files + the isOwnNote superset in queries.js); src/tools/notes.py adopted verbatim from eb40e40b, superseding the fork's b4d12932 graft; five static/js twins resynced, evidence sweep 0 mismatches. Gates: pytest 1428 passed / 17 pre-existing failures / 7 pre-existing env errors; frontend 27 passed / 1 pre-existing failure; node 497 tests 487 pass / 9 pre-existing historyResumeRendering subtest failures (deferred with the 34d61a61 structural divergence); node --check + git diff --check clean. Executor self-audit re-verified the committed diff and every recorded gate; unpushed pending owner approval; no push, deployment, restart, PROD modification, or history rewrite. Both previously deferred items are now executed: 34d61a61 (#7425) as 26e7aad7 (2026-12-05) and C9 as ecdf6edf (2026-12-06, unpushed).

- Cycle 2 (`a1a7f8fc^..e3d13f40`) closed on 2026-12-03 with every commit dispositioned: 30 `ALREADY-PRESENT`, 15 previously dispositioned, 69 inventory rows (40 `ACCEPTED`, 8 `NOT-APPLICABLE`, 9 `DEFER`, 9 pre-existing `N/A`, 3 `DECLINE`). Deferrals remain blocked on the C9 notes rework, `34d61a61` (#7425), `39303f19` (#6992), the markdown/document editor cluster and `6d975862`; `upstream/dev` is unchanged at `e3d13f40`, which is the next cycle's pin. One self-audit correction (D61) landed as revert/reapply `48fd7642`/`515c536a` after the CSS snapshot drift was proven pre-existing at `3b1dffd8`; no history was rewritten.
- The pre-cycle-2 span `8877273e..87193d23` (137 non-merge commits) is fully dispositioned (2026-12-05): 11 patch-identical; 93 spec-dispositioned; the 43 unmatched classify as 1 transcription artifact (`95884f89`), 3 spec/twin, 5 intentional customizations (fork CACHE_NAME buster scheme), 4 absorbed, 26 upstream-only test/review hardening (fork carries its own coverage), 2 modules absent from the fork, and 1 superseded by the fork's completion gating; the 2 genuine gaps (`1d251ef8` #6206, `22144050`) were ported in `21b5985b` (tests green). Every upstream commit at or below pin `e3d13f40` now has a recorded disposition.
- Upstream `9fdeb64a` remains declined as a wholesale Settings overhaul; its selected correctness nuggets were intent-ported separately. This does not decline unrelated upstream fixes.
- `2c7d2585`, `e6bef665`, `0096533c`, `aa182bf8`, `46d902fe`, `3115495e`, and `0cdef27d` remain deferred for the reasons recorded in `ROADMAP.md`; they must be revisited when prerequisites land.
- The Markdown-editor and large frontend-refactor clusters still require explicit adopt/adapt/decline decisions; selective correctness fixes within them remain eligible.
- Backlog #6's old opt-out list becomes an initial SUPERSEDE-FORK review queue, not the whole convergence scope.
