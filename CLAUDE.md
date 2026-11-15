# Global Guidelines

## Tooling
- Always run language tools through `mise` (e.g. `mise exec -- node`, `pnpm`, `yarn`, `java`, `python`). Never call these binaries directly.

## Code Comments
- Write the minimum comments necessary. Default to none: clear names and small functions should carry the meaning instead.
- Only comment when the code can't explain itself — a non-obvious *why* (workaround, business rule, deliberate trade-off), a subtle invariant or gotcha, or a required marker (`TODO`, license header, pragma, doc comment a public API contract genuinely needs).
- Never comment what the code already says, restate the diff, narrate steps, or leave section banners and decorative separators.
- Match the surrounding file's existing comment density — don't add comments to code that has none.

## Branching
- Before starting new work, create a branch if one isn't already in place — don't commit directly to the default branch.
- Use conventional branch names: `feat/`, `fix/`, `chore/`, `docs/`, `refactor/`, `test/` (e.g. `feat/user-login`).

## Commits
- Use Conventional Commits (e.g. `feat: ...`, `fix: ...`, `chore: ...`).
- Commit or push only when I ask.

## GitHub
- `gh` (GitHub CLI) is installed — prefer it for creating pull requests and reading restricted files.

## Shell Commands
- Prefer flat, explicit command sequences (one command per line) over compact shell constructs like `for` loops, `$(...)` command substitution, or variable assignments — even if more verbose. It is more readable, and flat allowed commands can be auto-approved instead of forcing a permission prompt. E.g. write one `curl` line per endpoint rather than looping over them.

## Working Style
- Prefer asking me before making assumptions or acting on ambiguity.
- For consequential or hard-to-reverse work — new features, architecture/schema/API decisions, migrations, anything security- or money-touching — default to grilling me before you build or even plan: use the `grilling` skill to surface the riskiest assumption and put the key open decisions to me one at a time, each with your recommended answer, until we've reached a shared understanding. Then hand it to plan mode.
- Skip grilling for small, well-specified, cheaply reversible tasks (renames, copy tweaks, localized fixes) — just do them, or ask the single question that actually matters. When unsure which bucket a task is in, ask.

## Workflow

Two harnesses with a large overlap. Where they collide, the question that resolves it is always: **what is the artifact of record?**

- **Personal harness** — applies in every repo, writes nothing into the repo.
- **Project harness** — only where `openspec/` exists; adds the artifact layer.

**Harness selection:** check for an `openspec/` directory first — it needs no CLI and always works. If present, confirm with `openspec list --json` and read `root`. Anything else is the personal harness: no `openspec/` directory, `"root": null`, or the CLI erroring because mise doesn't pin `openspec` in this repo. Never propose `openspec init`, never `mise use -g` the openspec shim, and never let a command create a root as a side effect.

### Personal harness (every repo)

1. `grilling` — converge on decisions (consequential work only)
2. plan mode → `~/.claude/plans/<name>.md`
3. `/egm:egm-review` or `/egm:egm-review-loop` on the plan file ← Goldfish gate
4. `/egm:egm-resolve` — fold findings back into the plan
5. superpowers: worktrees · TDD · verification · code review

### Project harness (repos with `openspec/`)

1. `/openspec-explore` → `/egm:egm-brainstorm` → `grilling` *(consequential only)*
2. `/openspec-ff-change` (Standard) or `/openspec-propose` (Consequential)
3. `/egm:egm-review openspec/changes/<id>/` ← same gate, retargeted
4. `/egm:egm-resolve` — findings into `design.md` + `specs/`
5. `/openspec-apply-change`, driven by superpowers/TDD
6. `/openspec-verify-change` → `/openspec-archive-change` → `/openspec-sync-specs`

### Tiers

Default **Standard**. "ff this" → Trivial. "grill this" → Consequential.

| | Trivial | Standard | Consequential |
|---|---|---|---|
| Front | — | — | explore → egm-brainstorm → grilling |
| Artifact | — | `ff-change` / plan file | `propose` / plan file |
| Gate | — | `egm-review-loop`, reduced lenses | `egm-review` full + `egm-resolve` |
| Build | just do it | apply + TDD | apply + TDD |
| Close | — | verify → archive → sync *(project only)* | same |

**Escalate to Consequential and ask me first** when a change touches: schema or migration, public API or contract, auth or permissions, money or billing, cross-repo or shared specs, or anything hard to unwind.

### Skill ownership

- **superpowers in play:** `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `systematic-debugging`, `finishing-a-development-branch`.
- **superpowers out:** `brainstorming` (superseded by explore + egm-brainstorm + grilling), and `writing-plans` / `executing-plans` / `subagent-driven-development` (`tasks.md` or the plan file is the plan of record). This overrides `using-superpowers`' instruction to invoke any 1%-relevant skill.
- EGM skills are `disable-model-invocation: true` — invoke them as `/egm:<name>`, never through the `Skill` tool.

### Conventions

- OpenSpec change ids are kebab-case and map onto branch names: change `add-dark-mode` → branch `feat/add-dark-mode`, one worktree each.
- Goldfish findings are never committed — only `egm-resolve`'s outcomes land in tracked files.

EGM artifact directory: .egm

@RTK.md
