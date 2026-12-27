# How it works

How the harness is wired together: the architecture, the `forge` internals, how output is kept small, the MCP servers and integrations, and a map of the files. The reasoning behind each piece is in the [design notes](design-notes.md). Back to the [README](../README.md).

Three diagrams cover the moving parts: what is wired together, what `forge` does internally, and how output is kept small.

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
  opt OpenSpec change
    forge->>forge: /opsx:archive, archive commit
  end
  forge-->>You: stop at the last local commit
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
`headroom` compresses context in flight for the whole session; `headroom_retrieve` pulls any compressed span back by its hash. See [context economy](design-notes.md#context-economy).

## MCP servers

| Server | Tier | Purpose | Used by |
|---|---|---|---|
| [serena](https://github.com/oraios/serena) | Core | Symbol-level code navigation | The agent, started and stopped per session by `serena-hooks`; headroom's own code memory is turned off in its favour |
| [headroom](https://github.com/headroomlabs-ai/headroom) | Core | `headroom_retrieve` for compressed spans | The agent, registered by `headroom wrap` |
| [context7](https://github.com/upstash/context7) | Core | Current library docs | The agent, for library lookups |
| [playwright](https://github.com/microsoft/playwright-mcp) | Optional | Browser checks | forge, for by-hand spec checks, when installed |

MCP configuration lives in your user-level Claude Code config and is deliberately not tracked.

## Integrations

### OpenSpec

[OpenSpec](https://github.com/Fission-AI/OpenSpec) is worth adopting in your own project repos, pinned per repo with mise. In a repo with an `openspec/` root, a task that changes behaviour a user or caller can observe gets an OpenSpec change; chores, refactors, docs and fixes that restore specified behaviour get a plan file. Without an `openspec/` root, `forge` always writes a plan file outside the repo. In an OpenSpec repo it then archives the change in its own commit once every check in the spec passes, or ends on `Next: /opsx:archive <id>`. The agent runs `openspec init` only when you choose it: by asking, or in `/project-setup`. [`my-blog-v3`](https://github.com/itsmicaio/my-blog-v3) is the worked example, with its [`openspec/specs/`](https://github.com/itsmicaio/my-blog-v3/tree/main/openspec/specs) tree. More in [the workflow notes](design-notes.md#workflow).

```mermaid
flowchart TD
  osp{"openspec/ present?"}
  osp -->|"yes, behaviour change"| chg["openspec/changes/#lt;id#gt;/ with /opsx:*"]
  chg --> br["branch #lt;type#gt;/#lt;id#gt;"]
  br --> arc["/opsx:archive #lt;id#gt;, own commit"]
  osp -->|"no"| plan["~/.claude/plans/#lt;name#gt;.md, never committed"]
  osp -->|"yes, a chore"| plan
```

### EGM

[EGM](https://github.com/google/elephant-goldfish-model) supplies the zero-context reviewers. `agents/` tiers their model and effort while the personas stay upstream. Spawn the bare names such as `egm-design`, never the `egm:`-scoped form, which keeps the untiered cost profile. Run `/egm:egm-review` by hand for the full nine-lens review. See [the roster](design-notes.md#the-roster--agents).

### Serena

[Serena](https://github.com/oraios/serena) is a symbol-level code navigation MCP server. `serena-hooks` starts and stops it per session and auto-approves its own tool calls. See [hooks](design-notes.md#hooks).

### rtk

[rtk](https://github.com/rtk-ai/rtk) condenses each command's output behind the `PreToolUse` hook. `RTK.md` is the contract for reading condensed output; run `rtk bypass <cmd>` when a result is unusable. See [rtk, per command](design-notes.md#rtk--per-command).

### headroom

[headroom](https://github.com/headroomlabs-ai/headroom) wraps Claude Code through an alias in your shell profile: `alias claude="headroom wrap claude"`. The alias passes no model flags, so the `[1m]` model in `settings.json` stays the single source of truth. See [headroom, per session](design-notes.md#headroom--per-session).

### grilling

Adapted from [mattpocock/skills](https://github.com/mattpocock/skills). It has no slash command; ask in plain words, such as "grill me on this plan". See [grilling](design-notes.md#grilling).

### superpowers

[superpowers](https://github.com/obra/superpowers) supplies the method. On: `test-driven-development`, `using-git-worktrees`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `systematic-debugging`, `finishing-a-development-branch`. Off: `brainstorming`, `writing-plans`, `executing-plans`, `subagent-driven-development`, which is narrowed rather than just disabled. See [what's switched off](design-notes.md#whats-switched-off).

### Orca

Optional. [Orca](https://github.com/stablyai/orca) is an agentic development environment that runs a fleet of agent sessions, Claude Code among them. Nothing here needs it: when it is installed, `statusline.sh` also forwards each status-line payload to Orca's hook so its pane can show the session, and without it that step is skipped.

## What's in here

The `.gitignore` is a whitelist: it ignores everything and re-includes only the hand-authored, portable config, so runtime state such as sessions, caches and plugin stores stays out.

| Path | What it is |
|---|---|
| `.gitignore` | The whitelist that keeps runtime state out |
| `agents/` | The nine EGM routing adapters (tiered model and effort, persona stays upstream) plus `scout`, `forge-hand` and `gate-runner` |
| `CHANGELOG.md` | Release notes and per-release upgrade steps |
| `CLAUDE.md` | Standing rules, loaded into every session |
| `docs/` | Design notes and the getting started, usage and how-it-works guides, plus the [feedback](feedback.md) catalogue |
| `LICENSE` | MIT license for the repo |
| `LICENSES/` | Apache-2.0 text for the EGM adapters |
| `README.md` | The landing page |
| `RTK.md` | Contract for reading condensed command output; imported by `CLAUDE.md` |
| `settings.example.json` | Permissions, hooks, `env`, model and UI preferences |
| `skills/` | The workflow skills, documented in [usage](usage.md) |
| `statusline.sh` | Statusline entry point; also forwards to [Orca](#orca)'s statusline hook when installed |
| `statusline-context.py` | Context-size meter that turns yellow at 150k and red at 200k tokens, well short of the 1M window; also shows the active skill and stage |

Deliberately not in this repo:

- MCP server configuration, which lives in `~/.claude.json`, outside this directory, and holds credentials
- Work-specific plugin marketplaces, kept local
- All runtime state: sessions, todos, history, caches, plugin stores
