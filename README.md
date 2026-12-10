# Anvil Harness

A Claude Code harness that researches before it asks, asks before it assumes, and stops before anything it can't undo.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> [!IMPORTANT]
> This repo is a live `~/.claude` directory in daily use, not a template. Cloning it over your own `~/.claude` replaces your Claude Code config, so copy pieces instead: `skills/` and the `permissions` block. `settings.example.json` is a subset, not a drop-in `settings.json`.

## What you get

- Workflow skills that each end at a human checkpoint: `forge` takes a feature from idea to a local commit, `refine` ends in a GitHub issue, `grilling` stress-tests a plan before anything is built.
- Zero-context reviewers: the spec is audited by subagents that see the document and the code it references, never the conversation that produced it.
- Two compression layers, one per command and one per session, so long sessions stay affordable.
- A broad, read-heavy permissions allowlist that denies the common write flags of the tools it allows, so routine investigation rarely prompts. It is a convenience, not a sandbox: see [Permissions](docs/design-notes.md#permissions).
- Standing rules in `CLAUDE.md`, loaded into every session: tooling through `mise`, branch before new work, Conventional Commits, flat one-command-per-line shell, and ask before assuming.

## Why this exists

I wanted an agent that behaves like a careful colleague: it looks facts up, asks me only about real decisions, and never commits or pushes on its own. Every skill here ends at a checkpoint I control, and the agent that wrote a design never grades it. The reasoning is in [the design principles](docs/design-notes.md#design-principles).

## Requirements

- Claude Code 2.1.271 or later, needed for the `omitClaudeMd` support EGM's isolation relies on
- [mise](https://mise.jdx.dev), because `CLAUDE.md` and the agents run every language tool through `mise exec`, and the statusline meter runs through it too
- [gh](https://cli.github.com)
- [rtk](https://github.com/rtk-ai/rtk)
- [headroom](https://github.com/headroomlabs-ai/headroom)
- [serena](https://github.com/oraios/serena), which provides `serena-hooks`
- The [superpowers](https://github.com/obra/superpowers) plugin from the official marketplace, enabled in `settings.example.json`
- The [egm](https://github.com/google/elephant-goldfish-model) plugin, which `settings.example.json` does not enable: `claude plugin marketplace add google/elephant-goldfish-model` then `claude plugin install egm@egm`
- Optional: [OpenSpec](https://github.com/Fission-AI/OpenSpec), per project, pinned with mise
- Optional: [Orca](https://github.com/stablyai/orca), an agentic development environment (ADE) for running Claude Code sessions side by side; see [Orca](#orca)

Step-by-step setup will live in `docs/installation.md` (coming soon).

## How it works

Four diagrams cover the moving parts: what is wired together, how work flows through the commands, what `forge` does internally, and how output is kept small.

### Architecture

```mermaid
flowchart LR
  user["You"] --> alias["claude alias"]
  alias --> wrap["headroom wrap"]
  wrap --> cc["Claude Code"]
  cc --> proxy["headroom proxy"]
  proxy --> api["Anthropic API"]
  cc --> rules["CLAUDE.md + RTK.md"]
  cc --> cfg["settings.json"]
  cc --> skills["skills/"]
  cc --> agents["agents/"]
  cc --> hrtk["rtk hook<br/>PreToolUse Bash"]
  cc --> hser["serena-hooks<br/>SessionStart / SessionEnd<br/>PreToolUse mcp__serena__*"]
  cc --> sl["statusline.sh"]
  sl --> slp["statusline-context.py"]
  sl -.-> orca["Orca pane, optional ADE"]
  cc --> mser["MCP: serena"]
  cc --> mhead["MCP: headroom"]
  cc --> mctx["MCP: context7"]
  cc -.-> mplay["MCP: playwright"]
  cc --> sp["plugin: superpowers"]
  cc --> egm["plugin: egm"]
  egm -->|"personas routed through"| agents
```

You start Claude Code through a `headroom wrap` alias, so every API call passes a local proxy. Claude Code then loads the standing rules, settings, skills and agents from this directory, runs two hooks around its tool calls, and talks to the MCP servers and plugins. The `egm` personas are routed through the tiered `agents/egm-*.md` adapters.

### Command flow

```mermaid
flowchart TD
  grill["grilling or /grill-me"] --> dec["decisions handed to plan mode"]
  dec --> forge["/forge"]
  refine["/refine"] --> stop1["human stop: File it"]
  stop1 --> issue["GitHub issue"]
  issue -->|"/forge #lt;issue#gt;"| forge
  stop1 -->|"File it and forge"| forge
  inv["/investigate"] --> rc["root-cause report"]
  rc -->|"you run /forge"| forge
  rc -->|"or /refine"| refine
  insp["/inspect"] --> standalone["standalone, read-only"]
  forge --> osp{"openspec/ present?"}
  osp -->|"yes"| specos["spec in openspec/changes"]
  osp -->|"no"| specplan["spec in a plan file"]
  specos --> chk1["★ checkpoint 1: approve spec"]
  specplan --> chk1
  chk1 --> chk2["★ checkpoint 2"]
  chk2 -->|"Forge it"| work["worktree, TDD, local gate"]
  chk2 -->|"Forge it and push"| work
  work --> cmt["local commit"]
  cmt -.->|"only after Forge it and push"| push["push + PR"]
```

### Inside `forge`

```mermaid
sequenceDiagram
  participant You
  participant forge
  participant scout as scout (sonnet)
  participant design as design (opus)
  participant impl as implementation-readiness (opus)
  participant cbd as codebase-details (sonnet)
  participant hand as forge-hand (sonnet)
  participant gate as gate-runner (haiku)
  You->>forge: idea
  forge->>scout: map the repo
  scout-->>forge: file:line map
  forge->>forge: write the spec in one pass
  par three zero-context reviewers
    forge->>design: audit the spec
    forge->>impl: audit the spec
    forge->>cbd: audit the spec
  end
  design-->>forge: findings
  impl-->>forge: findings
  cbd-->>forge: findings
  forge->>forge: apply mechanical fixes, escalate the rest
  forge->>You: batched decide questions
  You->>forge: approve spec
  forge->>You: Forge it prompt
  You->>forge: Forge it
  loop per task
    forge->>hand: implement one task
    hand-->>forge: failing test + diff
    forge->>forge: read the diff, re-run the test
  end
  forge->>gate: discover the verification command
  gate-->>forge: the command
  forge->>forge: run the gate
  forge->>forge: one Conventional Commit
  forge-->>You: stop at the local commit
```

### Context economy

```mermaid
flowchart LR
  subgraph cmd["Per command"]
    bash["Bash call"] --> hook["PreToolUse hook"]
    hook --> rtk["rtk"]
    rtk --> cond["condensed output"]
    cond -.->|"unusable? re-run with rtk bypass"| full["full output"]
  end
  subgraph sess["Per session"]
    req["every API request"] --> prox["headroom proxy"]
    prox --> spans["compressed spans marked with a hash"]
    spans --> retr["headroom_retrieve MCP tool"]
  end
```

`rtk` condenses each command's output before the model sees it; `rtk bypass <cmd>` returns the full output when a result is unusable.
`headroom` compresses context in flight for the whole session; `headroom_retrieve` pulls any compressed span back by its hash. See [context economy](docs/design-notes.md#context-economy).

## Commands

| Command | Invocation | What it does | Where it stops |
|---|---|---|---|
| `/forge` | Model-invocable | Idea to committed code in one flow: spec in one pass, zero-context review, TDD. [SKILL.md](skills/forge/SKILL.md), [design notes](docs/design-notes.md#forge) | Spec approval, then the `Forge it` prompt, then a local commit. `Forge it and push` also pushes and opens a PR |
| `/grilling` | Model-invocable | Stress-tests a plan or decision, one open decision at a time, before anything is built. [SKILL.md](skills/grilling/SKILL.md), [design notes](docs/design-notes.md#grilling) | Hands agreed decisions to plan mode; changes nothing until the plan is approved |
| `/grill-me` | Typed only | Wrapper that loads `grilling` and runs its process. [SKILL.md](skills/grill-me/SKILL.md), [design notes](docs/design-notes.md#grill-me) | Same as `grilling`: decisions go to plan mode, nothing changes until approved |
| `/refine` | Model-invocable | Discovery that ends in a GitHub issue grounded in the codebase, ready for `/forge`. [SKILL.md](skills/refine/SKILL.md), [design notes](docs/design-notes.md#refine) | The `File it` prompt. `File it and forge` files the issue and hands it to `/forge` |
| `/inspect` | Typed only | Explains a PR, diff, file or pasted text; judges it or plans a test only on request. [SKILL.md](skills/inspect/SKILL.md), [design notes](docs/design-notes.md#inspect) | After every answer; read-only |
| `/investigate` | Typed only | Pair troubleshooting that gathers evidence until a root cause is confirmed. [SKILL.md](skills/investigate/SKILL.md), [design notes](docs/design-notes.md#investigate) | A root-cause report with a fix direction, no code |
| `/egm:egm-review` | Typed only, from the egm plugin | Deliberate staged review of a design document through EGM's lenses, outside `forge`'s single pass | At each stage checkpoint; writes its reports to the working directory and edits the document only when you approve fixes |
| `/opsx:*` | From OpenSpec, per project | Spec-driven change commands; `forge` drives `/opsx:propose` and `/opsx:apply` in repos that have an `openspec/` root | Owned by OpenSpec; inside `forge`, `/opsx:propose`'s planning boundary coincides with checkpoint 1 |

## MCP servers

| Server | Tier | Purpose | Used by |
|---|---|---|---|
| [serena](https://github.com/oraios/serena) | Core | Symbol-level code navigation | The agent, started and stopped per session by `serena-hooks`; headroom's own code memory is turned off in its favour |
| [headroom](https://github.com/headroomlabs-ai/headroom) | Core | `headroom_retrieve` for compressed spans | The agent, registered by `headroom wrap` |
| [context7](https://github.com/upstash/context7) | Core | Current library docs | The agent, for library lookups |
| [playwright](https://github.com/microsoft/playwright-mcp) | Optional | Browser checks | Nothing tracked here depends on it |

MCP configuration lives in your user-level Claude Code config and is deliberately not tracked.

## Integrations

### OpenSpec

[OpenSpec](https://github.com/Fission-AI/OpenSpec) is worth adopting in your own project repos, pinned per repo with mise. An `openspec/` root routes `forge` to `openspec/changes/<id>/`; otherwise it writes a plan file outside the repo. The agent never runs `openspec init` for you. [`my-blog-v3`](https://github.com/itsmicaio/my-blog-v3) is the worked example, with its [`openspec/specs/`](https://github.com/itsmicaio/my-blog-v3/tree/main/openspec/specs) tree. More in [the workflow notes](docs/design-notes.md#workflow).

```mermaid
flowchart TD
  osp{"openspec/ present?"}
  osp -->|"yes"| chg["openspec/changes/#lt;id#gt;/ with /opsx:*"]
  chg --> br["branch #lt;type#gt;/#lt;id#gt;"]
  osp -->|"no"| plan["~/.claude/plans/#lt;name#gt;.md, never committed"]
```

### EGM

[EGM](https://github.com/google/elephant-goldfish-model) supplies the zero-context reviewers. `agents/` tiers their model and effort while the personas stay upstream. Spawn the bare names such as `egm-design`, never the `egm:`-scoped form, which keeps the untiered cost profile. Run `/egm:egm-review` by hand for the full nine-lens review. See [the roster](docs/design-notes.md#the-roster--agents).

### Serena

[Serena](https://github.com/oraios/serena) is a symbol-level code navigation MCP server. `serena-hooks` starts and stops it per session and auto-approves its own tool calls. See [hooks](docs/design-notes.md#hooks).

### rtk

[rtk](https://github.com/rtk-ai/rtk) condenses each command's output behind the `PreToolUse` hook. `RTK.md` is the contract for reading condensed output; run `rtk bypass <cmd>` when a result is unusable. See [rtk, per command](docs/design-notes.md#rtk--per-command).

### headroom

[headroom](https://github.com/headroomlabs-ai/headroom) wraps Claude Code through an alias in your shell profile: `alias claude="headroom wrap claude"`. The alias passes no model flags, so the `[1m]` model in `settings.json` stays the single source of truth. See [headroom, per session](docs/design-notes.md#headroom--per-session).

### grilling

Adapted from [mattpocock/skills](https://github.com/mattpocock/skills). `/grill-me` is the typed wrapper around `grilling`. See [grilling](docs/design-notes.md#grilling).

### superpowers

[superpowers](https://github.com/obra/superpowers) supplies the method. On: `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `systematic-debugging`, `finishing-a-development-branch`. Off: `brainstorming`, `writing-plans`, `executing-plans`, `subagent-driven-development`, which is narrowed rather than just disabled. See [what's switched off](docs/design-notes.md#whats-switched-off).

### Orca

Optional. [Orca](https://github.com/stablyai/orca) is an agentic development environment that runs a fleet of agent sessions, Claude Code among them. Nothing here needs it: when it is installed, `statusline.sh` also forwards each status-line payload to Orca's hook so its pane can show the session, and without it that step is skipped.

## What's in here

The `.gitignore` is a whitelist: it ignores everything and re-includes only the hand-authored, portable config, so runtime state such as sessions, caches and plugin stores stays out.

| Path | What it is |
|---|---|
| `.gitignore` | The whitelist that keeps runtime state out |
| `agents/` | The nine EGM routing adapters (tiered model and effort, persona stays upstream) plus `scout`, `forge-hand` and `gate-runner` |
| `CLAUDE.md` | Standing rules, loaded into every session |
| `docs/` | Design notes, plus installation and usage guides (coming soon) |
| `LICENSE` | MIT license for the repo |
| `LICENSES/` | Apache-2.0 text for the EGM adapters |
| `README.md` | This page |
| `RTK.md` | Contract for reading condensed command output; imported by `CLAUDE.md` |
| `settings.example.json` | Permissions, hooks, model and UI preferences |
| `skills/` | The workflow skills listed under Commands |
| `statusline.sh` | Statusline entry point; also forwards to [Orca](#orca)'s statusline hook when installed |
| `statusline-context.py` | Context-size meter that turns yellow at 150k and red at 200k tokens, well short of the 1M window |

Deliberately not in this repo:

- MCP server configuration, which lives in `~/.claude.json`, outside this directory, and holds credentials
- Work-specific plugin marketplaces, kept local
- All runtime state: sessions, todos, history, caches, plugin stores

## Documentation

- [docs/design-notes.md](docs/design-notes.md): the reasoning behind the design
- `docs/installation.md`: coming soon
- `docs/usage.md`: coming soon

## License

Released under the [MIT License](LICENSE). Two parts come from elsewhere:

- The nine `agents/egm-*.md` adapters are modified from [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) and remain under the [Apache License 2.0](LICENSES/Apache-2.0.txt).
- `skills/grilling` and `skills/grill-me` are adapted from [mattpocock/skills](https://github.com/mattpocock/skills), MIT License, Copyright (c) 2026 Matt Pocock.
