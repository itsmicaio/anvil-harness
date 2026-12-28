# Usage

How to drive the harness day to day: which command fits which job, what to type, and what each one asks of you before it acts. Where this page and a `skills/*/SKILL.md` disagree, the skill wins. Back to the [README](../README.md).

## Typical flows

The diagram below shows how the commands hand work to each other.

```mermaid
flowchart TD
  grill["grilling"] --> dec["decisions handed to plan mode"]
  dec --> forge["/forge"]
  refine["/refine"] --> stop1["human stop: File it"]
  stop1 --> issue["GitHub issue"]
  issue -->|"/forge #lt;issue#gt;"| forge
  stop1 -->|"File it and forge"| forge
  stop1 -->|"Forge without filing"| forge
  inv["/investigate"] --> rc["root-cause report"]
  rc -->|"you run /forge"| forge
  rc -->|"or /refine"| refine
  insp["/inspect"] --> standalone["standalone, read-only"]
  ps["/project-setup"] --> stop0["human stop: Scaffold it"]
  stop0 -->|"forge on the blueprint"| forge
  forge --> osp{"openspec/ present?"}
  osp -->|"yes, behaviour change"| specos["spec in openspec/changes"]
  osp -->|"no"| specplan["spec in a plan file"]
  osp -->|"yes, a chore"| specplan
  specos --> chk1["★ checkpoint 1: approve spec"]
  specplan --> chk1
  chk1 --> chk2["★ checkpoint 2"]
  chk2 -->|"Forge it"| work["worktree, TDD, local gate"]
  chk2 -->|"Forge it and push"| work
  work --> cmt["local commit"]
  cmt -.->|"only after Forge it and push"| push["push + PR"]
  cmt -->|"OpenSpec change"| arc["archive commit"]
  arc -.->|"only after Forge it and push"| push
```

Four paths cover most days.

### Build something

Describe the change, or type it as a command:

```text
/forge add a dark-mode toggle to the settings page
```

`forge` drafts a spec, has it reviewed, asks you about the assumptions it made, and waits for `Forge it` before writing code. If the design is still a set of open questions, ask to be grilled first ("grill me on this design"); its decisions carry into `forge` and are not asked again.

### Park it as an issue

When the work should wait, or someone else will build it:

```text
/refine users can't reset their password from the mobile app
```

`refine` files a GitHub issue after you pick `File it`. Later, `/forge #57` starts from that issue without redoing the discovery. `File it and forge` does both in one go. `Forge without filing` skips the issue and starts `/forge` on the local draft, keeping your answers.

### Debug a bug

```text
/investigate checkout returns 500 after the payment webhook retries
```

`investigate` gathers evidence and asks you only what it can't reach, until a root cause is confirmed. It ends with a report and a fix direction, never code. Hand the report to `/forge` to fix it now, or to `/refine` to park it.

### Understand a PR or a diff

```text
/inspect #128
```

`inspect` explains what the change does and why, in plain language. Then type `hate it` for the strongest case against it, or `how to test` for a by-hand test plan.

## Commands

| Command | Invocation | What it does | Where it stops |
|---|---|---|---|
| `/forge` | Model-invocable | Idea to committed code in one flow: spec in one pass, zero-context review, TDD. [SKILL.md](../skills/forge/SKILL.md), [design notes](design-notes.md#forge) | Spec approval, then the `Forge it` prompt, then a local commit. `Forge it and push` also pushes and opens a PR. In an OpenSpec repo it then archives the change in its own commit once every check in the spec passes, or ends on `Next: /opsx:archive <id>`. |
| `/refine` | Model-invocable | Discovery that ends in a GitHub issue grounded in the codebase, ready for `/forge`. [SKILL.md](../skills/refine/SKILL.md), [design notes](design-notes.md#refine) | The `File it` prompt. `File it and forge` files the issue and hands it to `/forge`; `Forge without filing` hands `/forge` the local draft instead |
| `/inspect` | Typed only | Explains a PR, diff, file or pasted text; judges it or plans a test only on request. [SKILL.md](../skills/inspect/SKILL.md), [design notes](design-notes.md#inspect) | After every answer; read-only |
| `/investigate` | Typed only | Pair troubleshooting that gathers evidence until a root cause is confirmed. [SKILL.md](../skills/investigate/SKILL.md), [design notes](design-notes.md#investigate) | A root-cause report with a fix direction, no code |
| `/project-setup` | Typed only | Turns a project description into a blueprint, one stage at a time, for `/forge` to scaffold. [SKILL.md](../skills/project-setup/SKILL.md), [design notes](design-notes.md#project-setup) | The `Scaffold it` prompt; nothing is written outside `~/.claude/plans/` before it |
| `/anvil-help` | Typed only | Prints a one-screen list of the harness's commands. [SKILL.md](../skills/anvil-help/SKILL.md) | After printing; read-only |
| `/egm:egm-review` | Typed only, from the egm plugin | Deliberate staged review of a design document through EGM's lenses, outside `forge`'s single pass | At each stage checkpoint; writes its reports to the working directory and edits the document only when you approve fixes |
| `/opsx:*` | From OpenSpec, per project | Spec-driven change commands; `forge` drives `/opsx:propose`, `/opsx:apply` and `/opsx:archive` for an OpenSpec change, in repos that have an `openspec/` root | Owned by OpenSpec; inside `forge`, `/opsx:propose`'s planning boundary coincides with checkpoint 1 |

Model-invocable commands also fire from plain requests such as "let's build X" or "open an issue for Y". Typed-only commands run only when you type them.

### `/forge`

```text
/forge <idea>
/forge #42
/forge https://github.com/<owner>/<repo>/issues/42
```

An issue can be given as `#n`, a URL or `owner/repo#n`, and a `refine` draft path is read the same way. A `/project-setup` blueprint is read the same way too, and needs no GitHub remote. Its decided items become constraints in the spec, and its open questions become `⚠ decide` markers. In a repo with an `openspec/` root, a task that changes behaviour a user or caller can observe gets an OpenSpec change; chores, refactors, docs and fixes that restore specified behaviour get a plan file. Everywhere else it goes to `~/.claude/plans/<name>.md`. When the tree has uncommitted changes, the work happens in a worktree under `.claude/worktrees/<id>`, so your tree stays untouched.

It stops at spec approval, then at the `Forge it` prompt, then at a local commit. In an OpenSpec repo it then archives the change in its own commit once every check in the spec passes, or ends on `Next: /opsx:archive <id>`. See [At a checkpoint](#at-a-checkpoint).

### `grilling`

Ask in plain words: "grill me on this plan", "stress-test this", "poke holes in it", "what am I missing". It also starts on its own before consequential, hard-to-reverse work. It names the riskiest assumption first, then asks one decision at a time, each with a recommended answer. It changes nothing; the agreed decisions go to plan mode. It has no slash command.

### `/refine`

```text
/refine <idea or problem>
/refine #57
```

With an existing issue, it rewrites the body in place and keeps the original in a `<details>` block. It stops at a prompt: `File it` / `File it and forge` / `Forge without filing` / `Not yet` for a new issue, the first, second and last for an existing one. It touches GitHub only after `File it` or `File it and forge`; `Forge without filing` hands the draft path to `/forge` instead. After `File it` it prints `Next: /forge <url>`.

### `/inspect`

```text
/inspect #128
/inspect <PR URL, git range, file, directory or pasted text>
/inspect
```

With no argument, it inspects the current branch. After the explanation, a message that is exactly `hate it` or `how to test` runs that mode on the same target:

- `hate it` returns at most five grounded objections, with paste-ready PR comments.
- `how to test` returns a by-hand reproduction: setup, seed data, steps and clean up.

It is read-only apart from a `gh pr checkout` you confirm first.

### `/investigate`

```text
/investigate <bug or symptom>
```

With no argument, it asks what the problem is. It keeps a visible Facts / Hypotheses / Eliminated ledger and asks one question per turn. It ends at a root-cause report with no code, and any diagnostic edit needs your consent first.

### `/project-setup`

```text
/project-setup <description>
```

It drafts a blueprint at `~/.claude/plans/project-<slug>.md`, then asks about each stage in turn: apps, stack, organization and infra. The organization stage asks whether to adopt OpenSpec, unless your description already says; on yes, `/forge` installs it as the scaffold's first item. If the target folder holds only files your description names, such as a brand PDF, `Scaffold it` also moves them out (to a sibling `<slug>-inputs/` by default) before `git init`. It stops at a `Scaffold it` / `Not yet` prompt; on `Scaffold it` it runs `git init` on the target with an empty initial commit, then either starts `/forge` in the session when the current directory was empty, or prints `Next: cd <target> && claude "/forge <blueprint path>"`.

### `/anvil-help`

```text
/anvil-help
```

Prints every harness command with a one-line explanation and a link back to this page. It reads no files and runs nothing.

### `/egm:egm-review`

```text
/egm:egm-review <design document>
```

From the egm plugin, not this repo. Use it when you deliberately want a document hammered through EGM's full staged review, which is heavier than `forge`'s single pass.

### `/opsx:*`

```text
/opsx:propose
/opsx:apply
/opsx:archive
```

From [OpenSpec](https://github.com/Fission-AI/OpenSpec), in repos that pin it. You rarely type these yourself: for an OpenSpec change, `forge` drives `/opsx:propose` for the spec, `/opsx:apply` for the tasks and `/opsx:archive` to close the change.

## At a checkpoint

Every command that acts stops first and asks through a prompt, not through prose.

- **`⚠ decide` questions.** `forge` and `refine` write the draft first and mark each assumption with `⚠ decide`. Then they ask about those markers in one batched round, each with the recommended option first. Answer the questions; you never edit the file. Pick "Other" to give your own answer.
- **The `Forge it` prompt.** The options are `Forge it`, `Forge it and push` and `Not yet`, and none is marked recommended. Typing "yes" doesn't count; it asks the prompt again. `Not yet` ends the turn and keeps the spec.
- **After `Forge it`.** `forge` runs to a green local gate without asking again. It stops only for a gate failure the spec doesn't resolve, a hard blocker such as missing credentials or an irreversible action, or scope the spec never described. It ends at a local commit. Push and PR happen only with `Forge it and push` or a separate request. In an OpenSpec repo it then archives the change in its own commit once every check in the spec passes, or ends on `Next: /opsx:archive <id>`.

## Reading condensed output

Two layers keep sessions affordable, and both can be undone. See [Context economy](how-it-works.md#context-economy).

- **`rtk`** condenses each Bash command's output. Treat it as the complete result. When a result is unusable (empty when output was expected, contradicting its exit code, or garbled), re-run it as `rtk bypass <cmd>`.
- **`headroom`** compresses context in flight and marks each compressed span with a hash. The `headroom_retrieve` MCP tool returns the original.
- **The 1M window.** Run `/context` in a fresh session to confirm it. If the model setting stops being honoured, the window drops to 200k without warning.
