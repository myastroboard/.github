# Organization standards

The single source of the rules and shared configuration of every MyAstroBoard repository.

| File | Synced to | Repositories |
|---|---|---|
| [ORG_STANDARDS.md](ORG_STANDARDS.md) | `.github/instructions/org-standards.instructions.md` | all |
| [ruff.base.toml](ruff.base.toml) | `.github/org/ruff.base.toml` | Python repositories |
| [pyright.base.json](pyright.base.json) | `.github/org/pyright.base.json` | Python repositories |
| [ai-tasks/](ai-tasks/) `<name>.md` | `.github/ai-tasks/<name>.md` | those listed in `ai_tasks` in the workflow matrix |

## How a change reaches the repositories

1. Edit the file here and merge to `main`.
2. [sync-standards](../.github/workflows/sync-standards.yml) opens (or updates) a pull request
   `chore: sync organization standards` in each repository, on the branch
   `chore/org-standards-sync`. It can also be run by hand from the Actions tab.
3. Review and merge each pull request. Until then, that repository keeps the previous version.

## How a repository uses them

- Its `CLAUDE.md` (or `AGENTS.md`) imports the rules on a line of its own:
  `@.github/instructions/org-standards.instructions.md`. GitHub Copilot reads the same file
  directly from `.github/instructions/`.
- Its `ruff.toml` (or `[tool.ruff]` in `pyproject.toml`) extends the baseline:
  `extend = ".github/org/ruff.base.toml"`, then adds rules with `extend-select`. Using `select`
  instead would replace the baseline rules, not add to them.
- Its `pyrightconfig.json`, at the root, extends the type-checking baseline:
  `"extends": ".github/org/pyright.base.json"`, then sets its own paths (`include`, `exclude`,
  `extraPaths`) and `pythonVersion`. The baseline holds no paths, because pyright resolves a base
  file's paths relative to that file, not to the repository root.

## Declaring a scheduled task

An AI scheduled task may commit and push only when it is declared (ORG_STANDARDS.md, section 1).
Write the declaration in `ai-tasks/<name>.md`, add `<name>` to the space-separated `ai_tasks` of
each repository it runs on in the workflow matrix, and merge. Merging here, then the sync pull
request in a repository, is the maintainer's approval for that repository. Removing a name from
`ai_tasks` removes the file from that repository on the next sync.

## The dependency update workflow

[ai-deps.yml](../.github/workflows/ai-deps.yml) is a reusable workflow that runs the declared `deps`
task and signs the result as the MyAstroBot GitHub App. It uses the skill in
[skills/maj-dependances](skills/maj-dependances/SKILL.md) straight from this repository's `main`:
the skill is not synced.

To move a repository to it:

1. Install the MyAstroBot App on the repository, and give the repository access to the
   `MYASTROBOT_CLIENT_ID` variable, the `MYASTROBOT_PRIVATE_KEY` secret and the
   `CLAUDE_CODE_OAUTH_TOKEN` secret.
2. Add a caller workflow with a `schedule` and a `workflow_dispatch` trigger (see
   `.github/workflows/ai-deps.yml` in myastroboard).
3. Run it by hand once, then turn off the repository's Claude scheduled task and update the
   *Runner* table of [ai-tasks/deps.md](ai-tasks/deps.md).

## Adding a repository

Add it to the `matrix` of [sync-standards.yml](../.github/workflows/sync-standards.yml), give the
sync token access to it, and add it to the family table in ORG_STANDARDS.md.

## The ORG_SYNC_TOKEN secret

The sync writes to other repositories, which the workflow's own `GITHUB_TOKEN` cannot do. It uses
a fine-grained personal access token stored as the `ORG_SYNC_TOKEN` Actions secret of this
repository:

- **Resource owner**: `myastroboard`
- **Repository access**: only the repositories listed in the workflow matrix
- **Permissions**: Contents: read and write, Pull requests: read and write (Metadata: read is
  added automatically)
- **Expiration**: the token expires; renew it before then, or the sync fails with a 401.

If the organization requires approval for fine-grained tokens, approve it under
Organization settings > Personal access tokens > Pending requests.
