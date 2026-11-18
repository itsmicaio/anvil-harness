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
3. `/egm:egm-review <plan> Step: uninterrupted — no additional context files` ← Goldfish gate (Consequential swaps `uninterrupted` for `interactive`)
4. `/egm:egm-resolve` — fold findings back into the plan
5. superpowers: worktrees · TDD · verification · code review

**The gate is mine to start, not yours.** EGM skills set `disable-model-invocation`, so you cannot invoke them — only I can, by typing the command. In plan mode this means: write the plan file, then **stop and hand me the exact command**. Do not call `ExitPlanMode` until `egm-resolve` has folded the findings back in. Exiting first ends plan mode and starts the build, which skips the gate entirely. `egm-resolve` can edit the plan file because plan mode permits exactly that one file.

**The command you hand me always carries every input.** `egm-review` asks for anything it was not given: `Step` omitted triggers the preset gate, and `GoldfishContext` omitted triggers the context prompt. Both are questions I should never have to answer. `Step: uninterrupted` selects Preset 1 and `— no additional context files` counts as an explicit empty context, so the run reaches the first reviewer with zero turns spent. Write the plan path out in full; never hand me a command with a placeholder still in it.

**`egm-review-loop` is not the gate.** It converges only on two consecutive clean rounds (cap 5) and takes a human turn per round, so a clean document still costs two full rounds. Reach for it only when I ask for it by name.

### Project harness (repos with `openspec/`)

1. `/opsx:explore` → `/egm:egm-brainstorm` → `grilling` *(consequential only)*
2. `/opsx:propose` — creates the change and every artifact in one step
3. `/egm:egm-review openspec/changes/<id>/` ← same gate, retargeted
4. `/egm:egm-resolve`, then `/opsx:update` to fold the outcomes back into the artifacts
5. `/opsx:apply`, driven by superpowers/TDD
6. `openspec validate` → `/opsx:archive` (answer **Sync now** — it runs `/opsx:sync` inline before moving the change)

### Tiers

Default **Standard**. "ff this" → Trivial. "grill this" → Consequential.

| | Trivial | Standard | Consequential |
|---|---|---|---|
| Front | — | — | explore → egm-brainstorm → grilling |
| Artifact | — | `/opsx:propose` / plan file | `/opsx:propose` / plan file |
| Gate | — | `egm-review` Preset 1, reduced lenses, stages dispatched in one message | `egm-review` Preset 0 full + `egm-resolve` |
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

### EGM dispatch

Reviewer models and effort live in `/agents/*.md`. These do **not** replace the plugin's agents — both register, and which one you get depends entirely on the name you spawn:

- `egm-design` — the local file, tiered.
- `egm:egm-design` — the plugin's original, untiered, still inheriting the main model at `xhigh`.

Never edit anything under `plugins/` — it is overwritten on update.

Spawn the **bare** names (`egm-design`), which resolve to those files. If a skill tells you to spawn the `egm:`-scoped form, spawn the bare name instead. When a scoped agent is spawned anyway, pass model and effort explicitly from this table — a dispatch-time override outranks every definition, so the tiering holds regardless of which one resolved:

| Lens | Model | Effort |
|---|---|---|
| `egm-inventive-catalyst` | `opus` | `xhigh` |
| `egm-design` | `opus` | `high` |
| `egm-zoom-out` | `opus` | `medium` |
| `egm-implementation-readiness` | `opus` | `medium` |
| `egm-codebase-details` | `sonnet` | `medium` |
| `egm-synthesizer` | `sonnet` | `medium` |
| `egm-comprehension` | `sonnet` | `low` |
| `egm-structural` | `sonnet` | `low` |
| `egm-style` | `sonnet` | `low` |

At Standard tier, drop every `opus` above to `sonnet` and every effort a notch.

- **Standard** — run `/egm:egm-review` at Preset 1 (uninterrupted), dropping `egm-inventive-catalyst` from stage 5, `egm-style` from stage 9 (it already ran at stage 7), and **stage 8 entirely**. Put `Tier: standard` in the synthesizer's task text so it downshifts the roster to Sonnet and lowers effort a notch.
- **Stage 8 is dead weight at Preset 1.** Its job is to re-check altitude after stages 6 and 7 changed the document — but Preset 1 applies no fixes, so it re-reviews text identical to what stage 5 saw. With `egm-inventive-catalyst` already dropped, stage 5 and stage 8 become the same dispatch (`egm-zoom-out` on `full file`) against the same bytes. At Preset 0 it keeps its meaning: `egm-resolve` has edited the document by then, so run it.
- **Dispatch the remaining Standard stages in a single message.** The 5 → 6 → 7 → 8 → 9 ordering exists because interactive runs mutate the document between stages. Uninterrupted, nothing mutates: stage 5 reads the full file, stage 6 reads it with no context, stage 7 reads `FeatureRange`, stage 9 reads `DetailedRange`, and none consumes another's report once stage 8 is gone. So issue all four spawns in one message, then consolidate the four reports into `consolidated_review_report.md` as the skill's uninterrupted subflow specifies. The gate costs one reviewer's latency instead of four. At Preset 0, keep them sequential — the checkpoints are the point.
- **Consequential** — Preset 0, full roster, stages sequential. Pass no `Tier:` line, so each reviewer uses its own model and effort.
- The synthesizer sets `omitClaudeMd: true` and never sees this file, so anything it needs goes in its task text — alongside the `EGM artifact directory:` line it already requires.
- Spawn reviewers by bare name (`egm-design`), never the `egm:`-scoped form, which bypasses the tiering.

EGM artifact directory: .egm

@RTK.md
