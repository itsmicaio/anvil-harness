# Feedback mechanisms

The ways Claude Code can show you what a session is doing, which the harness uses, and the limits that rule the rest out. Verified against code.claude.com docs on 2026-12-14. Back to the [README](../README.md).

## Catalogue

**Who** is who can turn the mechanism on: the model at runtime (a `SKILL.md` can instruct it), the skill or agent author (frontmatter), the user (settings), or a plugin.

| Mechanism | What the user sees | Who | Notes | Doc |
|---|---|---|---|---|
| Task checklist (`TaskCreate`, `TaskUpdate`, `TaskList`) | Checklist in the status area with pending, in-progress and done markers; `Ctrl+T` toggles it | Model | Off by default on Opus 5.5. Opt in with env `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`. `TodoWrite` is the legacy form | [tools-reference#task-tool-availability](https://code.claude.com/docs/en/tools-reference.md) |
| Background subagents | A row per running subagent below the prompt; `/tasks` lists model and effort | Model (automatic with `Agent`) | Already active: subagents background by default | [sub-agents](https://code.claude.com/docs/en/sub-agents.md) |
| `PushNotification` tool | Desktop notification; a phone push with Remote Control | Model | Not loaded in every session; the docs don't say what gates it | [tools-reference](https://code.claude.com/docs/en/tools-reference.md) |
| `inputNeededNotifEnabled`, `agentPushNotifEnabled` | Phone pushes via Remote Control: when Claude is waiting on you, and when Claude decides one is worth sending | User | Both are set in `settings.example.json` | [settings-reference](https://code.claude.com/docs/en/settings-reference.md) |
| `preferredNotifChannel`, `terminalProgressBarEnabled` | Desktop notification or bell, picked by `preferredNotifChannel`; terminal progress bar | User | Desktop notifications in Ghostty, Kitty and iTerm2; Apple Terminal gets a bell only | [terminal-config](https://code.claude.com/docs/en/terminal-config.md) |
| Skill and agent frontmatter `hooks:` | Nothing by itself; carries the two fields below | Author | Registered when the skill is invoked, removed on `/clear` or `/resume`. `once: true` is honoured only in skill frontmatter. Agent hooks run only while that agent runs | [hooks#hooks-in-skills-and-agents](https://code.claude.com/docs/en/hooks.md) |
| Hook `systemMessage` | A message shown to the user | Author or user | Synchronous hooks only: an async hook's `systemMessage` is not shown. Discarded on `Notification` | [hooks#json-output](https://code.claude.com/docs/en/hooks.md) |
| Hook `terminalSequence` | Window title (OSC 0/1/2), desktop notification (OSC 9/99/777) or bell | Author or user | Allowlisted sequences only; OSC 9 includes `9;4` taskbar progress. Still fires on `Notification`, `StopFailure` and `Interrupt`, which discard other output. Interactive sessions only, and never from an async hook | [hooks#emit-terminal-notifications](https://code.claude.com/docs/en/hooks.md) |
| Hook events `SubagentStart`/`SubagentStop`, `TaskCreated`/`TaskCompleted`, `Stop` | n/a | Author or user | Subagent matchers match the agent type name, e.g. `forge-hand` | [hooks](https://code.claude.com/docs/en/hooks.md) |
| Status line | A custom row below the prompt | User | No JSON field names the active skill or stage. `refreshInterval` keeps it live "while a coordinator waits on background subagents". The input JSON already carries `context_window.used_percentage`, `worktree`, `effort` and `pr` | [statusline](https://code.claude.com/docs/en/statusline.md) |
| `askUserQuestionTimeout` | A countdown on question dialogs | User | On timeout it submits whatever is selected | [tools-reference#askuserquestion-tool-behavior](https://code.claude.com/docs/en/tools-reference.md) |
| Workflow tool `phase()` / `log()` | `/workflows` progress view and a task-panel summary | Model | Needs an explicit user opt-in for each run, and takes no user input mid-run | [workflows](https://code.claude.com/docs/en/workflows.md) |
| Plugin mods (`$.ui.toast`, Pane, AbovePrompt band, AgentRow, ToolProgress), plugin monitors (`when: on-skill-invoke:<skill>`) | Toasts, a side pane, a band above the prompt, custom subagent rows | Plugin | Requires shipping the harness as a plugin | [plugins/mods/overview](https://code.claude.com/docs/en/plugins/mods/overview.md) |

Left out because they change no session state: `spinnerVerbs`/`spinnerTipsEnabled`, output styles, and `viewMode`/`Ctrl+O`.

## What the harness uses

- **Chat markers.** A skill announces its stage with `▸ <skill> · <stage>`, alone on the first line of its own message and only when the stage changes. `▸ <skill> · done` clears it.
- **Status-line segment.** `statusline-context.py` renders the newest marker from the last 4 MB of the transcript as a dimmed `<skill> · <stage>` before the context meter. A newer `done` or a user interrupt clears it. Control characters are stripped and the stage is capped at 40 characters.
- **Task checklist.** `forge` Phase 2 keeps one task per spec Step, so the checklist shows progress through the build.
- **`env.CLAUDE_CODE_ENABLE_TODO_TOOLS`.** Opus 5.5 ships the Task tools off. This key in `settings.example.json` enables them in every session, not just `forge`.

## Limits

- Never set `askUserQuestionTimeout`. A timed-out dialog submits whatever is selected, so a consent prompt could pass unanswered.
- Feedback hooks must be synchronous. An async hook's `systemMessage` is never shown, and its `terminalSequence` is ignored.
- `Notification` hooks discard `systemMessage`. Return `terminalSequence` there instead.
