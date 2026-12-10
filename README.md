<p align="center">
  <img src="logo.png" alt="Anvil Harness logo" width="240">
</p>

# Anvil Harness

A Claude Code harness that researches before it asks, asks before it assumes, and stops before anything it can't undo.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> [!IMPORTANT]
> This repo is a live `~/.claude` directory in daily use, not a template. Cloning it over your own `~/.claude` replaces your Claude Code config, so copy the pieces you want instead, as [Getting started](docs/getting-started.md) walks through, by hand or by pasting the repo into Claude Code. `settings.example.json` is a subset, not a drop-in `settings.json`.

## What you get

- Workflow skills that each end at a human checkpoint: `forge` takes a feature from idea to a local commit, `refine` ends in a GitHub issue, `grilling` stress-tests a plan before anything is built.
- Zero-context reviewers: the spec is audited by subagents that see the document and the code it references, never the conversation that produced it.
- Two compression layers, one per command and one per session, so long sessions stay affordable.
- A broad, read-heavy permissions allowlist that denies the common write flags of the tools it allows, so routine investigation rarely prompts. It is a convenience, not a sandbox: see [Permissions](docs/design-notes.md#permissions).
- Standing rules in `CLAUDE.md`, loaded into every session: tooling through `mise`, branch before new work, Conventional Commits, flat one-command-per-line shell, and ask before assuming.

## Why this exists

I wanted an agent that behaves like a careful colleague: it looks facts up, asks me only about real decisions, and never commits or pushes on its own. Every skill here ends at a checkpoint I control, and the agent that wrote a design never grades it. The reasoning is in [the design principles](docs/design-notes.md#design-principles).

## Command flow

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

Each command, its arguments and where it stops are in [usage](docs/usage.md).

## Documentation

- [Getting started](docs/getting-started.md): install by hand or by pasting the repo into Claude Code
- [Usage](docs/usage.md): typical flows and every command
- [How it works](docs/how-it-works.md): architecture, `forge` internals, context economy, integrations and the file map
- [Design notes](docs/design-notes.md): the reasoning behind the design

## License

Released under the [MIT License](LICENSE). Two parts come from elsewhere:

- The nine `agents/egm-*.md` adapters are modified from [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) and remain under the [Apache License 2.0](LICENSES/Apache-2.0.txt).
- `skills/grilling` and `skills/grill-me` are adapted from [mattpocock/skills](https://github.com/mattpocock/skills), MIT License, Copyright (c) 2026 Matt Pocock.
