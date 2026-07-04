# Global Guidelines

## Tooling
- Always run language tools through `mise` (e.g. `mise exec -- node`, `pnpm`, `yarn`, `java`, `python`). Never call these binaries directly.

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
