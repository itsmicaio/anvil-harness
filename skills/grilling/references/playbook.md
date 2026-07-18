# Grilling playbook — attack vectors

Pull from this catalog when a session is non-trivial. Each is a lens for turning a vague plan into a concrete, risk-ranked decision. You don't run all of them every time — pick the ones that bite for the work at hand.

## Framing the target
- **Right-problem check.** Is this solving the actual problem, or a proxy for it? What's the underlying need, and does the proposed work serve it?
- **Riskiest-assumption test.** Of everything being assumed, which single one, if false, breaks the most? Grill that first.

## Breaking a proposed approach
- **Steelman, then break.** State the strongest version of the approach, then find the input, scale, or state that defeats *that* version.
- **"What would make this wrong?"** Name the concrete conditions under which the choice is a mistake. Are any of them plausible here?
- **Reversibility / blast-radius test.** If this is wrong, how do we find out, how fast, and how expensive is the unwind? One-way doors get more scrutiny than two-way doors.
- **"Figure it out as I go" hunt.** Find every place the plan hand-waves a hard part to later. Force each into an explicit decision or an explicit, owned deferral.

## Stress dimensions
- **Scale & load** — behavior at 10x/100x data, users, or request rate.
- **Failure modes** — partial failure, retries, timeouts, idempotency, what happens when a dependency is down.
- **Concurrency & ordering** — races, double-submits, out-of-order events.
- **Security & privacy** — trust boundaries, authz, input validation, secrets, data exposure.
- **Cost & performance** — the expensive path, N+1s, unbounded growth.
- **Migration & rollout** — backfill, backward compatibility, feature-flagging, rollback.
- **Observability** — how do we know it's working, and how do we debug it when it isn't.

## Consistency
- **Contradiction sweep.** Does this decision conflict with one already made? Surface it and reconcile before moving on.
- **Second-order effects.** What does this decision force elsewhere — other teams, other systems, future changes?

## Guardrails against over-grilling
- **YAGNI / over-engineering check.** Is a decision being agonized over that's cheaply reversible or genuinely low-stakes? Recommend the simple default and move on.
- **Stop condition.** When the load-bearing branches are resolved, stop and synthesize. Exhaustiveness is not the goal; a defensible plan is.
