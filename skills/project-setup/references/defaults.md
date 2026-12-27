# House defaults

Starting points for a blueprint, not rules. Each choice the description states wins over this file.
Every inferred choice from here is marked `⚠ decide`.

## Baseline

- pnpm workspaces `apps/*` + `packages/*`, no Turborepo or Nx.
- One source-only shared package exporting `./src` with no build step, scoped `@<project>/*`.
- mise pins node and pnpm, plus the OpenSpec CLI when OpenSpec is adopted. Framework CLIs (expo, wrangler) are workspace dependencies, not mise tools.
- TypeScript 6 with a root `tsconfig.base.json` (`strict`, `noUncheckedIndexedAccess`, `verbatimModuleSyntax`). Astro apps extend Astro's strict presets.
- Biome 2 is the only linter and formatter.
- Astro 7 on Cloudflare Workers, no CSS framework, self-hosted fonts.
- No CI, Docker, IaC, git hooks or changesets by default. A local `check` (lint, typecheck, test) is the gate.
- OpenSpec is asked, with yes recommended. The wizard never runs `openspec init`; forge does when the owner adopted it. Conventional Commits, `type/slug` branches, PRs into `main`.

## Majors

- Node 24 (22 when Cloud Functions is chosen)
- pnpm 12
- TypeScript 6
- Biome 2
- Astro 7
- Vitest 4
- wrangler 4
- Expo: current major, by lookup
- OpenSpec CLI 1

Exact versions are resolved live (AC6): `mise latest <tool>@<major>` for mise tools; `mise exec -- npm view <pkg>@<major> version --json`, last array entry, for npm packages.
A failed lookup writes `<major>.x` marked `⚠ decide`.
These majors are hints. The live lookup wins inside the major.

## Convention axes

Each axis is decided per project. No bundles.
The organization stage asks at most four: the OpenSpec slot plus three of tests, deploy, language and task runner, with task runner the first to drop. The rest are recommended, not asked.

- Biome style
  - A: 2 spaces, single quotes, semicolons as needed.
  - B: tabs, double quotes.
  - Pick A or B to match the team's existing editor habits; with none, A.
- Tests (asked)
  - A: `node:test` + `tsx`, colocated.
  - B: Vitest + `@cloudflare/vitest-plugin`.
  - Pick B when Workers bindings (D1, R2, KV) must be tested; A for plain logic.
- Task runner (asked)
  - A: root `package.json` scripts.
  - B: mise tasks.
  - Pick B when tasks need per-environment arguments or span several tools; A otherwise.
- Deploy (asked)
  - A: Workers Builds on merge to `main`, branch previews.
  - B: manual `mise run deploy:<env>`.
  - Pick A when a merge should ship; B when a human gates staging and prod.
- Environments
  - A: prod + previews.
  - B: staging (top-level wrangler config) + prod (`env.<prod>`).
  - Pick B when a stable staging host is needed; A when previews are enough.
- Dependency pins
  - A: exact.
  - B: pnpm `catalog`, tilde ranges.
  - Pick B for a monorepo with shared versions across apps; A for a single package.
- Project rules
  - A: `CLAUDE.md` (Architecture, Environment, Conventions, Traps, Workflow).
  - B: `CLAUDE.md` + `openspec/config.yaml`. `CLAUDE.md` keeps environment, gate and traps; `config.yaml` carries context, principles and change rules.
  - Follows the OpenSpec answer: B when adopted, A otherwise.
- Language (asked)
  - A: code, specs and commits in English; product copy localized.
  - B: everything in the team's own language.
  - Docs language follows the audience; commits follow the team.

## Per-project axes

Never defaulted silently. Asked in stage 2 (apps), 3 (stack) or 5 (infra) unless the description states them.

Stage 2, apps:
- App roles and count.

Stage 3, stack:
- Rendering: static, on-demand, or a React island.
- Data: Firestore, D1 with numbered SQL migrations, R2 only, or none.
- Auth: Firebase Auth (anonymous, then linked), an internal SSO via JWT, or public.
- Abuse protection: App Check, or Turnstile plus rate limits.
- Mobile: Expo + EAS, which forces `nodeLinker: hoisted`.

Stage 5, infra:
- Hosting: Cloudflare Workers, Firebase, EAS, or a mix per app.
- Scheduled work: Cloud Scheduler or Cron Triggers.
- External data sources, and whether a fake upstream app is needed for staging.
- Secrets: EAS env plus `env:pull`, `.dev.vars.example` plus `--secrets-file`, or wrangler `vars` only.
- CI, Docker and IaC: one multi-select, default none.
- Deploy-target names: default the project slug.
- Repository owner and visibility: default the authenticated `gh` account, private.
- Security headers, for web hosting: default deferred until the first run with real pages.

## OpenSpec install

The first Scaffold scope item when OpenSpec is adopted. forge runs it, never the wizard. On a non-TypeScript stack, mise pins node only to run the CLI.

1. In `mise.toml` under `[tools]`, pin `"npm:@fission-ai/openspec" = "<1.x.y>"`, then `mise install`.
2. Run `git status --porcelain --untracked-files=all`, then, with the docs language as a BCP 47 `<tag>`:
   `mise exec -- openspec init --tools claude --profile core --language <tag> --no-animation`
3. Run the same `git status` again. The only new paths allowed are:
   - `.claude/commands/opsx/{apply,archive,explore,propose,sync,update}.md`
   - `.claude/skills/openspec-{apply-change,archive-change,explore,propose,sync-specs,update-change}/SKILL.md`
   - `openspec/config.yaml`, `openspec/specs/.gitkeep`, `openspec/changes/archive/.gitkeep`

   If init wrote anything outside this set, stop and report, leaving the files uncommitted.
4. Overwrite `openspec/config.yaml` with the skeleton below. Keep the language line only when the docs language is not English. Principles come from the blueprint's Decided groups.
   ```yaml
   schema: spec-driven
   context: |
     All artifacts in <language>; keep OpenSpec headings and SHALL/MUST in English
     <the project, in two sentences>
     Layout: <apps and packages>
     Principles:
     - <principle>
   rules:
     proposal:
       - List what is out of scope, with the reason for each.
     design:
       - Record the rejected alternatives and why.
       - State known flaws plainly.
     tasks:
       - Each task states how to verify it; `check` passing is the floor.
   ```
5. When Biome is the linter, add `"!.claude/commands/opsx"`, `"!.claude/skills/openspec-*"` and `"!openspec"` to `files.includes` in the root `biome.json`, after a leading `"**"` (add it when the list has none).
6. Track `openspec/specs/.gitkeep` and `openspec/changes/archive/.gitkeep`, creating either one if init did not.
7. Check: `mise exec -- openspec list --json` reports a non-null `root`.

## Traps

List in the blueprint only those that apply.

- React Native needs `nodeLinker: hoisted`. Applies when an Expo or React Native app is chosen.
- The Cloud Functions runtime pins the Node major. Applies when Cloud Functions is chosen.
- Workers Builds `NODE_VERSION` and `PNPM_VERSION` are synced with mise by hand. Applies when deploy is Workers Builds.
- Astro's Cloudflare adapter bakes the environment at build time: select it with `CLOUDFLARE_ENV`, not `--env`. Applies when an Astro app deploys to more than one environment.
- `@astrojs/check` rejects the next TypeScript major after the pinned one. Applies when an Astro app is typechecked; do not bump TypeScript past its major.
- A staging host inside a zone with WAF or cache rules needs skip rules. Applies when staging shares a zone with production.
- OpenSpec 2 removed the `/opsx:*` commands forge drives; keep the pin on major 1. Applies when OpenSpec is adopted.

## Non-TypeScript

No house defaults; recommendations come from a live docs lookup only.
