# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Each release's `### Upgrading` says what to copy, re-merge or delete, and [Update](docs/getting-started.md#update) walks you through applying it.

## [Unreleased]

### Added

- The `project-setup` skill: a typed-only wizard that turns a project description into a blueprint and hands it to `/forge` to scaffold. See [usage](docs/usage.md#project-setup).

### Changed

- `forge` reads a `/project-setup` blueprint (`~/.claude/plans/project-*.md`) as its input, with no GitHub remote needed.
- The `CLAUDE.md` rule and `forge` now allow `openspec init` when the owner chose it, by asking or by picking it in `/project-setup`. Unprompted proposals stay banned.
- `forge` archives the change when the run's spec is an OpenSpec change and every check in it passes: it ticks `tasks.md`, runs by-hand checks itself when it can, validates, syncs the delta specs and commits the archive separately. When it can't, its last line names `/opsx:archive <id>`.
- `forge` uses an OpenSpec change only for behaviour changes; chores in an OpenSpec repo get a plan file.

### Upgrading

**Ask** before replacing the `openspec init` line in the `## Workflow` section of `~/.claude/CLAUDE.md` with the current one from `~/anvil-harness/CLAUDE.md`. Replace it, do not append.

**Check**: `grep -n 'openspec init' ~/.claude/CLAUDE.md` prints one line, and it says `unprompted`.

## [1.0.0] - 2026-12-16

### Added

- Six skills: `forge`, `refine`, `grilling`, `inspect`, `investigate` and `anvil-help`. Every command is in [usage](docs/usage.md#commands).
- Twelve agents: the nine `egm-*` reviewers, plus `scout`, `forge-hand` and `gate-runner`. Tiers and roles are in [the roster](docs/design-notes.md#the-roster--agents).
- A status line with a context meter and the active skill's stage (`statusline.sh`, `statusline-context.py`).
- `settings.example.json`, a subset of settings to merge, not a drop-in `settings.json`. See [`settings.example.json`](docs/design-notes.md#settingsexamplejson).
- `CLAUDE.md` and `RTK.md`: the standing rules loaded into every session. See [standing rules](docs/design-notes.md#standing-rules--claudemd).
- The docs: [getting started](docs/getting-started.md), [usage](docs/usage.md), [how it works](docs/how-it-works.md), [feedback](docs/feedback.md) and [design notes](docs/design-notes.md).

### Upgrading

This applies only to installs made before 1.0.0, where `git -C ~/anvil-harness describe --tags --abbrev=0` finds no tag. `cp -R` never deletes, so an old `~/.claude` still has the old skills next to the new ones, and both can trigger.

| Old skill directory | Now | Commit |
| --- | --- | --- |
| `skills/fuza-forge` | `forge` | `1a8bcad` |
| `skills/fuza-inspect` | `inspect` | `1a8bcad` |
| `skills/fuza-drill` | `investigate` | `1a8bcad` |
| `skills/create-issue` | `refine` | `716203e` |
| `skills/review-pr` | `inspect` | `1966c8c` |
| `skills/grill-me` | removed | `086e5f1` |

The `/grill-me` and `/grilling` slash commands are gone too (`086e5f1`). `grilling` is now model-invoked only, so say "grill me on this plan".

**Ask** before deleting each old directory that exists in `~/.claude/skills`. First show its `SKILL.md` `name` and `description`, so the user can tell an Anvil copy from a skill of their own with the same name. Keep it unless the user says delete. To delete: `rm -r ~/.claude/skills/<name>`.

**Check**: `ls ~/.claude/skills` shows none of the old names the user chose to delete.

**Ask** before replacing the `## Workflow` section of `~/.claude/CLAUDE.md`, including `### Skill ownership`, with the current one from `~/anvil-harness/CLAUDE.md`. It routed to `fuza-forge` until `1a8bcad`. Replace it, do not append: [install step 5](docs/getting-started.md#5-merge-claudemd-and-rtkmd) appends, which would leave the stale section beside the new one.

**Check**: `grep -n 'fuza-' ~/.claude/CLAUDE.md` prints nothing.

Re-merge `statusLine` (`6836a4c`), `model` (`617d865`) and `env` (`27fe565`) from `settings.example.json` through [install step 4](docs/getting-started.md#4-merge-settingsexamplejson), with its Asks.

[Unreleased]: https://github.com/itsmicaio/anvil-harness/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/itsmicaio/anvil-harness/releases/tag/v1.0.0
