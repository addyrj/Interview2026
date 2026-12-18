# Ci Pipeline Q&A

## Important scenario Q&A

**Q. CI tests only pass on retry. What do you measure?**

**A.** Capture failing cases and runner conditions, reproduce with controlled timing and track first-attempt pass rate after the correction.

## [301. CI Pipeline — Complete Guide](../../devops-notes/13-ci-pipeline/301-ci-pipeline-complete-guide.md)

**Q. Tricky interview question**

**Q:** Your CI is green on the PR but `main` breaks right after merge. How is that possible and how do you stop it?

**A.** `pull_request` CI tests the PR merged with the base **at the time it ran** (GitHub tests a temporary merge commit). If another PR merged in between and conflicts semantically (not textually), the combination was never tested. Fixes: enable "Require branches to be up to date before merging", or use a **merge queue** (`merge_group` event) so CI runs on the exact final result before it lands; and also run CI on `push` to `main`.

**Q1. CI vs CD vs Continuous Deployment?**

**A.** CI = automatic build+test per change. Continuous Delivery = every green build is releasable, deploy is a manual click. Continuous Deployment = every green build deploys automatically.

**Q2. What makes a good CI pipeline?**

**A.** Fast (under ~10 minutes), reliable (no flaky tests), deterministic (pinned versions, lockfiles), and informative (clear failure messages, artifacts, coverage).

**Q3. Why `npm ci` and lockfiles?**

**A.** For reproducible installs; the same dependency tree on every run, preventing "works on my machine".

**Q4. How do you speed up a slow pipeline?**

**A.** Cache dependencies, parallelize jobs, run only affected parts with path filters, cancel superseded runs, use bigger runners if needed, and split slow integration tests.

**Q5. `push` vs `pull_request` trigger?**

**A.** `pull_request` validates proposed changes before merge (and fork safety applies); `push` to `main` validates the result after merge and can trigger deploy.

## [302. Trigger on Push + PR](../../devops-notes/13-ci-pipeline/302-trigger-on-push-and-pr.md)

**Q. Tricky interview question**

**Q:** You changed only `README.md` in a PR. The workflow has `paths-ignore: ['**.md']`, and branch protection requires the `test` check. What happens?

**A.** The workflow does not run, so the required check `test` is never reported. GitHub shows "Expected - Waiting for status to be reported", and the PR is blocked. (Skipped by `paths` is different from a skipped job, which does report success.) Solutions: remove the path filters from the workflow and use a `changes` job with `if`, or add a lightweight companion workflow with the same job name that reports success when only docs changed.

**Q1. Difference between `push` and `pull_request`?**

**A.** `push` runs on the pushed commit in the repo. `pull_request` runs on a temporary merge of the PR head into the base, with a read-only token and no secrets for forks. Use `pull_request` to validate proposals; `push` to `main` to verify after merge and to deploy.

**Q2. Default activity types for `pull_request`?**

**A.** `opened`, `synchronize`, `reopened`. Others like `ready_for_review`, `labeled`, `closed` must be listed explicitly.

**Q3. How do you run a workflow on tags only?**

**A.** `on: push: tags: ['v*.*.*']` and no branches filter. Note that if you specify both `branches` and `tags`, either match triggers it.

**Q4. How can you restrict a push workflow to certain files?**

**A.** `paths:` (allow list) or `paths-ignore:` (deny list); for combos use `!` patterns in `paths`. For tags, path filters are ignored.

**Q5. How do you test a workflow change without merging?**

**A.** Use `workflow_dispatch` on the branch, or open a PR; for `pull_request` GitHub uses the workflow file from the PR merge commit, so edits to the workflow apply to the PR itself. For `push`, it uses the file on the pushed branch.

## [303. Checkout Code (actions/checkout)](../../devops-notes/13-ci-pipeline/303-checkout-code-actions-checkout.md)

**Q. Tricky interview question**

**Q:** On a `pull_request` run, you print `git rev-parse HEAD` and it does not match the latest commit shown on the PR. Is checkout broken?

**A.** No. For `pull_request` the default ref is the **merge commit** `refs/pull/<n>/merge`, a temporary commit of the PR head merged into the base branch. So `HEAD` is a different SHA, and `github.sha` is also that merge SHA. This is intentional: you test what the code will look like after merging. If you need the actual PR head commit, use `ref: ${{ github.event.pull_request.head.sha }}` (and think about security), or read the head from `HEAD^2`.

**Q1. Why is `fetch-depth: 1` the default?**

**A.** Speed. Only the single commit is fetched, which saves time and bandwidth on large repos. Use `0` for full history, or a number for partial history.

**Q2. How does checkout authenticate for the current private repo?**

**A.** With the automatic `GITHUB_TOKEN` (the `token` input defaults to it). Its permissions come from the `permissions:` block (needs `contents: read`).

**Q3. What does `path:` do?**

**A.** Clones into a sub-folder of `$GITHUB_WORKSPACE`, allowing several repos in one job. Subsequent steps need `working-directory` or paths adjusted.

**Q4. What is `clean` and what happens on self-hosted runners?**

**A.** `clean: true` (default) runs `git clean -ffdx` and reset before checkout so old build files do not leak between runs. On self-hosted runners the workspace persists, so stale files and leaked secrets are real risks.

**Q5. How do you handle submodules and LFS?**

**A.** `submodules: true|recursive` and `lfs: true`. Private submodules need a token/SSH key that can read them.

## [304. Setup Node.js (actions/setup-node)](../../devops-notes/13-ci-pipeline/304-setup-nodejs-actions-setup-node.md)

**Q. Tricky interview question**

**Q:** `cache: npm` is set. You change `package-lock.json` and CI is still just as slow on the first run. Then the second run is fast. Why, and is the cache shared with other branches?

**A.** The cache key includes the hash of the lockfile. A changed lockfile means a new key, so the first run is a cache miss (it may use a restore-key fallback but still downloads new packages); the post step saves the new cache and the second run hits it. Caches are scoped: a branch can read caches from its own branch, the base branch, and the default branch, but not from sibling branches. So the first PR run can reuse `main`'s cache, but two different PRs do not share with each other. Caches also count against a 10 GB per-repo limit with least-recently-used eviction.

**Q1. `node-version: 20` vs `20.11.1` vs `lts/*`?**

**A.** `20` picks the latest 20.x; an exact version pins fully for reproducibility; `lts/*` follows the newest LTS which can change under you. Prefer a major version or exact version from `.nvmrc`.

**Q2. What is `node-version-file`?**

**A.** It reads the version from `.nvmrc`, `.node-version`, `.tool-versions`, or `package.json` `volta`/`engines`, so CI follows the same file developers use.

**Q3. What does the `cache` input actually cache?**

**A.** The package manager's global download cache (npm: `~/.npm`), keyed by OS, architecture and lockfile hash. Not `node_modules`.

**Q4. How do you install from a private registry?**

**A.** Set `registry-url` (and `scope` if needed), then pass `NODE_AUTH_TOKEN` as env in the install step. The action creates a temporary `.npmrc` referencing that variable.

**Q5. How do you test on multiple Node versions?**

**A.** A `strategy.matrix.node` list with `node-version: ${{ matrix.node }}`; use `fail-fast: false` so all versions report.

## [305. Setup Python (actions/setup-python)](../../devops-notes/13-ci-pipeline/305-setup-python-actions-setup-python.md)

**Q. Tricky interview question**

**Q:** Your matrix is `python: [3.9, 3.10, 3.11]` (unquoted). The 3.10 leg of CI fails with "Version 3.1 was not found", or someone "fixes" it by deleting that leg, and then production on 3.10 crashes. What went wrong?

**A.** YAML reads unquoted `3.10` as the number 3.1 (trailing zero dropped), so `setup-python` is asked for Python 3.1, which does not exist. The 3.10 interpreter was never tested, so a 3.10-only bug shipped. Always quote Python versions as strings (`"3.10"`), and print `python --version` or `steps.py.outputs.python-version` so the log proves which interpreter ran.

**Q1. Why use a venv in CI if the runner is disposable?**

**A.** It mirrors production, avoids system-package conflicts, makes commands identical to local development, and makes caching and cleanup explicit.

**Q2. What does `cache: pip` cache?**

**A.** pip's download/wheel cache (`~/.cache/pip`), keyed by OS, Python version and the hash of dependency files. It does not cache the venv itself.

**Q3. How do you support Poetry?**

**A.** Install Poetry (`pipx install poetry`) before `setup-python`, then `cache: poetry`, then `poetry install --no-interaction`.

**Q4. How do you run async FastAPI tests?**

**A.** `pytest` with `pytest-asyncio` or `anyio`, and `httpx.AsyncClient`/`TestClient`. CI needs nothing special beyond installing these dev dependencies.

**Q5. How do you read the Python version from a file?**

**A.** `python-version-file: .python-version` (also supports `pyproject.toml`'s `requires-python` and `.tool-versions`).

## [306. Cache Dependencies](../../devops-notes/13-ci-pipeline/306-cache-dependencies.md)

**Q. Tricky interview question**

**Q:** The cache key is `npm-${{ hashFiles('package-lock.json') }}`. You merge a PR that changes the lockfile; the next run on `main` is slow. A teammate's open PR (not rebased) is still fast. Why?

**A.** A new lockfile hash creates a new key, so `main` has a cache miss and rebuilds/saves it. The teammate's PR still has the old lockfile, so it computes the old key and hits the older cache. Caches are scoped by branch: a PR can restore from its own ref and from the base/default branch, but not from other PR branches; and entries are immutable, so nothing is overwritten. Once `main` saves the new key, rebased PRs will hit it.

**Q1. What is `restore-keys`?**

**A.** An ordered list of key prefixes used when the exact key misses. GitHub restores the most recent cache whose key starts with a prefix. The step reports `cache-hit: false` but the job gets a partial cache.

**Q2. Can you overwrite an existing cache key?**

**A.** No, cache entries are immutable. To update, change the key (e.g. add the lockfile hash or a run id suffix with restore-keys fallback).

**Q3. What are cache limits and eviction rules?**

**A.** By default 10 GB per repository (configurable by admins on paid plans); caches not accessed for 7 days are deleted, and oldest are evicted when over the limit. Check current docs as limits can change.

**Q4. What is the difference between `actions/cache`, `actions/cache/restore`, and `.../save`?**

**A.** `cache` restores and then auto-saves in the post step; `restore` only restores; `save` only saves (useful when you want to save even on failure or control exactly when).

**Q5. Cache vs artifact?**

**A.** Cache = speed-up of reusable inputs across runs (best-effort, may be missing). Artifact = output of a run you want to download or pass between jobs (reliable for that run).

## [307. Install Dependencies](../../devops-notes/13-ci-pipeline/307-install-dependencies.md)

**Q. Tricky interview question**

**Q:** `npm ci` fails with "package.json and package-lock.json are not in sync" on CI, but `npm install` works locally. A teammate suggests changing CI to `npm install`. What is the right fix?

**A.** Do not weaken CI; the failure is correct. Someone edited `package.json` (or upgraded Node/npm, producing a different lockfile format) without committing the updated lockfile. Run `npm install` locally with the project's Node/npm version, commit the updated `package-lock.json`, and push. Also add a CI check or pre-commit hook so lockfile drift is caught early. `npm ci` exists precisely to expose this.

**Q1. `npm ci` vs `npm install`?**

**A.** `npm ci` requires a lockfile, deletes `node_modules`, installs exact locked versions, never writes the lockfile, and errors on mismatch. `npm install` can resolve new versions and update the lockfile. Use `ci` in CI and Docker.

**Q2. Why `--omit=dev` in production images?**

**A.** Smaller image, fewer vulnerabilities, faster startup. Dev tools (jest, eslint, typescript) are not needed at runtime.

**Q3. What is a supply-chain attack and how does installation relate?**

**A.** Compromise of a dependency or registry account. Installs can run `postinstall` scripts. Mitigate with lockfiles, `--ignore-scripts`, `npm audit signatures`, minimal tokens, Dependabot, and reviewing new dependencies.

**Q4. What does `pip check` do?**

**A.** Verifies that installed packages have compatible requirements and reports conflicts.

**Q5. pnpm vs npm in CI?**

**A.** pnpm uses a content-addressable store and hard links: faster and stricter about undeclared dependencies. Use `pnpm install --frozen-lockfile`. Install pnpm via `pnpm/action-setup` before `setup-node` caching.

## [308. Run Linting (ESLint)](../../devops-notes/13-ci-pipeline/308-run-linting-eslint.md)

**Q. Tricky interview question**

**Q:** Lint passes on your laptop but fails in CI with "Parsing error: Cannot read file tsconfig.json" or with rules you never saw. What are the likely causes?

**A.** (1) Different ESLint/plugin versions: laptop used a globally installed ESLint, CI uses the lockfile. Fix by running only `npx eslint` from local `node_modules` and committing the lockfile. (2) Type-aware linting resolves `tsconfig.json` relative to the working directory; in a monorepo CI runs from another folder, so set `tsconfigRootDir` or `working-directory`. (3) Case-sensitive paths: macOS is case-insensitive, Linux is not, so an import `./Button` of `button.tsx` passes locally but fails in CI. (4) Different OS line endings or Node versions. Always reproduce with `npm ci && npm run lint` in a clean clone.

**Q1. Linter vs formatter vs type checker?**

**A.** Linter (ESLint) finds suspicious code patterns; formatter (Prettier) rewrites layout; type checker (tsc) verifies types. All three run in CI because they catch different problems.

**Q2. What does `--max-warnings 0` do?**

**A.** Makes ESLint exit with failure if any warning exists, so warnings cannot silently accumulate.

**Q3. How do you introduce ESLint to a large legacy codebase?**

**A.** Start with recommended rules as `warn`, fix automatically with `--fix`, then raise rules to `error` gradually; or lint only changed files (`lint-staged`) so new code is clean without a huge refactor.

**Q4. How can lint be a security tool?**

**A.** Plugins such as `eslint-plugin-security` and rules like `no-eval`, `no-implied-eval`, `no-new-func` flag dangerous patterns; `no-floating-promises` prevents silently ignored failures.

**Q5. Should lint run in parallel with tests?**

**A.** Yes. Lint needs no build and is fast; run it as a separate job so developers see style failures within seconds while tests continue.

## [309. Run Type Checking (TypeScript)](../../devops-notes/13-ci-pipeline/309-run-type-checking-typescript.md)

**Q. What is the main interview takeaway from Run Type Checking (TypeScript)?**

**A.** Add the project's type-check script after locked dependency installation. Use the project's tsconfig and make type errors fail the required CI check.

**Q. How can you practise or verify this topic?**

**A.** Introduce a type error that tests do not execute and confirm CI fails before packaging.

[GitHub Actions documentation](https://docs.github.com/en/actions)

## [310. Run Unit Tests (Jest/pytest)](../../devops-notes/13-ci-pipeline/310-run-unit-tests-jest-pytest.md)

**Q. Tricky interview question**

Your tests pass locally and fail in CI only for a date-formatting test. What do you check?

**A.** Time zone and locale. GitHub runners use UTC and `en_US`; your laptop may be IST. Tests that use `new Date()` or `datetime.now()` depend on the machine. Fix by injecting a fixed clock (`jest.useFakeTimers().setSystemTime(...)`, `freezegun` in Python) or setting `TZ: UTC` in `env`. Also check missing env files (`.env` is git-ignored), different Node versions, and file-name case sensitivity (macOS is case-insensitive, Linux is not).

**Q1. Why `npm ci` and not `npm install` in CI?**

**A.** `npm ci` deletes `node_modules`, installs exactly from `package-lock.json`, and errors on mismatch. It is faster, deterministic and never edits the lockfile.

**Q2. What is the difference between unit and integration tests?**

**A.** Unit tests check one function/class in isolation with mocks and run in milliseconds. Integration tests check several parts together (API + real DB) and are slower. CI runs unit tests first for fast feedback.

**Q3. How does the CI know a test failed?**

**A.** By process exit code. Jest and pytest exit non-zero on failure, and a step with non-zero exit fails the job (the shell runs with `-e` by default).

**Q4. How do you speed up unit tests in CI?**

**A.** Cache dependencies (`cache: npm`), run only changed tests on PRs if suitable (`jest --changedSince`), split with matrix or `--shard=1/3` (Jest) / `pytest-xdist -n auto`, and cancel stale runs with `concurrency`.

**Q5. A test is flaky 1 in 20 runs. What do you do?**

**A.** Find the root cause (shared state, timers, ordering, network). Short term, quarantine it with an issue; avoid blind retries because they hide real bugs.

## [311. Run Integration Tests](../../devops-notes/13-ci-pipeline/311-run-integration-tests.md)

**Q. Tricky interview question**

Tests pass on `localhost:5432` mapping but fail with "connection refused" after you add `container: node:20` to the job. Why?

**A.** When the job runs inside a container, it joins the same Docker network as service containers and no ports are published to the host for it. `localhost` now refers to the job container itself. Service containers are reachable by their label (`postgres`). Port mapping (`ports:`) is only needed when the job runs directly on the runner VM.

**Q1. What are service containers?**

**A.** Docker containers GitHub starts for a job (DB, cache, broker) that live only for that job and are destroyed afterward.

**Q2. Why do health checks matter?**

**A.** A container being "started" does not mean the database is ready. `--health-cmd` makes the runner wait until it is truly healthy.

**Q3. How do you avoid slow integration tests blocking PR feedback?**

**A.** Run unit tests first as a separate job, run integration in parallel, use `needs` only where required, and keep a smaller set of integration tests focused on boundaries.

**Q4. Can service containers run on macOS or Windows runners?**

**A.** No. They are supported on Linux runners only; use docker compose steps otherwise.

**Q5. How do you make integration tests deterministic?**

**A.** Fresh DB per run, migrations from scratch, seeded fixtures, fixed clock and random seed, no external network, and cleanup between tests.

## [312. Generate Test Coverage](../../devops-notes/13-ci-pipeline/312-generate-test-coverage.md)

**Q. Tricky interview question**

A file has 100% line coverage but a bug still reached production. How?

**A.** Line coverage only says a line executed. A line like `return a > 0 ? x : y` is covered when only one branch is tested; branch coverage would show the other side missing. Also tests may call the code without asserting results, or never test edge values (null, empty list, boundary). Coverage is a floor to find untested code, not proof of correctness. Use branch coverage, meaningful assertions, and mutation testing for deeper confidence.

**Q1. Line vs branch coverage?**

**A.** Line coverage counts executed lines; branch coverage counts each decision path (if/else, ternary, switch). Branch is stricter.

**Q2. How do you fail CI on low coverage?**

**A.** Jest `coverageThreshold`, pytest `--cov-fail-under=N`. The tool exits non-zero.

**Q3. What percentage is good?**

**A.** There is no universal number. 70-85% is common; critical modules (payments, auth) deserve more. Trend and meaningful tests matter more than the exact figure.

**Q4. How to avoid coverage dropping on new code only?**

**A.** Use "patch/diff coverage" in Codecov/SonarCloud (topics 313-314), which gates new code regardless of the legacy total.

**Q5. Does coverage slow tests?**

**A.** Yes, instrumentation adds overhead (Jest with `v8` provider is lighter). Run on one matrix leg.

## [313. Upload Coverage Report](../../devops-notes/13-ci-pipeline/313-upload-coverage-report.md)

**Q. Tricky interview question**

Codecov upload works on your branch PRs but fails for a contributor's fork PR with "token required". Why, and what are the options?

**A.** GitHub does not pass repository secrets to workflows triggered by `pull_request` from forks, so `CODECOV_TOKEN` is empty. Options: for public repos enable tokenless uploads in Codecov settings, make the step conditional, or use a separate trusted `workflow_run` workflow to upload. Do not switch to `pull_request_target` and check out fork code with secrets: that allows untrusted code to steal the token.

**Q1. Artifact vs Codecov?**

**A.** Artifacts are raw files stored per run for a limited time. Codecov stores parsed history, compares commits, and posts PR checks.

**Q2. Why `fail_ci_if_error: true`?**

**A.** By default an upload failure only warns. With true, a broken upload fails CI, so you do not silently lose coverage data.

**Q3. What is a coverage flag?**

**A.** A label (backend, frontend) that segments reports so each part has its own trend and threshold.

**Q4. How long are artifacts kept?**

**A.** Default 90 days (repo/org settings can change); set `retention-days` smaller to save storage.

**Q5. Is the coverage report sensitive?**

**A.** It reveals source structure and file paths. For private repos use a token and a trusted service; HTML artifacts are visible to anyone with repo read access.

## [314. Code Quality (SonarCloud)](../../devops-notes/13-ci-pipeline/314-code-quality-sonarcloud.md)

**Q. Tricky interview question**

The SonarCloud check is green, but your teammate says a hard-coded API key got merged. How is that possible?

**A.** The Quality Gate only judges rules and thresholds you configured. A secret may be reported as a hotspot or issue that is outside "new code" (older code), downgraded in severity, marked "safe" by someone, or in a file excluded by `sonar.exclusions`. Also static analysis is not a dedicated secret scanner. Add GitHub secret scanning/push protection, gitleaks in CI, and rotate the key immediately; removing it from the file does not remove it from git history.

**Q1. SonarCloud vs ESLint?**

**A.** ESLint enforces JS style and some bugs per file. Sonar tracks bugs, vulnerabilities, smells, duplication and coverage across languages, over time, with a gate.

**Q2. What is a Quality Gate?**

**A.** A set of conditions on metrics (usually for new code). If any fails, the analysis is marked failed and CI/PR check turns red.

**Q3. What is "Clean as You Code"?**

**A.** Focus on keeping new/changed code clean instead of fixing all legacy issues at once.

**Q4. Why are fork PRs a problem?**

**A.** Secrets such as `SONAR_TOKEN` are not available to fork PR workflows, so scans fail or are skipped; handle with a condition or trusted workflow.

**Q5. SonarCloud vs SonarQube?**

**A.** SonarCloud is SaaS (free for public repos); SonarQube is self-hosted. Same engine concept.

## [315. Security Scanning (Snyk)](../../devops-notes/13-ci-pipeline/315-security-scanning-snyk.md)

**Q. Tricky interview question**

Snyk reports a High vulnerability in a dev-only dependency (e.g. a test runner). Should the build fail?

**A.** Usually not the production gate. Dev dependencies are not shipped in the runtime image, so the exploitability in production is low, though CI itself can be an attack surface (supply chain). Scan with `--dev` off (default for production deps) or `--prod`, install production deps in the Docker image with `npm ci --omit=dev`, and treat dev-dependency findings as lower priority tickets. Still upgrade them, because a compromised dev dependency runs in your CI with access to secrets.

**Q1. What does Snyk scan?**

**A.** Open source dependencies (Snyk Open Source), your own code (Snyk Code, SAST), containers, and IaC (Terraform, Kubernetes, Dockerfile).

**Q2. What is a transitive dependency vulnerability?**

**A.** A flaw in a package your dependency uses. You fix by upgrading the direct parent that pulls a patched version, or via `overrides`/`resolutions`.

**Q3. What does `--severity-threshold=high` do?**

**A.** Only reports/fails for high and critical issues; low and medium are ignored for the exit code.

**Q4. Snyk vs `npm audit`?**

**A.** Both check known CVEs. Snyk has its own curated DB, fix PRs, reachability info, container/IaC/code scanning, and a policy workflow. `npm audit` is built in and free (topic 316).

**Q5. How do you handle false positives?**

**A.** Verify reachability, then add a `.snyk` ignore with reason and expiry, reviewed in PR.

## [316. Dependency Audit (npm audit / pip audit)](../../devops-notes/13-ci-pipeline/316-dependency-audit-npm-audit-pip-audit.md)

**Q. Tricky interview question**

`npm audit` reports a vulnerability but `npm audit fix` says "fix available via npm audit fix --force (breaking change)". What do you do?

**A.** Do not force it blindly. Check the dependency path (`npm ls <pkg>`), see if the vulnerable function is reachable, and look for a patched version of the direct parent. Try targeted upgrade of the parent, or add an `overrides` entry in `package.json` to pin the safe transitive version, then run the test suite. If the risk is not exploitable in your usage, document an exception with an expiry date and a ticket. A forced major bump can break the API in production.

**Q1. What does `npm audit` send to the registry?**

**A.** The dependency tree (names/versions) from the lockfile, not your source code.

**Q2. Difference between `npm audit` and `npm audit fix`?**

**A.** `audit` only reports; `fix` upgrades packages within semver ranges to patched versions and updates the lockfile.

**Q3. Why `--omit=dev`?**

**A.** Production exposure is what matters for the deploy gate; dev tools do not ship in the runtime image.

**Q4. How do you audit Python?**

**A.** `pip install pip-audit`, then `pip-audit -r requirements.txt` (or audit the active environment). Output can be JSON for tooling.

**Q5. How does this relate to Dependabot?**

**A.** Audit detects problems in CI; Dependabot automatically opens PRs that update vulnerable versions. Use both.

## [317. SAST Scanning (CodeQL)](../../devops-notes/13-ci-pipeline/317-sast-scanning-codeql.md)

**Q. Tricky interview question**

CodeQL did not flag your SQL injection even though `db.query("SELECT ... " + id)` is obviously unsafe. Why might it miss it?

**A.** SAST depends on recognised sources and sinks. If you use a custom wrapper `runSql(q)` that CodeQL's library does not model, or the data passes through an unmodelled function or dynamic property access, taint tracking breaks (a false negative). Also the code may be in an ignored path, a language not enabled, or generated at runtime. Mitigate with `security-extended` queries, custom models/queries, code review, parameterised queries as policy, and complementary DAST/penetration tests. SAST is not a guarantee.

**Q1. SAST vs DAST vs SCA?**

**A.** SAST scans source statically; DAST attacks a running app from outside; SCA (Snyk, npm audit) scans third-party dependencies.

**Q2. What is SARIF?**

**A.** Static Analysis Results Interchange Format, a JSON standard that GitHub Code Scanning ingests from many tools.

**Q3. Why `fail-fast: false` in the matrix?**

**A.** So a failure in one language does not cancel the other analysis.

**Q4. How do alerts block merges?**

**A.** Make the analysis a required status check and set a Code Scanning "merge protection" ruleset for severity levels, so high alerts block PRs.

**Q5. How do you reduce false positives?**

**A.** Exclude generated paths, tune query suites, dismiss with documented reason, write custom sanitiser models.

## [318. Docker Image Build in CI](../../devops-notes/13-ci-pipeline/318-docker-image-build-in-ci.md)

**Q. Tricky interview question**

Your CI build is fast locally but takes 6 minutes in CI every time, even for a README change. Why?

**A.** GitHub runners are fresh VMs with no Docker layer cache. Without `cache-from/cache-to` (GHA cache or a registry cache) every layer rebuilds. Fix with Buildx plus `type=gha,mode=max` (or `type=registry`), order Dockerfile layers from least to most frequently changing, add `paths` filters so docs-only changes skip the build, and use a `.dockerignore` so irrelevant files do not bust the `COPY` layer.

**Q1. What does `docker/build-push-action` add over `docker build`?**

**A.** Buildx/BuildKit features: cache import/export, multi-platform builds, secrets, provenance, outputs like digest, all in one declarative step.

**Q2. `load` vs `push`?**

**A.** `push` sends the image to a registry; `load` loads it into the runner's local Docker daemon so later steps (Trivy, tests) can use it. Multi-platform images cannot be loaded.

**Q3. Why tag with the commit SHA?**

**A.** It uniquely ties the image to code, gives easy rollback, and avoids mutable-tag surprises.

**Q4. How does GITHUB_TOKEN push to GHCR?**

**A.** Grant `packages: write` permission and log in with `${{ secrets.GITHUB_TOKEN }}`; the repo must be linked to the package.

**Q5. How to keep image small and safe?**

**A.** Multi-stage builds, slim/alpine bases, non-root user, `--omit=dev`, `.dockerignore`, pinned base image versions or digests.

## [319. Docker Image Scan (Trivy)](../../devops-notes/13-ci-pipeline/319-docker-image-scan-trivy.md)

**Q. Tricky interview question**

Trivy fails your build with a CRITICAL CVE in the base image, but no patched version exists. What do you do?

**A.** First verify exploitability and whether the vulnerable component is used. Options: switch to a different or smaller base (alpine, distroless, `-slim`) that does not include the package, remove the package in the Dockerfile, wait for upstream, or add a time-limited `.trivyignore` entry with a documented justification and ticket. Using `--ignore-unfixed` hides it from the gate but the risk still exists, so keep it visible in the SARIF report and re-scan daily.

**Q1. Trivy vs Snyk?**

**A.** Trivy is open-source and CLI-first, covering images, filesystems, IaC and secrets for free. Snyk is a commercial platform with its own DB, fix PRs and dashboards. Many teams use Trivy in CI and Snyk or ECR for management.

**Q2. Why does a small base image matter?**

**A.** Fewer packages mean fewer CVEs, smaller attack surface, faster pulls.

**Q3. What does `--ignore-unfixed` do?**

**A.** Hides vulnerabilities with no available fix, so the gate only fails on things you can actually act on.

**Q4. How can the scan itself be fast?**

**A.** Cache the Trivy DB (`actions/cache`, or the action's built-in caching), scan after the build in the same job, avoid scanning huge unused layers.

**Q5. Scan before or after pushing?**

**A.** Before. Push only if the gate passes, so vulnerable images never enter the registry the VPS pulls from.

## [320. PR Comments with Results](../../devops-notes/13-ci-pipeline/320-pr-comments-with-results.md)

**Q. Tricky interview question**

The comment step works for your team's PRs but fails with 403 on PRs from external contributors' forks. Why, and how do you safely fix it?

**A.** For `pull_request` events from forks, GitHub gives `GITHUB_TOKEN` read-only permissions and withholds secrets. Switching to `pull_request_target` gives a write token but runs in the base repo context, so checking out and executing the fork's code would let an attacker steal secrets. Safe pattern: the untrusted `pull_request` workflow only produces an artifact (the markdown). A second workflow on `workflow_run` (trusted, base-branch code) downloads that artifact as data and posts the comment, never executing it.

**Q1. Why is it `issues.createComment` for a PR?**

**A.** In GitHub's API, PR conversation comments are issue comments; review comments on diff lines use `pulls.createReviewComment`.

**Q2. What is `$GITHUB_STEP_SUMMARY`?**

**A.** A file whose markdown content is rendered on the workflow run summary page. No special permissions needed, works for forks too.

**Q3. How do you avoid duplicate comments?**

**A.** Add a hidden HTML comment marker, list comments, update the one containing it.

**Q4. Where does `GITHUB_TOKEN` get its power?**

**A.** From the `permissions:` block; default can be read-only depending on org settings, so declare what you need explicitly.

**Q5. Review comment vs issue comment?**

**A.** Issue comment is general conversation; review comment attaches to a line/file in the diff (used by linters, SARIF annotations).

## [321. Status Checks for PR](../../devops-notes/13-ci-pipeline/321-status-checks-for-pr.md)

**Q. Tricky interview question**

All your jobs pass but the PR merge box still says "Expected: waiting for status to be reported" and cannot merge. What happened?

**A.** A required check never reported. Common causes: the workflow did not trigger (a `paths`/`branches` filter excluded this PR), the job was renamed so the required name no longer exists, the job is in a workflow that needs approval (first-time contributor), or a matrix changed the check names (`Unit tests (Node 20)` vs `Unit tests`). Fix by making the workflow always run (or add an aggregate job), match the exact check name in the protection rule, and approve pending workflow runs.

**Q1. Check run vs commit status?**

**A.** Check runs (Checks API, used by Actions) have rich output, annotations and re-run buttons. Commit statuses (Statuses API) are simpler state+context+URL, used by older integrations.

**Q2. What are possible job conclusions?**

**A.** success, failure, cancelled, skipped, neutral, timed_out, action_required, stale.

**Q3. How do matrix jobs appear?**

**A.** One check per combination; the name is `job-name (value1, value2)` unless you set `name:`.

**Q4. How can you re-run only failed jobs?**

**A.** In the Actions run page, "Re-run failed jobs", or `gh run rerun <id> --failed`.

**Q5. Why use an aggregate job?**

**A.** Matrix and conditional job names change; one stable `CI OK` check is easy to require and tolerates refactoring.

## [322. Required Status Checks](../../devops-notes/13-ci-pipeline/322-required-status-checks.md)

**Q. Tricky interview question**

You require the check `test`, and a developer adds a matrix to that job. After merging that workflow change, every PR is stuck at "Expected - Waiting for status to be reported". Why?

**A.** Adding a matrix changes the check names from `test` to `test (node 18)`, `test (node 20)`, so no check called `test` is ever reported anymore, and the rule waits for it. The workflow change itself could be merged only because it was tested in a different state. Fix: update the required list to the new names, or better, require a single aggregate job (`CI OK`) that does not change when the matrix changes, and set the `name:` of matrix jobs explicitly.

**Q1. Branch protection rules vs rulesets?**

**A.** Rulesets are newer: multiple rulesets layer together, can target many branches/tags by pattern, have bypass lists, evaluate mode ("evaluate" to test), and are viewable by all collaborators. Classic rules are one-per-pattern and simpler.

**Q2. What does "Require branches to be up to date" (strict) do?**

**A.** The PR branch must contain the latest base commit, so checks ran against the merged result. It is safer but forces rebases or "update branch" clicks; merge queue automates it.

**Q3. What is a merge queue?**

**A.** A GitHub feature that tests PRs in order against the latest main combined with queued changes, merging automatically when green. Workflows must also trigger on `merge_group`.

**Q4. Who can bypass?**

**A.** Repo admins unless "do not allow bypassing" / enforce for admins is set; in rulesets only listed bypass actors.

**Q5. Why only pick checks that run on every PR?**

**A.** Anything conditional may not report, leaving the required check pending forever.

## [323. Fail Fast Strategy](../../devops-notes/13-ci-pipeline/323-fail-fast-strategy.md)

**Q. Tricky interview question**

**Q:** A matrix of Node 18/20/22 has `fail-fast: true`. Node 22 fails in 30 s. What happens to Node 18 and 20 that were already running, and what does the PR show?

**A.** GitHub cancels the in-progress sibling jobs, and they show as "cancelled", not "failed". The PR check is red because at least one leg failed. The trap: a cancelled leg proves nothing about whether Node 18 passes, so a developer might fix 22 and discover a separate Node 18 failure on the next run. If you need the full picture on every run, set `fail-fast: false`.

**Q1. What is fail fast in CI?**

**A.** Ordering and configuring a pipeline so the quickest checks run first and the run stops at the first failure, giving fast feedback and saving runner minutes.

**Q2. What is the default value of `strategy.fail-fast`?**

**A.** `true`. When any matrix job fails, GitHub cancels the remaining in-progress and queued matrix jobs.

**Q3. How do you stop a Docker build from running if lint fails?**

**A.** Put `needs: lint` (or the list of gate jobs) on the build job. If a needed job fails or is skipped, the dependent job is skipped.

**Q4. Difference between `fail-fast` and `continue-on-error`?**

**A.** `fail-fast` controls whether sibling matrix jobs are cancelled. `continue-on-error` makes a single job or step failure not fail the workflow. They solve opposite problems.

**Q5. Does `concurrency: cancel-in-progress` belong on a deploy workflow?**

**A.** Generally no. Cancelling a half-finished deploy can leave the VPS in a mixed state. Use `cancel-in-progress: false` there so deploys queue up.

## [324. Timeout Configuration](../../devops-notes/13-ci-pipeline/324-timeout-configuration.md)

**Q. Tricky interview question**

**Q:** A job has `timeout-minutes: 10`, and a step inside has `timeout-minutes: 20`. What actually happens when the step runs 15 minutes?

**A.** The job is cancelled at 10 minutes. The job timeout is an upper bound for everything inside it; the larger step value cannot extend it. Steps that have `if: always()` may still run briefly for cleanup, but the job ends failed with a timeout message. Also note a step timeout cannot be larger than the remaining job time in effect.

**Q1. What is the default timeout for a GitHub Actions job?**

**A.** 360 minutes (6 hours) by default. GitHub-hosted runners cap a job at 6 hours; self-hosted runners allow longer jobs (documented limit is 5 days), so set explicit timeouts anyway.

**Q2. Where do you set a timeout?**

**A.** `jobs.<job_id>.timeout-minutes` for jobs and `jobs.<job_id>.steps[*].timeout-minutes` for steps.

**Q3. Why add timeouts if the tool has its own?**

**A.** Tool timeouts (pytest-timeout, curl `--max-time`) catch one operation; workflow timeouts are a safety net for anything you did not anticipate, including infrastructure stalls.

**Q4. Is a timed-out job "failed" or "cancelled"?**

**A.** It is shown as failed (timed out). That makes the required status check red, which is what you want.

**Q5. How would you pick the right number?**

**A.** Take the p95 duration of recent successful runs, multiply by 2-3, and review quarterly.

## [325. Retry Failed Steps](../../devops-notes/13-ci-pipeline/325-retry-failed-steps.md)

**Q. Tricky interview question**

**Q:** Your deploy step runs `docker compose up -d` and then a migration `npm run migrate`. The step failed after the migration partly ran. Should you wrap both in a retry loop?

**A.** No. Migrations are usually not safely repeatable; a retry could apply a half-done change twice or hit a "table exists" error that masks the real problem. Retry only the idempotent, network-sensitive parts (pull image, health check). Make migrations idempotent through a migration tool that tracks applied versions (Alembic, Prisma Migrate), run them as their own step, and fail loudly so a human decides.

**Q1. Does GitHub Actions have a native step retry?**

**A.** Not as a built-in step key. You use a marketplace action, a shell loop, or tool flags. You can re-run failed jobs natively from the UI, API or `gh run rerun --failed`.

**Q2. What is the difference between "Re-run all jobs" and "Re-run failed jobs"?**

**A.** Re-run failed jobs only re-executes jobs that failed (and those depending on them), reusing earlier successful results; re-run all repeats everything. Both increment `run_attempt`.

**Q3. Why retry with backoff instead of immediately?**

**A.** Immediate retries often hit the same outage or worsen rate limiting. A delay (ideally exponential with jitter) gives the remote system time to recover.

**Q4. What should never be retried automatically?**

**A.** Non-idempotent operations: payments, emails, database migrations, package publishing, and any action with irreversible side effects.

**Q5. How do you see how often retries happen?**

**A.** Echo attempt numbers in logs, or emit a summary line into `$GITHUB_STEP_SUMMARY`, then review trends.

## [326. CI Pipeline for Node.js](../../devops-notes/13-ci-pipeline/326-ci-pipeline-for-nodejs.md)

**Q. Tricky interview question**

**Q:** CI is green on Node 20 but the app crashes in production with "Cannot find module". `package.json` is fine. What could differ?

**A.** Likely a dev dependency used at runtime. CI installs with `npm ci` (including devDependencies), so tests pass, but the production image runs `npm ci --omit=dev`, which removes it. Fix: move the package to `dependencies`, and make the CI docker job start the container and run a smoke test (`docker run ... node -e "require('./server')"`/health check) so this class of bug fails in CI.

**Q1. Why `npm ci` over `npm install`?**

**A.** `npm ci` deletes `node_modules`, installs exactly from the lock file and errors if `package.json` and the lock disagree. It is faster and reproducible.

**Q2. How does `cache: npm` work?**

**A.** `setup-node` caches the npm download cache directory with a key derived from the lock file hash, so unchanged dependencies are not downloaded again.

**Q3. Why service containers instead of mocks?**

**A.** They give real SQL behaviour (constraints, transactions) and catch driver/config bugs mocks cannot.

**Q4. How do you speed up a slow Node CI?**

**A.** Cache dependencies, run lint/type-check in parallel to tests, shard tests, use `--bail`, limit matrix size, and use Docker layer cache.

**Q5. What belongs in CI vs CD?**

**A.** CI verifies (lint, test, build, scan). CD ships (push image, deploy, migrate). Secrets for production belong only in CD.

## [327. CI Pipeline for Python/FastAPI](../../devops-notes/13-ci-pipeline/327-ci-pipeline-for-python-fastapi.md)

**Q. Tricky interview question**

**Q:** Pytest passes locally but fails in CI with `sqlalchemy.exc.OperationalError: connection refused`. The service container is declared. Why?

**A.** Either the tests start before Postgres is ready (missing `--health-cmd` options, so Actions does not wait), or the host is wrong. With a job running directly on the runner you reach the service at `localhost:5432` (port mapped). If the job runs inside a `container:`, you must use the service name (`postgres`) as hostname. Add health options and use the matching host.

**Q1. How do you cache pip in Actions?**

**A.** `actions/setup-python` with `cache: pip` (and optionally `cache-dependency-path`). The key comes from the hash of the requirements files.

**Q2. Why run mypy and ruff separately from pytest?**

**A.** They are fast and catch many errors without a DB, so they act as the fail-fast gate before slower tests.

**Q3. What does `pytest --cov-fail-under=80` do?**

**A.** It makes pytest exit non-zero when total coverage is below 80 percent, failing the job (requires pytest-cov).

**Q4. How do you test async FastAPI endpoints?**

**A.** Use `pytest-asyncio` (or `anyio`) with `httpx.AsyncClient(app=app, base_url=...)` or Starlette's `TestClient` for sync-style tests; override dependencies like the DB session.

**Q5. How do you avoid leaking secrets in test logs?**

**A.** Use fake CI-only credentials, keep real secrets out of CI, and rely on GitHub's automatic masking only as a backup.

## [328. CI Pipeline for React](../../devops-notes/13-ci-pipeline/328-ci-pipeline-for-react.md)

**Q. Tricky interview question**

**Q:** CI is green, the site deploys, but users see a blank page on refresh of `/orders/42` while `/` works. Why, and can CI catch it?

**A.** The static server does not fall back to `index.html` for client-side routes, so Nginx returns 404 (or blank). Fix with `try_files $uri /index.html;`. CI can catch it by building the Docker image, running it, and curling a deep route (or a Playwright test that opens `/orders/42` directly), which checks both the bundle and the server config together.

**Q1. Why does `npm run build` matter in CI?**

**A.** It runs the real bundler with tree-shaking and type/import resolution, finding errors tests never touch.

**Q2. How do you stop environment-specific values from being hardcoded?**

**A.** Use build-time variables (`VITE_*`) set per environment in the workflow/Docker `ARG`, or runtime config via a `/config.json`; never commit `.env` with secrets.

**Q3. Jest vs Vitest in CI?**

**A.** Both work. Vitest shares Vite config and is faster for Vite apps; Jest is the CRA-era default. In CI use non-watch flags in both.

**Q4. How do you control bundle size?**

**A.** Code splitting (`React.lazy`), analyzer plugins, and a CI budget check that fails on regression.

**Q5. Should e2e run on every PR?**

**A.** Run a small smoke e2e on PRs, the full suite on main or nightly, because browsers are slow and flaky if overused.

## [329. CI Pipeline for NestJS](../../devops-notes/13-ci-pipeline/329-ci-pipeline-for-nestjs.md)

**Q. Tricky interview question**

**Q:** Unit tests pass at 95 percent coverage and `nest build` succeeds, but the container exits immediately in production with a DI error. How did CI miss it, and what is the cheapest fix?

**A.** Unit tests construct providers manually or mock them, and `nest build` only type-checks; neither resolves the real dependency graph. The container fails at bootstrap when Nest instantiates modules. The cheapest fix is an e2e or smoke test that calls `NestFactory.create(AppModule)` (or `Test.createTestingModule({ imports: [AppModule] })`) in CI, or the Docker smoke test that starts the image and probes `/health`.

**Q1. Difference between unit and e2e tests in Nest?**

**A.** Unit tests isolate a class with mocked providers; e2e tests create the app from `AppModule`, use `supertest` over HTTP, and exercise guards, pipes, interceptors and DB together.

**Q2. What does `nest build` produce?**

**A.** A compiled `dist/` folder (`dist/main.js`) using the TypeScript compiler (or SWC if configured).

**Q3. How do you override a provider in e2e?**

**A.** `Test.createTestingModule({ imports: [AppModule] }).overrideProvider(MailService).useValue(fakeMail).compile()`.

**Q4. How do you speed up e2e runs?**

**A.** Run with `--runInBand` only when needed for DB isolation, use transactions or truncate tables, cache dependencies, and keep the suite focused.

**Q5. Why is `synchronize: true` risky?**

**A.** It auto-alters schema from entities and can drop columns; fine locally, dangerous in production, and it skips testing real migrations.

## [330. Monorepo CI Strategy](../../devops-notes/13-ci-pipeline/330-monorepo-ci-strategy.md)

**Q. Tricky interview question**

**Q:** Branch protection requires the check "Web CI / test". A PR changes only `api/`, so `web-only.yml` (with a `paths` filter) never runs. Why can't the PR merge, and what is the fix?

**A.** Because of the path filter the workflow is not triggered, so the required check never reports and GitHub keeps it "Expected - Waiting for status". Fix options: (1) one workflow that always runs and contains a `changes` job plus an aggregate `ci-ok` job set as the only required check, or (2) a companion workflow with the inverse `paths-ignore` that reports a passing job with the same name.

**Q1. Monorepo vs polyrepo for CI?**

**A.** Monorepo gives atomic cross-project changes and shared tooling but needs selective CI. Polyrepo isolates pipelines but makes cross-repo changes and versioning harder.

**Q2. How does `dorny/paths-filter` differ from the `paths:` trigger?**

**A.** `paths:` decides whether the whole workflow starts. `paths-filter` runs inside a workflow and outputs flags per area, so you can skip individual jobs while the workflow itself still reports.

**Q3. How do you reuse CI logic across projects?**

**A.** Reusable workflows with `on: workflow_call` and `uses: ./.github/workflows/file.yml`, or composite actions for step bundles.

**Q4. Tools that help beyond Actions?**

**A.** Nx, Turborepo, Bazel: they compute the affected graph and cache task results (remote cache), cutting CI time further.

**Q5. How should deployment work in a monorepo?**

**A.** Build and deploy each service only when its flag is true, tag images with the commit SHA, and deploy through environments with protection rules.
