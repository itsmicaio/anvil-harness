# Getting started

How to install the harness into your own `~/.claude` without overwriting what is already there. The steps are the same whether you follow them yourself or hand them to Claude Code. Back to the [README](../README.md).

## Install with an agent

Open Claude Code in any directory and paste:

```text
Install the Anvil Harness from https://github.com/itsmicaio/anvil-harness by following docs/getting-started.md. Run each step's Do and Check in order. Stop at every Ask and wait for my answer.
```

The agent clones the repo, reads this page and works through the steps below. Each step has up to three parts:

- **Do**: the commands to run.
- **Check**: how to prove the step worked. If a check fails, stop and report it rather than moving on.
- **Ask**: where the agent stops and waits for you. Nothing in your `~/.claude` is overwritten, merged or adopted without your answer.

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
- Optional: [Orca](https://github.com/stablyai/orca), an agentic development environment (ADE) for running Claude Code sessions side by side; see [Orca](how-it-works.md#orca)

## Steps

### 1. Check the tools

**Do**

```sh
claude --version
command -v mise
command -v gh
command -v rtk
command -v headroom
command -v serena-hooks
ls -l ~/.local/bin/mise ~/.local/bin/serena-hooks
mise exec -- python3 --version
```

**Check**

- `claude --version` reports 2.1.271 or later.
- Every `command -v` prints a path.
- Both `~/.local/bin` paths exist. The hooks in `settings.example.json` call `$HOME/.local/bin/serena-hooks`, and `statusline.sh` calls `$HOME/.local/bin/mise`. If yours live elsewhere, change those paths after steps 3 and 4.
- `mise exec -- python3` prints a version, since the status line runs through it.

**Ask** before installing anything. For each missing tool, show its link from [Requirements](#requirements) and ask whether to install it. Each tool's own page is the install reference, not this guide.

### 2. Install the plugins

**Do**

```sh
claude plugin install superpowers@claude-plugins-official
claude plugin marketplace add google/elephant-goldfish-model
claude plugin install egm@egm
```

**Check**

```sh
claude plugin list
```

Both `superpowers` and `egm` are listed.

### 3. Clone and copy the pieces

Clone anywhere outside `~/.claude`. Never clone over it: this repo is a live `~/.claude` and would replace your config.

**Do**

```sh
git clone https://github.com/itsmicaio/anvil-harness.git ~/anvil-harness
ls ~/.claude/skills ~/.claude/agents
ls ~/.claude/statusline.sh ~/.claude/statusline-context.py ~/.claude/RTK.md
```

**Ask** before copying over anything that already exists. The repo brings seven skills (`forge`, `grilling`, `refine`, `inspect`, `investigate`, `project-setup`, `anvil-help`) and twelve agents (nine `egm-*`, plus `scout`, `forge-hand` and `gate-runner`). If any of those names, or `statusline.sh`, `statusline-context.py` or `RTK.md`, is already in `~/.claude`, ask whether to overwrite, keep yours, or skip it.

Then copy:

```sh
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/LICENSES
cp -R ~/anvil-harness/skills/. ~/.claude/skills/
cp -R ~/anvil-harness/agents/. ~/.claude/agents/
cp -R ~/anvil-harness/LICENSES/. ~/.claude/LICENSES/
cp ~/anvil-harness/statusline.sh ~/.claude/
cp ~/anvil-harness/statusline-context.py ~/.claude/
cp ~/anvil-harness/RTK.md ~/.claude/
```

`LICENSES/` carries the Apache-2.0 text the `egm-*` adapters are under. `README.md`, `LICENSE`, `docs/` and `.gitignore` stay in the clone. `settings.example.json` and `CLAUDE.md` are merged in steps 4 and 5, not copied. The [file map](how-it-works.md#whats-in-here) says what each piece is. To update later, follow [Update](#update).

**Check**: `ls ~/.claude/skills` shows the seven skills, and `ls ~/.claude/agents` shows the twelve agents.

### 4. Merge `settings.example.json`

`settings.example.json` is a subset, not a drop-in `settings.json`. Merge it key by key and never replace your file wholesale.

**Do**: back up first. If `~/.claude/settings.json` doesn't exist, merge into an empty `{}` instead.

```sh
cp ~/.claude/settings.json ~/.claude/settings.json.bak
```

| Key | Lines | What it does | How to merge |
|---|---|---|---|
| `permissions` | 6–91 | 59 allow and 21 deny patterns, so routine read-only commands run without a prompt | Append to your `allow` and `deny` arrays, skipping duplicates |
| `hooks` | 117–160 | `rtk hook claude` on `PreToolUse` Bash; `serena-hooks` on `SessionStart`, `SessionEnd` and `PreToolUse` `mcp__serena__*` | Append each entry to the matching event array; keep your existing hooks |
| `statusLine` | 92–96 | The context-size meter and the active skill and stage segment, through `statusline.sh` | Add it if you have none; otherwise ask |
| `env` | 97–99 | Enables Claude Code's task checklist tools in every session on any model, not just `forge`; Opus 5.5 ships them off | Add to your `env` object |
| `enabledPlugins` | 114–116 | Enables `superpowers` | Add the entry. `egm` is not listed here; step 2 installs it |
| `attribution` | 2–5 | Drops the Claude co-author footer from commits and PRs | Personal preference |
| `model`, `effortLevel`, `modelSettings` | 100–109 | Opus 5.5 on the 1M-token window at `xhigh` effort | Personal and cost-bearing. The `[1m]` suffix is what unlocks the 1M window |
| `tui`, `theme`, `inputNeededNotifEnabled`, `agentPushNotifEnabled` | 110–113 | Fullscreen UI, theme and notifications | Personal preference |

**Ask** before merging `permissions` and `hooks`. The allowlist is broad by design: it also auto-approves `mise exec:*`, `curl:*` and several git and docker verbs that change state. It is a convenience, not a sandbox; read [Permissions](design-notes.md#permissions) first.

**Ask** which personal choices to adopt: `attribution`, the model and effort keys, and the UI keys.

**Check**: the merged file is valid JSON.

```sh
mise exec -- python3 -m json.tool ~/.claude/settings.json
```

### 5. Merge `CLAUDE.md` and `RTK.md`

`RTK.md` was copied in step 3. `CLAUDE.md` mixes rules the harness depends on with the author's own preferences, so merge it section by section into your `~/.claude/CLAUDE.md`, creating the file if it doesn't exist.

The harness depends on three parts:

- `## Tooling`: language tools run through `mise exec`. The agents, hooks and status line assume it.
- `## Workflow`, including `### Skill ownership`: routes substantive work through `forge`, and switches off superpowers' `brainstorming`, `writing-plans`, `executing-plans` and `subagent-driven-development`, which would otherwise compete with `grilling` and `forge`.
- The `@RTK.md` line: imports the contract for reading condensed command output.

The rest is preference. `## Shell Commands` (flat, one command per line) is what lets the permissions allowlist auto-approve commands. `## Working Style` routes consequential work through `grilling` first. `## Code Comments`, `## Branching`, `## Commits` and `## GitHub` are house style. The rules are written in the first person, as in "commit or push only when I ask", so reword what you keep.

**Do**: append the three required parts to `~/.claude/CLAUDE.md`.

**Ask** which of the other sections to adopt.

**Check**

```sh
grep -n '## Tooling' ~/.claude/CLAUDE.md
grep -n '## Workflow' ~/.claude/CLAUDE.md
grep -n '@RTK.md' ~/.claude/CLAUDE.md
```

Each prints a line.

### 6. Route Claude Code through headroom

`headroom wrap` starts a local proxy that compresses context for the whole session and registers the `headroom_retrieve` MCP tool. The alias passes no model flags, so the `model` key in `settings.json` stays the single source of truth.

**Ask** before editing a shell profile.

**Do**: add the alias to `~/.zshrc`, or your shell's equivalent:

```sh
alias claude="headroom wrap claude"
```

Optionally, turn off headroom's telemetry, update checks and code memory in `~/.zshenv`. Code memory is off because Serena already provides code intelligence:

```sh
export HEADROOM_BEACON=off
export DO_NOT_TRACK=1
export HEADROOM_UPDATE_CHECK=off
export HEADROOM_CODE_MEMORY=none
```

**Check**: in a new terminal, `alias claude` prints the alias.

### 7. Register the MCP servers

MCP configuration lives in `~/.claude.json`, outside `~/.claude/`, and is deliberately not tracked because it holds credentials. The [MCP servers](how-it-works.md#mcp-servers) table says what each server is for.

- **headroom**: nothing to do; the first `headroom wrap` run registers it.
- **serena**: register it following [its own instructions](https://github.com/oraios/serena). The `serena-hooks` entries from step 4 then start and stop it each session.
- **context7**: register it following [its own instructions](https://github.com/upstash/context7).
- **playwright**: optional; nothing here depends on it.

**Ask** before registering each server, since some take an API key.

**Check**

```sh
claude mcp list
```

serena and context7 are listed, and headroom too once you have started Claude Code through the alias.

### 8. Verify

Start a fresh session with `claude`.

**Check**

- `/agents` lists `scout`, `forge-hand`, `gate-runner` and the nine `egm-*` adapters.
- `/context` reports a 1M-token window. If it shows 200k, the `[1m]` suffix in `model` is not being honoured; see [headroom, per session](design-notes.md#headroom--per-session).
- The status line shows the context meter.
- While a harness skill such as `/refine` runs, the status line shows `refine · <stage>` before the context meter.
- Typing `/` offers `/forge`, `/refine`, `/inspect`, `/investigate`, `/project-setup` and `/anvil-help`.

## Update

How to move an existing install to the latest release. The steps are the same whether you follow them yourself or hand them to Claude Code. Each release's changes and upgrade notes are in the [changelog](../CHANGELOG.md).

Open Claude Code in any directory and paste:

```text
Update the Anvil Harness in ~/anvil-harness by following the Update section of docs/getting-started.md. Run each step's Do and Check in order. Stop at every Ask and wait for my answer.
```

### 1. Find the installed version

Read this before moving the clone.

**Do**

```sh
git -C ~/anvil-harness describe --tags --abbrev=0
```

**Check**: it prints a tag such as `v1.0.0`. Note it. Exit 128 with "No names found" means a pre-1.0 install: apply every changelog entry. That is not a failed Check. If `~/anvil-harness` is missing, clone it again with the `git clone` line from [install step 3](#3-clone-and-copy-the-pieces) and treat the install as pre-1.0.

### 2. Move the clone to the latest release

Never update to `main`'s head, and never apply `[Unreleased]`.

**Do**

```sh
git -C ~/anvil-harness fetch --tags
git -C ~/anvil-harness tag --list 'v*' --sort=-v:refname
git -C ~/anvil-harness checkout <tag>
```

Use the first tag the list prints as `<tag>`.

**Check**: `git -C ~/anvil-harness describe --tags` prints that tag.

### 3. Apply the upgrade notes

**Do**: read the entries in `~/anvil-harness/CHANGELOG.md` newer than the version from step 1, oldest first, and follow each entry's `### Upgrading`.

**Ask** before every deletion or replacement an entry lists. Send every re-merge through [install step 4](#4-merge-settingsexamplejson) and [install step 5](#5-merge-claudemd-and-rtkmd), with their Asks.

### 4. Copy the new files

**Do**: list what differs from the clone.

```sh
diff -rq ~/anvil-harness/skills ~/.claude/skills
diff -rq ~/anvil-harness/agents ~/.claude/agents
diff -q ~/anvil-harness/statusline.sh ~/.claude/statusline.sh
diff -q ~/anvil-harness/statusline-context.py ~/.claude/statusline-context.py
diff -q ~/anvil-harness/RTK.md ~/.claude/RTK.md
```

`Only in ~/.claude/...` lines are your own files; `cp` leaves them alone.

**Ask** once whether to overwrite the files that differ.

Then repeat only the `cp` block from [install step 3](#3-clone-and-copy-the-pieces), not the clone.

### 5. Check the update

**Check**: run the checks in [install step 8](#8-verify), plus each applied entry's Upgrading checks.

Next: [Usage](usage.md), for what to type once it is installed.
