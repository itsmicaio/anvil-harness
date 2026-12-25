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
- Substantive work runs through the `forge` skill. Grilled work comes back to `forge` with its decisions made.
- Judge risk by what acting on the change does, not what the diff touches — an `AGENTS.md` edit is not a copy tweak.
- Never propose `openspec init` unprompted (`/project-setup`'s OpenSpec question is the one standing exception), and never let a command create an `openspec/` root unless I asked for it or picked it there.
- Worktrees live inside the repo at `.claude/worktrees/<topic>` (globally gitignored) — never a sibling like `../<repo>-<topic>`.

### Skill ownership
- **superpowers in play:** `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `systematic-debugging`, `finishing-a-development-branch`.
- **superpowers out:** `brainstorming` (superseded by `grilling`), `writing-plans`, `executing-plans`, `subagent-driven-development`. This overrides `using-superpowers`' instruction to invoke any 1%-relevant skill.
- Never edit anything under `plugins/` — it is overwritten on update.

@RTK.md
