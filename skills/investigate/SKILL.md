---
name: investigate
description: Pair-troubleshoot a bug or symptom with the user until a root cause is confirmed — gathers every fact it can reach itself (code, git history, logs, read-only MCP sources, the existing repro), asks the user one question at a time only for what it cannot reach, keeps a visible ledger of Facts, Hypotheses and Eliminated, and ends with a root-cause report, not a fix. Typed only (`/investigate <bug or symptom>`). Do NOT use for planning or writing the fix (that's forge), for an autonomous debug-and-fix pass with no pairing (that's systematic-debugging), for stress-testing a plan (that's grilling), or for filing the bug (that's refine).
disable-model-invocation: true
---

# Investigate

Investigate a problem with the user as a pair until the cause is proven, not just plausible. You do the legwork, ask only what you cannot find out, and say why you are asking. The run ends at a root-cause report and a human checkpoint. You never write the fix.

How this differs from its neighbours:
- `superpowers:systematic-debugging` is the method this skill loads. It debugs and fixes on its own; this skill pairs with the user and stops at the report.
- `grilling` stress-tests a plan. This skill interrogates a failure, and its questions are evidence requests, not decisions.
- `forge` plans and writes the fix. This skill hands it the report.
- `refine` turns the fix into an issue for a later `/forge`. This skill can feed it the report.

## Core rules

These hold for the entire session:

- **One question per turn.** Never stack questions. Let the answer reshape the hypotheses, then pick the next move.
- **Check before you ask.** Anything you can read, run or query yourself, you do. The user's attention goes only to their environment, what they saw, what changed, and what only they can run.
- **Every question names its hypothesis** and says what each possible answer would mean. A question you cannot justify that way is not worth asking.
- **Verify claims.** For load-bearing user claims, ask "how do you know?" or check them. "Nothing changed" gets tested against `git log`. Surface contradictions before moving on.
- **Stop at the root cause.** Never edit toward a fix, never write one. The deliverable is the report in stage E.
- Shell is flat: one command per line, no `$(...)`, no loops, no variable assignments. Language tools run through `mise exec --`.

## Hard constraints

Read-only by default.

**No consent needed:**
- Reading code.
- Read-only git commands.
- Running the repo's existing test or repro for the failing case, but only when it is local and hermetic: no network, no database, no env-pointed hosts, no snapshot-update flags.
- Calling MCP tools whose name and description are clearly get, list, search or query.

**Consent each time:**
- A diagnostic edit: a log line, or a probe script kept in the session scratchpad.
- A state-changing command.
- Any MCP tool that is ambiguous or that writes.
- Browser interaction beyond navigate-and-read.

**Undoing diagnostic edits:**
- Record each one in the ledger as a Fact the moment it is made.
- Undo it with the exact reverse Edit, or by deleting your own probe file. Never `git checkout`, `git restore`, `git stash` or `git reset`: they would take the user's uncommitted work with them.
- The undo runs on every exit path, including "stop" and abandoning the investigation. The report lists what was reverted.

**Commands handed to the user** follow the same line. They are read-only by default. A state-changing one is labelled with its blast radius and asked as its own request.

**Never:** commit, push, deploy, write the fix, or change anything in a shared or production environment. Read-only queries under the no-consent list are fine.

**Precedence over `systematic-debugging`.** These constraints and the stop-at-report rule override every instruction in that method to edit, instrument, implement or move to a fix. In particular:
- Phase 1's boundary instrumentation;
- Phase 3's smallest change and its "Yes → Phase 4";
- Phase 4 entirely;
- the "No Root Cause" handling.

Its compound-shell examples yield to the flat one-command-per-line rule above.

## Stages

Stages are lettered so they never collide with `systematic-debugging`'s Phase 1–4.

Print the marker alone on the first line of its own message, before any tool call in that message, and only when the stage changes: `▸ investigate` at stage A, and `▸ investigate · done` opening the message with the root-cause report or a stop. No per-stage markers.

### A. Frame and load the method

Load `superpowers:systematic-debugging` and use it for the method, with the precedence rule above. Restate the argument as:

- **Expected**, **Actual**, **Where**, **Since when**, **How often**

Mark each field known or missing. Missing fields become candidate questions; do not ask them yet. If no argument was given, ask the user for the problem in chat. That is the only question allowed before the first ledger is printed.

### B. Gather before asking

- Read the full error text or stack trace.
- Locate the code paths involved.
- Run `git log` and `git diff` on the suspects and on recent changes.
- Use `ToolSearch` to find MCP sources matching the system (logs, error trackers, observability, a browser for UI repro) and query them within the no-consent list. Do not assume a fixed set; what is connected varies by session. If nothing matches, carry on without one.
- Run the existing repro when the no-consent list allows it.

### C. Open the ledger

Print the ledger before the first question. It lives in the conversation only; write nothing to disk.

```markdown
## Ledger

**Facts**
- F1 [src/queue.ts:88] retry count is read from `opts.retries`, default 0
- F2 [git log -n 5 -- src/queue.ts] last change 3 days ago, "drop legacy retry shim"
- F3 [user said] failures began "last week"
- F4 [diagnostic edit] added log line at src/queue.ts:91, revert with the exact reverse Edit

**Hypotheses** (ranked; ties broken by the cheaper test)
- H1 The retry shim removal left callers on the default of 0. Predicts: jobs from callers without `retries` fail once, never retry.
- H2 The broker times out under load. Predicts: failures cluster at peak hours, retried or not.

**Eliminated**
- (none yet)
```

- Tag every Fact with its source: a `file:line`, a command, an MCP tool, or "user said".
- Quote a minimal excerpt and point to where the data lives (file, query, trace ID). Do not paste raw payloads, and never paste PII or secrets.
- Print what changed after every move, and the full ledger every few moves or on request.
- Every ledger update repeats the diagnostic edits still awaiting revert, so the latest message always carries the list even after the conversation compacts.

### D. Pair loop

One move per turn. Pick the cheapest check that discriminates between the leading hypotheses. If you can run it, run it. If only the user can (their environment, production access, the UI, hardware, their memory of what changed), ask.

Questions have a required shape: they name the hypothesis they test and what each answer would mean. A fork with 2–4 possible answers goes through `AskUserQuestion`, always with a "Don't know / can't check" option. Mark no option as recommended: anchoring a factual answer corrupts the evidence.

```text
question: Which retry config do the failing jobs use? Tests H1 (shim removal left callers on the default).
options:
  - Passes `retries` explicitly: H1 weakens, since the default would not apply
  - Omits `retries`: H1 strengthens, since these callers now get the default of 0
  - Don't know / can't check: ranking unchanged; I look for another check that separates H1
```

A request to run or observe something goes in chat, not `AskUserQuestion`. Give a flat, copy-pasteable command and say what to look for:

```text
Run this and tell me whether the first line shows a retry attempt (H1 predicts none):
mise exec -- node scripts/replay.js --job 4812
```

After every answer, update the ledger, re-rank, and sweep for contradictions with earlier Facts. A hypothesis moves to Eliminated only when a result contradicts a prediction it stated. Being unnecessary to explain the Facts does not eliminate it.

**Step back.** After every third elimination, re-verify each user-sourced Fact against something you can check, and print what changed. Only then form a new hypothesis.

**"You drive"** means keep going with your own checks and ask the user nothing more. **"Stop"** ends the run: revert every diagnostic edit, then print the report, capped at *probable* unless the confirmation rule is already met.

### E. Confirm, report, stop

A cause is **confirmed** only when both hold:
- It explains every Fact in the ledger. A Fact you flag as unexplained, or a gap in the causal chain, blocks *confirmed*.
- A discriminating check, stated before it ran, came out as predicted, and at least one surviving rival predicted a different result. That rival moves to Eliminated.

Anything less is reported as *probable*, together with the check that would confirm it.

Revert all diagnostic edits first, then print the report and stop:

```markdown
## Root-cause report

**Root cause:** one sentence.
**Causal chain:** trigger -> ... -> symptom, each link with `file:line`.
**Confirming evidence:** the check, its stated prediction, and the result.
**Eliminated:** one line per hypothesis, with what killed it.
**Confidence:** confirmed, or probable plus the check that would confirm.
**Fix direction:** one or two sentences, no code.
**Reverted diagnostic edits:** each edit and how it was undone, or "none".

**Next steps**
- Plan the fix with `/forge`, using this report as its input.
- If the fix should wait, turn it into an issue with `/refine`, handing over the report with secrets and PII redacted.
```

Then stop. Do not start the fix, commit, or invoke the next step yourself.

## Notes

- **A plausible story is not a cause.** If every Fact fits but no discriminating check ran, the honest label is *probable*.
- **Cheap discriminating checks beat thorough ones.** Prefer the one observation that separates two hypotheses over a broad sweep.
- **Do not interrogate for its own sake.** If you can answer it yourself, the question was a failure of stage B.
