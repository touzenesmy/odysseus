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

- Work only in `/home/samy/odysseus-dev` on `ImprovementsDev`; PROD is read-only except for its test interpreter.
- Use small, bounded, dependency-ordered commits. Prefer clean `-x` cherry-picks; use ADAPT only where the fork requires it.
- Do not blind-rebase, bulk-reset, or adopt a large upstream mega-commit merely to reduce the behind count.
- Do not weaken or delete a failing regression test to obtain a green gate. Establish whether a failure is pre-existing by testing the base where necessary.
- Run focused and adjacent suites, import/syntax checks where applicable, and `git diff --check`.
- Kimi audits the real diff and reproduces the gates; executor narration alone is not acceptance evidence.
- No push, deployment, service restart, or PROD edit without an explicit owner request.
- Keep `ROADMAP.md` and `commit-map.md` current. Record deferred and declined work as decisions, never as completed ports.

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
- Upstream `9fdeb64a` remains declined as a wholesale Settings overhaul; its selected correctness nuggets were intent-ported separately. This does not decline unrelated upstream fixes.
- `2c7d2585`, `e6bef665`, `0096533c`, `aa182bf8`, `46d902fe`, `3115495e`, and `0cdef27d` remain deferred for the reasons recorded in `ROADMAP.md`; they must be revisited when prerequisites land.
- The Markdown-editor and large frontend-refactor clusters still require explicit adopt/adapt/decline decisions; selective correctness fixes within them remain eligible.
- Backlog #6's old opt-out list becomes an initial SUPERSEDE-FORK review queue, not the whole convergence scope.
