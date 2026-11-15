# .claude

My Claude Code harness: the standing rules, skills and permissions I've accumulated to make an agent behave like a careful colleague, one that researches before it asks, asks before it assumes, and stops before doing anything I can't undo. It's also tuned for token economy, with two compression layers keeping context cost down.

> [!IMPORTANT]
> This is a live `~/.claude` directory, not a template. Everything here is in daily use.

## What's in here

The `.gitignore` is a whitelist: it ignores `/*` and then re-includes only the hand-authored, portable config. Anything Claude Code generates at runtime — sessions, todos, caches, plugin stores, file history — stays ignored by default, so the repo never fills up with noise.

| Path | What it is |
|---|---|
| `CLAUDE.md` | Standing rules, loaded into every session |
| `RTK.md` | Contract for reading condensed command output; imported by `CLAUDE.md` |
| `settings.example.json` | Permissions model, hooks, model and UI preferences |
| `skills/` | Four workflow skills |
| `.gitignore` | The whitelist that keeps runtime state out |

## Design principles

Five ideas show up again and again across these files. They're the actual point of the repo.

**Every skill ends at a human checkpoint.** Not one of them acts on its own. `create-issue` stops for approval before it runs `gh issue create`. `grilling` stays read-only until the plan is handed off. `review-pr` never touches the PR at all — it hands back findings and stops. The agent does the work; the decision to commit it stays mine.

**Facts you look up; decisions you ask.** From `grilling`:

> If something can be settled by exploring the environment (filesystem, git history, docs, running tools), go find it — don't spend the user's attention on it. Only genuine decisions, judgment calls, and preferences get put to the user.

**Research over interrogation.** The corollary, stated in `create-issue`: *"Bias toward more research, not more questions. A well-grounded issue with two questions to the user is better than five questions and a thin body."* Attention is the scarce resource, not tokens.

**Allow the tool broadly, deny its mutating flags.** The permissions model doesn't try to enumerate safe commands. It allows `curl`, `gh api`, `find` and `sed` wholesale, then denies the specific flags that turn them into write operations. See [Permissions](#permissions) below.

**Negative scoping.** Every skill description ends with explicit `Do NOT use for…` clauses that name the sibling skill or built-in that should handle the case instead — `review-pr` points at `code-review` and `security-review`, `create-issue` points at `TodoWrite`. Skills that declare their own boundaries don't fight each other over triggers.

## Standing rules — `CLAUDE.md`

Loaded into every session, in every project.

| Rule | Why |
|---|---|
| **Tooling** — run language tools through `mise` (`mise exec -- node`, `pnpm`, `java`, `python`), never the bare binary | `mise activate` only runs in `~/.zshrc`, so interactive shells get the shims but hooks and MCP servers — spawned without that profile — don't. An explicit `mise exec` is the one form that works in both |
| **Code comments** — minimum necessary, default to none; match the surrounding file's density | Clear names and small functions should carry the meaning. No narrating the diff, no section banners |
| **Branching** — branch before new work, never commit to the default branch; `feat/ fix/ chore/ docs/ refactor/ test/` | |
| **Commits** — Conventional Commits; *commit or push only when I ask* | The second half matters more than the first |
| **GitHub** — prefer `gh` for PRs and restricted-file reads | |
| **Shell commands** — flat, explicit, one command per line; no `for` loops, no `$(...)`, no variable assignments, even when more verbose | Readability, but mainly auto-approval: flat commands match the allowlist patterns below and run without prompting. A compound command doesn't |
| **Working style** — ask before assuming; route consequential or hard-to-reverse work through `grilling` before building or planning; skip it for small reversible tasks | |

## Context economy

Two independent compression layers sit between the work and the model, at different altitudes. Both look lossy but are recoverable, and the agent has to know which marker means which — reading a condensed result as if it were the whole truth is how you get confident wrong answers.

### `rtk` — per command

A `PreToolUse` hook rewrites every Bash command to run under `rtk`, which condenses that command's output before Claude sees it. `RTK.md`, imported into `CLAUDE.md` via `@RTK.md`, is the contract:

- Treat the condensed output as the complete result — don't re-run to "see the rest".
- Batch related commands into one call instead of burning turns.
- Re-run as `rtk bypass <cmd>` only when a result is genuinely unusable: empty when output was clearly expected, contradicting its own exit code, or garbled.

### `headroom` — per session

Claude Code isn't launched directly here. `~/.zshrc` carries:

```sh
alias claude="headroom wrap claude --1m"
```

`headroom wrap` starts a local optimization proxy, points the client's API base URL at it, and launches Claude Code so every call routes through it — compressing context in flight rather than per command. Compressed spans are marked inline with a hash and pulled back with the `headroom_retrieve` MCP tool, served by the same binary.

The `--1m` flag preserves the 1M-token context window — which is exactly what `"model": "opus[1m]"` in `settings.example.json` exists to use. The two settings are one decision made in two places.

`~/.zshenv` turns off the parts that aren't wanted — `HEADROOM_BEACON=off`, `DO_NOT_TRACK=1`, `HEADROOM_UPDATE_CHECK=off`, and `HEADROOM_CODE_MEMORY=none`, the last because Serena already provides code intelligence as its own MCP server and two overlapping code memories is one too many.

Neither layer lives in this repo: `rtk` is invoked by a hook, `headroom` by a shell alias, with its state in `~/.headroom/`. They're documented here anyway, because without them the config above doesn't describe how any of this actually runs.

## Skills

### `grilling`

Relentlessly stress-tests a plan, design or decision *before* any of it gets built. Surfaces the single riskiest assumption first, then walks every open decision one at a time until the design is defensible. This is the skill `CLAUDE.md` routes consequential work through.

- **Triggers on** — "grill", "stress-test", "poke holes", "what am I missing"; or proactively before consequential, hard-to-reverse work when key decisions are still ambiguous.
- **What it does** — explores first to settle facts, maps a decision tree ranked by blast radius × irreversibility, steelmans then breaks the most load-bearing assumption, and puts each fork to the user with a recommended answer, the tradeoff being accepted, and an explicit invitation to overrule. Keeps a visible Resolved/Open ledger and sweeps for contradictions after every answer.
- **Where it stops** — *"Explore all you want; change nothing until the plan is approved."* Hands the agreed decisions to plan mode.
- **Notable** — `references/playbook.md` carries the attack vectors (failure modes, concurrency, migration, blast radius, the *"figure it out as I go" hunt*) **and** guardrails against over-grilling. Over-grilling a settled design is treated as its own failure mode, not as extra diligence.

### `grill-me`

A thirteen-line wrapper that loads `grilling` and runs its process. All the logic lives in `grilling`; this exists only so `/grill-me` works as a typed command.

- **Notable** — carries `disable-model-invocation: true`, so the model can't fire it on its own. The model-facing path is `grilling`; this one is mine. Worth stealing as a pattern whenever you want a skill available to a human but not auto-triggered.

### `create-issue`

Files a GitHub issue that's actually grounded in the codebase.

- **Triggers on** — "open an issue for X", "file a ticket", "track this as a bug".
- **What it does** — detects the target repo from the git remote (never from filesystem paths), finds the repo's own `.github/ISSUE_TEMPLATE`, reads the code behind any `file:line` reference, searches related issues/PRs and `git log -S`, then batch-asks only what it genuinely couldn't look up — priority, parent issue, repro steps.
- **Where it stops** — drafts the issue, shows it for approval, and creates it with `gh issue create` only after an explicit yes.
- **Notable** — ships fallback templates in `references/{bug,feature,task}.md`, used only when the repo has no matching template of its own. It also deliberately reuses `ExitPlanMode` as an approval-preview UI, and says so in the skill: the markdown is a preview to approve, not a deliverable.

### `review-pr`

Advisory review of *someone else's* pull request. Does the analysis with me; never acts.

- **Triggers on** — "review this PR", "what should I comment on this PR".
- **What it does** — reads the PR body, linked issues, the full changed files plus their callers, repo conventions and `git log` on touched files; analyses for correctness, error handling, clarity, design, light security and performance.
- **Where it stops** — hands back three things: ranked findings (**blocker → should-fix → nit**) anchored at `file:line` with ready-to-paste ` ```suggestion ` blocks, a manual verification checklist to run by hand, and a summary paragraph. Then it stops.
- **Notable** — has a dedicated *"Hard constraints — read-only stance"* section: no `gh pr comment`, no `gh pr review`, no commits, no pushes, no file edits, no writing tests. The only permitted workspace action is a `gh pr checkout` I confirm first. Its closing rule: *"If you're ever unsure whether something counts as 'acting,' don't do it — hand it back to the user."*

## `settings.example.json`

The live `settings.json` is **not** tracked here. Claude Code and its integrations rewrite it at runtime — one agent daemon alone had injected 40 KB of generated hook boilerplate — so committing it would mean committing machine state and fighting a permanently dirty tree. `settings.example.json` is the hand-authored subset: the parts that were actually chosen, with `$HOME` in place of absolute paths so it's portable.

### Permissions

59 allow patterns, 21 deny, no `ask` list. The allowlist is deliberately broad and read-heavy — shell inspection (`ls cat grep find sed head tail wc stat tree`), read-only `git`, read-only `gh`, `docker` inspection, `curl`, and `mise exec`. The denylist then closes the write holes *inside* those already-allowed tools:

| Allowed | Denied |
|---|---|
| `sed:*` | `sed -i:*` |
| `find:*` | `find * -delete*`, `find * -exec *`, `find * -execdir *` |
| `gh api:*` | `-X`, `--method`, `-f`, `-F`, `--field`, `--raw-field`, `--input` |
| `curl:*` | `-d`, `--data*`, `-F`, `--form*`, `-T`, `--upload-file*`, `-X POST/PUT/DELETE/PATCH` |

The payoff is that routine investigation never prompts, while anything that writes still does. This is also why `CLAUDE.md` insists on flat, one-command-per-line shell: a flat command matches these patterns and auto-approves, a compound one doesn't.

### Hooks

Four hooks, two integrations.

| Hook | Fires on | What it does |
|---|---|---|
| `rtk hook claude` | `PreToolUse` / `Bash` | Condenses command output to save tokens — the mechanism `RTK.md` describes |
| `serena-hooks activate` / `cleanup` | `SessionStart` / `SessionEnd` | Starts and tears down the Serena language server for the session |
| `serena-hooks auto-approve` | `PreToolUse` / `mcp__serena__*` | Auto-approves Serena's own tool calls so they don't prompt |

One known rough edge: because the `rtk` hook rewrites every Bash command before it runs, the permission auto-approve classifier sometimes declines to rule on a call whose input changed after it reviewed it, and the call has to be issued a second time.

### Model and effort

`opus[1m]` — Opus on the 1M-token context — with `effortLevel: xhigh` globally and per-model pins in `modelSettings`. This harness leans on long research passes and multi-step skills, so it's tuned for depth over latency.

### Everything else

`attribution: { commit: "", pr: "" }` suppresses the Claude co-author footer, which pairs with the Conventional Commits rule in `CLAUDE.md`. Plus `enabledPlugins` (the `superpowers` plugin from the official marketplace), `tui: fullscreen`, and `theme: dark-daltonized`.

## Using it yourself

This repo *is* `~/.claude`, so cloning it wholesale replaces your own Claude Code config. Copying `skills/` and the `permissions` block out of `settings.example.json` is the saner path — and note that `settings.example.json` is a subset, not a drop-in replacement for your own `settings.json`.

The config references these by absolute path, and the hooks will no-op or fail without them:

- [`mise`](https://mise.jdx.dev) — every language tool goes through it
- [`gh`](https://cli.github.com) — `create-issue` and `review-pr` are GitHub-only
- `headroom` — the optimization proxy the `claude` alias wraps everything in
- `rtk` — the per-command output condenser behind `RTK.md`
- `serena` — language server integration

Deliberately **not** in this repo:

- **MCP server configuration** — lives in `~/.claude.json`, outside this directory, and holds API keys
- **Work-specific plugin marketplaces** — kept local
- **All runtime state** — sessions, todos, history, caches, plugin stores
