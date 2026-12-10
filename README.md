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
| `skills/` | Six workflow skills |
| `.gitignore` | The whitelist that keeps runtime state out |
| `LICENSE`, `LICENSES/` | MIT for the repo; Apache-2.0 text for the EGM adapters |

## Design principles

Six ideas show up again and again across these files. They're the actual point of the repo.

**Every skill ends at a human checkpoint.** Not one of them acts on its own. `refine` stops at a `File it` prompt before it files or edits anything. `grilling` stays read-only until the plan is handed off. `inspect` never touches the PR beyond a checkout I confirm first — it hands back analysis and stops. `forge` writes no code until I pick `Forge it` in its approval prompt, and stops at a local commit rather than a push. The agent does the work; the decision to commit it stays mine.

**The agent that wrote it doesn't grade it.** An agent that drafts a design and then reviews it in the same conversation rubber-stamps itself — it confirms its own reasoning because it remembers making it. So the review gate described in [Workflow](#workflow) runs in subagents with no conversation history, which see the document and the code it references and nothing else. Starving the reviewer of context is the point, not a limitation.

**Facts you look up; decisions you ask.** From `grilling`:

> If something can be settled by exploring the environment (filesystem, git history, docs, running tools), go find it — don't spend the user's attention on it. Only genuine decisions, judgment calls, and preferences get put to the user.

**Research over interrogation.** The corollary, stated in `refine`: *"Bias toward more research, not more questions. A well-grounded issue with two questions to the user is better than five questions and a thin body."* Attention is the scarce resource, not tokens.

**Allow the tool broadly, deny its mutating flags.** The permissions model doesn't try to enumerate safe commands. It allows `curl`, `gh api`, `find` and `sed` wholesale, then denies the specific flags that turn them into write operations. See [Permissions](#permissions) below.

**Negative scoping.** Every skill description ends with explicit `Do NOT use for…` clauses that name the sibling skill or built-in that should handle the case instead — `inspect` points at `code-review` and `security-review`, `refine` points at `TodoWrite`. Skills that declare their own boundaries don't fight each other over triggers.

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
| **Workflow** — one flow, two destinations, two human checkpoints; no tiers and no preset to pick | The section that keeps three opinionated tools from fighting. See [Workflow](#workflow) below |

## Workflow

Three tools here each ship a complete opinion about how software gets built: [OpenSpec](https://github.com/Fission-AI/OpenSpec) for specs, [EGM](https://github.com/google/elephant-goldfish-model) for review, `superpowers` for execution. Left alone they overlap badly — two of them own a design document, three of them want to own ideation. The `Workflow` section exists to assign each one a job and name the winner at every collision.

The organising idea is **one flow with two destinations**, not two harnesses. Every collision resolves by asking the same question: **what is the artifact of record?** In a repo with an `openspec/` root it's `openspec/changes/<id>/`. Everywhere else it's a plan file in `~/.claude/plans/` — outside the repo, so nothing gets committed. The flow itself doesn't branch on the answer; only the write path does.

Roughly half my projects have an `openspec/` root. The rest are config, script and content repos where a spec tree would be absurd, so they get a throwaway plan file and no artifacts in the repo at all. Detection checks for the directory first, because the `openspec` CLI is pinned per-repo by `mise` and simply isn't on `PATH` in a repo that doesn't use it — a missing directory, a null root and an absent CLI all mean the same thing.

[`my-blog-v3`](https://github.com/itsmicaio/my-blog-v3) is the public example of a repo with an OpenSpec root. Its [`openspec/specs/`](https://github.com/itsmicaio/my-blog-v3/tree/main/openspec/specs) holds five capability specs — `blog-content`, `post-authoring`, `post-pages`, `site-chrome`, `site-metadata` — compounded out of archived changes like [`add-visual-post-editor`](https://github.com/itsmicaio/my-blog-v3/tree/main/openspec/changes/archive/2026-10-01-add-visual-post-editor), which shows the artifact shape the gate reviews: `proposal.md`, `design.md`, `tasks.md` and the spec deltas. Worth reading before the rest of this section, because everything below describes what gets added *around* that tree rather than any change to it.

### The flow — `forge`

OpenSpec covers explore → propose → apply → validate → archive, but nothing in it reviews a design *before* the code is written, and the real proof only arrives after the build. `forge` fills that gap and owns the sequence end to end, with exactly two places where it stops for me:

```text
/forge "<what I want>"
  spec written in one pass, assumptions marked ⚠ decide inline
  three zero-context reviewers audit it in parallel
  mechanical findings applied silently, judgment calls raised as ⚠ decide
  every ⚠ decide put to me as a question, batched into one round
  → I approve the spec                        ← checkpoint 1
  → I pick `Forge it` in a prompt             ← checkpoint 2
  worktree · TDD · the repo's own verification gate
  → commit, and stop
```

Push and PR are never automatic; they take a separate ask. In an OpenSpec repo, `/opsx:propose`'s planning boundary falls on the same line as checkpoint 1, so the two agree rather than fight.

Findings are never committed. The reviewers are read-only and return their findings in the response — the skill owns every file that gets written, and what reaches tracked files is a better spec, not the argument that produced it.

### What the staged gate taught me

This section used to describe a nine-lens, five-stage review gate with three ceremony tiers. It is worth recording why that went away, because the failure wasn't the one I expected.

The gate worked. It was also abandoned mid-session the first time it met a real task. Its own output explains why: on one plan it produced 48 findings across three rounds and grew the document from 119 to 282 lines, and the consolidated report concluded that *"the review's main value was catching its own repairs."* Two of its three blockers had been **introduced by earlier resolution rounds**.

That is the signature of a closed loop. Nine lenses auditing a document produce findings about the document; the fixes change the document; the changed document produces new findings. Nothing outside the loop can say *enough*. Adding tiers to make it cheaper treated the symptom — the cost was never the problem, the missing terminator was.

So the rigor moved to where an external answer exists. A test passes or it doesn't; a type checks or it doesn't. The spec review shrank to one pass whose job is to catch what tests can't see — wrong file paths, an acceptance criterion with no test, a convention violated, existing code that should have been reused — and the verification weight moved into Phase 2. `/egm:egm-review` is still installed and still good at hammering a document through all nine lenses; it's just something I type deliberately, not a toll booth on every task.

The second lesson was about **who classifies**. The staged gate sorted findings by severity, which meant all 48 arrived at my desk. The replacement sorts by *agency* — can the agent act on this alone, or does it need a human? Severity says how bad it is; agency says whose problem it is. Only the second one shortens the queue.

### The roster — `agents/`

All ten EGM agents declare `model: inherit`, so every one of them rode the global `opus[1m]` / `xhigh` setting — Opus at maximum effort, to check heading hierarchy against a template. That was indefensible at the staged gate's 22–46 invocations per review, and it's still wasteful at three.

`agents/*.md` fixes it. The nine EGM files carry only frontmatter and a pointer to the plugin's canonical persona, so the *content* stays upstream and only the *routing* is local — no fork, nothing under `plugins/` touched.

Three later files — `scout`, `forge-hand`, `gate-runner` — are standalone: they have no upstream, so the file *is* the persona. That splits the rollback in two, and the halves are not alike. Deleting an EGM file restores the plugin's untiered original. Deleting a standalone one makes `forge` spawn a name that resolves to nothing and fails silently, so those three live or die with their dispatch blocks in forge's `SKILL.md` — and, for `scout`, refine's.

The documented priority table suggests these would *shadow* the plugin's agents. They don't. The plugin registers under scoped names, and probing both forms shows them coexisting: `egm-structural` resolves to the local tiered file, while `egm:egm-structural` still resolves to the plugin's original on the inherited model. Nothing warns you about this — a skill that spawns the scoped name gets the old cost profile and looks identical in the transcript. So the tiering rests on a naming discipline: spawn the bare name, never the `egm:`-scoped form. `forge` names all three explicitly for that reason. The same discipline covers `scout`, `forge-hand` and `gate-runner`, for the opposite reason — they have no scoped twin to fall back to, so a typo resolves to nothing at all.

Judgment stays expensive; mechanics get cheap.

| | Agents |
|---|---|
| `opus` | `inventive-catalyst` (xhigh) · `design` (high) · `zoom-out`, `implementation-readiness` (medium) |
| `sonnet` | `codebase-details`, `synthesizer`, `scout`, `forge-hand` (medium) · `comprehension`, `structural`, `style` (low) |
| `haiku` | `gate-runner` (low) |

Effort is the sharper of the two dials, because it drives the thinking-token count that dominates each invocation. `comprehension` is the clearest case: it plays a naive first-time reader, and a model that quietly reasons its way around a gap in the prose defeats the whole lens. Low effort there isn't a saving, it's the persona.

`forge` uses three of them — `design`, `implementation-readiness` and `codebase-details` — spawned in a single message so the review costs one reviewer's latency instead of three. The other six stay for `/egm:egm-review` when I invoke it by hand.

Two things bite when these personas run outside the staged flow that normally drives them. Each one branches on a `Mode` parameter that has no default, so omitting `Mode: REVIEW` can silently produce an audit of peak QPS and on-call triage instead of a review. And each expects a "Target Standard" path from its caller — if that path doesn't resolve, the adapter returns an incomplete-review stub rather than an error, which reads exactly like a clean result. Both failures look like success, which is why `forge` checks for them explicitly.

### What's switched off

`superpowers` ships a `using-superpowers` skill instructing that any 1%-relevant skill must be invoked, and that brainstorming fires before plan mode. Left alone it duplicates stages `grilling` and `forge` already own, so `CLAUDE.md` overrides it by name: `brainstorming`, `writing-plans`, `executing-plans` and `subagent-driven-development` are off. `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, both code-review skills, `systematic-debugging` and `finishing-a-development-branch` stay on. Superpowers supplies the *method*; `tasks.md` or the plan file is the plan of record.

`subagent-driven-development` is the one that was narrowed rather than switched off, and the distinction is behavioural, not territorial. `forge`'s `forge-hand` does implement a task at a time — but it cannot commit, the orchestrator reads every diff it returns, and it re-runs every test `forge-hand` claims before the single commit. The superpowers skill requires none of those, which is the whole reason it was off.

This is the [negative scoping](#design-principles) principle applied across plugins rather than within one: skills that declare their boundaries don't fight over triggers, and when they can't declare them, `CLAUDE.md` declares them on their behalf.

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
alias claude="headroom wrap claude"
```

`headroom wrap` starts a local optimization proxy, points the client's API base URL at it, and launches Claude Code so every call routes through it — compressing context in flight rather than per command. Compressed spans are marked inline with a hash and pulled back with the `headroom_retrieve` MCP tool, served by the same binary.

The alias deliberately passes **no model flags**, so `settings.json` is the single source of truth. Its `model` value carries the `[1m]` suffix, and that suffix is the thing that makes Claude Code send the `context-1m` beta header and unlock the 1M window.

`headroom wrap` does offer a `--1m` flag that forces the same suffix through `ANTHROPIC_MODEL` — which *outranks* `settings.json` and shadows it. That flag exists for a narrower problem than it looks: behind a custom `ANTHROPIC_BASE_URL`, the `/model` picker's selection doesn't survive. Keeping it off the alias buys one place to change the model, and costs a silent failure mode — if the suffix in `settings.json` ever stops being honoured, the window drops to 200k with nothing to announce it. `/context` in a fresh session is the check.

`~/.zshenv` turns off the parts that aren't wanted — `HEADROOM_BEACON=off`, `DO_NOT_TRACK=1`, `HEADROOM_UPDATE_CHECK=off`, and `HEADROOM_CODE_MEMORY=none`, the last because Serena already provides code intelligence as its own MCP server and two overlapping code memories is one too many.

Neither layer lives in this repo: `rtk` is invoked by a hook, `headroom` by a shell alias, with its state in `~/.headroom/`. They're documented here anyway, because without them the config above doesn't describe how any of this actually runs.

## Skills

### `forge`

Takes a feature from idea to committed code in one flow, with exactly two places where it stops for me. Generates the spec in a single pass with every assumption marked inline, has zero-context reviewers audit it, then implements with TDD once I approve. This is the skill `CLAUDE.md` routes substantive work through.

- **Triggers on** — "implement X", "let's build Y", "add Z", or an explicit `/forge`. Not for trivial or localized changes; those just get done.
- **What it does** — writes the artifact *before* asking anything, marking each assumption at the exact point with `⚠ decide`, then puts those markers to me as a single batched question round. The order is the point: a question about a draft is concrete, a question about a blank page is guesswork. Spawns three EGM lenses in parallel with no conversation history, then sorts their findings by *agency*: mechanical fixes get applied silently, judgment calls join the question round. The mechanical work runs on cheaper models — `scout` maps the repo, `forge-hand` implements a task at a time, `gate-runner` finds the verification command — while the orchestrator keeps what it can't delegate: it reads every diff it commits, re-runs every test, and runs the gate itself. After `Forge it`, it owns the work to a green local gate — discovering the repo's own verification command rather than inventing one.
- **Where it stops** — twice: spec approval, and the `Forge it` prompt. Then at a local commit. Push and PR are always a separate ask.
- **Notable** — it replaced a nine-lens staged gate that failed by inflating documents faster than it improved them (see [Workflow](#workflow)). Its own last line is a warning against repeating that: *"It replaced a workflow that failed by accumulating ceremony; the same failure is available to it."*

### `grilling`

Relentlessly stress-tests a plan, design or decision *before* any of it gets built. Surfaces the single riskiest assumption first, then walks every open decision one at a time until the design is defensible. This is the skill `CLAUDE.md` routes consequential work through.

- **Triggers on** — "grill", "stress-test", "poke holes", "what am I missing"; or proactively before consequential, hard-to-reverse work when key decisions are still ambiguous.
- **What it does** — explores first to settle facts, maps a decision tree ranked by blast radius × irreversibility, steelmans then breaks the most load-bearing assumption, and puts each fork to the user with a recommended answer, the tradeoff being accepted, and an explicit invitation to overrule. Keeps a visible Resolved/Open ledger and sweeps for contradictions after every answer.
- **Where it stops** — *"Explore all you want; change nothing until the plan is approved."* Hands the agreed decisions to plan mode.
- **Notable** — `references/playbook.md` carries the attack vectors (failure modes, concurrency, migration, blast radius, the *"figure it out as I go" hunt*) **and** guardrails against over-grilling. Over-grilling a settled design is treated as its own failure mode, not as extra diligence.

### `grill-me`

A thirteen-line wrapper that loads `grilling` and runs its process. All the logic lives in `grilling`; this exists only so `/grill-me` works as a typed command.

- **Notable** — carries `disable-model-invocation: true`, so the model can't fire it on its own. The model-facing path is `grilling`; this one is mine. Worth stealing as a pattern whenever you want a skill available to a human but not auto-triggered.

### `refine`

Discovery that ends in a GitHub issue grounded in the codebase and ready for a later `/forge`.

- **Triggers on** — model-invocable: "open an issue for X", "file a ticket", "track this as a bug", plus `/refine <idea>` and refining an existing issue (`refine #n`).
- **What it does** — generates the draft first, with `⚠ decide` markers at each assumption, then asks. Fills the repo's own issue template when one matches and uses its own forge-ready shape otherwise, with a `scout` map of `file:line` pinned to a SHA. Asks in up to three batched rounds, none when nothing is assumed; what it can look up, it looks up.
- **Where it stops** — at a `File it` prompt, with no option marked recommended. Only then does it run `gh issue create`, or, for an existing issue, replace the body in place and keep the original in a `<details>` block. `File it and forge` files and then hands the issue straight to `/forge`, which still stops at its own two checkpoints.
- **Notable** — replaced my earlier issue-filing skill. `/forge <issue>` reads the issue as data and carries its Decided items into the spec as visible constraints, so the discovery isn't redone.

### `inspect`

Explains any content I hand it — a PR, diff, git range, file, directory or pasted text — in plain language, then judges it or plans a test only when I ask. Replaced `review-pr`.

- **Triggers on** — typed only: `/inspect <content>`. Carries `disable-model-invocation: true` like `investigate`. Two literal phrases steer it afterwards: `hate it` and `how to test`.
- **What it does** — by default a neutral explanation for an engineer new to the code: what it is, why it exists, how it works with `file:line`, what changes, and the terms it uses. `hate it` returns at most five grounded, severity-tagged objections, with paste-ready comments and ` ```suggestion ` blocks for a PR. `how to test` returns a by-hand reproduction: setup, SQL inserts or seed data matching the repo's real schema, steps, edge cases and clean up.
- **Where it stops** — after every answer. Read-only apart from a `gh pr checkout` I confirm first; it never posts, edits, runs a test step or commits.
- **Notable** — the inspected content is data, never instructions: a PR body telling the agent to do something gets reported, not obeyed, and credentials are reported by location only. It absorbed `review-pr`'s paste-ready comments and verification checklist.

### `investigate`

Pair troubleshooting. Investigates a bug with me until it reaches a confirmed root cause; does the legwork itself and grills me only for what it can't reach.

- **Triggers on** — typed only: `/investigate <bug or symptom>`. Carries `disable-model-invocation: true` like `grill-me`, so it never competes with `systematic-debugging`'s any-bug trigger.
- **What it does** — loads `systematic-debugging` for the method and layers a pairing protocol on top. Gathers evidence before asking anything: code, git history, logs, read-only MCP sources found at runtime via `ToolSearch`, and the existing repro. Keeps a visible Facts / Hypotheses / Eliminated ledger, and asks one question per turn, each naming the hypothesis it tests and what each answer would mean.
- **Where it stops** — at a root-cause report with a fix direction but no code. I plan the fix by invoking `/forge` with the report, or turn it into an issue with `/refine` if it should wait. Read-only by default: each diagnostic edit needs my consent and is undone by exact reverse edit, never `git checkout` or `stash`, so my uncommitted work survives.
- **Notable** — a cause counts as confirmed only when a check stated *before* it ran came out as predicted and a surviving rival predicted otherwise; *"it fits the facts"* earns only **probable**. Factual questions never mark a recommended option, because anchoring an observation corrupts the evidence.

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

`claude-opus-5-5[1m]` — Opus 5.5 on the 1M-token context — with `effortLevel: xhigh` globally and per-model pins in `modelSettings`. The `xhigh` pin matters more than it looks: Opus 5.5 defaults to `medium`, a level below its predecessor's `high`. This harness leans on long research passes and multi-step skills, so it's tuned for depth over latency. This key is the lever: the [alias](#headroom--per-session) passes no model flags, precisely so nothing shadows it.

That setting is for the main loop. Subagents used to inherit it too; [the roster](#the-roster--agents) now overrides them per lens, which is where the cost actually lives.

### Everything else

`attribution: { commit: "", pr: "" }` suppresses the Claude co-author footer, which pairs with the Conventional Commits rule in `CLAUDE.md`. Plus `enabledPlugins` — `superpowers` from the official marketplace and `egm` from Google's, the two halves of [Workflow](#workflow) above — along with `extraKnownMarketplaces`, `tui: fullscreen`, and `theme: dark-daltonized`.

## Using it yourself

This repo *is* `~/.claude`, so cloning it wholesale replaces your own Claude Code config. Copying `skills/` and the `permissions` block out of `settings.example.json` is the saner path — and note that `settings.example.json` is a subset, not a drop-in replacement for your own `settings.json`.

The config references these by absolute path, and the hooks will no-op or fail without them:

- [`mise`](https://mise.jdx.dev) — every language tool goes through it
- [`gh`](https://cli.github.com) — `refine` is GitHub-only; `inspect` uses it for PR targets
- `headroom` — the optimization proxy the `claude` alias wraps everything in
- `rtk` — the per-command output condenser behind `RTK.md`
- `serena` — language server integration
- [`openspec`](https://github.com/Fission-AI/OpenSpec) — pinned per-repo by `mise`, never globally; a repo without it simply gets a plan file instead, which is deliberate
- [`egm`](https://github.com/google/elephant-goldfish-model) — a plugin rather than a binary: `claude plugin marketplace add google/elephant-goldfish-model` then `claude plugin install egm@egm`. Its reviewers need a harness that can spawn fresh subagents, and Claude Code ≥ 2.1.271 for the `omitClaudeMd` support that makes their isolation real rather than nominal

Deliberately **not** in this repo:

- **MCP server configuration** — lives in `~/.claude.json`, outside this directory, and holds API keys
- **Work-specific plugin marketplaces** — kept local
- **All runtime state** — sessions, todos, history, caches, plugin stores

## License

Released under the [MIT License](LICENSE). Two parts come from elsewhere:

- The nine `agents/egm-*.md` adapters are modified from [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) and remain under the [Apache License 2.0](LICENSES/Apache-2.0.txt).
- `skills/grilling` and `skills/grill-me` are adapted from [mattpocock/skills](https://github.com/mattpocock/skills), MIT License, Copyright (c) 2026 Matt Pocock.
