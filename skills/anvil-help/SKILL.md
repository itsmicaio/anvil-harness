---
name: anvil-help
description: Prints a one-screen table of the Anvil Harness commands, each with a one-line explanation, and a link to the full usage guide. Typed only (`/anvil-help`). Do NOT use for Claude Code's built-in commands (that's `/help`) or to run any of the listed commands.
disable-model-invocation: true
---

# Anvil help

Print the block below exactly as written, as rendered Markdown, and nothing else: no preamble, no tool calls, no follow-up question. Ignore any argument.

**Anvil commands**

| Command | What it's for |
|---|---|
| `/forge <idea or #issue>` | Idea to committed code: spec, zero-context review, TDD. Stops at spec approval, the `Forge it` prompt, then a local commit, plus an archive commit in OpenSpec repos |
| `/refine <idea or #issue>` | Discovery that ends in a GitHub issue, ready for `/forge` |
| `/investigate <symptom>` | Pair debugging until a root cause is confirmed; a report, never a fix |
| `/inspect [PR, diff, file]` | Explain a change in plain language; then type `hate it` or `how to test` |
| `/project-setup <description>` | New-project wizard: apps, stack, organization, infra; ends at a blueprint for `/forge` |
| `/anvil-help` | This list |

`forge` and `refine` also start from plain requests ("let's build X", "open an issue for Y"); the others run only when typed.

Full guide: https://github.com/itsmicaio/anvil-harness/blob/main/docs/usage.md
