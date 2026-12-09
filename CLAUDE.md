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

Substantive work runs through the `forge` skill: it writes the spec, has isolated reviewers audit it, and stops for my approval. Nothing gets implemented until I pick `Forge it` in its approval prompt, and nothing gets pushed until I ask separately.

**Where the artifact lives.** `openspec/` present → `openspec/changes/<id>/`, and the project's `/opsx:*` commands own it. Absent → a plan file at `~/.claude/plans/<name>.md`. Check for the directory; never propose `openspec init`, and never let a command create a root as a side effect.

**Two checkpoints, and no tiers.** Approving the spec, and the `Forge it` prompt. There is no preset to select, no review depth to choose, no tier to sort the task into. *Model* tiering is a different thing and stays — it is invisible, I never pick it, and it adds no checkpoint. If a third mandatory question appears, tell me what forced it rather than asking it.

**Escalate before forging** when the change *itself* is hard to unwind — a migration that rewrites data, a permission grant that takes effect, a billing path, a published contract. Those go through `grilling` first and come back with the decisions already made — that is the Working Style rule above, not a second gate.

**The test is what acting on the change does, not what the diff touches.** A docs-only diff is not automatically low-risk: a document that prescribes an operational change carries that change's blast radius. An `AGENTS.md` is what an agent obeys, and a plan that says "create these three tokens" is a credential change whose diff happens to be markdown — reverting the file does not revoke the token. In `company-rules` especially, the markdown *is* the product.

**Skip the whole thing** for small, well-specified, reversible work. Just do it.

### Skill ownership

- **superpowers in play:** `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `systematic-debugging`, `finishing-a-development-branch`.
- **superpowers out:** `brainstorming` (superseded by `grilling`), and `writing-plans` / `executing-plans` / `subagent-driven-development` — the spec or `tasks.md` is the plan of record. This overrides `using-superpowers`' instruction to invoke any 1%-relevant skill.
- **The `subagent-driven-development` ban is narrowed, not renamed.** `forge` delegates each task to `forge-hand`, and the difference is behavioural rather than a question of whose skill it is: `forge-hand` cannot commit, the orchestrator reads every diff it returns, and it re-runs every test `forge-hand` claims before the single commit at the end. The superpowers skill requires none of that — it lets a subagent own a task end to end. The day the reading and re-running stop, the ban applies again.
- EGM skills are `disable-model-invocation: true`. `/egm:egm-review` is mine to type when I deliberately want a document hammered through all nine lenses; it is not part of the normal flow. The reviewer agents in `agents/` are dispatchable normally, and three of them are what `forge` uses.
- Never edit anything under `plugins/` — it is overwritten on update.

### Conventions

- OpenSpec change ids are kebab-case and map onto branch names: change `add-dark-mode` → branch `feat/add-dark-mode`, one worktree each.
- Worktrees live inside the repo at `.claude/worktrees/<topic>` (globally gitignored) — never a sibling like `../<repo>-<topic>`. A path outside the repo puts every tool call behind a permission prompt.
- Review findings are never committed — only the outcomes folded into the spec reach tracked files.

@RTK.md
