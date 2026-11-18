---
name: fuza-forge
description: Takes a feature, fix or change from idea to committed code in one flow — generates the spec directly with every assumption marked inline, has zero-context reviewers audit it, then implements with TDD once you approve. Use when the user wants to build something of real substance — e.g. "implement X", "let's build Y", "add Z", or an explicit /fuza-forge. Stops at exactly two points: spec approval, and the literal phrase `forge it` before any code is written. Never pushes or opens a PR unless asked. Do NOT use for trivial, localized changes (just do them), for pressure-testing a design that is still undecided (that's `grilling`), for filing GitHub issues (that's `create-issue`), or for in-conversation task tracking (that's TodoWrite).
---

# fuza-forge

One flow from idea to commit, with exactly two human checkpoints. Phase 1 produces a reviewed
spec and ends when the user approves it. Phase 2 implements it and ends at a local commit.

## Core rules

These hold for the entire run:

- **Two checkpoints, no more.** Approving the spec, and the literal phrase `forge it`. If a
  third mandatory question appears, something in this flow is wrong — name it rather than
  asking it.
- **Generate, don't interview.** Never ask a question whose answer you could assume and mark.
  The artifact is the question.
- **Reviewers never see this conversation.** They get file paths and parameters, nothing else.
  Conversation history leaking into a reviewer defeats the entire point of running one.
- **Never invent a verification command, and never fabricate a passing test.** Discover what
  the repo actually has.
- **Phase 2 ends at a commit.** Push and PR require a separate, explicit request.

## Phase 1 — Spec

### 1. Locate the artifact of record

`openspec/` present → the artifacts live in `openspec/changes/<id>/`. Absent → a single plan
file at `~/.claude/plans/<name>.md`.

Never run `openspec init`, and never let a command create a root as a side effect. If the
directory is absent, that is the answer — not a problem to fix.

This is the only difference between the two worlds. Everything below is identical.

### 2. Explore before writing a line

- Read the target repo's `CLAUDE.md` or `AGENTS.md`, and whatever reference files they point at.
- Find what already exists and will be reused, citing `file:line`. Prefer extending existing
  code over adding new code.
- Keep a short list of the files the change will touch — step 4 needs it.
- Separate what you verified in the code from what you are assuming. Never present an
  assumption as a fact.

### 3. Generate direct, with the assumptions marked

Write the whole artifact in one pass. Where you are unsure, assume the most reasonable default
for this repo and mark it at the exact point with:

```
⚠ decidir: <what you assumed, and the alternative you rejected>
```

- **Intent decisions** — business rules, scope, externally visible behaviour — always get a
  `⚠ decidir`, even when your assumption is good.
- **Implementation-only decisions** can be made silently.

In an OpenSpec repo, follow the project's `/opsx:propose` flow and its schema artifacts
(`proposal.md`, `specs/<capability-path>/spec.md`, `design.md`, `tasks.md`) — **with one
override**: where it tells you to ask the user about material ambiguity before creating the
change, assume and mark instead. Everything else about that workflow stands, including its
planning boundary.

Without OpenSpec, write one plan file with: Resumo · A decidir · Goal · Constraints ·
Acceptance Criteria (each testable) · Passos (each naming `file:line`) · Testes · Out of Scope.

### 4. Review it in isolation, one pass

Spawn three reviewers **in parallel, in a single message**, using the bare agent names
(`egm-design`, `egm-implementation-readiness`, `egm-codebase-details`) so they resolve to the
tiered local definitions in `~/.claude/agents/` rather than the plugin's untiered originals.

Each one gets only this — no conversation history, no summary, no rationale:

```
Mode: REVIEW
Target: <absolute path to the artifact>
Repo: <absolute path to the target repo>
Standard: <absolute path, see below>
Context files: <the file list from step 2 — for egm-codebase-details>
Cite file:line evidence for every finding.
```

`Mode: REVIEW` is mandatory and has no default. The personas branch into REVIEW and BRAINSTORM
with no fallback; omit it and you may get an audit of QPS and on-call triage instead of a
review of your document.

Standards live under `~/.claude/plugins/marketplaces/egm/resources/document_standards/`:

| Reviewer | Standard |
|---|---|
| `egm-design` | `feature-spec-standard.md` |
| `egm-implementation-readiness` | `implementation-readiness-standard.md` |
| `egm-codebase-details` | `implementation-readiness-standard.md` |

**Confirm the standard file is readable before naming it.** A path that does not resolve makes
the reviewer return an incomplete-review stub instead of findings, and that stub looks like a
clean result. Naming no standard is safer than naming a broken one.

Give `egm-codebase-details` the file list from step 2. It is the one lens that genuinely
degrades without a curated reading list — without one it falls back to unbounded Grep/Glob.

If a reviewer fails, errors or times out, continue with the others and note it in one clause
(`lente design indisponível`). Never block the spec on a reviewer failure.

### 5. Classify every finding by agency

The reviewers return `Blocker | Major | Nit` severity. Severity is not the decision — **you**
decide who acts on each finding:

- **Apply it yourself**, without asking, when the fix is mechanical and verifiable: a wrong
  path, steps in an impossible order, an acceptance criterion with no test, a repo convention
  violated, existing code that should have been reused.
- **Escalate it** into a `⚠ decidir` at the exact point when the fix changes intent, scope, an
  external contract, or a trade-off.
- **Tiebreaker:** if fixing it means choosing between two defensible behaviours, escalate.
- **Discard** any finding whose evidence does not check out — a cited `file:line` that does not
  exist is a discarded finding, not a question for the user.

### 6. Print

Show the spec, then one line:

```
Revisão isolada: <N> aplicados, <M> escalados (lentes: <list>)
```

### 7. Iterate

The user resolves the `⚠ decidir` markers and corrects anything wrong. Reprint only what
changed. **Do not re-run the review** unless the user asks, or unless the change touched Passos,
Acceptance Criteria or Testes.

### 8. Stop

> Spec aprovada. Digite `forge it` para implementar.

Wait for it. Spec approval is consent to the spec, not to write code. In an OpenSpec repo this
is also exactly where `/opsx:propose`'s planning boundary falls — the two stops coincide.

## Phase 2 — Forge

**Autonomy contract: once the user says `forge it`, you own it to a green local gate.** Run
this phase end to end without asking for further confirmation. Act on your own tool calls —
edits, tests, git — and take responsibility for the implementation decisions. Stop only when:

- the local gate fails in a way the spec does not resolve;
- a hard external blocker appears — missing credentials, a destructive or irreversible action,
  or a product decision the approved spec never settled;
- the apply loop hits scope beyond what the spec describes. Surface the added scope; do not
  absorb it silently.

Otherwise decide and proceed. Do not re-ask anything the spec already answered.

### 1. Isolate the work

Create a worktree when the repo has uncommitted changes, so the current tree stays untouched.
Branch name `feat/<change-id>` — an OpenSpec change id is already kebab-case and maps directly.

### 2. Implement

Drive the repo's apply loop where one exists (`/opsx:apply` walks `tasks.md` and flips
`- [ ]` → `- [x]`), with the discipline from `superpowers:test-driven-development` on top:
a failing test first, then the code that passes it. Without OpenSpec, the spec's Passos are
the task list.

### 3. Run the local gate — discover it, don't invent it

In this order, stopping at the first that resolves:

1. `mise tasks` — a check, test or lint task
2. `package.json` scripts — prefer an aggregate (`check`, `verify`, `ci`); otherwise compose
   whichever of `lint`, `typecheck`, `test` exist
3. Python — `pyproject.toml` conventions (pytest, ruff, black)
4. Nothing found → ask once what the command is, and suggest recording it in the repo's
   `CLAUDE.md` so the question never repeats

Run language tools through `mise`. A gate that does not exist is not a passing gate — say so
rather than claiming green.

### 4. Commit, then stop

Commit to the branch using Conventional Commits. **Stop there.** Push and PR are a separate
request; `forge it and push` authorizes both in one turn.

## Notes

- **This skill replaces the staged EGM gate, it does not wrap it.** `/egm:egm-review` still
  exists for deliberately hammering a document through all nine lenses — invoke it by hand when
  that is what you want. It is not part of this flow.
- **Escalate before forging** when the change touches schema or migrations, auth or
  permissions, money or billing, a public API or contract, or anything hard to unwind. Those go
  through `grilling` first, then come back here with the decisions already made.
- **The reviewers are read-only and write nothing.** This skill owns every file that gets
  written. Review findings are never committed.
- The three reviewer definitions read their personas from
  `~/.claude/plugins/marketplaces/egm/`, so they depend on the EGM plugin staying installed.
  If it is removed, the symptom is the incomplete-review stub from step 4.
- Keep this file short. It replaced a workflow that failed by accumulating ceremony; the same
  failure is available to it.
