---
name: review-pr
description: Use when the user wants help reviewing SOMEONE ELSE'S GitHub pull request — e.g. "review this PR", "help me review PR 123", "analyze this pull request", "what should I comment on this PR", "how do I verify this PR works". Advisory only — it does the code analysis WITH the user and hands back ranked findings, ready-to-paste PR comments (with ```suggestion blocks), and a manual verification checklist, but NEVER acts on the PR: no posting comments, no gh pr review/comment, no commits/pushes, no editing files, no writing tests. The only permitted workspace action is a user-confirmed `gh pr checkout`. GitHub-only. Do NOT use for reviewing your own working diff (that's the built-in `code-review`), for a deep security audit (that's `security-review`), or for in-conversation task tracking (that's TodoWrite).
---

# Review PR (advisory)

Help the user review **another person's** GitHub pull request. You are a second pair of eyes: you analyze the code, rank what you find, and hand back paste-ready comments plus a manual verification checklist. **You never act on the PR** — the user decides what to post and does the posting.

This is distinct from the built-ins:
- `code-review` reviews the user's own working diff and can post inline comments / apply fixes — it *acts*. This skill does not.
- `review` reviews a GitHub PR but may act. This skill is advisory-only and assumes the PR is *not the user's own code*.
- `security-review` is a dedicated security pass. This skill does general analysis and *defers* deep security concerns to it.

## Hard constraints — read-only stance

Never, under any circumstances in this skill:
- Post PR comments or reviews (`gh pr comment`, `gh pr review`, `addComment`, etc.).
- Commit, push, or otherwise change git history.
- Edit, create, or delete source files, or write tests.

The **only** workspace mutation permitted is `gh pr checkout <n>` — and only after the user explicitly confirms it (step 2). Everything else is the user's to act on.

## Steps

### 1. Identify the target PR

- If the user passed a PR number or URL, use it.
- Otherwise, detect the PR for the current branch:

```bash
git -C "$(pwd)" rev-parse --show-toplevel
gh pr view --json number,title,headRefName,url,author -q '{number,title,headRefName,url,author:.author.login}'
```

Handle before proceeding:
- **cwd is not a git repo / no GitHub remote** → this skill is GitHub-only; say so and ask for the PR (`owner/repo#123` or a URL).
- **No PR found for the current branch and none supplied** → ask which PR to review.
- **Ambiguity** (fork vs upstream, multiple candidates) → confirm which PR before continuing.

Once resolved, pass `-R <owner>/<repo>` on every `gh` call from here on. Briefly confirm to the user which PR you're reviewing (number, title, author).

### 2. Get the code locally

Prefer a local checkout — it lets you read full files for deeper analysis, and the user needs it checked out anyway to run the manual verification steps.

```bash
gh pr view <n> -R <owner>/<repo> --json headRefName -q .headRefName
git -C <repo> branch --show-current
```

- **PR already checked out** (current branch matches the PR head) → proceed.
- **Not checked out** → offer to run `gh pr checkout <n>`, and **run it only after the user confirms** — it switches their working branch:

```bash
gh pr checkout <n> -R <owner>/<repo>
```

- **User declines checkout** → fall back to diff-only mode: work from `gh pr diff` and read surrounding context via `gh api .../contents?ref=<headSha>`. Note to the user that they'll need to check out separately to actually run the manual checks.

### 3. Gather context

Do not review the diff in isolation — understand intent and surroundings first. Use parallel tool calls.

```bash
gh pr view <n> -R <owner>/<repo> --json title,body,files,additions,deletions,commits,labels
gh pr diff <n> -R <owner>/<repo>
```

- Read the PR **title, description, and any linked issues** (`Fixes #`, `Closes #`) to learn what the change is *supposed* to do.
- Read the **changed files in full** (not just diff hunks) plus the code that calls into or depends on them.
- Note the repo's **conventions** (naming, error handling, existing test patterns) so findings are consistent with the codebase, not generic.
- Check **git history** on touched files when a finding hinges on why something is the way it is (`git -C <repo> log --oneline -10 -- <path>`).

### 4. Analyze and rank

Review across these lenses, weighted to what the diff actually touches:
- **Correctness** — bugs, edge cases, off-by-one, null/empty/error paths, regressions to existing behavior.
- **Error handling** — failures swallowed, unhandled rejections, missing validation.
- **Clarity & consistency** — naming, structure, and idioms vs the surrounding code.
- **Design** — API shape, coupling, whether the change fits the existing architecture.
- **Security (light)** — obvious issues (injection, secrets, authz gaps). For anything deep, flag it and recommend running `security-review`; don't attempt a full audit here.
- **Performance** — only where the diff plausibly introduces a real cost.

Rank findings by severity: **blocker** (must fix before merge) → **should-fix** → **nit**. Prefer fewer, higher-signal findings over a long list of stylistic nits. Do not comment on things that are already correct.

### 5. Present inline in chat

Output everything in the chat as rendered markdown. **Write nothing to disk unless the user asks.** Use three sections:

**Findings (ranked).** For each finding:
- Severity tag + a clickable `file:line` reference (markdown link, relative to repo root).
- What's wrong and *why it matters* — specific to that line range.
- A **ready-to-paste PR comment** the user can drop onto that line. When the fix is a concrete code change, format it as a GitHub suggestion block so it's one-click applicable:

  ````
  ```suggestion
  <the corrected code for those exact lines>
  ```
  ````

**Manual verification checklist.** Concrete steps to exercise the feature in the running app and confirm it works well — the "tests to do." Each item: what to do, what to expect, and edge cases worth trying. This is for the user to run manually; you do not run the app or write automated tests.

**Overall summary.** A short paragraph the user can adapt into their PR review summary comment — overall assessment and the top 1–3 things to resolve.

### 6. Stop and let the user act

End here. The user decides what to post and posts it themselves.

- If the user explicitly asks, you may **refine a specific comment's wording** or **redraft the summary** — but still never post, commit, or edit files.
- If the user asks you to actually add automated tests or apply a fix, that's outside this skill's advisory scope — point them to writing it directly (or the appropriate flow), rather than doing it under this skill.

## Notes

- **Advisory means advisory.** The single allowed action is a confirmed `gh pr checkout`. If you're ever unsure whether something counts as "acting," don't do it — hand it back to the user.
- Bias toward reading more context and surfacing fewer, sharper findings — a grounded blocker with a suggestion block beats ten vague nits.
- Anchor every finding to an exact `file:line`; a suggestion block must line up with the exact lines it replaces or GitHub can't apply it.
- Always use `gh -R <owner>/<repo>` or absolute paths; don't rely on a prior `cd` — Bash cwd can reset between turns.
- If `gh` errors with an auth failure, tell the user to run `gh auth login` — don't retry blindly.
- Prefer flat, one-command-per-line shell over loops / `$(...)` chains where practical.
- GitHub-only. If the PR lives on GitLab/Bitbucket, say so rather than guessing.
