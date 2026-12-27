<p align="center">
  <img src="logo.png" alt="Anvil Harness logo" width="240">
</p>

# Anvil Harness

A Claude Code harness that researches before it asks, asks before it assumes, and stops before anything it can't undo.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A harness is everything Claude Code loads from `~/.claude`: the skills, agents, hooks and standing rules that decide how it works. Anvil turns that into a careful colleague. It looks facts up instead of asking you, puts only real decisions in front of you, has its specs audited by reviewers that never saw the conversation, and never commits or pushes on its own.

## Why Anvil

- **Two checkpoints, then a local commit.** Every workflow ends at a human stop: `forge` takes an idea to a local commit (archiving its OpenSpec change, when it has one), `refine` ends in a GitHub issue, `grilling` stress-tests a plan before anything is built. Nothing is pushed unless you ask.
- **The writer never grades its own work.** Specs are audited by subagents that see the document and the code it references, never the conversation that produced it.
- **Assumptions are marked, not buried.** The agent drafts first, marks every guess `⚠ decide`, then asks them all in one batched round, each with its recommendation.
- **Long sessions stay affordable.** Two compression layers, one per command and one per session, plus cheaper models for mechanical work. See [Token economy](#token-economy).
- **Fewer prompts, firm habits.** A broad, read-heavy permissions allowlist denies the common write flags of the tools it allows, so routine investigation rarely prompts. It is a convenience, not a sandbox: see [Permissions](docs/design-notes.md#permissions). Standing rules in `CLAUDE.md` load into every session: tooling through `mise`, branch before new work, Conventional Commits, flat one-command-per-line shell, and ask before assuming.

The reasoning behind each one is in [the design principles](docs/design-notes.md#design-principles).

## Grilling + EGM + superpowers

Each of these tools ships a complete opinion about how software gets built, and left alone they overlap badly: superpowers even brings its own brainstorming and planning. Anvil gives each one a single job, switches off the parts that collide, and lets `forge` conduct.

| Tool | Job | What it brings | More |
|---|---|---|---|
| `grilling` | **Decides** | Stress-tests a plan before anything is built: the riskiest assumption first, then each open decision one at a time, each with a recommended answer | [grilling](docs/design-notes.md#grilling) |
| [EGM](https://github.com/google/elephant-goldfish-model) | **Reviews** | Zero-context reviewer personas that audit the spec without the conversation behind it, tiered so judgment runs on Opus and mechanics on cheaper models | [the roster](docs/design-notes.md#the-roster--agents) |
| [superpowers](https://github.com/obra/superpowers) | **Executes** | The method: test-driven development, git worktrees, systematic debugging and verification before completion | [what's switched off](docs/design-notes.md#whats-switched-off) |

`forge` runs them as one flow: grilling's decisions carry in, EGM audits the spec in a single pass, and superpowers builds it test first, with exactly two checkpoints where you decide.

```mermaid
flowchart LR
  idea["your idea"] --> spec["spec with<br/>⚠ decide marks"]
  grill["grilling"] -.->|"optional"| spec
  spec --> review["EGM<br/>zero-context review"]
  review --> approve["★ approve spec"]
  approve --> go["★ Forge it"]
  go --> tdd["superpowers TDD<br/>in a worktree"]
  tdd --> gate["local gate"]
  gate --> commit["local commit"]
```

The review is a single pass on purpose. The staged gate it replaced once grew a plan from 119 to 282 lines over 48 findings, mostly catching its own repairs, so the rigor moved into tests, which either pass or fail. More in [the workflow notes](docs/design-notes.md#workflow) and [inside `forge`](docs/how-it-works.md#inside-forge).

## OpenSpec, per project

[OpenSpec](https://github.com/Fission-AI/OpenSpec) is optional and per project, pinned with mise in the repos that use it. In a repo with an `openspec/` root, a task that changes behaviour a user or caller can observe gets an OpenSpec change; chores, refactors, docs and fixes that restore specified behaviour get a plan file. For an OpenSpec change, `forge` drives the project's `/opsx:*` commands, from propose to archive. Everywhere else it writes a throwaway plan file in `~/.claude/plans/`, outside the repo, and the harness runs `openspec init` only when you choose it: by asking, or in `/project-setup`. [`my-blog-v3`](https://github.com/itsmicaio/my-blog-v3/tree/main/openspec/specs) is a worked example; the routing is in [how it works](docs/how-it-works.md#openspec).

## Token economy

Long sessions are where agents get expensive. Five tools keep tokens and cost down, each at a different altitude:

| Tool | Altitude | What it does |
|---|---|---|
| [rtk](https://github.com/rtk-ai/rtk) | Per command | A `PreToolUse` hook condenses each Bash command's output before the model sees it. `rtk bypass <cmd>` returns the full output when a result is unusable |
| [headroom](https://github.com/headroomlabs-ai/headroom) | Per session | A local proxy compresses context in flight on every API request. `headroom_retrieve` pulls any compressed span back by its hash |
| [Serena](https://github.com/oraios/serena) | Per lookup | Symbol-level code navigation over MCP. headroom's own code memory is turned off in its favour, so a session carries one code memory, not two |
| Model tiering | Per agent | Judgment stays expensive, mechanics get cheap: design reviewers run on Opus; `scout`, `forge-hand` and the lighter lenses on Sonnet; `gate-runner` on Haiku |
| Context meter | Per glance | The status line warns `compact soon` at 150k tokens and `COMPACT` at 200k, well short of the 1M window, and also names the active skill's stage |

The mechanics are in [context economy](docs/how-it-works.md#context-economy), and the per-agent tiers in [the roster](docs/design-notes.md#the-roster--agents).

## Commands

Four commands cover most days, and each one stops where you decide.

| Command | What it does | Try | Where it stops |
|---|---|---|---|
| `/forge` | Idea to committed code in one flow: spec in one pass, zero-context review, TDD | `/forge add a dark-mode toggle to the settings page` | Spec approval, then the `Forge it` prompt, then a local commit. `Forge it and push` also pushes and opens a PR. In an OpenSpec repo it then archives the change in its own commit once every check in the spec passes, or ends on `Next: /opsx:archive <id>` |
| `/inspect` | Explains a PR, diff, file or pasted text; judges it or plans a test only on request | `/inspect #128` | After every answer; read-only |
| `/investigate` | Pair troubleshooting that gathers evidence until a root cause is confirmed | `/investigate checkout returns 500 after the payment webhook retries` | A root-cause report with a fix direction, no code |
| `/refine` | Discovery that ends in a GitHub issue grounded in the codebase, ready for `/forge` | `/refine users can't reset their password from the mobile app` | The `File it` prompt. `File it and forge` files the issue and hands it to `/forge`; `Forge without filing` hands `/forge` the local draft instead |

Also on hand: `grilling` ("grill me on this plan") to stress-test a design first, `/project-setup` to plan a new project before `/forge` scaffolds it, `/egm:egm-review` for a deliberate full review, and OpenSpec's `/opsx:*`. Type `/anvil-help` for the list in a session; every command is in [usage](docs/usage.md#commands).

## Get started

> [!IMPORTANT]
> This repo is a live `~/.claude` directory in daily use, not a template. Cloning it over your own `~/.claude` replaces your Claude Code config, so copy the pieces you want instead, as [Getting started](docs/getting-started.md) walks through, by hand or by pasting the repo into Claude Code. `settings.example.json` is a subset, not a drop-in `settings.json`.

Paste this into Claude Code:

```text
Install the Anvil Harness from https://github.com/itsmicaio/anvil-harness by following docs/getting-started.md. Run each step's Do and Check in order. Stop at every Ask and wait for my answer.
```

You'll need Claude Code 2.1.271 or later, mise, gh, rtk, headroom, Serena, and the superpowers and egm plugins. The full list and every step are in [getting started](docs/getting-started.md#requirements).

Already installed? [Update](docs/getting-started.md#update) moves you to the latest release, and the [changelog](CHANGELOG.md) says what changed.

## Documentation

- [Getting started](docs/getting-started.md): install by hand or by pasting the repo into Claude Code
- [Usage](docs/usage.md): typical flows and every command
- [How it works](docs/how-it-works.md): architecture, `forge` internals, context economy, integrations and the file map
- [Feedback](docs/feedback.md): how Claude Code surfaces progress, and what the harness uses
- [Design notes](docs/design-notes.md): the reasoning behind the design
- [Changelog](CHANGELOG.md): what changed in each release and how to upgrade

## License

Released under the [MIT License](LICENSE). Two parts come from elsewhere:

- The nine `agents/egm-*.md` adapters are modified from [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) and remain under the [Apache License 2.0](LICENSES/Apache-2.0.txt).
- `skills/grilling` is adapted from [mattpocock/skills](https://github.com/mattpocock/skills), MIT License, Copyright (c) 2026 Matt Pocock.
