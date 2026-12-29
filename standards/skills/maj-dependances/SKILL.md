---
name: "maj-dependances"
description: "Update a project's frontend and backend dependencies without breaking anything: changelog analysis, tested batches, documented and re-checked pins, before/after table."
---

# Careful dependency updates

Goal: update a project's libraries (frontend and backend) in a reasoned way, not a blind version bump. Every update is understood, tested, and either applied or set aside with a reason. Pinned versions are documented and re-checked on every run.

Possible arguments (`$ARGUMENTS`, all optional):
- `front` / `back` / `all` (default `all`): scope
- `audit`: analysis and report only, no changes
- `no-major`: handle patch and minor only
- `security`: only dependencies with a known vulnerability
- `auto`: unattended run (scheduled task). No questions asked. If the repository contains the declaration `.github/ai-tasks/deps.md` and everything is correct, Claude commits, pushes the work branch and opens the PR itself with a review request, within the scope set by the declaration. Without a declaration, falls back to `audit` mode (see "`auto` mode"). Can be combined with the other arguments (`auto no-major`, `auto security`...)
- `reviewer=<login>`: GitHub account to request the review from in `auto` mode (default `WorldOfGZ`)

## Non-negotiable rules

- Never edit a lockfile by hand. Always go through the package manager.
- Never use `--force`, `--legacy-peer-deps`, bulk `npm-check-updates -u`, or a global `pip install -U` without stating it explicitly in the report and justifying it.
- Never change a test to make it pass, unless the test checked internal behavior of the library that has legitimately changed. In that case, say so explicitly in the report.
- Do not change the runtime version (Node, Python, .NET, PHP, Go) or the `engines`, `.nvmrc`, `requires-python`, `TargetFramework` fields without asking.
- Work on a dedicated branch. **No automatic commit**: the user decides at the end (step 8). Never push.
  - **Single exception: `auto` mode.** Commit, push of the work branch and PR creation by Claude are allowed only if the repository contains a task declaration `.github/ai-tasks/deps.md` on its up-to-date default branch (`git show origin/<default branch>:.github/ai-tasks/deps.md`), and only within the scope it sets (branch, allowed paths, conditions, PR rules). Without a declaration: fall back to `audit` mode and say so in the final message. The declaration and the repository standards (CLAUDE.md, .github/instructions/...) take precedence over this skill in case of conflict. Never merge, never approve, never auto-merge, never push to the default branch, never `--force`.
- If serious doubt remains about a major upgrade, do not apply it: leave it as "not updated" with the reason.
- **The "Before" version is read from the code, never from a report.** For every dependency (managed by a package manager or vendored), the current version is read again from the present state of the default branch (see step 2, "Current version"). Previous reports in `docs/deps/` are context only: no version, status or reason is copied from them without being re-checked against the current code.
- **Language of deliverables.** Commit messages, PR title and body, issues, `docs/deps/*.md` and `DEPENDENCY_PINS.md` (header and field names included) are written in English, ASCII punctuation only (straight apostrophe, simple hyphen, straight quotes, no emoji), unless the repository standards impose another language. Table statuses are: Updated, Not updated, Pinned, Unpinned, Up to date, Updated with caveat. License verdicts are: OK, To check, Incompatible. The report in the conversation may be in the user's language.
- **No personal data and no session link.** Never write the maintainer's real name (write "the maintainer") or a link to the Claude session in commits, the PR, issues or files. Only the Co-Authored-By line is added.

## Step 0: Preparation

1. Check that the git tree is clean (`git status`). Otherwise, stop and ask (in `auto` mode: stop and report it in the final message, without changing anything).
2. Create the work branch: the one given in the declaration `.github/ai-tasks/deps.md` if it exists (currently `chore/ai-deps-YYYY-MM-DD`), otherwise `chore/deps-YYYY-MM-DD`. In `auto` mode, create it from the up-to-date default branch (`git fetch origin` then `git switch -c <work branch> origin/<default branch>`). If the branch already exists on `origin` (rerun the same day), add the suffix `-2`, `-3`...
3. Detect the ecosystems and package managers present (including monorepos / workspaces):
   - JS/TS: `package.json` + lockfile (`package-lock.json` -> npm, `pnpm-lock.yaml` -> pnpm, `yarn.lock` -> yarn, `bun.lockb` -> bun)
   - Python: `pyproject.toml` (uv / poetry / pdm / pip), `requirements*.txt`, `Pipfile`
   - .NET: `*.csproj`, `Directory.Packages.props`
   - PHP: `composer.json`
   - Go: `go.mod`; Rust: `Cargo.toml`
   - Docker: base images in `Dockerfile` / `compose.yaml` (list them, update only if asked)
4. Identify the verification commands for each part: tests, typecheck, lint, build (`package.json` scripts, `Makefile`, `tox`/`nox`, CI in `.github/workflows`, `.gitlab-ci.yml`...). CI is the best source of truth.
5. **Run the baseline**: clean install + typecheck + lint + tests + build BEFORE any change. Record the exact result (number of tests passing/failing, tests already failing, warnings). A test that was already red must not be blamed on an update.
6. **Identify the repository license** and record it as an SPDX identifier (`MIT`, `GPL-3.0-or-later`, `AGPL-3.0-only`...). Sources, in order of priority: `LICENSE` / `LICENSE.md` / `COPYING` file at the root, `license` field of the root `package.json`, `license` in `pyproject.toml`, `<PackageLicenseExpression>` in `.csproj` files, `license` in `composer.json` / `Cargo.toml`. If the sources disagree, keep the `LICENSE` file and flag it in the points of attention. If the repository has no license: write it in the report. In that case, compatibility is not assessed, only license changes between the old and new version of a package are reported.
7. **List the PRs merged since the previous run** that touch dependencies: manifests and lockfiles, `requirements*.txt`, vendored folders (e.g. `static/vendor/`), `Dockerfile`. Reference date: the date of the most recent report in `docs/deps/` on the default branch (if none, 30 days). Commands:
   - `git log origin/<default branch> --first-parent --since=<date> --format='%h %cs %s' -- <paths>` (the PR number appears in squash merge titles, e.g. `(#302)`)
   - `gh pr list --state merged --search "merged:>=<date>" --json number,title,mergedAt,files` to confirm the files touched

   For each PR, record the packages concerned and the version it installed. These PRs are taken into account explicitly in the report (step 7). Note: a previous report describes the state of its own branch, not necessarily that of the default branch, and a PR merged after it may have changed the versions.

## Step 1: Review of existing pins

Read `DEPENDENCY_PINS.md` at the root of the repository (see format below). For each entry:

1. Re-read the reason and the unpin condition.
2. Check whether the condition is met: upstream issue closed? fix release published? peer dependency relaxed? incompatible code removed from the project in the meantime? (check the issue, the releases, the changelog, search the code).
3. Classify:
   - **Still valid** -> keep pinned, update the last-checked date.
   - **Obsolete** -> try to remove the pin in the matching batch (step 4). If the unpin succeeds, remove the entry from the registry. If it fails, update the reason.
   - **Uncertain** -> keep pinned, report what remains to be checked.
4. Also spot **undocumented** pins (exact version without `^`/`~` in `package.json`, `==` in requirements, `[x.y.z]` in NuGet...). Report them and, if the reason can be found (git blame, comment, commit message), create the missing entry.

## Step 2: Inventory of available updates

Typical commands (adapt to the detected package manager, JSON output when possible):
- npm: `npm outdated --json`, `npm audit --json`
- pnpm: `pnpm outdated --format json -r`, `pnpm audit --json`
- yarn: `yarn outdated` / `yarn npm audit`
- uv: `uv pip list --outdated` / `uv lock --upgrade --dry-run`; poetry: `poetry show --outdated`; pip: `pip list --outdated --format json`, `pip-audit`
- .NET: `dotnet list package --outdated --include-transitive`, `dotnet list package --vulnerable`
- composer: `composer outdated --direct --format=json`, `composer audit`
- Go: `go list -u -m -json all`; Rust: `cargo outdated`, `cargo audit`

For each direct dependency, record: current version and its source (see below), declared range, latest version compatible with the range, latest absolute version, kind of jump (patch / minor / major), known vulnerabilities, **license of the current version and license of the target version** (a license can change between two versions, e.g. a move from MIT/Apache to SSPL, BUSL or Elastic License), and whether it is a runtime dependency or a development-only one.

### Current version ("Before")

For every dependency, Python, JS or vendored, the current version is read from the present state of the default branch, and its source is recorded (it appears in the table of step 7). Accepted sources, in order of reliability:
- Vendored file: header or banner of the file itself (e.g. `head -n 5 static/vendor/<lib>/dist/<file>.js`), or a `package.json` / `version` file shipped in the vendored folder if there is one. First list the actual content of the folder (`ls`): an expected file may have been replaced or renamed.
- Version parameter in the loading URL (`?v=x.y.z` in the JS or HTML that loads the file). Cross-check it with the file header: if they disagree, keep the header and flag the mismatch in the points of attention.
- Package manager: `requirements*.txt`, `pyproject.toml`, `package.json` + lockfile, and the output of the commands above.

Forbidden: taking the "Before" version from a report in `docs/deps/`, from a PR or from a previous run. If no source in the code gives the version, write "unknown" with the reason, rather than copying an old value.

Previous reports are context only: history, reasons for an earlier deferral, majors already analyzed. Any reason taken from them (e.g. "heavy major, migration to plan") is re-checked against the current code: is the installed version still the one concerned, do the usages cited still exist? If it no longer holds, it is not carried over.

Reading licenses (adapt to the package manager, JSON output when possible):
- npm / pnpm / yarn: `npm view <pkg>@<version> license --json` for a given version, `pnpm licenses list --json` for the installed tree, or `npx --yes license-checker-rseidelsohn --json --production`
- Python: `pip-licenses --format=json --with-urls` (in the project environment), or PyPI metadata (`License-Expression`, `License`, classifiers)
- .NET: `<license>` / `<licenseUrl>` from the `.nuspec` (NuGet cache or nuget.org), or the `nuget-license` tool if available
- composer: `composer licenses --format=json`
- Go: `go-licenses report ./...`; Rust: `cargo license --json` or `cargo deny check licenses`

If the license is missing, `UNLICENSED`, `SEE LICENSE IN ...` or free text: read the package's license file and record it as is.

## Step 3: Analysis before applying

- **Patch / minor**: skim the changelog for deprecations or announced behavior changes (some libraries break in minors, especially in 0.x where every minor is potentially breaking).
- **Major**: read the release notes and the migration guide (GitHub releases, CHANGELOG.md, official docs). List the breaking changes, then search the code for affected usages (`grep` for removed or renamed APIs, config options, imports). Estimate the effort: trivial / moderate / heavy.
- **Related dependencies** to upgrade together: `react` + `react-dom` + `@types/react*`, `@angular/*`, `vue` + `@vue/*`, `vite` + plugins, `eslint` + plugins + `typescript-eslint`, `jest` + `ts-jest` + `@types/jest`, `@nestjs/*`, `django` + extensions, `sqlalchemy` + `alembic`, `Microsoft.EntityFrameworkCore.*`, `Microsoft.AspNetCore.*`, `symfony/*`... Respect peer dependencies.
- Check compatibility with the current runtime (a version that requires Node 22 or Python 3.12 while the project is below = not applicable, record the reason).
- **Check the license compatibility** of the target version with the repository license (see below).

### License compatibility

For each package, give the target version a verdict: **OK**, **To check** or **Incompatible**, with a one-line reason.

Reading rules:
- Expression `A OR B`: keep the option most favorable to the repository. Expression `A AND B`: both apply, keep the most restrictive.
- **Development-only dependencies** (devDependencies, test, lint, build tooling, not distributed nor embedded in the deliverable): copyleft does not propagate. Verdict OK unless the license restricts use itself (non-free, commercial use forbidden...).
- **Runtime dependencies**: code embedded in the frontend bundle, shipped with the application or run on the server. For a network-accessible service, AGPL counts even without distribution.

Grid for runtime dependencies:

| Repository license | OK | To check | Incompatible |
|---|---|---|---|
| Permissive (MIT, BSD, ISC, Apache-2.0, 0BSD, Unlicense) | permissive, MPL-2.0 (unmodified files), LGPL dynamically linked / unmodified package on the backend | LGPL embedded in a frontend bundle, CC-BY-* on code | GPL-*, AGPL-* |
| GPL-3.0 / GPL-3.0-or-later | permissive (Apache-2.0 included), MPL-2.0, LGPL, GPL-2.0-or-later, GPL-3.0 | AGPL-3.0 (combination allowed by section 13, but the network part becomes AGPL) | GPL-2.0-only |
| GPL-2.0-only | MIT, BSD, ISC, LGPL-2.1, GPL-2.0 | MPL-2.0 | Apache-2.0, GPL-3.0, LGPL-3.0, AGPL |
| AGPL-3.0 | permissive, MPL-2.0, LGPL, GPL-3.0, AGPL-3.0 | | GPL-2.0-only |
| Proprietary / all rights reserved | permissive | LGPL, MPL-2.0 | GPL-*, AGPL-* |

Whatever the repository license:
- **Non-free or use-restricted licenses** (SSPL, BUSL, Elastic-2.0, Commons Clause, "non commercial", `UNLICENSED`, proprietary license): Incompatible for an open source repository, To check for a proprietary repository.
- **Unknown or unrecognized license**: To check, with the text or link found.
- **License change between the current and target version**: always report it, even if the new verdict is OK.

Consequences:
- Target version **Incompatible** while the current version was OK: do not apply the update. Status Not updated with the reason ("license changed from MIT to BUSL-1.1 in 3.0, incompatible with the repository's MIT license"). If the declared range would let a future `install` fetch that version, pin it (step 5) with a return to a compatible license or the replacement of the package as unpin condition.
- Package **already Incompatible** before the update: do not block the update for that reason, but flag it in the points of attention (existing issue, not introduced by this run).
- Verdict **To check**: the update can be applied, the question is passed on to the reviewer.

This verdict is a review aid, not legal advice. The report says so in one sentence.

## Step 4: Applying in batches

Order:
1. Security fixes
2. Patch + minor, grouped by ecosystem (front then back)
3. Removal of obsolete pins
4. Majors, **one per batch** (or one group of related packages per batch)

For each batch:
1. Update through the package manager (`npm install pkg@x.y.z`, `pnpm up`, `uv add pkg==` / `uv lock --upgrade-package`, `poetry add pkg@^x`, `dotnet add package -v`, `composer require`...). Keep the project's existing range style (`^`, `~`, exact).
2. If needed, adapt the code to the breaking changes (minimal, targeted changes, no opportunistic refactor).
3. Run typecheck + lint + tests + build on the affected part.
4. Result:
   - **Green** (same as or better than the baseline) -> `git add` the batch files (the index serves as a save point, **no commit**). Record the batch in the batch log: files touched and proposed commit message `chore(deps): <batch summary>`.
   - **Red** -> analyze the cause. If the fix is simple and safe, fix and rerun. Otherwise, roll back for that package only (`git checkout -- <manifest> <lockfile>`, which restores the index version, i.e. the state after the last green batch, then reinstall), and record the precise reason (error, API concerned, link to the issue or migration guide). If the batch contained several packages, bisect to isolate the culprit rather than dropping everything.
5. New deprecation warnings: record them in the report even if everything is green.

## Step 5: Pin when necessary

A library that is not updated does not always need pinning. Pin only if the declared range would let a future `install` / `update` fetch a breaking version (e.g. `^4.2.0` while 4.5 breaks). In that case:

1. Narrow the range in the manifest (exact version or `~`, or `<x.y` on the Python side, or exact NuGet version).
2. Add an inline comment when the format allows it, pointing to the registry:
   - `requirements.txt` / `pyproject.toml` / `Dockerfile`: `# PIN: see DEPENDENCY_PINS.md`
   - `.csproj` / XML: `<!-- PIN: see DEPENDENCY_PINS.md -->`
   - `package.json` / `composer.json` (no comments in JSON): registry only
3. Add or update the entry in `DEPENDENCY_PINS.md`.

### `DEPENDENCY_PINS.md` format

Create the file if it does not exist, with this header then one section per package:

```markdown
# Pinned dependencies

File maintained by the `maj-dependances` skill. Every entry is re-checked on each run.

## <package-name> (<ecosystem>, <manifest path>)

- **Pinned to**: `<exact constraint in the manifest>`
- **Latest version available when pinned**: x.y.z
- **Reason**: <what breaks, precisely: error, API, incompatibility>
- **Reference**: <link to issue / changelog / upstream PR, if any>
- **Unpin condition**: <verifiable event: "issue #123 closed", "version >= 5.2 released", "migration from X to Y done in the project", "move to Node 22">
- **How to re-check**: <command or test to run, or project file concerned>
- **Pinned on**: YYYY-MM-DD
- **Last checked**: YYYY-MM-DD, <still valid / uncertain + detail>
```

The unpin condition must be **verifiable** by a future run, not a vague "when it is stable".

## Step 6: Final verification

1. Clean reinstall from the lockfile (`npm ci`, `pnpm install --frozen-lockfile`, `uv sync --frozen`, `dotnet restore --locked-mode` if applicable, `composer install`...).
2. Full suite: typecheck + lint + tests + build, front and back.
3. Compare with the baseline (number of tests, failures, warnings).
4. Rerun the security audit to confirm the vulnerabilities fixed and remaining.
5. Rerun the license inventory on the installed tree (runtime dependencies). Spot **new transitive dependencies** introduced by the updates and give a verdict to those that are not permissive. An Incompatible transitive introduced by a batch means going back on that batch (roll back the responsible package, status Not updated with the reason).

## Step 7: Report

Produce the report in the conversation, and save it to `docs/deps/YYYY-MM-DD.md` (the folder is created if needed, the file is added to the index with `git add`, no commit).

Before writing, consistency check:
1. Go back to the list of PRs merged since the previous run (step 0.7). Every package touched by one of them appears in the table with a "Before" version equal to the one that PR installed, and the PR is cited in the remark (e.g. "Already up to date via #302"). A row that contradicts one of these PRs is wrong: re-read the file and fix it.
2. The versions cited in the summary, the vulnerabilities and the points of attention are those of the table, never those of a previous report.
3. No Not updated or Pinned reason is copied from a previous report without being re-checked (step 2, "Current version").

### 1. Summary

A few lines: number of packages updated / not updated / pinned / unpinned, vulnerabilities fixed, test results before -> after, branch and number of validated batches (awaiting commit).

### 2. Summary table

Sorted by part (Frontend, Backend, Tooling) then by status.

| Part | Package | Before | "Before" source | After | Jump | License | Status | Remark / reason |
|---|---|---|---|---|---|---|---|---|
| Front | react | 18.3.1 | `package-lock.json` | 19.1.0 | major | MIT: OK | Updated | `forwardRef` migration in 3 components |
| Front | vite | 5.4.10 | `package-lock.json` | 5.4.19 | patch | MIT: OK | Updated | |
| Front | Leaflet.markercluster | 2.0.0 | header of `dist/leaflet.markercluster-global.js` | 2.0.0 | - | MIT: OK | Up to date | Already up to date via #302 |
| Back | sqlalchemy | 2.0.30 | `requirements.txt` | 2.0.30 | minor available (2.1) | MIT: OK | Pinned | Alembic incompatible, see DEPENDENCY_PINS.md |
| Back | pydantic | 1.10.x | `requirements.txt` | 1.10.x | major available (2.x) | MIT: OK | Not updated | Heavy migration (~40 models), to plan |
| Back | some-lib | 2.4.0 | `requirements.txt` | 2.4.0 | major available (3.0) | Apache-2.0 -> BUSL-1.1: Incompatible | Not updated | License changed in 3.0, incompatible with the repository's MIT license |
| Front | date-fns | 2.30.0 | `package-lock.json` | 4.1.0 | major | MIT: OK | Unpinned | Condition met: issue #xxx closed |

"Before" source column: the file (and, when useful, the part of the file) the "Before" version was read from, precise enough for a reviewer to check it with one command: `requirements.txt`, `package-lock.json`, "header of `dist/<file>.js`", "`?v=` in `static/js/<file>.js`". Never a report from `docs/deps/`.

License column: SPDX identifier of the retained version (`old -> new` if it changed), followed by the verdict OK / To check / Incompatible.

Statuses: Updated, Not updated (reason required), Pinned (registry entry required), Unpinned, Up to date, Updated with caveat (give details).

Every Not updated, Pinned or Updated with caveat row must have a concrete reason (error encountered, breaking change identified, runtime incompatibility, peer dependency), not "risky".

### 3. Pin review

Table: package, status in this run (still valid / removed / uncertain), justification.

### 4. Code changes

List of files changed to adapt to the new versions, with the reason. Explicitly flag any modified test.

### 5. Points of attention

New deprecation warnings, remaining vulnerabilities, majors to plan with an effort estimate, recommended manual checks (UI, behavior not covered by tests).

### 6. Licenses

- Repository license (SPDX) and its source (`LICENSE` file, `package.json`...), or "no license declared".
- Table limited to the rows that deserve attention: package, runtime or dev dependency, license before -> after, verdict, reason. It includes every license change, every To check or Incompatible verdict, and every new non-permissive transitive dependency. If everything is permissive and unchanged, one line is enough: "All updated dependencies remain under a permissive license compatible with <repository license>."
- Pre-existing license issues (packages already Incompatible before this run).
- One sentence recalling that this check is a review aid, not legal advice.

## Step 8: Commit decision (by the user)

Commit nothing without explicit agreement. Present:

1. `git status` and `git diff --cached --stat` (all validated work is in the index).
2. The batch log: for each batch, files and proposed commit message.

Then ask the user (AskUserQuestion if available, otherwise in text) what they want to do:

- **A single commit** `chore(deps): update dependencies YYYY-MM-DD` with the list of batches in the message body
- **One commit per batch**, with the proposed messages (`git reset` then `git add` batch by batch according to the log)
- **No commit**: leave the changes in the index, the user reviews and commits themselves
- **See the diff first**: show the full diff (or that of a specific file) then ask again

Apply only the choice made. Never push. If the user is not there to answer, stop on **No commit** and say so in the report.

In `auto` mode, this step is replaced by step 8 of "`auto` mode" below.

## `auto` mode (scheduled task)

Designed for an unattended weekly run. Nobody answers: never use AskUserQuestion or wait for an answer. Take the cautious decision provided by the skill and write it in the report. Steps 0 to 7 all apply normally.

### Run by the organization workflow

When the prompt says the run is executed by the `ai-deps.yml` workflow of `myastroboard/.github`, a
separate job without AI does everything that writes to GitHub. The rest of the skill applies, with
these differences:

- The work branch is already created and checked out: do not create or rename it.
- The GitHub token is read-only and `gh` may not be authenticated. The merged and open pull
  requests are in `.ai-deps/merged-prs.json` and `.ai-deps/open-prs.json`.
- There is no web search, and only the hosts named in the prompt can be reached. Read changelogs and
  migration guides in the project's GitHub repository or in the published package. If a major
  update's guide cannot be reached, leave it Not updated with that reason.
- Commit locally as in step 8.1 below (one commit per batch, then the report). Do not push, and do
  not create the PR, the issue, the labels or the review request (steps 8.2, 8.3 and 8.5).
- Write the PR body (step 8.4), or the issue body if the run is blocked, to `.ai-deps/body.md`.
  Never commit `.ai-deps/`.
- If a condition is not met, leave no commit on the branch.
- Return the structured result the prompt asks for instead of the final message (step 8.7).

### Additional precautions

- Majors: apply only those whose effort is estimated trivial or moderate. "Heavy" majors stay Not updated with the effort estimate, for an interactive session.
- Docker base images: listed only, never changed.
- Never commit a secrets file (`.env`, keys, tokens) or a file unrelated to dependencies.
- Change only the paths allowed by the declaration. Anything else spotted goes into the PR's points of attention, not into the diff.
- If a PR opened by a previous run is still open on a `chore/ai-deps-*` or `chore/deps-*` branch (find it with `gh api "repos/<owner>/<repo>/pulls?state=open&per_page=100"` filtering on `head.ref`), do not close or change it. The new PR mentions it: "Supersedes #N, to be closed after review."

### "Everything is correct" conditions (all required)

1. The baseline of step 0 could be run (install + build OK, even if some tests were already red).
2. At least one green batch in the index.
3. Final verification (step 6) from the lockfile: clean install OK, typecheck, lint and build OK, no failing test that was not already failing in the baseline, number of tests run not lower than the baseline.
4. No modified test, no Updated with caveat row in the table.
5. No non-negotiable rule bypassed (`--force`, `--legacy-peer-deps`, lockfile edited by hand...).
6. The Definition of done of the repository standards is fully met (language, ASCII, allowed paths).
7. No license-**Incompatible** version introduced by the batches (direct or transitive). To check verdicts do not block: they are passed on in the PR.

If a single condition is not met: **no commit, no push, no PR.** Instead open an issue `chore(deps): scheduled update blocked YYYY-MM-DD` (via `gh api repos/<owner>/<repo>/issues`) with the blocking condition, the failing output and the state of the batches, and give the issue link in the final message. If there is nothing to update: one line, no branch, no PR or issue.

### Step 8 (`auto` mode): commits, push and PR

1. **One commit per batch**, in the order of the log, with the proposed messages `chore(deps): <batch summary>`, then a last commit `docs(deps): add report YYYY-MM-DD` for `docs/deps/YYYY-MM-DD.md` and `DEPENDENCY_PINS.md`. Each message ends with the Co-Authored-By line only, no session link.
2. `git push -u origin <work branch>` (never `--force`, never the default branch).
3. Create the PR with `gh pr create --base <default branch> --head <work branch> --title "chore(deps): update dependencies YYYY-MM-DD" --body-file <file> --reviewer <reviewer>`. If `gh pr create` does not work: `gh api repos/<owner>/<repo>/pulls` then `gh api repos/<owner>/<repo>/pulls/<n>/requested_reviewers -f "reviewers[]=<reviewer>"`. Label `dependencies` only if it already exists (`gh label list`), without creating it.
4. **PR body** (written in the language of deliverables, see "Language of deliverables"):
   - At the top: "Opened by a scheduled task, declared in `.github/ai-tasks/deps.md` (skill `maj-dependances`, `auto` mode). Please review before merging."
   - Summary (step 7.1) and tests/typecheck/lint/build results **before -> after**, exact figures
   - Full summary table (step 7.2)
   - Pin review (7.3), code changes with reason (7.4), points of attention (7.5)
   - Batch log: commit, packages, files touched
   - Vulnerabilities fixed and remaining (final audit)
   - License compatibility (step 7.6), with the repository license at the top of the section
   - Recommended manual checks for the reviewer (checkboxes `- [ ]`), including one box per To check or changed license (e.g. `- [ ] Check license change of <pkg> (MIT -> MPL-2.0)`)
   - Previous PR to close, if any
   - At the bottom: "Written with Claude Code (AI-assisted).", no session link
   - If the body exceeds ~60,000 characters, keep the summary, the Not updated / Pinned / Unpinned rows and the points of attention, and point to `docs/deps/YYYY-MM-DD.md` for the full table.
5. **Review request**: GitHub refuses a review request addressed to the PR author. If the PR is created with the reviewer's own account (the command fails on `--reviewer`, or `gh api user --jq .login` returns the same login), recreate the request without `--reviewer` and add `--assignee <reviewer>`, and say so in the final message.
6. Never merge, enable auto-merge or approve the PR.
7. Final session message: PR link, summary in 3 or 4 lines, majors to plan.

## `audit` mode

Takes precedence over `auto` if both are given (no changes, no PR). Run steps 0 (without creating a branch, baseline included), 1, 2 and 3, then produce the report with the "After" column replaced by "Proposed target" and a projected status. No file changes.