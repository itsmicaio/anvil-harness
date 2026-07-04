---
name: create-issue
description: Use when the user asks to file, open, create, or track a GitHub issue — e.g. "open an issue for X", "let's file a ticket", "track this as a bug", "create an issue about Y". Detects the target repo from the git remote, researches the codebase + related issues/PRs/git history to fill in concrete context, asks the user only for what can't be researched (priority, parent issue, repro steps, etc.), drafts using the repo's own issue template if one matches (or a bundled default by type otherwise), shows it for approval, then creates via `gh issue create`. GitHub-only. Do NOT use for in-conversation task tracking — that's TodoWrite. Do NOT use for PRs.
---

# Create GitHub Issue

Files a GitHub issue in the repo containing the current working directory. Works in any GitHub repo — nothing here is project-specific.

## Steps

### 1. Detect target repo

Derive the GitHub `owner/name` from the git remote of the enclosing repo — never from filesystem paths.

```bash
git -C "$(pwd)" rev-parse --show-toplevel
gh repo view --json nameWithOwner -q .nameWithOwner
```

Handle these cases before proceeding:

- **cwd is not a git repo** (first command errors) → ask the user which GitHub repo the issue belongs to (`owner/name`).
- **No remote / `gh` finds no GitHub repo** → the remote may be GitLab, Bitbucket, or a bare local repo. This skill is GitHub-only; say so and ask how to proceed.
- **Multiple remotes or a fork** (`origin` vs `upstream`) → if it's ambiguous which repo issues should go to, ask.

Once resolved, use `-R <owner>/<repo>` on every `gh` call from here on — don't rely on cwd.

### 2. Find an issue template

Look for the repo's own templates, in order:

- `.github/ISSUE_TEMPLATE/` directory — one or more `.md` templates and/or `.yml` issue forms.
- `.github/ISSUE_TEMPLATE.md` or `.github/issue_template.md` — single legacy template.

List and read the **full body** of each candidate (not just frontmatter) so you know which sections to fill. Then:

- If exactly one template clearly matches the user's request, use it.
- If several could match, show the list and ask the user to pick.
- For `.yml` **issue forms**, the `gh` CLI can't fill form fields structurally — mirror the form's fields as body headings and fill those.
- **If the repo has no template that fits (or none exist), fall back to this skill's bundled default.** Read the file from this skill's own `references/` directory that matches the request type:
  - bug / defect / regression → `references/bug.md`
  - feature / enhancement / new capability → `references/feature.md`
  - chore / refactor / docs / anything else → `references/task.md`

### 3. Research before drafting

Do not draft from the user's one-liner alone. Gather supporting context first so the issue is self-contained for whoever picks it up later. Spend real effort here — this is the step that distinguishes a useful issue from a vague TODO. Depending on the issue type, do some or all of:

- **Read referenced code.** If the user named files, screens, components, functions, errors, or routes, open them (Read tool) and pull concrete `file:line` references. Grep for the symbol or string to find all call sites.
- **Check related work.** Search recent issues (`gh -R <owner>/<repo> issue list --search "<keywords>"`) and recent PRs (`gh -R <owner>/<repo> pr list --search "<keywords>" --state all`) for parent initiatives, prior attempts, or duplicates. Cite anything relevant.
- **Check git history.** For bugs or refactors, `git -C <repo> log --oneline -20 -- <path>` and `git -C <repo> log -S '<symbol>'` often surface the introducing change.
- **For bug reports:** capture the version/commit, platform, and runtime channel (dev/staging/prod) and any error/log/monitoring evidence the user mentioned.
- **For features/refactors:** identify affected files and any cross-repo dependencies. Cross-repo refs use `owner/repo#<n>` format.

Use parallel tool calls aggressively here — multiple greps, file reads, and `gh` queries can fan out in one turn.

### 4. Identify gaps and ask the user

After research, list out the sections the chosen template requires (or the bundled default's sections). For each section, decide:

- **Filled** — you have enough from the conversation + research.
- **Missing** — you don't, and the user is the only source.

Ask **only** for missing items, in a single batched message using `AskUserQuestion` where possible. Examples of things only the user can supply:

- Priority / impact / frequency (for bugs)
- Whether this is part of a parent initiative (`Part of #X`)
- Acceptance criteria not derivable from code
- Screenshots, logs, or repro steps not yet provided
- Whether non-goals should be called out

Do not ask questions whose answers are findable in the codebase — go look first. Do not ask for things a template marks as optional unless their absence would make the issue hard to action.

### 5. Draft the issue

Compose:

- **title** — match the repo's observed convention. Check recent issues (`gh -R <owner>/<repo> issue list --limit 10`): if the repo consistently uses a bracketed area tag (e.g. `[Bug]`, `[Feature]`) or a `type:` prefix, follow it; otherwise use a plain imperative summary. Do not invent a tagging scheme the repo doesn't use.
- **body** — fill the chosen/default template, preserving its section headings and replacing `<!-- HTML comment -->` or `<placeholder>` hints with concrete content. Delete sections that are genuinely N/A. For a plain default, structure as **Context** / **Proposed change** or **Expected vs actual** / **Notes**.
- **labels** — start from the template's `labels:` frontmatter (if any), add any inferred from research (`bug`, `enhancement`, `chore`, `documentation`, etc.). Validated for existence in step 7.

The body should read like a planning doc, not a chat message. Use concrete `file:line` links, cross-repo refs, code snippets in fenced blocks, and ASCII mockups for UI work — matching the style of recent issues in the repo.

### 6. Confirm with the user

Present the draft via `ExitPlanMode` so the user sees it in the harness's rendered-markdown approval UI (same view used for implementation plans) — much easier to skim than a fenced code block in chat.

Pass the full draft as the `plan` argument, formatted as a single markdown document:

```markdown
**Repo:** <owner>/<repo>
**Title:** <title>
**Labels:** `<label1>`, `<label2>`

---

<rendered issue body — actual H2s, lists, code blocks, ASCII mockups>
```

Do NOT wrap the body in an outer code fence — keep it as live markdown so headings, lists, and mockups render. Inner code blocks and ASCII art still use their own fences as usual.

When `ExitPlanMode` returns approval, proceed to step 7. If the user requests edits in the approval dialog or in chat, revise and re-present via `ExitPlanMode` again. Do not call `gh issue create` until the user has explicitly approved.

(This is the one case in this skill where `ExitPlanMode` is the right tool — the markdown is a _preview for approval_, not a deliverable artifact being written to disk.)

### 7. Verify labels exist, then create

Before creating, sanity-check labels:

```bash
gh -R <owner>/<repo> label list --json name -q '.[].name'
```

Drop any drafted label that doesn't exist (or ask whether to create it).

Then create the issue, passing body via HEREDOC:

```bash
gh -R <owner>/<repo> issue create \
  --title "<title>" \
  --label "<label1>,<label2>" \
  --body "$(cat <<'EOF'
<body>
EOF
)"
```

Return the issue URL to the user.

## Notes

- Don't assign anyone unless the user asks.
- Bias toward more research, not more questions. A well-grounded issue with two questions to the user is better than five questions and a thin body.
- If `gh` errors with an auth failure, tell the user to run `gh auth login` — don't retry blindly.
- Always use absolute paths or `gh -R <owner>/<repo>` flags. Don't rely on a prior `cd` — Bash cwd can reset between turns.
- Prefer flat, one-command-per-line shell over loops / `$(...)` chains where practical.
- GitHub-only. If the repo lives on GitLab/Bitbucket/another tracker, say so rather than guessing — optionally offer to hand back the drafted body as markdown to paste elsewhere.
- This skill creates issues only. For PRs, use the standard PR flow.
