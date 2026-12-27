Target: <absolute path>
<holds the recommended directory, marked ⚠ decide, until stage 2 confirms it; rewritten from `git rev-parse --show-toplevel` after Scaffold it>

## Summary
<what is being built, for whom, and the shape of it in two or three sentences>

## Decided

**From the description**
1. <decision> — <why>

**From answers**
1. <decision> — <why>

**Accepted default**
1. <decision> — <why>

## To decide
- ⚠ decide: <assumption> — Recommend: <option>, because <why>. Rejected: <alternative>, because <why>.

## Apps & layout
- Apps: <name> — <role>
- Layout: <monorepo (pnpm workspace, two or more apps now or planned) | single-package> — <why>
- Directory tree:
  ```
  <tree of the skeleton: root config, apps/<name>, packages/<shared>>
  ```

## Stack per app
**<app name>**
- Framework: <name> <exact version>
- Language and runtime: <name> <exact version>
- Data: <store, or none>
- Auth: <approach, or none>
- Rendering: <static | server | hybrid | native>
- Other dependencies: <name> <exact version>

## Organization
- Lint and format style: <tool, indentation, quotes>
- Test runner: <tool>
- Task runner: <root scripts | mise tasks>
- Deploy model: <deploy on merge | manual staging and prod>
- Environments: <list>
- Dependency pins: <exact | range>, tool versions pinned in <file>
- OpenSpec: <adopted, CLI <1.x.y>, artifacts in <tag> | not adopted>
- Where project rules live: <CLAUDE.md | CLAUDE.md + openspec/config.yaml>
- Docs and commit language: <language>, <commit convention>

## Infra
- Hosting: <platform, or none>
- Deploy targets: <name per deployed app, or none>
- Repository: <owner>/<name>, <private|public>
- Security headers: <headers | deferred | not web hosting>
- Environments: <list, or none>
- Secrets: <where they live, or none>
- Scheduled work: <cron or queue, or none>
- CI: none
- Docker: none
- IaC: none

## Traps
- <a known pitfall that applies to this project, and how the skeleton avoids it>

## Scaffold scope
Skeleton only:
- <when OpenSpec is adopted, first: the steps of `## OpenSpec install` in `references/defaults.md`, copied here with exact values>
- root config
- each app's minimal runnable entry
- the shared package
- `CLAUDE.md` with the gate
- `README.md` in the docs language: what the project is; how to run it (`mise install`, <install command>, `check`); the Owner checklist as "First-time setup"
- a `check` gate that passes

Features go in later `/forge` runs.

## Owner checklist
Run by the owner after forge's commit, in order. Omit a step whose condition is false. A value the redaction sweep strips stays a `<placeholder>`.
1. `gh repo create <owner>/<name> --<private|public> --source "<target>" --remote origin --push`
2. <when hosted> Create the hosting project `<deploy-target name>`, connected to the repo when the host builds.
3. <when the host builds> Set its build env vars to the pinned versions: `NODE_VERSION=<version>`, `PNPM_VERSION=<version>`.
4. <when there are secrets> Set the secrets, by name only: <names>.
5. <when there is a custom domain> Add `<domain>` and cut DNS over.

## Unknowns
- <what needs a spike or a lookup before it can be decided>

## Out of scope
- <what this blueprint deliberately does not cover>

Ready for /forge <blueprint path>. Decided items are settled; To decide lines become forge's ⚠ decide markers.
