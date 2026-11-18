# Runbook

## 1. Pick the harness

```
ls openspec/
```

Present → **project harness**. Absent → **personal harness**.

Confirm with `openspec list --json` and read `root`. A `null` root, or the CLI erroring because mise doesn't pin `openspec` here, means personal harness. Never run `openspec init`, and never let a command create a root as a side effect.

## 2. Pick the tier

Default **Standard**. "ff this" → Trivial. "grill this" → Consequential.

Escalate to Consequential **and ask first** when the change touches schema or migration, public API or contract, auth or permissions, money or billing, cross-repo or shared specs, or anything hard to unwind.

## 3. Personal harness — any repo

| Trivial | Standard | Consequential |
|---|---|---|
| Just do it. | 1. plan mode → `~/.claude/plans/<name>.md`<br>2. `/egm:egm-review <plan> Step: uninterrupted — no additional context files`<br>3. `/egm:egm-resolve`<br>4. approve `ExitPlanMode`<br>5. build | 1. `grilling`<br>2. plan mode → plan file<br>3. `/egm:egm-review <plan> Step: interactive — no additional context files`<br>4. `/egm:egm-resolve`<br>5. approve `ExitPlanMode`<br>6. build |

**Always pass `Step` and the context clause.** Omitting `Step` triggers the preset-selection gate; omitting context triggers the reading-list prompt. Both are questions you answer the same way every time, and both disappear when the command carries them. Claude's hand-off must be the full command with the plan path written out.

Build means: worktree → TDD → verification → code review.

### Where the gate sits relative to `ExitPlanMode`

The gate runs **inside plan mode, before approval**. Claude cannot start it — EGM skills set `disable-model-invocation`, so the command only fires when you type it. Claude's job is to write the plan file, then stop and hand you the command.

If Claude calls `ExitPlanMode` before the gate has run, **decline it** and type the review command instead. Approving ends plan mode and starts the build, and the gate is then reviewing a design that is already being implemented.

`egm-resolve` edits the plan file in place, which plan mode allows — the plan file is the one file it permits. Once the findings are folded in, let Claude call `ExitPlanMode` and approve.

## 4. Project harness — `openspec/` present

```
/opsx:explore                            think it through, clarify requirements
/opsx:propose                            create the change and every artifact
/egm:egm-review openspec/changes/<id>/   the gate
/egm:egm-resolve                         defend or fold each finding
/opsx:update                             fold the outcomes back into the artifacts
/opsx:apply                              implement, driven by TDD
openspec validate                        check against schema
/opsx:archive                            answer "Sync now"
```

Consequential adds `/egm:egm-brainstorm` and `grilling` before `/opsx:propose`, and runs the gate at Preset 0.

## 5. The EGM gate

| | Standard | Consequential |
|---|---|---|
| Preset | 1 — uninterrupted | 0 — interactive, all rubrics |
| Stages | 5, 6, 7, 9 — all four spawned in one message | 5 → 6 → 7 → 8 → 9, sequential |
| Invocations | ~10 | 22–46 |
| Round-trips | 1 | 5, plus a loop at stages 7 and 9 |
| Questions | 0 | 5 checkpoints + a gate per loop round |
| Lenses | drop `egm-inventive-catalyst` from stage 5, `egm-style` from stage 9, and stage 8 outright | full roster |
| Task text | include `Tier: standard` | no `Tier:` line |

**Why stage 8 goes at Standard.** It exists to re-check altitude after earlier stages changed the document. Preset 1 applies no fixes, so it re-reads the text stage 5 already read — and with the catalyst dropped, it is the same lens on the same bytes. At Preset 0 the document has been edited by `egm-resolve` before stage 8 runs, so there it earns its place.

**Why the stages can run at once.** The 5 → 6 → 7 → 8 → 9 dependency is a dependency on the document changing between stages. Uninterrupted, it never changes, and once stage 8 is dropped no remaining stage reads another's report. They are four independent reads of one frozen file.

**Always spawn bare agent names.** `egm-design` is the tiered local definition; `egm:egm-design` is the plugin's original, still on the inherited model at `xhigh`. Both are registered and nothing warns you which one ran.

Artifacts land in `.egm/`. They are never committed — only `egm-resolve`'s outcomes reach tracked files.

## 6. Commands that actually exist

| Command | Does |
|---|---|
| `/opsx:explore` | Think through ideas, investigate, clarify requirements |
| `/opsx:propose` | Create a change and generate all artifacts in one step |
| `/opsx:update` | Revise existing planning artifacts and keep them coherent |
| `/opsx:apply` | Implement tasks from a change |
| `/opsx:archive` | Archive a completed change; prompts to sync first |
| `/opsx:sync` | Sync delta specs to main specs, standalone |
| `openspec validate` | Validate changes and specs |
| `openspec list` · `show` · `doctor` · `context` | Inspect state |

`/opsx:*` are per-project, installed into `.claude/commands/opsx/` by the OpenSpec CLI — they do not exist in `~/.claude`. There is **no** `ff-change` and **no** `verify-change`; `openspec validate` is the verification step.

## 7. Gotchas

- `/opsx:archive` runs `/opsx:sync` inline before moving the change. Do not run sync after archive.
- EGM skills set `disable-model-invocation`. Type `/egm:<name>`; they are unreachable through the `Skill` tool.
- **`egm-review-loop` is not a faster `egm-review`.** It converges only on *two consecutive clean rounds* (cap 5) and takes a human turn per round, so even a clean document costs two full rounds plus a confirm-config question and a resolve gate each time. Preset 1 never invokes it; Preset 0 invokes it at stages 7 and 9, which is where the 22–46 invocations come from. Use it standalone only when sharpening a document you expect to need several passes.
- `/opsx:apply` and `/opsx:update` are marked Experimental upstream.
- The Standard/Consequential split is ceremony, not a different artifact command — both use `/opsx:propose`.
