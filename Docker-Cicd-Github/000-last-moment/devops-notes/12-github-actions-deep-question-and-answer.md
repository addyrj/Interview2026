# Github Actions Deep Q&A

## Important scenario Q&A

**Q. Parallel jobs assume another job's output already exists. What changes?**

**A.** Declare dependencies and publish shared outputs explicitly. Check unsuccessful or skipped jobs cannot let promotion continue.

## [261. Contexts in GitHub Actions](../../devops-notes/12-github-actions-deep/261-contexts-in-github-actions.md)

**Q. Tricky interview question**

Why does `jobs.build.if: ${{ steps.x.outputs.ok == 'true' }}` fail while the same expression works inside a step's `if:`?

**A.** Context availability. A job-level `if:` is evaluated before any step of that job exists, so the `steps` context is not available there (only github, needs, vars, inputs). A step-level `if:` runs after earlier steps, so `steps` is available. To gate a whole job on a computed value, produce it in a previous job and read `needs.<job>.outputs`.

**Q1. Name the main contexts.**

**A.** github, env, vars, job, jobs, steps, runner, secrets, strategy, matrix, needs, inputs.

**Q2. Are contexts case-sensitive?**

**A.** Property names are case-insensitive in expressions, but env var names on the runner follow OS rules. Keep them consistent anyway.

**Q3. Context vs environment variable?**

**A.** Contexts are expression-time objects (`${{ }}`) available in YAML; env vars live in the runner shell process. Some data exists in both (`github.sha` and `$GITHUB_SHA`).

**Q4. Why is `secrets` special?**

**A.** Values are masked in logs, not available to fork PRs, and cannot be used in `if:` directly.

**Q5. How do you find out where a context is allowed?**

**A.** The "Context availability" table in GitHub docs; invalid use produces a workflow validation error before the run starts.

## [262. github Context](../../devops-notes/12-github-actions-deep/262-github-context.md)

**Q. Tricky interview question**

A PR from a fork runs your workflow. A step reads `${{ secrets.NPM_TOKEN }}` and `${{ github.token }}`. What do they contain and why?

**A.** For `pull_request` from a fork, secrets (other than the token) are empty and `github.token` is read-only. This protects secrets from malicious PR code. With `pull_request_target` the workflow runs in the base repo context with secrets, which is dangerous if you also check out and run the fork's code; treat that pattern as high risk.

**Q1. Difference between `github.ref`, `ref_name`, `head_ref`?**

**A.** `ref` = full ref (`refs/heads/x`), `ref_name` = short name (`x`), `head_ref` = source branch of a PR (PR events only).

**Q2. What is `github.event`?**

**A.** The full webhook payload, e.g. `github.event.pull_request.number`, `github.event.release.tag_name`. Its shape depends on the event.

**Q3. `github.token` vs `secrets.GITHUB_TOKEN`?**

**A.** Same token. Its scope is controlled by `permissions:`; it expires when the job ends.

**Q4. How to view the whole context?**

**A.** `${{ toJSON(github) }}` in a debug step (not in prod; it may expose tokens in some fields masked but still avoid).

**Q5. Which fields identify a re-run?**

**A.** `run_id` stays the same, `run_attempt` increments on re-run.

## [263. env Context](../../devops-notes/12-github-actions-deep/263-env-context.md)

**Q. Tricky interview question**

`echo "${{ env.TOKEN }}"` and `echo "$TOKEN"` appear to print the same. When is it dangerous to prefer the first form?

**A.** The `${{ }}` form is text-substituted into the script file before bash parses it. If the value contains quotes, `$()` or backticks (for example from `github.event.issue.title` copied into env), the shell treats it as code, which is script injection. The `$TOKEN` form is read as data by the shell. So prefer `$VAR` inside `run:` and keep `${{ env.X }}` for YAML keys such as `with:` and `if:`.

**Q1. `${{ env.X }}` vs `$X`?**

**A.** First is replaced by GitHub before the shell; second is expanded by the shell. Use `$X` in `run:` for safety.

**Q2. Where is the `env` context not available?**

**A.** `jobs.<id>.runs-on`, `jobs.<id>.if`, `jobs.<id>.strategy`, and workflow-level `name`/`on`.

**Q3. How do you create an env var for later steps?**

**A.** `echo "NAME=value" >> "$GITHUB_ENV"`.

**Q4. Are variables inherited by called reusable workflows?**

**A.** No; each workflow has its own env. Pass values via `with:` inputs.

**Q5. Are env values masked in logs?**

**A.** Only if they come from secrets (or `::add-mask::`). Plain values print as-is.

## [264. vars Context](../../devops-notes/12-github-actions-deep/264-vars-context.md)

**Q. Tricky interview question**

The same variable `API_URL` exists at org, repo and environment (`production`) level with three different values. The job has no `environment:` key. Which value is used?

**A.** The repository value. Environment-level variables are only loaded when the job references that environment. Precedence among those available is environment > repository > organization, so with no `environment:` the repo value overrides the org value. Adding `environment: production` switches it to the environment value.

**Q1. `vars` vs `secrets`?**

**A.** `vars` are plain, visible, for config; `secrets` are encrypted, masked, write-only, for credentials.

**Q2. Can `vars` be used in `runs-on` and job `if`?**

**A.** Yes. That is a key advantage over `env`, which cannot be used there.

**Q3. `vars` vs `env:` in YAML?**

**A.** `env:` is versioned with code and scoped by YAML; `vars` live in settings, are shareable across repos and editable without a commit.

**Q4. Are there default variables?**

**A.** Yes, GitHub sets default env vars like `GITHUB_*`, `RUNNER_*`, `CI`. These are not in `vars`.

**Q5. Is there a size limit?**

**A.** Variables are limited in size (about 48 KB each) and count per scope; check current docs. Not for large blobs.

## [265. secrets Context](../../devops-notes/12-github-actions-deep/265-secrets-context.md)

**Q. Tricky interview question**

A secret `TOKEN=abc123` is masked in logs. A step runs `echo ${TOKEN:0:3} ${TOKEN:3}` and the log shows `abc 123`. Why, and how do you prevent it?

**A.** Masking is exact string matching on the full value. Printing parts (or encoded/split forms) bypasses it. Prevention: never print secrets, restrict who can edit workflows (a malicious PR to a workflow can exfiltrate), require environment approvals, use OIDC short-lived credentials, and rotate if exposure is suspected. Registering derived values with `::add-mask::` helps only for values you know.

**Q1. Where can secrets be defined?**

**A.** Organization, repository and environment levels; also separate Dependabot and Codespaces secrets.

**Q2. Are secrets passed to forked PR workflows?**

**A.** No (only a read-only `GITHUB_TOKEN`) for `pull_request`. This blocks theft by malicious forks.

**Q3. How do reusable workflows get secrets?**

**A.** Via `secrets:` (explicit mapping) or `secrets: inherit` in the caller job.

**Q4. Size limit?**

**A.** About 48 KB per secret; for larger content encrypt a file with GPG and store the passphrase as the secret.

**Q5. How to avoid long-lived cloud keys?**

**A.** OIDC federation: the job gets a short-lived token from GitHub and exchanges it for temporary cloud credentials.

## [266. needs Context](../../devops-notes/12-github-actions-deep/266-needs-context.md)

**Q. Tricky interview question**

`test-web` is skipped (no web changes). `deploy` has `needs: [test-api, test-web]` and no `if:`. Does deploy run?

**A.** No. With the implicit `success()` condition, a skipped dependency causes deploy to be skipped too, even though nothing failed. Fix with an explicit condition such as `if: ${{ !cancelled() && !contains(needs.*.result, 'failure') }}` so skipped counts as acceptable but failures still block.

**Q1. What does `needs.<job>.result` contain?**

**A.** One of `success`, `failure`, `cancelled`, `skipped`.

**Q2. Does `needs:` order execution?**

**A.** Yes, jobs without `needs` run in parallel; `needs` creates the dependency graph (DAG).

**Q3. How do you read outputs from a reusable workflow?**

**A.** The caller job uses `needs.<call-job>.outputs.<name>` after the reusable workflow declares `on.workflow_call.outputs`.

**Q4. Can `needs` create cycles?**

**A.** No; GitHub rejects circular dependencies when validating the workflow.

**Q5. Is `needs` available in `jobs.<id>.if`?**

**A.** Yes (with github, vars, inputs), but `steps` and `env` are not.

## [267. runner Context](../../devops-notes/12-github-actions-deep/267-runner-context.md)

**Q. Tricky interview question**

Why can't you write `runs-on: ${{ runner.os }}` and how do you run one job on different OSes?

**A.** `runs-on` selects the runner, so the `runner` context cannot exist yet. Use a build matrix: `strategy.matrix.os: [ubuntu-24.04, windows-2022]` with `runs-on: ${{ matrix.os }}`. Inside the job, `runner.os` then confirms what you got and drives conditional steps.

**Q1. Name `runner` context properties.**

**A.** name, os, arch, temp, tool_cache, debug, environment.

**Q2. What is `runner.temp`?**

**A.** A per-job temporary directory emptied at job start/end; do not use it for persistent data.

**Q3. Hosted vs self-hosted differences?**

**A.** Hosted: fresh VM per job, managed images, per-minute billing for private repos. Self-hosted: your hardware, persistent, you manage security and updates, access to private network.

**Q4. What is `runner.debug`?**

**A.** `1` when debug logging is enabled (re-run with debug); useful to print extra info.

**Q5. Environment variable equivalents?**

**A.** `RUNNER_OS`, `RUNNER_ARCH`, `RUNNER_NAME`, `RUNNER_TEMP`, `RUNNER_TOOL_CACHE`.

## [268. steps Context](../../devops-notes/12-github-actions-deep/268-steps-context.md)

**Q. Tricky interview question**

Step `lint` has `continue-on-error: true` and fails. The next step has `if: steps.lint.conclusion == 'failure'`. Does it run?

**A.** No. `continue-on-error` converts the failure into conclusion `success` while `outcome` stays `failure`. The check should be `steps.lint.outcome == 'failure'`. Also remember the implicit `success()` applies to the job's overall status, which is still success here, so the step is eligible to run.

**Q1. Possible values of outcome/conclusion?**

**A.** `success`, `failure`, `cancelled`, `skipped`.

**Q2. How do you set a step output?**

**A.** Append `name=value` to the file at `$GITHUB_OUTPUT`.

**Q3. Can steps read outputs from a later step?**

**A.** No, only from steps that already ran (earlier in order).

**Q4. Output vs `$GITHUB_ENV`?**

**A.** Output is namespaced, read through the `steps` context, can be exported at job level; `$GITHUB_ENV` creates env vars for later steps with global names.

**Q5. Are outputs always strings?**

**A.** Yes. Use `fromJSON()` for structured data and compare booleans as `'true'`.

## [269. inputs Context](../../devops-notes/12-github-actions-deep/269-inputs-context.md)

**Q. Tricky interview question**

A boolean input `dry_run` defaults to `false`. A step has `if: github.event.inputs.dry_run == false`. It never runs when dry_run is false. Why?

**A.** In `github.event.inputs` all values are strings, so `'false' == false` coerces differently: the string `'false'` converts to NaN/0-like comparison and the expression is not what you intended. Use the typed `inputs` context: `if: ${{ !inputs.dry_run }}` or compare string explicitly: `github.event.inputs.dry_run == 'false'`.

**Q1. Which triggers provide `inputs`?**

**A.** `workflow_dispatch` and `workflow_call`.

**Q2. Input types?**

**A.** `string`, `boolean`, `number`, `choice` (dispatch only), `environment` (dispatch only).

**Q3. `inputs` vs `github.event.inputs`?**

**A.** `inputs` preserves types and works for both triggers; `github.event.inputs` is dispatch only and all strings.

**Q4. How to trigger with inputs from CLI/API?**

**A.** `gh workflow run file.yml -f key=value` or the REST `workflow_dispatch` endpoint with an `inputs` object.

**Q5. How does a reusable workflow return values?**

**A.** Declare `on.workflow_call.outputs` mapped to job outputs; caller reads `needs.<job>.outputs`.

## [270. Expressions in Actions](../../devops-notes/12-github-actions-deep/270-expressions-in-actions.md)

**Q. Tricky interview question**

`${{ github.event_name == 'push' && '' || 'fallback' }}` returns `fallback` on push, not the empty string. Why?

**A.** The `&& ... ||` idiom relies on the middle value being truthy. An empty string is falsy, so `a && '' ` yields `''`, and then `'' || 'fallback'` picks `'fallback'`. The same happens for `0`, `false` and `null`. If the middle can be falsy, restructure the logic (compute with two steps, or use `format`/`fromJSON` tricks) instead of the pseudo-ternary.

**Q1. When do I need `${{ }}`?**

**A.** In every key except `if:` (and a few that implicitly evaluate), e.g. `with:`, `env:`, `run:`, `runs-on`.

**Q2. What types exist?**

**A.** boolean, null, number, string, array, object.

**Q3. How does truthiness work?**

**A.** Falsy: `false`, `0`, `-0`, `''`, `null`. Everything else (including `'false'` string and empty arrays/objects) is truthy.

**Q4. What is the difference between expression and shell evaluation?**

**A.** Expressions run on GitHub's side before the script is created; the shell runs on the runner later. Expression output is pasted into the script text.

**Q5. How to debug expressions?**

**A.** `echo '${{ toJSON(github) }}'` carefully, set `ACTIONS_STEP_DEBUG=true` secret, or re-run with debug logging enabled.

## [271. Expression Syntax ${{ }}](../../devops-notes/12-github-actions-deep/271-expression-syntax.md)

**Q. Tricky interview question**

`if: ${{ matrix.os }} == 'ubuntu-latest'` — job always runs even on windows. Why?

**A.** When `${{ }}` is mixed with other text, GitHub treats the whole value as a string: `"ubuntu-latest == 'ubuntu-latest'"` (or `"windows-latest == 'ubuntu-latest'"`). Any non-empty string is truthy, so the step runs every time. Write `if: matrix.os == 'ubuntu-latest'`.

**Q1. What is the difference between an expression and a shell variable?**

**A.** An expression `${{ }}` is evaluated by GitHub before the step starts and pasted as text. A shell variable `$VAR` is evaluated by bash while the step runs.

**Q2. Do you need `${{ }}` in `if:`?**

**A.** No. `if:` is automatically evaluated as an expression. Braces are optional there, but required in most other keys (`env`, `with`, `run`, `name`).

**Q3. Which literal types exist?**

**A.** boolean (`true`/`false`), null, number (including hex and exponent), and string (single quotes; escape a quote by doubling it `''`).

**Q4. What is the object filter `*`?**

**A.** `github.event.commits.*.message` returns an array of the `message` from every commit. Often combined with `contains()` or `toJSON()`.

**Q5. How is script injection through expressions prevented?**

**A.** Never interpolate untrusted data (issue titles, PR body, branch names) into `run:`. Assign it to an environment variable and reference the shell variable; also limit `GITHUB_TOKEN` permissions.

## [272. Operators in Expressions](../../devops-notes/12-github-actions-deep/272-operators-in-expressions.md)

**Q. Tricky interview question**

`if: github.event.inputs.dry_run == false` never skips the step when you set dry_run to false in the UI. Why?

**A.** `workflow_dispatch` inputs arrive as strings (`'false'`), not booleans, in the `github.event.inputs` context. `'false' == false` coerces: boolean becomes number 0, the string `'false'` becomes NaN, so the comparison is false. Use `inputs.dry_run` (typed boolean input) or compare to the string `'false'`.

**Q1. List the comparison and logical operators.**

**A.** `<`, `<=`, `>`, `>=`, `==`, `!=` for comparison; `!`, `&&`, `||` for logic; `( )` grouping; `.` and `[ ]` for property access.

**Q2. Is `==` case-sensitive?**

**A.** No, string comparisons ignore case.

**Q3. What does `||` return?**

**A.** Not just a boolean. It returns the first truthy operand (or the last operand), so `inputs.x || 'default'` works as a default.

**Q4. What is falsy?**

**A.** `false`, `0`, `-0`, `''`, `""` (empty string) and `null`. Objects and arrays are always truthy.

**Q5. How do you write a ternary?**

**A.** There is no `?:`. Use `cond && valueIfTrue || valueIfFalse` and make sure valueIfTrue is truthy.

## [273. Functions in Expressions](../../devops-notes/12-github-actions-deep/273-functions-in-expressions.md)

**Q. Tricky interview question**

A cleanup step has `if: steps.test.outcome == 'failure'` but never runs when tests fail. Why?

**A.** A step with an `if:` that has no status-check function is wrapped as `success() && (your condition)`. After the failed test step, `success()` is false, so the step is skipped. Use `if: always() && steps.test.outcome == 'failure'` (or `failure() && ...`).

**Q1. Difference between `steps.x.outcome` and `steps.x.conclusion`?**

**A.** `outcome` is the raw result before `continue-on-error` is applied; `conclusion` is the result after it. Both can be success, failure, cancelled, skipped.

**Q2. What does `always()` do vs `failure()`?**

**A.** `always()` runs the step even if cancelled or failed; `failure()` runs only when a previous step/job failed. `always()` can run after a cancel, so prefer `!cancelled()` when you do not want that.

**Q3. What does `hashFiles` return when nothing matches?**

**A.** An empty string. Cache keys then collide, so check patterns.

**Q4. Why `fromJSON`?**

**A.** Outputs and inputs are strings. `fromJSON` parses a JSON string to an object/array/number/boolean so you can build matrices or compare numbers.

**Q5. How do you debug a context?**

**A.** `echo '${{ toJSON(github) }}'` (never print `secrets` context; secrets are masked but do not rely on it).

## [274. Environment Variables](../../devops-notes/12-github-actions-deep/274-environment-variables.md)

**Q. Tricky interview question**

You set `NODE_ENV: production` at workflow level and `NODE_ENV: test` at step level, then the step runs `npm test` but the next step shows `production`. Is something wrong?

**A.** No, that is expected. Step-level env applies only to that step and has the highest precedence, but it does not persist. The next step falls back to job/workflow values. To persist a value across steps use `$GITHUB_ENV`.

**Q1. What are the 3 scopes and precedence?**

**A.** workflow, job, step. The narrowest scope overrides the wider.

**Q2. `env` vs `vars` vs `secrets`?**

**A.** `env` is inline config written in YAML, `vars` are configuration variables stored in repo/org/environment settings (not secret), `secrets` are encrypted and masked in logs.

**Q3. Are env values always strings?**

**A.** Yes. `PORT: 3000` becomes the string `"3000"`; booleans too (`"true"`).

**Q4. Why pass untrusted data through env?**

**A.** With `run: echo ${{ github.event.issue.title }}` the text is pasted into the script (injection). Through env, the shell treats it as one variable value.

**Q5. Does a child process inherit env?**

**A.** Yes, `npm test` and anything it spawns inherit the step environment.

## [275. Default Environment Variables](../../devops-notes/12-github-actions-deep/275-default-environment-variables.md)

**Q. Tricky interview question**

Why does `echo "BUILD=1" >> $GITHUB_ENV` not make `$BUILD` available in the SAME step?

**A.** `GITHUB_ENV` is read by the runner after the step finishes, and injected into the environment of subsequent steps. The current step process already started with its env. Use a normal `export BUILD=1` for the current step plus `$GITHUB_ENV` for later ones.

**Q1. Is `CI=true` set on GitHub Actions?**

**A.** Yes, always, together with `GITHUB_ACTIONS=true`.

**Q2. Difference between `$GITHUB_SHA` and `${{ github.sha }}`?**

**A.** Same value. The first is read by bash at run time; the second is substituted by GitHub before the step starts and works in non-shell keys like `with:` and `if:`.

**Q3. Which variable points to checked-out code?**

**A.** `GITHUB_WORKSPACE`, normally `/home/runner/work/<repo>/<repo>`.

**Q4. What are `GITHUB_OUTPUT`, `GITHUB_PATH`, `GITHUB_STEP_SUMMARY`?**

**A.** File paths. Append `name=value` to GITHUB_OUTPUT for step outputs, a directory to GITHUB_PATH to extend PATH, markdown to GITHUB_STEP_SUMMARY to render a summary.

**Q5. Can default variables be used in `if:`?**

**A.** Not as `$VAR`; `if:` is an expression, so use the contexts (`github.ref`, `runner.os`).

## [276. Setting Custom Env Variables](../../devops-notes/12-github-actions-deep/276-setting-custom-env-variables.md)

**Q. Tricky interview question**

A step does `echo "TOKEN=$X" >> $GITHUB_ENV` in a pull request from a fork, and a later step runs the contributor's code. What is the risk?

**A.** Data controlled by an attacker can define env variables for later steps, including `NODE_OPTIONS` or `PATH`, leading to arbitrary code execution in the job (and token theft if secrets are present). The fix is not to write untrusted data to `GITHUB_ENV`, use least-privilege `permissions`, and avoid `pull_request_target` with checkout of fork code.

**Q1. How do you pass a value from step A to step B?**

**A.** `GITHUB_ENV` (as `$NAME`) or `GITHUB_OUTPUT` (as `steps.a.outputs.name`).

**Q2. Between jobs?**

**A.** Job-level `outputs:` mapped from step outputs, read via `needs.<job>.outputs.<name>`. Values are strings, limited in size.

**Q3. What are `vars`?**

**A.** Configuration variables set in repo, org or environment settings; readable via `${{ vars.NAME }}`; not encrypted.

**Q4. How to set a multi-line value?**

**A.** `NAME<<DELIM` newline, value lines, then `DELIM` on its own line, appended to `GITHUB_ENV`.

**Q5. Are `::set-env` commands still supported?**

**A.** No, they were disabled for security; use environment files.

## [277. Secrets — Complete Guide](../../devops-notes/12-github-actions-deep/277-secrets-complete-guide.md)

**Q. Tricky interview question**

Secrets are masked in logs, so is it safe for a workflow to run code from any contributor's pull request?

**A.** No. Masking only hides exact text in logs. Malicious code in the PR can send `$SECRET` to an attacker's server over the network or encode it (base64, reversed) to bypass masking. That is why fork PRs do not receive secrets, why environments need approvals, and why you must not combine `pull_request_target` with checking out untrusted code.

**Q1. How are secrets stored?**

**A.** Encrypted (libsodium sealed boxes) before reaching GitHub and decrypted only on the runner for the job.

**Q2. Can you read a secret back in the UI?**

**A.** No. You can only update or delete it.

**Q3. Secret size limit?**

**A.** 48 KB per secret; for larger files, encrypt with gpg and store the passphrase as the secret.

**Q4. Are secrets passed to reusable workflows automatically?**

**A.** Not unless you pass them explicitly or use `secrets: inherit`.

**Q5. How do you reduce secrets risk?**

**A.** OIDC short-lived creds, environment protection, least privilege, rotation, no secrets in forks, secret scanning and push protection.

## [278. GitHub Secrets Setup](../../devops-notes/12-github-actions-deep/278-github-secrets-setup.md)

**Q. Tricky interview question**

You rotated `DOCKERHUB_TOKEN` in the UI but the old workflow run is still using the old token. Why?

**A.** Secret values are resolved when a job starts. A run already in progress (or a re-run of an older attempt) keeps the value it received at start; and for a re-run, GitHub re-reads current secrets only for a fresh job start. Always revoke the old token at the provider (Docker Hub) too; updating GitHub alone does not invalidate it.

**Q1. Where do you add repository secrets?**

**A.** Settings > Secrets and variables > Actions > New repository secret, or `gh secret set`.

**Q2. Can you edit a secret's value?**

**A.** You can overwrite it, never view it.

**Q3. Do secrets exist for pull requests from forks?**

**A.** No (except `GITHUB_TOKEN` with read-only), unless you use risky triggers.

**Q4. Difference between repository secret and environment secret?**

**A.** Repository secrets are available to all jobs; environment secrets only to jobs that reference that environment (and pass its protection rules).

**Q5. How do you list secrets?**

**A.** `gh secret list` shows names and update times only.

## [279. Organization Secrets](../../devops-notes/12-github-actions-deep/279-organization-secrets.md)

**Q. Tricky interview question**

You rotated an org secret but one repo keeps failing with the old token. What do you check?

**A.** (1) A repository- or environment-level secret with the same name overrides the org secret. (2) The repo may not be in the allowed list. (3) The run may be a re-run or a workflow from a stale branch that references a different name. (4) Dependabot runs use the separate Dependabot secret store. Delete the overriding secret or update it.

**Q1. Who can manage organization secrets?**

**A.** Organization owners (and users with custom roles allowing it).

**Q2. What are the visibility options?**

**A.** All repositories, private repositories (and internal), selected repositories.

**Q3. Precedence if names clash?**

**A.** Environment secret beats repository secret beats organization secret.

**Q4. Do reusable workflows receive org secrets?**

**A.** Only if the caller passes them (`secrets:` mapping or `secrets: inherit`).

**Q5. Can you create them by API/CLI?**

**A.** Yes: `gh secret set NAME --org ORG --repos a,b` or the REST API with encrypted payload.

## [280. Environment Secrets](../../devops-notes/12-github-actions-deep/280-environment-secrets.md)

**Q. Tricky interview question**

A job has `environment: production` but the approval is pending for 2 days. Do the earlier steps in the same job run in the meantime?

**A.** No. The whole job waits; the approval gate is evaluated before the job starts, so no step runs and no environment secrets are exposed until approval. Other jobs without that environment keep running. Pending runs time out after 30 days.

**Q1. What protection rules exist?**

**A.** Required reviewers (up to 6), wait timer, deployment branch/tag restrictions, and custom protection rules via GitHub Apps.

**Q2. Which wins for the same name: repo or environment secret?**

**A.** Environment secret.

**Q3. Can you reference environment secrets in `needs` jobs?**

**A.** Only in the job that declares the environment.

**Q4. How do you create one with CLI?**

**A.** `gh secret set NAME --env production`.

**Q5. Does `environment:` help the deployment history?**

**A.** Yes. GitHub records deployments per environment, with the URL, shown on the repo's Deployments page.

## [281. secrets.GITHUB_TOKEN](../../devops-notes/12-github-actions-deep/281-secrets-github-token.md)

**Q. Tricky interview question**

Your release workflow creates a tag with `GITHUB_TOKEN`, and a separate workflow `on: push: tags` never runs. Why, and how do you fix it?

**A.** Events created by `GITHUB_TOKEN` intentionally do not trigger other workflows, to avoid recursive runs. Fix by using a GitHub App installation token or a fine-grained PAT for the tag push, or call the second workflow via `workflow_call` / `workflow_dispatch` (which are allowed).

**Q1. Do you need to create `GITHUB_TOKEN`?**

**A.** No, it is generated per job automatically.

**Q2. How do you limit it?**

**A.** `permissions:` at workflow or job level; once any permission is specified, the unspecified ones become `none`. Org/repo setting can make the default read-only.

**Q3. Difference from a PAT?**

**A.** GITHUB_TOKEN is repo-scoped, auto-expiring, not tied to a person; PAT is long-lived, user-scoped.

**Q4. Is it the same as `github.token`?**

**A.** Yes, same value.

**Q5. Which permission for OIDC to AWS?**

**A.** `id-token: write` (separate from GITHUB_TOKEN usage but configured in the same `permissions:` block).

## [282. Artifact Upload + Download](../../devops-notes/12-github-actions-deep/282-artifact-upload-download.md)

**Q. Tricky interview question**

`deploy` job downloads artifact `web-dist` but fails with "Artifact not found" even though `build` succeeded. Name two causes.

**A.** (1) The upload happened with a different name (typo, or name included a matrix value / run id the download doesn't know). (2) The upload step was skipped or found no files (`if-no-files-found: ignore` hides it), or the jobs are not linked with `needs`, so deploy started before upload finished. Also, in v4, a download from a different workflow run needs `run-id` and a token with `actions: read`.

**Q1. Artifact vs cache?**

**A.** Cache speeds up repeated dependency downloads (keyed, best effort). Artifact preserves outputs of a specific run for later jobs and for humans.

**Q2. Default retention?**

**A.** 90 days (repo/org setting can reduce); override with `retention-days`.

**Q3. How to download from CLI?**

**A.** `gh run download <run-id> -n web-dist`.

**Q4. Are artifacts private?**

**A.** Visible to anyone who can read the repo (public repo: public). Never upload secrets.

**Q5. Difference between v3 and v4?**

**A.** v4 is faster, artifacts are immutable (cannot upload twice with the same name), up to 500 per job, and download across runs needs an explicit `run-id` and token.

## [283. actions/upload-artifact](../../devops-notes/12-github-actions-deep/283-actions-upload-artifact.md)

**Q. Tricky interview question**

You upload a shell script `deploy.sh` (executable) as an artifact, download it in another job and `./deploy.sh` gives "Permission denied". Why?

**A.** The artifact service zips files and does not preserve Unix permissions (the executable bit is lost). Either `chmod +x` after download, or `tar` the files before upload and extract after download, which keeps permissions.

**Q1. What are the key inputs?**

**A.** `name`, `path` (required), `if-no-files-found` (warn/error/ignore), `retention-days`, `compression-level`, `overwrite`, `include-hidden-files`.

**Q2. What does the action output?**

**A.** `artifact-id`, `artifact-url` (and in newer versions `artifact-digest`; check the README).

**Q3. Can you upload from multiple jobs with the same name in v4?**

**A.** No, names must be unique per run unless `overwrite: true`; for merging use `pattern` + `merge-multiple` on download or `upload-artifact/merge`.

**Q4. Does it work on self-hosted runners?**

**A.** Yes, but the runner needs outbound access to the Actions artifact service; on GHES v4 may not be supported.

**Q5. How do you run it after a failed step?**

**A.** `if: always()` or `if: ${{ !cancelled() }}`.

## [284. actions/download-artifact](../../devops-notes/12-github-actions-deep/284-actions-download-artifact.md)

**Q. Tricky interview question**

Your `deploy` job downloads `web-dist` successfully, but the site shows a blank page. `ls` shows `dist/web-dist/index.html` inside the download folder. What happened?

**A.** With a single `name`, files are extracted directly into `path`. But if you used `pattern` or no name, each artifact is placed in a sub-folder named after it, so rsync copied `dist/` including the extra `web-dist/` directory level and Nginx root pointed to the wrong folder. Fix: use `name: web-dist` with `path: dist`, or `merge-multiple: true`, or rsync from `artifacts/web-dist/`. Also check `upload-artifact` path: the least common ancestor of uploaded files becomes the zip root.

**Q1. Why do we need download-artifact at all?**

**A.** Jobs run on separate fresh runners with no shared disk. Artifacts are the official way to move files between jobs (and from a run to a human).

**Q2. Difference between `name` and `pattern`?**

**A.** `name` fetches exactly one artifact; `pattern` is a glob that selects many. Without both, all artifacts of the run are downloaded.

**Q3. What does `merge-multiple` do?**

**A.** When several artifacts are downloaded, it merges their contents into one folder instead of one sub-folder each. Conflicting file names get overwritten, so keep names unique.

**Q4. How do you download an artifact from a different workflow run?**

**A.** Set `run-id` (and `repository` if another repo) plus `github-token` with `actions: read`. Often used by a `workflow_run` triggered deploy workflow.

**Q5. Is artifact data secure?**

**A.** Anyone with read access to the repo can download artifacts of its runs, and they appear in the UI. Never upload `.env`, SSH keys or tokens. Artifacts expire after the retention period (default up to 90 days, configurable).

## [285. Caching in GitHub Actions](../../devops-notes/12-github-actions-deep/285-caching-in-github-actions.md)

**Q. Tricky interview question**

Your cache step shows "Cache restored from key" but the build is still slow, and a teammate says the cache "is poisoned" after a bad dependency got cached. How do you reason about and fix it?

**A.** A hit only means the archive was restored, not that it is correct. Since keys are immutable, a bad cache stays until it expires or the key changes. Fix by bumping a manual version prefix in the key (`v2-npm-...`), deleting the cache via the Actions UI or `gh cache delete`, and by using `npm ci` (which verifies against the lockfile) instead of trusting cached `node_modules`. Security-wise, restrict who can write caches: caches from PRs of forks are isolated, and a branch can read caches from its base branch and default branch only.

**Q1. Cache vs artifact?**

**A.** Cache = speed optimization across runs, best-effort, may disappear. Artifact = deliberate output of a run, stored for download or later jobs, guaranteed for its retention period.

**Q2. What are the cache size limits and eviction rules?**

**A.** 10 GB per repository by default; caches not accessed for 7 days are removed; when the limit is exceeded, least recently used are evicted. (Limits can differ per plan or settings; verify in current docs.)

**Q3. Which caches can a branch read?**

**A.** Its own branch, its base branch (for PRs), and the default branch. Sibling feature branches cannot read each other's caches. So warm the cache on `main`.

**Q4. Why `npm ci` plus cache of `~/.npm` instead of caching `node_modules`?**

**A.** `npm ci` deletes `node_modules` anyway and guarantees lockfile accuracy; the cache just avoids downloads.

**Q5. How do you speed up Docker builds with Actions cache?**

**A.** Use buildx with `cache-from: type=gha` and `cache-to: type=gha,mode=max` so layers are reused across runs.

## [286. actions/cache](../../devops-notes/12-github-actions-deep/286-actions-cache.md)

**Q. Tricky interview question**

The tests fail at step 10, so the job fails. The cache step was early and the cache was a miss. Next run is again a miss. Why, and how do you fix it?

**A.** The implicit post-save step only runs when the job succeeds, so a failing job never saves the cache, and every retry starts cold. Fix: split into `actions/cache/restore` plus `actions/cache/save` with `if: always()` (or right after the install step, as in the advanced example). Be careful to save only trustworthy content, because saving after failure may cache broken partial state; saving right after a successful install step is the safest.

**Q1. What is `cache-hit` exactly?**

**A.** A string output, `'true'` when the exact `key` matched, `'false'` on restore-key match, empty if none.

**Q2. Why split restore and save?**

**A.** To control when saving happens (e.g. on failure, only on main) and to avoid saving from PR jobs. Also lets separate jobs restore without ever saving.

**Q3. How does `hashFiles()` behave?**

**A.** It hashes the content of matching files (glob relative to workspace) with SHA-256; returns empty string if nothing matches, which then produces a weak key; always verify the glob matches.

**Q4. Can two jobs write the same key?**

**A.** First one wins; later saves emit a warning because cache entries are immutable.

**Q5. Security of caches?**

**A.** Caches are scoped by branch; fork PRs cannot write to the base repo cache. Still, a compromised workflow on a branch can poison its own scope, so don't cache executables you later run with high privileges on the default branch.

## [287. Cache Key Strategy](../../devops-notes/12-github-actions-deep/287-cache-key-strategy.md)

**Q. Tricky interview question**

You changed `package.json` (a new dependency) but forgot to commit the updated `package-lock.json`. CI still shows a cache hit and installs old dependencies. Why does this show up as a "works on CI, fails on prod" bug, and what key rule protects you?

**A.** The key hashes only the lockfile, so unchanged lockfile => same key => same cache. With `npm ci`, a mismatch between `package.json` and lockfile actually fails the install, which is the safety net. With `npm install`, it would silently resolve something different. Rule: hash the file that is the source of truth (lockfile), use `npm ci`, and never hash only `package.json` unless you also have no lockfile. For apps without a lockfile, hash both and pin versions.

**Q1. What makes a good cache key?**

**A.** Deterministic, derived from content-defining files, includes OS/arch/tool version, and has a manual version prefix for forced invalidation.

**Q2. Why can't we update an existing cache entry?**

**A.** Keys are immutable in the cache service to avoid races between concurrent jobs; to update, create a new key.

**Q3. How do you invalidate all caches quickly?**

**A.** Bump the prefix (`v2-`), or delete caches with `gh cache delete --all` / the Actions UI.

**Q4. When is `github.sha` in a key appropriate?**

**A.** For incremental build outputs where each commit may add small changes; combine with restore-keys so the previous commit's cache is used as a start.

**Q5. How do keys interact with branch scoping?**

**A.** Lookup checks the current branch, then base/default branch caches. Feature branches reuse main's caches, so the same key format across branches is important.

## [288. Cache Restore Keys](../../devops-notes/12-github-actions-deep/288-cache-restore-keys.md)

**Q. Tricky interview question**

Your logs say "Cache restored from key: npm-Linux-aaa111", but `steps.c.outputs.cache-hit` is `'false'`. A colleague says that is a bug. Is it?

**A.** No. `cache-hit` is `'true'` only when the exact `key` matched. Here a restore-key prefix matched an older entry (`aaa111`), so files were restored, `cache-hit` is `'false'`, and the post step will save a new cache under the current key. Conditions like `if: steps.c.outputs.cache-hit != 'true'` for "install" are therefore correct: you still run the install to fix the delta. A key point to add in the interview: the empty string appears when nothing matched at all.

**Q1. What is the lookup order?**

**A.** Exact key, then each restore key in order; for prefix matches the newest cache with that prefix.

**Q2. Is the restored cache saved again under the old key?**

**A.** No. It is saved under the new exact key, as long as the job succeeds.

**Q3. Can restore-keys cross branches?**

**A.** Scope rules still apply: current branch, base branch, default branch. A PR's job can restore from `main` caches, but not from sibling feature branches.

**Q4. Why use `restore-keys` with a build cache but not with, say, a compiled binary used for deploy?**

**A.** Build tools know how to reuse partial state safely; a deploy binary must match source exactly, so use an exact key or artifacts.

**Q5. Does a restore-key hit reduce correctness risk?**

**A.** It slightly increases it (stale files). Mitigate with `npm ci`/clean steps, version prefix and periodic invalidation.

## [289. Job Outputs](../../devops-notes/12-github-actions-deep/289-job-outputs.md)

**Q. Tricky interview question**

Job `deploy` has `needs: build`, and `build` has `needs: meta`. Deploy uses `${{ needs.meta.outputs.tag }}` and gets an empty string. Why?

**A.** `needs.<id>` contains only the jobs listed directly in that job's own `needs`. Transitive dependencies are not included in the context. Fix: `needs: [meta, build]`, or forward the value (`build` re-exposes it as its own output). Another cause could be that `meta` failed/skipped, giving empty values; also check the job-level `outputs:` mapping exists, because step outputs alone do not cross job boundaries.

**Q1. Difference between step outputs and job outputs?**

**A.** Step outputs live within a job (`steps.<id>.outputs`). Job outputs are explicitly declared and exposed to other jobs via `needs`.

**Q2. How do you set an output from a shell step?**

**A.** Append `name=value` to the file `$GITHUB_OUTPUT`.

**Q3. What data types are possible?**

**A.** Only strings. Use JSON and `fromJSON()` / `toJSON()` for structured data.

**Q4. Can a reusable workflow expose outputs?**

**A.** Yes, through `on.workflow_call.outputs`, mapped from its jobs' outputs; callers read `needs.<call_job>.outputs`.

**Q5. Why use env: instead of direct `${{ }}` in `run`?**

**A.** Direct interpolation pastes text into the script, enabling script injection if the value is attacker-controlled (branch name, PR title). Env variables are passed as data.

## [290. Step Outputs](../../devops-notes/12-github-actions-deep/290-step-outputs.md)

**Q. Tricky interview question**

A step writes `echo "msg=hello world" >> $GITHUB_OUTPUT` and the next step prints `${{ steps.a.outputs.msg }}` and sees `hello world` fine. But when the message comes from `git log -1 --pretty=%B` containing a newline, only the first line shows. Why and how to fix?

**A.** The output file format is one `name=value` per line, so a newline ends the value and the extra lines are parsed as garbage or ignored. Use the multi-line syntax `name<<DELIMITER` / value / `DELIMITER`. If the content can be attacker-controlled, use a random delimiter (as in the example) so the content cannot contain the terminator and inject extra outputs. This is a known injection vector.

**Q1. How is a step output different from `$GITHUB_ENV`?**

**A.** `$GITHUB_ENV` sets environment variables for all later steps in the job, with no namespacing. Outputs are namespaced by step id and can be mapped to job outputs.

**Q2. What is `steps.<id>.outcome` used for?**

**A.** The real result (`success`, `failure`, `cancelled`, `skipped`) before `continue-on-error`; `conclusion` is the result after it.

**Q3. How do JavaScript actions set outputs?**

**A.** With `core.setOutput('name', value)` from `@actions/core`, which writes to `$GITHUB_OUTPUT`.

**Q4. How to hide a value in logs?**

**A.** `echo "::add-mask::$VALUE"` before printing; do not put masked secrets in outputs.

**Q5. Can step outputs be used in `if:`?**

**A.** Yes: `if: steps.check.outputs.changed == 'true'`.

## [291. Passing Data Between Jobs](../../devops-notes/12-github-actions-deep/291-passing-data-between-jobs.md)

**Q. Tricky interview question**

You need to share a 700 MB Docker image tarball between `build` and `scan` jobs. Artifact upload takes 4 minutes. What is a better design?

**A.** Push the image to a registry (GHCR/ECR) from `build` under an immutable tag or digest, pass the digest as a job output, and let `scan` and `deploy` pull it. Registries use layer deduplication, so only changed layers move, which is much faster than zipping a whole tarball. If the image must not be published before scanning, push to a temporary tag or a private staging repo and promote/retag after the scan passes. Artifacts remain suitable for small files (reports, bundles).

**Q1. Name the ways to pass data between jobs.**

**A.** Job outputs (small strings), artifacts (files), registry/external storage (images and large data), and caches only for speed.

**Q2. Why can't I use environment variables across jobs?**

**A.** Each job runs on its own runner (new VM or container), so process and file state are not shared.

**Q3. How would you pass a JSON list of services to build in a matrix?**

**A.** Output a JSON string from a planning job and use `fromJSON(needs.plan.outputs.services)` in `strategy.matrix`.

**Q4. How to ensure the deployed artifact is the tested one?**

**A.** Build once, publish with an immutable identifier (digest/checksum), deploy by that identifier, and verify before deploy.

**Q5. How are secrets handled between jobs?**

**A.** They are not passed. Every job that needs a secret reads it from `secrets` (or an environment). Outputs containing secrets get redacted or are a leak risk.

## [292. Matrix Strategy](../../devops-notes/12-github-actions-deep/292-matrix-strategy.md)

**Q. Tricky interview question**

Your matrix is `node: [18, 20]` and you add `include: - node: 22`. Another time you add `include: - os: windows-latest` with no other keys. What happens in each case?

**A.** Case 1: `node: 22` does not match any existing combination on all original keys, so it becomes a new, separate job (22). Case 2: `include` entries first try to attach to existing combinations: if adding the keys would not overwrite an original matrix value, they are added to every matching combo. Here `os` is a new key not present in original matrix, so `os: windows-latest` is added to all existing combinations (it does not create a new job). To get an extra Windows job, you must also specify `node:` in that include entry (with a value not in the original matrix or combined to create a distinct entry). Include never overwrites original matrix values but may overwrite values added by earlier includes.

**Q1. What does `fail-fast` do?**

**A.** When true (default), a failing job cancels other running or queued matrix jobs. False lets all finish.

**Q2. How many jobs can a matrix make?**

**A.** Up to 256 per workflow run.

**Q3. How to create a dynamic matrix?**

**A.** Compute a JSON string in an earlier job and use `matrix: ${{ fromJSON(needs.plan.outputs.matrix) }}`.

**Q4. How do I run a job only once, not per matrix entry?**

**A.** Put it in a separate job outside the matrix, with `needs`, or condition with `if: matrix.coverage`.

**Q5. Where is a matrix value usable?**

**A.** In `runs-on`, `name`, `steps`, `env`, `if`, `container`, and `services` via the `matrix` context.

## [293. Matrix Build](../../devops-notes/12-github-actions-deep/293-matrix-build.md)

**Q. Tricky interview question**

You have a 3-service matrix. Service `api` fails, but `web` and `fastapi` already pushed their images. Branch protection requires "build-ok". The deploy job is skipped. What state are you in, and what protects production?

**A.** The registry now holds images for two services with the new SHA, but not `api`. Because `deploy` has `needs: build-ok` and `build-ok` fails when any matrix job fails, nothing is rolled out, so production keeps running the previous consistent set. Unused SHA-tagged images are harmless (clean them with lifecycle rules). Had deploy depended on individual jobs with `if: always()`, you could deploy a mixed version set. This is why the aggregator pattern and immutable SHA tags matter.

**Q1. How do you pass different build contexts to each matrix job?**

**A.** Use `include:` entries with custom keys (context, dockerfile) and read them as `matrix.context`.

**Q2. How to build only changed services?**

**A.** A `changes` job computes a JSON list (using `git diff` or a paths-filter action), outputs it, and the build job uses `matrix: ${{ fromJSON(needs.changes.outputs.services) }}`.

**Q3. How do you make multi-arch images with a matrix?**

**A.** Build each platform in its own job (pushing by digest), then a final job runs `docker buildx imagetools create` to merge them into one manifest list.

**Q4. Why `fail-fast: false` for builds?**

**A.** You see all failing services at once instead of fixing one at a time.

**Q5. How to limit cost?**

**A.** Use caches, `max-parallel`, path filters, and cancel obsolete runs with `concurrency`.

## [294. Parallel Jobs](../../devops-notes/12-github-actions-deep/294-parallel-jobs.md)

**Q. Tricky interview question**

You have 30 parallel jobs but only 20 start at once, and the PR takes much longer than the slowest job. Why, and what are the options?

**A.** Concurrent job quota (20 on the free plan; plan dependent) means 10 jobs sit in Queued, so total time is roughly two waves. Options: reduce the number of jobs (merge tiny ones, a job has about 30-60 seconds of startup overhead), use `max-parallel` to avoid one matrix starving others, upgrade plan or use larger runners / self-hosted runners, and cancel stale runs via `concurrency`. Parallel does not mean unlimited; the tradeoff is startup cost per job vs. wall-clock savings.

**Q1. Are jobs parallel or sequential by default?**

**A.** Parallel. Sequential order requires `needs`.

**Q2. Do parallel jobs share files?**

**A.** No. Each has its own runner and file system. Use artifacts/outputs.

**Q3. What stops two runs from deploying simultaneously?**

**A.** A `concurrency` group with `cancel-in-progress: false` (queues; note only one pending run is kept per group, older pending ones are cancelled).

**Q4. How does a failing job affect others?**

**A.** Independent jobs continue. Jobs that `needs` it are skipped unless `if: always()` / `!cancelled()` is used.

**Q5. How to speed up one slow test job?**

**A.** Shard it with a matrix and a test runner that supports sharding (Jest `--shard`, pytest-xdist or `pytest-split`).

## [295. Sequential Jobs](../../devops-notes/12-github-actions-deep/295-sequential-jobs.md)

**Q. Tricky interview question**

`deploy` has `needs: [test]` and `if: always()`. The `test` job fails. Does `deploy` run? What if you wrote `if: success()` or nothing?

**A.** With `if: always()` yes, deploy runs even though tests failed, which is dangerous. With no `if` at all, the implicit condition is `success()`, so deploy is skipped when a needed job did not succeed. The key rule: if your `if:` contains a status-check function (`always()`, `failure()`, `cancelled()`, `success()`), the implicit `success()` is NOT added. A plain `if: github.ref == 'refs/heads/main'` (no status function) still gets the implicit `success() &&`. A safe pattern for gated jobs is `if: ${{ !cancelled() && needs.test.result == 'success' }}`.

**Q1. How do you run job B after job A?**

**A.** `needs: A` in job B.

**Q2. What if A fails?**

**A.** B is skipped (default). Override with `if: always()` or `if: failure()`.

**Q3. Can `needs` take a list?**

**A.** Yes, `needs: [a, b]` waits for all listed jobs.

**Q4. How do you require manual approval between stages?**

**A.** Attach an `environment` with required reviewers to the later job.

**Q5. How to pass the built output to later stages?**

**A.** Artifacts for files, job outputs for small values, a registry for images.

## [296. Job Dependencies (needs:)](../../devops-notes/12-github-actions-deep/296-job-dependencies-needs.md)

**Q. Tricky interview question**

An aggregator job `ready` has `needs: [lint, unit]` and no `if`. `unit` fails. Branch protection requires `ready`. What does the PR show, and can it be merged?

**A.** `ready` is skipped (not failed) because its needed job failed and the implicit `success()` condition is false. In branch protection, a required check that is **skipped** is treated as passing, so the PR could be merged despite failing tests. This is the well-known trap. Fix: give `ready` `if: always()` and make it explicitly fail when any need failed or was cancelled (`contains(needs.*.result, 'failure')`), so the required check is red, not skipped.

**Q1. Does `needs` accept names or ids?**

**A.** Job ids (the YAML keys), as a string or list.

**Q2. Which needs' outputs can I read?**

**A.** Only jobs directly listed in this job's `needs`.

**Q3. What happens when a needed job is skipped?**

**A.** Dependent job is skipped by default too (cascade), unless a status function like `always()` is used.

**Q4. What are possible values of `needs.<id>.result`?**

**A.** `success`, `failure`, `cancelled`, `skipped`.

**Q5. How does `needs` interact with a matrix job?**

**A.** A job needing a matrix job waits for all of its combinations; `result` is failure if any combination failed.

## [297. Conditional Jobs](../../devops-notes/12-github-actions-deep/297-conditional-jobs.md)

**Q. Tricky interview question**

**Q:** `test-backend` is skipped because only frontend files changed. `deploy` has `needs: [test-backend, test-frontend]` and `if: github.ref == 'refs/heads/main'`. Will deploy run?

**A.** No. When any job in `needs` is skipped, the dependent job is skipped as well, because the implicit check is `success()`. Once you write your own `if:` without a status function, GitHub still prepends the implicit `success()`. Fix: add `!cancelled() && !contains(needs.*.result,'failure')`. Any status function in your `if` (`always`, `failure`, `cancelled`, `success`) replaces the implicit check.

**Q1. What is the difference between a skipped job and a failed job?**

**A.** Skipped means the `if:` was false (or a dependency was skipped); no steps ran and the check shows grey. Failed means steps ran and returned non-zero. A skipped required check can still satisfy branch protection only when configured so; a skipped job does not block merging by itself in most setups, but a job depending on it is skipped.

**Q2. What are the four status check functions?**

**A.** `success()` (default; all previous succeeded), `failure()` (any previous failed), `always()` (run regardless, even if cancelled), `cancelled()` (workflow was cancelled).

**Q3. Job-level `if` vs step-level `if`?**

**A.** Job-level decides whether a whole runner is even started (saves cost). Step-level decides one step inside a running job. Step-level `if` can use `secrets` indirectly via `env`; job-level cannot use `secrets` or `env` context at all.

**Q4. How do you run a job only if specific files changed?**

**A.** Use a small `changes` job with `dorny/paths-filter` (or `git diff`) that outputs booleans, then `if: needs.changes.outputs.backend == 'true'`. Workflow-level `paths:` filters apply to the whole workflow, not to individual jobs.

**Q5. How do you prevent deploys from forked PRs?**

**A.** Check `github.event.pull_request.head.repo.fork != true` or `github.repository == 'owner/repo'`. Also forks do not receive secrets for `pull_request` events, and `pull_request_target` is dangerous with checkout of untrusted code.

## [298. Reusable Workflows](../../devops-notes/12-github-actions-deep/298-reusable-workflows.md)

**Q. Tricky interview question**

**Q:** A called workflow has `runs-on: ubuntu-latest`. The caller job says `runs-on: self-hosted`. Which runner is used?

**A.** The caller job cannot have `runs-on` at all; a job that uses `uses:` is only allowed `with`, `secrets`, `needs`, `if`, `permissions`, `strategy`, `concurrency`. The runner is decided inside the called workflow. If you want caller-controlled runners, pass a `runner` input and write `runs-on: ${{ inputs.runner }}` in the called workflow. Also remember the `GITHUB_TOKEN` permissions of the called workflow can only be equal or lower than the caller's.

**Q1. Reusable workflow vs composite action?**

**A.** A reusable workflow contains whole **jobs** (own runners, `needs`, matrix, environments, secrets). A composite action bundles **steps** and runs inside the caller's job on the same runner. Use workflows for pipelines, composites for repeated step groups.

**Q2. How do you return data from a reusable workflow?**

**A.** Define `on.workflow_call.outputs` with `value: ${{ jobs.<id>.outputs.<name> }}`, and the caller reads `needs.<job>.outputs.<name>`.

**Q3. What does `secrets: inherit` do and what is the risk?**

**A.** It passes all caller secrets to the called workflow without naming them. Risk: the called workflow gets more secrets than it needs; prefer explicit mapping for external or shared repos.

**Q4. Can a private repo's reusable workflow be used by another repo?**

**A.** Yes, if the repo's Actions settings allow access ("Accessible from repositories in the organization"). Public repos can call workflows from public repos.

**Q5. How do you test a change to a shared workflow safely?**

**A.** Create a branch or pre-release tag in the shared repo and point one test caller to `@my-branch`; once it works, merge and release `v1.x`, then move the `v1` tag.

## [299. Composite Actions](../../devops-notes/12-github-actions-deep/299-composite-actions.md)

**Q. Tricky interview question**

**Q:** Your composite action has 5 steps, and step 3 fails. In the workflow UI you see only one step ("Run ./.github/actions/node-setup"). How do you debug, and does the caller continue?

**A.** The caller step fails as a whole and the job stops (unless `continue-on-error: true` on the caller step). Inner steps are still shown as grouped log sections inside that step. To debug, enable step debug logging (secret `ACTIONS_STEP_DEBUG=true`) and add `name:` to every inner step. Inner steps do support `if:`, `id:`, `name:` and `working-directory:`.

**Q1. Composite action vs reusable workflow?**

**A.** Composite = steps, runs inside caller's job and runner, referenced at step level. Reusable workflow = jobs, own runners, secrets and environments, referenced at job level. Composite cannot define `runs-on`, `services`, or matrix.

**Q2. Why is `shell` required?**

**A.** Normal workflow steps default to the runner's shell; in composite actions the runner platform is unknown at definition time, so you must say which shell to use explicitly.

**Q3. How do you return an output from a composite action?**

**A.** Write `name=value` to `$GITHUB_OUTPUT` in a step with an `id`, then declare `outputs.<name>.value: ${{ steps.<id>.outputs.<name> }}` in `action.yml`.

**Q4. Where can a composite action live?**

**A.** In the same repo (`./path`), or in another repo (`owner/repo/path@ref`), or at repo root of a dedicated public/private actions repo (`owner/repo@v1`). Private ones need Actions access sharing enabled.

**Q5. Can a composite action use other composite actions?**

**A.** Yes, composite actions can call other actions including other composites, with nesting limits (check current docs for depth limit).

## [300. Custom Actions (JS + Docker)](../../devops-notes/12-github-actions-deep/300-custom-actions-js-docker.md)

**Q. Tricky interview question**

**Q:** Your Docker action works on `ubuntu-latest` but a teammate runs the same workflow on `windows-latest` and it fails immediately. Why, and what are the options?

**A.** Docker container actions only run on Linux runners (the runner must be able to run Linux containers). On Windows/macOS GitHub-hosted runners there is no Linux container support for actions. Options: rewrite as a JavaScript action (cross-platform), make it a composite action using a cross-platform tool, or restrict the job to `runs-on: ubuntu-latest`.

**Q1. JS vs Docker vs composite action: how to choose?**

**A.** Composite for step bundles; JS for fast cross-platform logic; Docker when you need specific language/tools/OS packages and are fine with Linux only and slower start.

**Q2. How do inputs reach a JS action?**

**A.** As env vars `INPUT_<UPPERCASE_NAME>` (spaces become underscores, dashes are kept). The `@actions/core` toolkit's `getInput` reads them for you.

**Q3. How do you fail an action and write a log annotation?**

**A.** Exit with non-zero code or `core.setFailed(msg)`; for annotations print `::error::msg`, `::warning::msg`, `::notice::msg`.

**Q4. What are `pre` and `post` in JS actions?**

**A.** Optional entry points: `runs.pre` runs before `main`, `runs.post` after the job (for cleanup, e.g. stop a daemon). `pre-if`/`post-if` control when they run.

**Q5. Security considerations when publishing actions?**

**A.** Pin dependencies, keep a lockfile, review third-party actions, never log secrets (use `::add-mask::`), do not echo untrusted input into shell, use least privilege token permissions, and tell users to pin your action by SHA.
