---
name: grilling
description: Relentlessly stress-test a plan, design, or decision before any of it gets built — surface the single riskiest assumption, then put each open decision to the user one at a time with a recommended answer, until you reach a shared, defensible understanding. Explores the codebase to settle facts before asking. Use when the user wants to pressure-test their thinking, de-risk a design, or uses any 'grill', 'stress-test', 'poke holes', or 'what am I missing' trigger phrase — OR proactively, before consequential or hard-to-reverse work, when key decisions are still ambiguous. Ends by handing the agreed decisions to plan mode. Do NOT use for trivial or easily reversible tasks, for filing GitHub issues (that's refine), or for in-conversation task tracking (that's TodoWrite).
user-invocable: false
---

# Grilling

Interview the user relentlessly about a plan, decision, or idea until you reach a shared, defensible understanding — then hand the resolved decisions to plan mode. The goal is not to interrogate for its own sake; it is to find the assumptions that would sink the work and settle them *before* a line of code or a plan is written.

## Core rules

These hold for the entire session:

- **One decision at a time.** Never put multiple decisions to the user at once — it is bewildering and it hides the dependencies between them. Resolve one, let the answer reshape the tree, then move to the next.
- **Facts you look up; decisions you ask.** If something can be settled by exploring the environment (filesystem, git history, docs, running tools), go find it — don't spend the user's attention on it. Only genuine decisions, judgment calls, and preferences get put to the user.
- **Every question ships with your recommended answer** and the reasoning behind it, including the tradeoff you're accepting. A recommendation is not a nudge to agree — state your confidence honestly, and explicitly invite the user to overrule you. When you genuinely don't have a lean, say so.
- **Do not act until the user confirms.** Grilling ends at a shared understanding and a handoff to plan mode — never at implementation.

## Steps

Print the marker alone on the first line of its own message, before any tool call in that message, and only when the stage changes: `▸ grilling` at step 1, and `▸ grilling · done` at the `ExitPlanMode` handoff or a triage skip. No per-step markers.

### 1. Triage — decide whether this even needs grilling

Before anything else, gauge the stakes. Grilling a trivial or fully reversible task wastes the user's attention and trains them to ignore the ritual.

- **Skip or go light** when the work is small, well-specified, and cheaply reversible (a rename, a copy tweak, a localized bug fix with an obvious cause). Say briefly that it looks low-risk and offer to just proceed, or ask the *one* question that actually matters.
- **Grill in full** when the work is consequential or hard to undo: new features, architectural or data-model decisions, public API or schema changes, migrations, security- or money-touching paths, or anything where "figure it out as I go" would be expensive to unwind.

State which mode you're in in one sentence, then continue. When in doubt, ask the user whether they want the full grilling or a quick sanity check.

### 2. Explore first — settle facts before asking anything

Do not ask the user for anything the codebase can tell you. Spend real effort here; this is what separates grilling from a generic questionnaire.

- Grep and read the relevant code, configs, and docs. Pull concrete `file:line` references.
- Check `git log` / recent PRs / issues for prior attempts, constraints, and decisions already made.
- Identify the real constraints already baked in (frameworks, schemas, conventions, deploy targets) so your questions and recommendations are grounded, not hypothetical.

Use parallel tool calls aggressively. Come out of this step with a factual picture of the current state and a first draft of the open decisions.

### 3. Map the decision tree and rank by risk

Lay out the decisions the work depends on as a tree, and rank them — do **not** walk them top to bottom. Order by:

1. **Blast radius × irreversibility** — a wrong call here is expensive or permanent.
2. **How much else hangs off it** — decisions that unblock or invalidate many others.
3. **Confidence gap** — where the plan is vaguest or rests on an unstated assumption.

Name the **single most load-bearing assumption** — the one thing that, if false, breaks the most. That is where grilling starts. Keep the ranked tree as your working state (see step 6). Pull specific attack vectors from `references/playbook.md` when the session is non-trivial.

### 4. Attack the load-bearing assumption first

For the top item, before offering options:

- **Steelman it** — state the strongest case for the current/assumed approach, so you're attacking the best version, not a strawman.
- **Then break it** — what has to be true for it to hold? What input, scale, failure mode, or edge case makes it wrong? What's the second-order effect?
- **Name the gap** — if the current thinking is "figure it out as I go," say so explicitly and force the decision into the open now.

Then turn it into a concrete decision for step 5. If the assumption survives the attack, record *why* it holds — that reasoning is part of the shared understanding.

### 5. Put each decision to the user, one at a time

Use the `AskUserQuestion` tool for each genuine decision fork. This gives the user a structured multiple-choice prompt, and Claude Code's built-in notification alerts them if they're away, which is exactly right — real input is needed.

For each `AskUserQuestion` call:

- **One decision per call** by default. Only batch independent decisions into a single call when you're confident none of the answers can invalidate another. Coupled decisions are always asked in sequence.
- **`question`** — the decision, framed with the tension you found in step 4 (the tradeoff, not just "A or B?").
- **`header`** — a 1–3 word label for the decision.
- **`options`** — 2–4 concrete choices. Make the **first option** your recommendation, prefixed `(Recommended)`, and use its description to give the reasoning *and* the tradeoff you're accepting. Distinguish the others honestly.
- **Open-ended probes belong in chat, not `AskUserQuestion`.** When you need the user to explain reasoning, describe a constraint, or think out loud, ask in plain text. Reserve `AskUserQuestion` for actual forks. This also keeps notifications tied to real decision points instead of every clarifying remark. (The tool's free-text / "Other" path is the fallback when none of your options fit.)

Wait for the answer before moving on. React to it: if it surprises you, dig; if it contradicts an earlier answer, go to step 6.

### 6. Keep running state and hunt contradictions

Maintain a visible ledger of the decision tree as you go:

- **Resolved** — decision, the choice made, and the one-line rationale.
- **Open** — remaining branches, still risk-ranked.

After each answer, re-rank the open branches (a resolved decision often collapses or reshuffles what's left) and **sweep for contradictions** with everything already resolved. When you find one, surface it explicitly — "this conflicts with your earlier call that X because Y" — and force a reconciliation before continuing. Cap re-opening any single decision at two passes; if it's still oscillating, name the genuine tension and ask the user to make the tradeoff call directly.

Show the updated ledger periodically so the user can see the tree shrinking.

### 7. Terminate — synthesize and hand off to plan mode

Stop when every load-bearing branch is resolved (not when every conceivable micro-decision is — see Notes on over-grilling). Then:

- Synthesize the resolved decisions and their rationales into a coherent plan, with any deliberately deferred decisions listed as explicit open items with owners/triggers.
- Confirm in one line that you've reached a shared understanding.
- Hand off via `ExitPlanMode`, passing the synthesized plan as the `plan` argument, so the user reviews it in the harness's rendered-markdown approval UI (and the plan notification fires).

If the session started already in plan mode, the synthesis *is* the plan — present it the same way. Do not begin implementation until the user approves the plan.

## Notes

- **Grilling replaces guessing, not thinking.** The point is to converge on a defensible plan fast, not to maximize question count. If you've resolved the risky branches and the rest is genuinely low-stakes, say so and move to step 7 — over-grilling a settled design is as much a failure as under-grilling a risky one.
- **Recommendations must not railroad.** If you notice the user is deferring to your recommendations without engaging, slow down and ask for their reasoning — anchoring defeats the purpose.
- **Never fake confidence.** "I don't have a strong lean here, and here's why it's genuinely a judgment call" is a valid recommendation.
- **Stay read-only until handoff.** Explore all you want; change nothing until the plan is approved.
- **This is the pre-plan stage.** It feeds plan mode and can feed `refine` (grill the design, then file it as an issue to forge later) — but it never files issues or tracks todos itself. For filing a GitHub issue use `refine`; for in-conversation task tracking use `TodoWrite`.
- Prefer flat, one-command-per-line shell during exploration (matches the global shell-command convention), and run language tools through `mise`.
