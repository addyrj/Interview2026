# Github Actions Basics Q&A

## Important scenario Q&A

**Q. A required PR check never reports for an excluded file path. How do you diagnose it?**

**A.** Compare workflow triggers, path filters and required checks. Verify both included and excluded changes reach the intended status.

## [231. GitHub Actions — What + Why](../../devops-notes/11-github-actions-basics/231-github-actions-what-and-why.md)

**Q. Tricky interview question**

**Q:** A workflow works on `push` but the same job fails on a pull request from a fork with "secret is empty / permission denied". Why, and is it safe to switch to `pull_request_target` to fix it?

**A.** For security, GitHub does not pass repository secrets, and gives a read-only token, to workflows triggered by `pull_request` from forks, since a stranger could edit the workflow to print the secrets. `pull_request_target` runs in the context of the base repository with secrets, so it is dangerous if it checks out and runs the PR's code (a classic "pwn request"). Safe approach: keep untrusted code in `pull_request` without secrets, and use a separate trusted workflow (e.g. `workflow_run` or label-gated approval) for steps needing secrets, never executing fork code there.

**Q1. What are the main parts of GitHub Actions?**

**A.** Workflow (YAML file), event, job, step, action, runner, plus secrets, variables, artifacts and caches.

**Q2. GitHub-hosted vs self-hosted runners?**

**A.** Hosted: fresh VM per job, no maintenance, limited minutes, can't reach your private network. Self-hosted: your machine, access to private resources and custom hardware, but you secure and maintain it (never use on public repos with untrusted PRs).

**Q3. Do jobs share files?**

**A.** No. Each job runs on a separate fresh runner. Use `needs:` for order, artifacts/cache to pass files, and job `outputs` to pass small values.

**Q4. How do you deploy without storing AWS keys?**

**A.** OIDC: GitHub issues a short-lived token that AWS exchanges for temporary role credentials through a trust policy limited to your repo/branch.

**Q5. How do you stop two deploys from colliding?**

**A.** `concurrency` groups, plus environments with required reviewers.

## [232. GitHub Actions vs Jenkins vs GitLab CI vs CircleCI](../../devops-notes/11-github-actions-basics/232-github-actions-vs-jenkins-vs-gitlab-ci-vs-circleci.md)

**Q. Tricky interview question**

"Our code is on GitHub, but the security team says build servers must be inside our private network and nothing may run on shared infrastructure. Can we still use GitHub Actions?"

**A.** Yes. GitHub Actions separates the **control plane** (GitHub schedules and shows workflows) from the **execution plane** (runners). Use **self-hosted runners** inside your VPC. Jobs run on your machines, in your network, and only job metadata and logs go back to GitHub. Add ephemeral runners (one job per VM/container) so a compromised job cannot leave anything behind, and never attach self-hosted runners to public repos where forks can run arbitrary code. Jenkins is not the only option for private builds.

**Q1. Why would you choose GitHub Actions over Jenkins?**

**A.** Zero server maintenance, native GitHub events and PR checks, a huge marketplace of actions, free minutes for small teams, and YAML in the repo next to the code. Jenkins wins only when you need heavy customization or fully on-prem control.

**Q2. What are the config file names of the four tools?**

**A.** `.github/workflows/*.yml` (GHA), `Jenkinsfile` (Jenkins), `.gitlab-ci.yml` (GitLab), `.circleci/config.yml` (CircleCI).

**Q3. What is the equivalent of GitHub Actions "runner" in other tools?**

**A.** Jenkins: agent/node. GitLab: GitLab Runner. CircleCI: executor (docker/machine) or self-hosted runner.

**Q4. What are Jenkins plugins and why are they a risk?**

**A.** Plugins add features (Git, Docker, Slack). They are separately versioned, can conflict, and have had security vulnerabilities, so you must update and test them regularly.

**Q5. What is a CircleCI Orb vs a GitHub Action?**

**A.** Both are reusable packaged pieces. An Orb bundles config (jobs, commands, executors) in CircleCI; an Action is a reusable step (JavaScript, Docker or composite) used with `uses:`.

## [233. GitHub Actions Concepts](../../devops-notes/11-github-actions-basics/233-github-actions-concepts.md)

**Q. Tricky interview question**

"A step does `export TOKEN=abc` in one step, and the next step prints `$TOKEN` but gets an empty value. The runner is the same. Why?"

**A.** Each `run:` step starts a **new shell process**, so plain `export` dies with that shell. To pass a variable to later steps in the same job, append to the special file: `echo "TOKEN=abc" >> "$GITHUB_ENV"`. To pass a value to other jobs, use step `outputs` plus job `outputs`, then read them via `needs.<job>.outputs.<name>`. Never write real secrets to `GITHUB_ENV` unless they are already masked.

**Q1. Explain workflow, job, step in one line each.**

**A.** Workflow = one YAML file defining an automation. Job = a set of steps that runs on one runner. Step = a single command (`run`) or action (`uses`).

**Q2. Do jobs share a filesystem?**

**A.** No. Each job runs on a new runner. Share data using artifacts, caches or job outputs.

**Q3. Do steps in the same job share a filesystem?**

**A.** Yes, same machine and same workspace directory, but not the same shell session or exported variables.

**Q4. How do you run jobs in order?**

**A.** With `needs:`. Without it, jobs run in parallel.

**Q5. What is the difference between an action and a step?**

**A.** A step is a position in a job. An action is a reusable unit you call from a step using `uses:`.

## [234. Workflow — What it is](../../devops-notes/11-github-actions-basics/234-workflow-what-it-is.md)

**Q. Tricky interview question**

"You edit `deploy.yml` in a pull request to add a malicious step that prints secrets. A contributor from a fork opens the PR. Will the new step run with your secrets?"

**A.** No for forks. With the `pull_request` event, workflows from forked PRs run with a read-only token and **without secrets**. The danger is `pull_request_target`, which runs the base repo's workflow with secrets; if you check out and run the PR's code there, you hand secrets to an attacker. Prefer `pull_request`, require approval for workflows from first-time contributors, and never execute untrusted PR code under `pull_request_target`.

**Q1. Where must workflow files live?**

**A.** In `.github/workflows/` at the repo root, with `.yml` or `.yaml` extension.

**Q2. Can one repo have multiple workflows?**

**A.** Yes, any number. Each is independent and shows separately in the Actions tab.

**Q3. What is the minimum a valid workflow needs?**

**A.** An `on:` trigger and a `jobs:` section with at least one job that has `runs-on` and `steps` (or `uses` for a reusable workflow).

**Q4. What does `run-name` do?**

**A.** Sets the title of each run in the UI; it supports expressions like `${{ github.actor }}`.

**Q5. How do you stop two deploy runs overlapping?**

**A.** Use `concurrency` with a fixed group name; set `cancel-in-progress: false` for deploys so a running deploy is not killed halfway.

## [235. Event — What triggers workflow](../../devops-notes/11-github-actions-basics/235-event-what-triggers-workflow.md)

**Q. Tricky interview question**

"You pushed a tag `v1.0.0` and also pushed to `main` in the same `git push`. Your workflow has `on: push: branches: [main]`. Does it run for the tag?"

**A.** Not for the tag. A filter matches only what is listed. A tag push has `github.ref = refs/tags/v1.0.0`, which does not match `branches: [main]`. The `main` push fires one run, the tag push fires nothing unless you add `tags: ['v*']`. If you list only `tags`, branch pushes do not run. To trigger on both, list both keys under `push`.

**Q1. What is the difference between `push` and `pull_request`?**

**A.** `push` fires when commits land on a branch or tag. `pull_request` fires on PR activity (opened, synchronize, reopened by default) and runs against the merge commit of the PR.

**Q2. How do you read the event payload?**

**A.** Through the `github.event` context, e.g. `github.event.pull_request.title`. The raw JSON is also at `$GITHUB_EVENT_PATH`.

**Q3. How do you trigger a workflow via API?**

**A.** `workflow_dispatch` (REST: create a workflow dispatch event) or `repository_dispatch` (custom event types), both need a token with proper permission.

**Q4. Why does a scheduled workflow sometimes run late?**

**A.** GitHub queues cron jobs on shared capacity; delays at peak times (top of the hour) are normal. Also, schedules in repos with 60 days of no activity may be disabled for public repos.

**Q5. What is script injection via events?**

**A.** Putting untrusted event data (PR title, branch name, comment body) inside a `run:` shell via `${{ }}` lets an attacker inject commands. Assign it to an `env:` variable and use `"$VAR"`.

## [236. Job — What it is](../../devops-notes/11-github-actions-basics/236-job-what-it-is.md)

**Q. Tricky interview question**

"Job `deploy` has `needs: [test]`. `test` is a matrix with Node 18 and 20, and the Node 18 leg fails. What happens to `deploy`?"

**A.** The matrix job counts as failed if any leg fails (unless that leg is marked `continue-on-error: true` or the matrix uses `fail-fast: false` with only informational legs), so `deploy` is **skipped**. Also note `fail-fast: true` (the default) cancels the other in-progress legs as soon as one fails. If Node 18 is only "nice to have", mark it with `matrix.experimental` and `continue-on-error: ${{ matrix.experimental }}`.

**Q1. Do jobs run in parallel or sequentially by default?**

**A.** Parallel. Use `needs` for dependencies.

**Q2. How do you pass a value from one job to another?**

**A.** Write to `$GITHUB_OUTPUT` in a step with an `id`, expose it in the job `outputs:`, then read `needs.<job>.outputs.<name>`.

**Q3. How do you share files between jobs?**

**A.** `actions/upload-artifact` and `actions/download-artifact`, or a cache for dependencies.

**Q4. What is the default job timeout?**

**A.** 360 minutes (6 hours) for GitHub-hosted runners; set `timeout-minutes` lower to catch hangs early.

**Q5. What are service containers?**

**A.** Docker containers (Postgres, Redis...) started by the job on Linux runners and reachable at `localhost` (when job runs on the runner) or by service name (when job runs in a `container:`).

## [237. Step — What it is](../../devops-notes/11-github-actions-basics/237-step-what-it-is.md)

**Q. Tricky interview question**

"A step runs `npm test || true`. The tests fail but the job is green. Another engineer replaced it with `continue-on-error: true`. What is the difference?"

**A.** `|| true` hides the exit code **inside the shell**, so the step is reported successful (green check) and later `if: failure()` steps never fire. `continue-on-error: true` lets the job continue but the step outcome is still recorded as `failure` (`steps.x.outcome == 'failure'`, while `conclusion` is `success`), and the UI shows a warning. The second is more transparent and queryable, but remember the job's final result stays success.

**Q1. What are the two kinds of steps?**

**A.** `run` steps execute shell commands; `uses` steps execute an action (from a repo, Marketplace, Docker image or local path).

**Q2. Do steps in one job share environment variables set with `export`?**

**A.** No, each `run` step is a new shell. Use `$GITHUB_ENV` for env, `$GITHUB_OUTPUT` for outputs, `$GITHUB_PATH` for PATH.

**Q3. How do you make a step run only on failure?**

**A.** `if: failure()`. Other status functions: `success()`, `always()`, `cancelled()`.

**Q4. What is the default shell for `run` on Linux?**

**A.** `bash -e {0}` when `shell` is not set (falls back to `sh` if bash is unavailable). Explicit `shell: bash` adds `-eo pipefail`.

**Q5. How can a step set a job summary?**

**A.** Append Markdown to `$GITHUB_STEP_SUMMARY`.

## [238. Action — What it is](../../devops-notes/11-github-actions-basics/238-action-what-it-is.md)

**Q. Tricky interview question**

"Your team pinned `uses: vendor/deploy-action@v2`. One morning production deploys start leaking secrets, though nobody changed your repo. How is this possible and how do you prevent it?"

**A.** Git tags are mutable. The action owner (or an attacker who compromised the account) can move `v2` to a malicious commit, and your workflow pulls it automatically. Prevention: pin to the full 40-character commit SHA (`uses: vendor/deploy-action@<sha> # v2.1.0`), let Dependabot propose updates as PRs, restrict allowed actions in org settings ("allow actions created by GitHub, verified creators, or specific list"), and use short-lived OIDC credentials so leaked secrets are less valuable.

**Q1. What is the difference between a step and an action?**

**A.** A step is a slot in a job. An action is reusable code you invoke from a step with `uses:`. A step can also be a plain `run:` command with no action.

**Q2. What three types of actions exist?**

**A.** JavaScript, Docker container and composite.

**Q3. What file defines an action?**

**A.** `action.yml` (or `action.yaml`) at the action's root, with name, description, inputs, outputs and `runs`.

**Q4. How do you pass inputs and read outputs?**

**A.** Inputs via `with:`; outputs via `steps.<id>.outputs.<name>` (the step needs an `id`).

**Q5. Reusable workflow vs composite action?**

**A.** A reusable workflow (`workflow_call`) is a whole workflow with jobs, called at job level via `jobs.<id>.uses`. A composite action is a bundle of steps called at step level inside one job.

## [239. Runner — What it is](../../devops-notes/11-github-actions-basics/239-runner-what-it-is.md)

**Q. Tricky interview question**

"Your self-hosted runner is behind a corporate firewall that blocks all inbound traffic. Will GitHub still be able to send jobs to it?"

**A.** Yes. The runner makes **outbound** HTTPS (long-poll) connections to GitHub and pulls jobs; no inbound port is needed. You only need to allow outbound 443 to GitHub's required hostnames (github.com, api.github.com, `*.actions.githubusercontent.com` and, for downloads, others listed in the docs). That is why self-hosted runners work well inside strict networks.

**Q1. What is a runner?**

**A.** A machine running the GitHub Actions runner app that executes jobs.

**Q2. How many jobs can a runner run at once?**

**A.** One. For parallelism, you need more runners (or hosted runners, which scale automatically).

**Q3. How is a runner selected?**

**A.** By `runs-on` labels; all labels must match.

**Q4. Are hosted runners persistent?**

**A.** No. Fresh VM per job, destroyed after.

**Q5. Which OS options exist for hosted runners?**

**A.** Ubuntu (Linux), Windows and macOS, with various versions and architectures; larger paid runners also exist.

## [240. GitHub-hosted Runners](../../devops-notes/11-github-actions-basics/240-github-hosted-runners.md)

**Q. Tricky interview question**

"Your build needs 30 GB of disk but the hosted runner has ~14 GB free. What are your options without buying anything?"

**A.** Free space by removing unneeded preinstalled toolchains (e.g. `sudo rm -rf /usr/share/dotnet /opt/ghc /usr/local/lib/android` is a common trick; verify paths on the current image), reduce what you build or cache, split the work across jobs, or use docker build cache selectively. Paid alternatives: larger runners with more disk or self-hosted runners. Never rely on the free-space trick for production-critical pipelines because image layout can change.

**Q1. What does `ubuntu-latest` mean?**

**A.** GitHub's current default Ubuntu image; it changes when GitHub migrates, so pin a version for reproducibility.

**Q2. Is state kept between jobs on hosted runners?**

**A.** No, every job is a fresh VM.

**Q3. Can I use sudo?**

**A.** Yes on Linux and macOS hosted runners (passwordless); hosted runners are single-use so it is safe within the VM.

**Q4. How is usage billed?**

**A.** Private repos consume included minutes then pay per minute, with different multipliers per OS. Public repos use standard runners for free.

**Q5. How do I get a static IP for my firewall?**

**A.** Use larger runners with static IP ranges, or a self-hosted runner, or use SSH keys + jump host rather than IP allow-listing.

## [241. Self-hosted Runners](../../devops-notes/11-github-actions-basics/241-self-hosted-runners.md)

**Q. Tricky interview question**

"A contributor forks your private-org public repo and opens a PR that edits the workflow to run `cat ~/.ssh/*` on your self-hosted runner. How do you stop this?"

**A.** Do not use self-hosted runners for public repos at all. If unavoidable: require approval for all outside collaborators' workflow runs, restrict the runner group to selected private repos, use ephemeral runners in disposable VMs with no credentials on disk, run on a segregated network, and protect `.github/workflows` with CODEOWNERS. The default token for fork PRs is read-only, but the runner machine itself is the asset at risk, since code runs directly on it.

**Q1. How does a self-hosted runner communicate with GitHub?**

**A.** Outbound HTTPS long polling; no inbound ports.

**Q2. What does `--ephemeral` do?**

**A.** The runner accepts exactly one job, then unregisters and exits, giving a clean slate each time.

**Q3. What are runner labels?**

**A.** Tags like `self-hosted`, OS, architecture and custom values; a job needs a runner having all labels in `runs-on`.

**Q4. Who updates the runner software?**

**A.** The runner auto-updates itself, but you patch the OS, Docker and tooling.

**Q5. What is ARC?**

**A.** Actions Runner Controller, a Kubernetes operator that autoscales ephemeral runner pods based on queued jobs.

## [242. Workflow YAML Structure](../../devops-notes/11-github-actions-basics/242-workflow-yaml-structure.md)

**Q. Tricky interview question**

"You set `python-version: 3.10` in YAML and CI installs Python 3.1. Why?"

**A.** YAML parses `3.10` as the floating-point number 3.1 (trailing zero dropped). Quote it: `python-version: "3.10"`. The same trap hits `node-version: 20.10` less often but versions like `1.10` anywhere. Rule: always quote versions that look like decimals.

**Q1. Which top-level keys are required?**

**A.** `on` and `jobs`. Each job needs `runs-on` and `steps` (or `uses` for a reusable workflow).

**Q2. What is the precedence of `env`?**

**A.** Step overrides job overrides workflow.

**Q3. What does `defaults.run` do?**

**A.** Sets default `shell` and `working-directory` for `run` steps at workflow or job level.

**Q4. Where do `permissions` go and what is the effect?**

**A.** Workflow level or job level; job-level replaces (not merges) the workflow-level set for that job. Unlisted permissions become `none`.

**Q5. How do you reuse values across jobs?**

**A.** Workflow-level `env` for constants, `vars` for repo/org variables, job `outputs` for runtime values.

## [243. on: — Trigger Events](../../devops-notes/11-github-actions-basics/243-on-trigger-events.md)

**Q. Tricky interview question**

"A PR changes only `README.md`. Your workflow has `paths-ignore: ['**.md']` and is a **required status check**. The PR can never be merged. Why?"

**A.** When a workflow is skipped by path filters, its check never reports. A required check that never appears stays "Expected - waiting for status", blocking the merge. Solutions: remove path filters on required workflows and use job-level logic (e.g., `dorny/paths-filter` plus `if:`) so the workflow always runs and quickly exits successful; or create a lightweight workflow with the same job names that reports success for ignored paths. Note this differs from a job skipped via `if:`, which reports as skipped/success.

**Q1. Are multiple events combined by AND or OR?**

**A.** OR. Any matching event starts the workflow. Filters inside one event are ANDed.

**Q2. How do you trigger only for tags like v1.2.3?**

**A.** `on: push: tags: ["v[0-9]+.[0-9]+.[0-9]+"]`.

**Q3. Which timezone does cron use?**

**A.** UTC. Minimum interval is 5 minutes.

**Q4. Why does my workflow not run on the PR from a fork?**

**A.** First-time contributors need approval, or the workflow file on the base branch does not match; for `pull_request`, the workflow definition comes from the merge commit of the PR.

**Q5. How do you run a workflow only for non-draft PRs?**

**A.** Add `if: github.event.pull_request.draft == false` and include `ready_for_review` in `types`.

## [244. push Event](../../devops-notes/11-github-actions-basics/244-push-event.md)

**Q. Tricky interview question**

"You run `git push origin main v2.0.0` in one command. Your workflow has `on: push: branches: [main], tags: ['v*']`. How many runs happen and what is `github.ref` in each?"

**A.** Two runs. Branch push and tag push are separate ref updates, each creating its own push event: one with `github.ref = refs/heads/main`, another with `github.ref = refs/tags/v2.0.0`, both pointing at the same SHA. If both trigger a deploy job you could deploy twice, so use `if:` conditions per ref type and a shared `concurrency` group to serialize. (If the two refs were pushed together, GitHub still emits separate events.)

**Q1. What commit does a push-triggered run build?**

**A.** `GITHUB_SHA`, the head commit of the pushed ref.

**Q2. How do you skip CI for a commit?**

**A.** Put `[skip ci]` (or `[ci skip]`, `[no ci]`, `[skip actions]`, `[actions skip]`) in the commit message.

**Q3. How do you run only when `src/` changes?**

**A.** `paths: ["src/**"]` under `on.push`.

**Q4. Does `push` fire on PR merges?**

**A.** Yes, merging creates a push to the base branch.

**Q5. How do you prevent running on branch deletion?**

**A.** `if: github.event.deleted == false` (the push event payload has `deleted`).

## [245. pull_request Event](../../devops-notes/11-github-actions-basics/245-pull-request-event.md)

**Q. Tricky interview question**

A contributor opens a PR from a fork that modifies `.github/workflows/ci.yml` to print `${{ secrets.AWS_SECRET_ACCESS_KEY }}`. Will the secret leak?

**A.** No, with `pull_request` it will not. For fork PRs GitHub does not pass repository secrets and gives a read-only `GITHUB_TOKEN`. The danger is `pull_request_target`: it runs in the context of the BASE repo with secrets available, so if it checks out and runs the PR's code, an attacker can steal secrets. Rule: never check out untrusted PR head code inside `pull_request_target` together with secrets.

**Q1. What are the default activity types of `pull_request`?**

**A.** `opened`, `synchronize`, `reopened`. Others like `labeled` or `ready_for_review` must be listed under `types:`.

**Q2. Which commit does the workflow run on?**

**A.** On the temporary merge commit `refs/pull/<n>/merge` (PR head merged into base). `github.sha` is that merge commit; the PR head SHA is `github.event.pull_request.head.sha`.

**Q3. `pull_request` vs `push` - when both fire?**

**A.** Pushing to a branch with an open PR fires both if both are configured, causing duplicates. Fix: `push` only for `main`, `pull_request` for PR branches.

**Q4. How do you stop a PR from merging if tests fail?**

**A.** Branch protection / rulesets with "Require status checks to pass", selecting the job names produced by the workflow.

**Q5. How do you run only on changes in a folder?**

**A.** `on.pull_request.paths` (or `paths-ignore`). Beware required-check deadlocks when a workflow is skipped.

## [246. schedule Event (cron)](../../devops-notes/11-github-actions-basics/246-schedule-event-cron.md)

**Q. Tricky interview question**

Your nightly workflow has `cron: "0 0 31 * *"` for "last day of month". What happens in April?

**A.** Nothing - April has 30 days so day 31 never occurs, the job skips that month (also February). Cron has no "last day" token. Run daily on `28-31`, then inside the job check whether tomorrow is the 1st (`[ "$(date -d tomorrow +%d)" = "01" ]`) and exit successfully otherwise.

**Q1. What timezone does GitHub cron use?**

**A.** UTC only; there is no timezone option.

**Q2. What is the minimum interval?**

**A.** Every 5 minutes; shorter intervals are not supported and runs may be delayed.

**Q3. On which branch does a schedule run?**

**A.** Only the default branch's latest commit. `github.ref` is the default branch.

**Q4. How can two cron entries drive different jobs?**

**A.** Compare `github.event.schedule` in each job's `if:` to the exact cron string.

**Q5. How do you test a scheduled workflow without waiting?**

**A.** Add `workflow_dispatch` to the same workflow and run it manually (on default branch or select the branch via CLI/UI).

## [247. workflow_dispatch Event](../../devops-notes/11-github-actions-basics/247-workflow-dispatch-event.md)

**Q. Tricky interview question**

You added `workflow_dispatch` to a workflow on a feature branch, but the Actions tab shows no "Run workflow" button. Why, and how do you test?

**A.** The UI lists dispatchable workflows from the default branch. Until the file exists on the default branch, there is no button. Options: merge a minimal version to default, then run it selecting your feature branch in the "Use workflow from" dropdown (it then executes the feature branch's version of the file); or use the API/`gh workflow run -r feature` once GitHub knows the workflow.

**Q1. What input types exist?**

**A.** string, boolean, choice, number and environment.

**Q2. Who can trigger it?**

**A.** Users with write access to the repository (or via token with `actions: write`).

**Q3. How is it different from `repository_dispatch`?**

**A.** `workflow_dispatch` targets a specific workflow file with typed inputs and a UI; `repository_dispatch` is an API-only event with a custom `event_type` and free-form `client_payload` that can fan out to many workflows.

**Q4. How can another workflow trigger a `workflow_dispatch` one?**

**A.** With the API (`gh workflow run` / `POST .../dispatches`) using a token with `actions: write`. Events created with `GITHUB_TOKEN` do not trigger new workflow runs except `workflow_dispatch` and `repository_dispatch`.

**Q5. Can you combine it with push?**

**A.** Yes: `on: [push, workflow_dispatch]`; `inputs` are empty on push, so use defaults carefully.

## [248. workflow_call Event](../../devops-notes/11-github-actions-basics/248-workflow-call-event.md)

**Q. Tricky interview question**

A reusable workflow declares `permissions: packages: write`, but the caller workflow only has `contents: read`. Does the push work?

**A.** No. The GITHUB_TOKEN permissions of a called workflow can only be maintained or reduced by the callee, never elevated beyond what the caller grants. Add `packages: write` to the caller (workflow or job level) too, otherwise login/push fails with 403.

**Q1. Reusable workflow vs composite action?**

**A.** Reusable: whole jobs, own runner, can use secrets/matrix, called at job level. Composite: steps only, runs in the caller's job and runner, called at step level.

**Q2. How does a callee return data?**

**A.** `on.workflow_call.outputs` mapped to job outputs; caller reads `needs.<job>.outputs.<name>`.

**Q3. Can you call a private repo's reusable workflow?**

**A.** Yes, if that repo's Actions settings allow access from other repos in the org/user ("Accessible from repositories in the organization").

**Q4. Are env variables passed through?**

**A.** No; use `inputs`. The `env` context of the caller is not available in the called workflow.

**Q5. What is `github.event_name` in the callee?**

**A.** The caller's event (for example `push`), because the context is inherited from the caller.

## [249. release Event](../../devops-notes/11-github-actions-basics/249-release-event.md)

**Q. Tricky interview question**

You publish a release from a draft and notice the workflow ran on the wrong code - the tag was created from `main` an hour ago, but `main` has moved. What commit does the workflow build?

**A.** The commit the tag points to (`github.sha`), not the latest `main`. The release's `target_commitish` was resolved to a SHA when the tag was created. `actions/checkout` on a release event checks out `refs/tags/<tag>`. That is a feature: the build reproduces exactly what was tagged. If you wanted newer code, create a new tag.

**Q1. Difference between `published` and `released`?**

**A.** `published` fires for any publish (stable or pre-release). `released` fires when a release or pre-release is edited to a full release. `prereleased` for pre-releases.

**Q2. Where is the version available?**

**A.** `github.event.release.tag_name`, and `github.ref_name` (the tag).

**Q3. Release vs `push: tags: ["v*"]`?**

**A.** Tag push fires without creating release notes; the `release` event requires a Release object (notes, assets, UI). Tag-push is easier for pure automation; release event suits human-gated publishing.

**Q4. How can you restrict who releases?**

**A.** Repository roles (write access) and tag protection/rulesets; deploy job behind a protected environment.

**Q5. How do you avoid deploying pre-releases to prod?**

**A.** `if: github.event.release.prerelease == false` or listen to `types: [released]`.

## [250. repository_dispatch Event](../../devops-notes/11-github-actions-basics/250-repository-dispatch-event.md)

**Q. Tricky interview question**

Your dispatch call returns 204, but no workflow starts. List the likely causes.

**A.** (1) the `event_type` does not match any `types:` list (case-sensitive); (2) the workflow file is not on the default branch; (3) the workflow is disabled (for example, inactive scheduled workflow, or Actions disabled); (4) you dispatched to a different repository (or a fork) than the one holding the workflow; (5) a bad token normally gives 403/404 and an oversized payload (more than 10 top-level properties) gives 422, so those are not silent. Check the Actions tab filtered by event "repository_dispatch" and the audit log.

**Q1. How does `repository_dispatch` differ from `workflow_dispatch`?**

**A.** It is repo-wide with a free `event_type` and `client_payload`; any number of workflows can listen. `workflow_dispatch` targets one workflow with typed inputs and a UI button.

**Q2. Where does the run execute?**

**A.** On the default branch's latest commit.

**Q3. What payload limits exist?**

**A.** Up to 10 top-level properties in `client_payload` and roughly 64 KB total (see current docs).

**Q4. What permissions does the token need?**

**A.** Fine-grained: Contents write (check docs; Actions write for workflow_dispatch). Classic PAT: `repo` scope. GitHub App: contents write.

**Q5. Can `GITHUB_TOKEN` trigger it from another workflow?**

**A.** Yes; `repository_dispatch` and `workflow_dispatch` are the exceptions allowed to be created with `GITHUB_TOKEN` and start new runs (same-repo token needs `contents: write`).

## [251. jobs: Structure](../../devops-notes/11-github-actions-basics/251-jobs-structure.md)

**Q. Tricky interview question**

`deploy` has `needs: [test, lint]`. `lint` is skipped by an `if:` condition. Does `deploy` run?

**A.** By default, a job whose needed job was skipped is also skipped (skipped is neither success nor failure for dependency purposes, and the implicit `success()` check fails). To run deploy anyway use `if: ${{ !failure() && !cancelled() }}`, which treats skipped needs as acceptable while still stopping on real failure.

**Q1. Do jobs run in parallel or sequence?**

**A.** Parallel by default; sequence through `needs`. Available runners and concurrency limits still apply.

**Q2. How do jobs share data?**

**A.** Small values via `outputs`; files via `upload-artifact`/`download-artifact` or caches.

**Q3. Max number of jobs / duration?**

**A.** Job time limit is 6 hours on hosted runners (default timeout 360 min); a workflow run is limited to 35 days queued+run; matrix up to 256 jobs per workflow run (check current limits).

**Q4. Valid job id characters?**

**A.** Must start with a letter or `_` and contain only letters, numbers, `-`, `_`.

**Q5. How to run a job only if previous failed?**

**A.** `needs: other` + `if: failure()` (or `needs.other.result == 'failure'`).

## [252. runs-on](../../devops-notes/11-github-actions-basics/252-runs-on.md)

**Q. Tricky interview question**

You wrote `runs-on: [self-hosted, linux]` and you have two runners labeled `linux` and `gpu` respectively (one has `self-hosted, linux`, another `self-hosted, gpu`). Which one runs the job?

**A.** Only runners having ALL listed labels qualify: `self-hosted` and `linux`. The first runner matches; the gpu one does not (unless it also has `linux`). Labels are an AND filter, not OR. Every self-hosted runner automatically has `self-hosted` plus OS and architecture labels.

**Q1. Is `runs-on` required?**

**A.** Yes for normal jobs. Not allowed on jobs that call a reusable workflow with `uses:`.

**Q2. Hosted vs self-hosted?**

**A.** Hosted: managed, ephemeral, clean, billed per minute (free quota). Self-hosted: you manage patching/security, can access private network/hardware, persistent unless ephemeral.

**Q3. How to choose runner dynamically?**

**A.** Expression such as `runs-on: ${{ matrix.os }}` or `${{ github.event_name == 'push' && 'ubuntu-24.04' || 'ubuntu-22.04' }}`, or `fromJSON` of an input.

**Q4. What does a job do if no runner is available?**

**A.** Waits in queue; fails after about 24 hours if never picked.

**Q5. Is Docker available on hosted runners?**

**A.** Linux hosted runners have Docker; Windows/macOS hosted runners generally do not support running Linux containers the same way (macOS has no Docker by default).

## [253. steps:](../../devops-notes/11-github-actions-basics/253-steps.md)

**Q. Tricky interview question**

Step 3 fails; step 5 has `if: always()` and step 6 has no `if`. What runs, and what is the job conclusion?

**A.** Step 4 (no `if`, default `success()`) is skipped, step 5 runs, step 6 is skipped because the implicit condition `success()` is false after a failure. The job conclusion is failure, even if step 5 succeeds. `always()` also runs when the workflow is cancelled; for "run unless cancelled" use `!cancelled()`.

**Q1. Do steps share environment variables?**

**A.** No by default; each `run` step has its own shell. Persist with `$GITHUB_ENV`. Job/workflow-level `env:` is available to all steps.

**Q2. Do steps share the filesystem?**

**A.** Yes, the workspace and the runner disk are shared by all steps of the job.

**Q3. Max number of steps?**

**A.** Practical limits exist (docs mention up to 1,000 steps per job, verify current docs).

**Q4. How do I run a step only on `main`?**

**A.** `if: github.ref == 'refs/heads/main'`.

**Q5. `continue-on-error` vs `if: always()`?**

**A.** `continue-on-error: true` lets THIS step fail without failing the job. `if: always()` makes a step RUN even after failures; job still fails because of the earlier failure.

## [254. uses: (Action)](../../devops-notes/11-github-actions-basics/254-uses-action.md)

**Q. Tricky interview question**

You pinned `uses: org/action@v1`. The maintainer's account is compromised and they move the `v1` tag to malicious code. What happens, and how to prevent it?

**A.** Tags are mutable pointers, so your next run executes the malicious code with access to the job's secrets and `GITHUB_TOKEN`. Prevention: pin to the full 40-character commit SHA (immutable), review diffs on Dependabot bumps, restrict allowed actions in org settings ("Allow select actions" / SHA pinning policies), scope `permissions` to least privilege, avoid exposing secrets to steps that do not need them, and use OIDC short-lived credentials.

**Q1. What are the three types of actions?**

**A.** JavaScript (runs on Node on the runner), Docker container (Linux only, isolated), Composite (a list of steps).

**Q2. `uses` vs `run`?**

**A.** `uses` runs a packaged action; `run` executes a shell command. A step has exactly one of them.

**Q3. How do you pass data to an action and read its result?**

**A.** `with:` for inputs, `steps.<id>.outputs.<name>` for outputs (requires `id:`).

**Q4. Where do I find action docs?**

**A.** In the action repo's README and `action.yml` (inputs/outputs), plus GitHub Marketplace.

**Q5. How to restrict which actions your org may use?**

**A.** Org/repo Settings -> Actions -> General -> allow only GitHub-owned, verified creators, or an explicit allowlist (and require SHA pinning where offered).

## [255. run: (Shell command)](../../devops-notes/11-github-actions-basics/255-run-shell-command.md)

**Q. Tricky interview question**

`run: cat missing.txt | tee out.txt` where `missing.txt` does not exist. The step is green. Why?

**A.** Without `pipefail`, a pipeline's exit status is that of the LAST command (`tee`), which succeeds, so the failure of `cat` is hidden. The default Linux shell when `shell:` is omitted is `bash -e {0}` (no pipefail). Setting `shell: bash` (which runs `bash --noprofile --norc -eo pipefail {0}`) or `set -o pipefail` makes any failing stage fail the pipeline.

**Q1. What is the default shell?**

**A.** bash on Linux/macOS (as `bash -e {0}` when unspecified) and PowerShell Core on Windows (`pwsh`, falling back to `powershell`).

**Q2. How do you run multiple commands?**

**A.** Use `run: |` multi-line block; each line is a command in the same shell process.

**Q3. `|` vs `>` in YAML?**

**A.** `|` keeps newlines (script); `>` folds newlines to spaces (one long line).

**Q4. How do you pass a variable to later steps?**

**A.** Append `NAME=value` to `$GITHUB_ENV` (environment) or `name=value` to `$GITHUB_OUTPUT` (step output).

**Q5. How do you prevent script injection?**

**A.** Never interpolate untrusted `${{ }}` data into `run:`; use `env:` and shell variables; or use an action with `with:` inputs.

## [256. name: Field](../../devops-notes/11-github-actions-basics/256-name-field.md)

**Q. Tricky interview question**

Branch protection requires the check `build`. You rename the job's `name:` from `build` to `Build image`. PRs can no longer be merged, though all checks are green. Why?

**A.** Required status checks are matched by their exact name string. The new check is called `Build image`, but the rule still waits for a check named `build` that nothing reports anymore. Fix by editing the rule to the new name (or by using one stable aggregate job). Also note the displayed check name is the job `name` when given, otherwise the job id; the workflow name is shown as a prefix in UI but the context stored in the rule is the job name.

**Q1. Is `name:` required?**

**A.** No. Defaults: workflow = file path relative to repo root; job = job id; step = `Run <command>` or the action reference.

**Q2. What does `run-name:` do?**

**A.** Sets the display name of each run, supports `github` and `inputs` contexts.

**Q3. Can names contain expressions?**

**A.** Yes for workflow `run-name`, job `name` (with matrix/github/inputs/vars) and step `name`.

**Q4. Job id vs job name?**

**A.** ID is the YAML key, used in `needs`, outputs and expressions. Name is only the label.

**Q5. How do you show a badge for a workflow?**

**A.** `https://github.com/OWNER/REPO/actions/workflows/<file>.yml/badge.svg` in the README.

## [257. id: Field](../../devops-notes/11-github-actions-basics/257-id-field.md)

**Q. Tricky interview question**

A step has `continue-on-error: true` and fails. What are `steps.x.outcome` and `steps.x.conclusion`, and does the job fail?

**A.** `outcome` is `failure` (the real result before `continue-on-error` is applied); `conclusion` is `success` (after being applied). The job does not fail because of that step. Use `outcome` when you must know the true result (to decide on rollback or to fail later).

**Q1. Difference between step id and job id?**

**A.** Step id is under `steps[].id` and is used in the `steps` context within one job. Job id is the key under `jobs:`; used in `needs` and `needs.<id>.outputs`.

**Q2. How do I set a multiline output?**

**A.** `{ echo "notes<<EOF"; cat CHANGELOG.md; echo "EOF"; } >> "$GITHUB_OUTPUT"` (choose a random delimiter for untrusted content).

**Q3. What can the `steps` context hold?**

**A.** `outputs`, `outcome`, `conclusion` per step id.

**Q4. Are outputs strings?**

**A.** Yes, always strings; use `fromJSON()` for structures and compare booleans as strings.

**Q5. Max output size?**

**A.** About 1 MB per job output, 50 MB total per run (check current docs); use artifacts for large data.

## [258. env: in Steps](../../devops-notes/11-github-actions-basics/258-env-in-steps.md)

**Q. Tricky interview question**

Workflow env has `MODE: prod`, the job env has `MODE: staging`, and a step has `env: { MODE: dev }`. The step runs `echo $MODE`, then the next step (with no env of its own) also runs `echo $MODE`. What does each print, and why?

**A.** The first prints `dev` (step beats job beats workflow). The next prints `staging`: the step-level value existed only in the first step's process, and job env now beats workflow env. Many people wrongly expect `dev` to stick. To make it stick, write `MODE=dev` into `$GITHUB_ENV` (avoid reusing a name already set in YAML env, to prevent precedence confusion; use a new name).

**Q1. What is the precedence of env at workflow, job and step level?**

**A.** Step overrides job, job overrides workflow. The most specific scope wins.

**Q2. How do you pass a variable from one step to the next?**

**A.** Append `NAME=value` to the file `$GITHUB_ENV`, or write to `$GITHUB_OUTPUT` and read it via `steps.<id>.outputs.NAME`.

**Q3. Why scope secrets at step level instead of job level?**

**A.** To shrink the blast radius. Any third-party action or script in the job can read job-level env; step-level limits exposure to one step.

**Q4. Are env values typed?**

**A.** No, they are always strings. `true`, `1`, `null` all become text; compare with strings in `if:`.

**Q5. Can `env:` use expressions?**

**A.** Yes. `env: TAG: ${{ github.sha }}` evaluates before the step starts. Contexts allowed at step env: github, needs, strategy, matrix, job, runner, env, vars, secrets, steps, inputs.

## [259. with: Parameters](../../devops-notes/11-github-actions-basics/259-with-parameters.md)

**Q. Tricky interview question**

You wrote `with: { node-version: 20, cache: npm }` but your Node project uses `yarn.lock`. The step passes but the next run is no faster. Why?

**A.** `cache: npm` makes `setup-node` look for `package-lock.json` to compute the cache key; with `yarn.lock` it either errors ("Dependencies lock file is not found") or never matches, so nothing is reused. Set `cache: yarn` (or `pnpm`), or point `cache-dependency-path` to the right lock file. Also confirm you run the install after setup-node so the cache has something to restore.

**Q1. What is the difference between `with:` and `env:`?**

**A.** `with:` passes declared inputs to an action. `env:` sets environment variables for the step process. Actions may read both, but only `with:` is validated against `action.yml`.

**Q2. How does an action receive `with:` values?**

**A.** As environment variables named `INPUT_<NAME>` (uppercased, spaces to underscores); toolkit helpers like `core.getInput` read them.

**Q3. Are `with:` values typed?**

**A.** No. Everything is a string, even if you write `true` or `20`.

**Q4. Can `with:` accept expressions?**

**A.** Yes, `${{ }}` is evaluated first (contexts allowed include github, needs, matrix, steps, env, vars, secrets, inputs).

**Q5. Does `with:` also exist on jobs?**

**A.** Yes, for a job that calls a reusable workflow (`uses: ./.github/workflows/x.yml`), `with:` passes `workflow_call` inputs, and `secrets:` passes secrets.

## [260. if: Conditionals](../../devops-notes/11-github-actions-basics/260-if-conditionals.md)

**Q. Tricky interview question**

`if: github.ref == 'refs/heads/main' || github.event_name == 'workflow_dispatch'` plus a previous step that failed. Will this step run?

**A.** No (usually). Once an `if:` does not contain a status function, GitHub implicitly adds `success() &&` in front. The earlier failure makes `success()` false, so the step is skipped even though your own condition is true. Write `if: ${{ failure() || (github.ref == ... ) }}` or add `always() &&` explicitly when you want it to run regardless.

**Q1. What is the default `if:`?**

**A.** `success()`. Skipped if any earlier step (or needed job) failed.

**Q2. Do you need `${{ }}` in `if:`?**

**A.** No, GitHub wraps it automatically. Required only when the expression starts with `!` or contains characters YAML might misparse, or when mixing text.

**Q3. Difference between skipped and failed?**

**A.** Skipped means the condition was false (neutral). Failed means it ran and returned non-zero.

**Q4. How to run a cleanup step even if the job was cancelled?**

**A.** `if: always()`. Be careful: this also runs on cancel; use `${{ !cancelled() }}` to avoid that.

**Q5. Can job-level `if:` use `steps`?**

**A.** No. Job-level `if:` is evaluated before steps exist; it can use github, needs, vars and inputs contexts only.
