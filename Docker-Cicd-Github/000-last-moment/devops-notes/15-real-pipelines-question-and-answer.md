# Real Pipelines Q&A

## Important scenario Q&A

**Q. A UI deploy skips a changed shared API contract. How do you prevent it?**

**A.** Map shared changes to all affected consumers and make contract validation a release dependency. Test a shared change.

## [361. Complete Node.js Pipeline (Test → Build → Push → Deploy)](../../devops-notes/15-real-pipelines/361-complete-nodejs-pipeline.md)

**Q. Tricky interview question**

The tests pass in CI, the image deploys, `docker compose up -d` returns success, but users get 502 from Nginx. What do you check?

**A.** `up -d` only means the container started, not that the app is ready. Check `docker compose logs api` (crash at boot, missing env var, DB not reachable), whether the app listens on `0.0.0.0` and the port Nginx proxies to, whether the published port binding matches, and `docker inspect` health status. This is why the pipeline polls `/health` after the deploy and fails (and rolls back) if it never passes.

**Q1. Why separate test, build-push and deploy jobs?**

**A.** Clear failure points, parallelism where possible, different permissions per job (only the build job can write packages), and the ability to re-run or gate each stage.

**Q2. How do you pass the image tag between jobs?**

**A.** Job `outputs` read via `needs.<job>.outputs.<name>`.

**Q3. How do you prevent a PR from deploying?**

**A.** Use `if:` conditions on branch and event, and protect the `production` environment with required reviewers.

**Q4. How do you speed up the pipeline?**

**A.** Cache npm and Docker layers (`cache: npm`, `type=gha`), use `npm ci`, run independent jobs in parallel and skip unchanged paths with `paths:` filters.

**Q5. How would this change for AWS ECS?**

**A.** Authenticate with OIDC, push to ECR, render a new task definition and call `ecs update-service`; ECS handles the rolling update and health checks.

## [362. Complete FastAPI Pipeline](../../devops-notes/15-real-pipelines/362-complete-fastapi-pipeline.md)

**Q. Tricky interview question**

Your pipeline is green, the container started, but users see 502 from Nginx for 10 seconds after each deploy. Why, and how do you fix it?

**A.** `docker compose up -d` returns as soon as the container starts, not when Uvicorn is ready. Nginx forwards to a port that is not listening yet. Fix with a healthcheck plus waiting for healthy status (or a retry loop on `/health`), and for true zero downtime run two replicas (blue/green) and switch Nginx upstream only after the new one is healthy.

**Q1. Why use `needs:` between jobs?**

**A.** It enforces order and stops later jobs if an earlier one fails, so a failing test never produces a deployed image.

**Q2. Why a short git SHA as the image tag?**

**A.** It is unique, traceable to a commit, and enables exact rollbacks. `latest` is mutable and hides what is running.

**Q3. How do you speed up builds?**

**A.** Order Dockerfile layers (deps before source), use `cache-from/cache-to type=gha`, and use pip caching in `setup-python`.

**Q4. How do secrets reach the server safely?**

**A.** GitHub Secrets for the SSH key and pull token; app secrets stay in a server-side `.env` or AWS Secrets Manager, never in the image or repo.

**Q5. What does `concurrency` do here?**

**A.** It prevents overlapping runs on the same ref so two deploys do not fight over the same container.

## [363. Complete React Pipeline](../../devops-notes/15-real-pipelines/363-complete-react-pipeline.md)

**Q. Tricky interview question**

You deployed a new React build, but some users still see the old UI and some see a blank page. Why?

**A.** Old `index.html` was cached and points to old hashed JS files that your `--delete` sync already removed, so they 404 and the app goes blank. Fix: keep `index.html` uncached, invalidate it, and avoid deleting previous assets immediately (keep last few versions or delay cleanup).

**Q1. Difference between `npm ci` and `npm install`?**

**A.** `ci` deletes `node_modules`, installs exactly from the lockfile, fails if lock and package.json differ. Deterministic for CI.

**Q2. When do React env vars get their values?**

**A.** At build time, not runtime. They are replaced in the bundle. For runtime config use a `config.js` loaded before the app or Nginx-injected values.

**Q3. Why multi-stage Docker for React?**

**A.** Node and node_modules (hundreds of MB) are needed only to build. The final Nginx image has only static files, so it is small and has less attack surface.

**Q4. S3+CloudFront or Nginx on a VPS?**

**A.** S3+CloudFront gives global CDN, cheap scale, no server to patch. VPS Nginx is simpler when you already run everything on one box.

**Q5. How do you avoid deploying a broken build?**

**A.** `needs:` gates (lint, test, type check), plus a smoke check by curling the deployed URL.

## [364. Complete NestJS Pipeline](../../devops-notes/15-real-pipelines/364-complete-nestjs-pipeline.md)

**Q. Tricky interview question**

e2e tests pass in CI but the deployed app fails with "relation does not exist". Why?

**A.** CI created the schema (migration or `synchronize: true`), while production DB never got the migration. Never rely on `synchronize` in prod. Run migrations explicitly in the deploy step, before starting the new version, and make migrations backward compatible.

**Q1. Why prune dev dependencies?**

**A.** Smaller image, faster pulls, fewer vulnerable packages.

**Q2. Unit vs e2e in CI?**

**A.** Unit tests isolate logic with mocks (fast). e2e boots the app against real services to catch wiring, DB and auth bugs.

**Q3. Why `services:` instead of docker compose in CI?**

**A.** GitHub starts and health-checks them before steps run, with less YAML and simple localhost access.

**Q4. How to avoid downtime while migrating?**

**A.** Use expand/contract migrations: add columns first, deploy code, remove old columns later.

**Q5. How do you pass secrets at runtime?**

**A.** `env_file` on the server, Docker secrets, or AWS Secrets Manager. Not baked via `ARG`.

## [365. Complete Full Stack Pipeline](../../devops-notes/15-real-pipelines/365-complete-full-stack-pipeline.md)

**Q. Tricky interview question**

How do you release a breaking API change without breaking users who still have the old frontend open in their browser?

**A.** Do not break it in one step. Use expand/contract: ship the API supporting both old and new shape (or versioned `/v2`), deploy the frontend, wait until old clients age out, then remove the old shape in a later release.

**Q1. Monorepo or separate repos for full stack?**

**A.** Monorepo makes atomic changes and a single pipeline easy; separate repos give independent release cycles. Choose by team size and coupling.

**Q2. Why a smoke test in CI?**

**A.** Unit tests do not prove containers talk to each other. The smoke test checks Nginx, API, DB wiring and static serving.

**Q3. How to run the matrix efficiently?**

**A.** Use `strategy.matrix` and per-part cache scopes to avoid cache collisions.

**Q4. What if only the frontend changed?**

**A.** Add `paths:` filters or `dorny/paths-filter` to skip the backend job (see Monorepo topic).

**Q5. How do you roll back both?**

**A.** Redeploy the previous SHA tag for both; images are immutable so it is deterministic.

## [366. Monorepo Pipeline Strategy](../../devops-notes/15-real-pipelines/366-monorepo-pipeline-strategy.md)

**Q. Tricky interview question**

A PR changes only `README.md`, no jobs run, and the merge button stays blocked "Waiting for status". Why?

**A.** Required checks were configured for workflows skipped by `paths:` at workflow level, so those checks never report. Use job-level `if` conditions with a final always-run gate job (reports success), and require that one.

**Q1. Monorepo pros and cons?**

**A.** Pros: atomic cross-app changes, shared tooling. Cons: slower clones, need smart CI, coarse access control.

**Q2. `paths` vs `paths-filter`?**

**A.** `paths` filters entire workflows. `paths-filter` lets one workflow compute per-area booleans and run chosen jobs.

**Q3. How to handle shared lib changes?**

**A.** Treat it as upstream of dependents; map it into each dependent filter, or use Nx/Turbo dependency graph.

**Q4. Docker build context in a monorepo?**

**A.** Use repo root as context with `-f apps/x/Dockerfile` and a `.dockerignore` so the context stays small.

**Q5. How to cache efficiently?**

**A.** Per-app cache scope (`scope=api`) and per-app dependency lockfile paths.

## [367. Microservices Pipeline](../../devops-notes/15-real-pipelines/367-microservices-pipeline.md)

**Q. Tricky interview question**

Service A deployed fine and its tests pass, yet Service B starts failing in production. How could your pipeline have prevented it?

**A.** A changed its response contract and B depended on it. Add consumer-driven contract tests (e.g. Pact) run on A's pipeline using B's expectations, plus API versioning and canary deploys. Unit tests alone cannot see cross-service breaks.

**Q1. Reusable workflow vs composite action?**

**A.** A reusable workflow is a full workflow with jobs, called by `uses:` at job level. A composite action bundles steps inside one job.

**Q2. Why version the template?**

**A.** Controlled rollout of pipeline changes, and an easy rollback if the template breaks.

**Q3. How do you tag images?**

**A.** Git SHA for traceability, semver on releases, and never rely on `latest`.

**Q4. How do you deploy to production safely?**

**A.** GitHub `environment` with required reviewers, health checks, canary or blue/green.

**Q5. Biggest pitfall of microservices CI/CD?**

**A.** Distributed breakage: contract drift, version skew, and observability gaps.

## [368. Database Migration Pipeline](../../devops-notes/15-real-pipelines/368-database-migration-pipeline.md)

**Q. Tricky interview question**

A migration adding a NOT NULL column with a default takes 20 minutes and locks the table. How do you ship it?

**A.** On big tables a plain `ADD COLUMN ... NOT NULL DEFAULT` may rewrite or lock (behaviour depends on database version). Add the column nullable, backfill in small batches, add a CHECK ... NOT VALID then validate, finally set NOT NULL. Create indexes with `CONCURRENTLY` in Postgres. Test on a production-sized copy.

**Q1. What is expand/contract?**

**A.** Make schema changes in compatible steps: add new, support both, migrate data, remove old.

**Q2. Why back up before migrating?**

**A.** Down migrations cannot restore deleted data. A restore point can.

**Q3. Should migrations run in CI against real data?**

**A.** Run on an empty DB for correctness and on an anonymised production-sized copy for timing/lock risk.

**Q4. How do you stop concurrent migrations?**

**A.** Pipeline `concurrency`, plus the tool's own lock (Alembic/Flyway use a version table; Postgres advisory locks for custom scripts).

**Q5. Rollback strategy?**

**A.** Prefer roll-forward fixes; restore from backup for destructive failures; keep changes backward compatible so app rollback works without DB rollback.

## [369. Scheduled Jobs Pipeline](../../devops-notes/15-real-pipelines/369-scheduled-jobs-pipeline.md)

**Q. Tricky interview question**

Your nightly backup workflow has been green for two months, but the restore fails: the dump is 0 bytes. How did the pipeline lie?

**A.** Without `set -euo pipefail` and a size check, a failed `pg_dump` piped to a file still exits 0 for the shell step. Always assert non-empty output, verify the dump (for example `pg_restore --list`), and periodically perform a real restore test. A green job only proves the script finished.

**Q1. Cron syntax `*/15 9-17 * * 1-5` means?**

**A.** Every 15 minutes between 09:00 and 17:59 UTC on Monday to Friday.

**Q2. Minimum interval?**

**A.** Every 5 minutes is the shortest GitHub supports.

**Q3. How to run a scheduled workflow on a non-default branch?**

**A.** You cannot; the schedule uses the default branch. Use `workflow_dispatch` or `gh workflow run --ref`.

**Q4. GitHub Actions or server cron?**

**A.** Actions for visibility, logs and Git-versioned logic; server cron for second-level precision or when the task must run on private networks without runners.

**Q5. How to know a job stopped running?**

**A.** External heartbeat monitors alert on missing pings.

## [370. Cleanup Pipeline](../../devops-notes/15-real-pipelines/370-cleanup-pipeline.md)

**Q. Tricky interview question**

After `docker image prune -a`, a container restart fails with "image not found". Why?

**A.** `prune -a` removes all images not used by an existing container. Stopped containers were pruned earlier or were never created from that image, so the image was considered unused and deleted. Restarting with a compose file then needs a pull that fails if the registry copy was also cleaned. Keep recent tags in both places.

**Q1. Difference between `docker prune` options?**

**A.** `image prune` removes dangling images (`-a` all unused), `container prune` stopped containers, `volume prune` unused volumes, `system prune` combines them.

**Q2. What are dangling images?**

**A.** Untagged layers left after a tag moves to a newer build.

**Q3. Better than workflows for ECR?**

**A.** ECR lifecycle policies do it natively and reliably.

**Q4. How to avoid deleting what is in use?**

**A.** Keep newest N tags, protect `release-*` tags, and compare against running images.

**Q5. Why is disk the silent killer?**

**A.** Logs, images and volumes grow quietly; a full disk breaks DB writes and logging.

## [371. Dependency Update Pipeline](../../devops-notes/15-real-pipelines/371-dependency-update-pipeline.md)

**Q. Tricky interview question**

A Dependabot PR is green and auto-merged, but production breaks. How can a green CI miss it?

**A.** Tests did not cover the changed behaviour (a runtime-only or integration change), or a lockfile transitive update changed behaviour. Mitigate with integration/smoke tests, canary rollout, grouped minor updates limited to well-tested areas, and never auto-merge for critical packages like ORMs or auth libraries.

**Q1. Dependabot vs Renovate?**

**A.** Dependabot is built into GitHub and simple. Renovate is more configurable (grouping, regex managers, schedules, many platforms).

**Q2. Why update GitHub Actions?**

**A.** Old actions use deprecated Node runtimes and may contain vulnerabilities.

**Q3. Version updates vs security updates?**

**A.** Version updates follow your schedule; security updates open as soon as an advisory exists.

**Q4. What is semver?**

**A.** MAJOR.MINOR.PATCH; major may break, minor adds features compatibly, patch fixes bugs.

**Q5. Why lockfiles?**

**A.** They pin exact versions so builds are reproducible and updates are explicit PRs.

## [372. Security Scan Pipeline](../../devops-notes/15-real-pipelines/372-security-scan-pipeline.md)

**Q. Tricky interview question**

Trivy reports a critical CVE in a library, but your code never calls the vulnerable function. Do you ignore it?

**A.** Not blindly. Assess reachability and exploitability. If truly unreachable, add a documented, time-limited ignore (`.trivyignore` with reason and expiry, or a VEX statement). Prefer upgrading when a fix exists, because code paths and configurations change.

**Q1. SAST vs DAST vs SCA?**

**A.** SAST scans source code, DAST attacks a running app, SCA scans third-party dependencies.

**Q2. What is SARIF?**

**A.** A standard JSON format for static analysis results that GitHub renders in the Security tab.

**Q3. A secret was committed. Steps?**

**A.** Revoke and rotate first, then remove from history if needed, then add scanning to prevent repeats.

**Q4. Why `ignore-unfixed`?**

**A.** There is nothing to action yet; it reduces noise while still tracking.

**Q5. Where do secrets scanners run best?**

**A.** Locally (pre-commit) and in CI; server-side push protection on GitHub as a third layer.

## [373. Performance Test Pipeline](../../devops-notes/15-real-pipelines/373-performance-test-pipeline.md)

**Q. Tricky interview question**

Your load test shows 200 ms average and passes, yet users complain of slowness. What did you miss?

**A.** Averages hide the tail. A few requests at 5 s barely move the mean. Check p95/p99, error rate, and "coordinated omission" (a generator that waits for slow responses sends fewer requests). Also test realistic traffic mixes and data sizes, not one fast endpoint.

**Q1. Load vs stress vs spike vs soak test?**

**A.** Load: expected traffic. Stress: beyond limits to find breaking point. Spike: sudden surge. Soak: long duration to find leaks.

**Q2. What is p95?**

**A.** 95 percent of requests are faster than this value.

**Q3. Why use thresholds?**

**A.** They turn a load test into a pass/fail gate so regressions block releases.

**Q4. Virtual user vs requests per second?**

**A.** VUs model concurrent users with think time; arrival-rate executors fix request rate regardless of response time.

**Q5. Common bottlenecks?**

**A.** DB queries and missing indexes, connection pools, single-threaded work, N+1 calls, and slow third-party calls.

## [374. Multi-Environment Pipeline](../../devops-notes/15-real-pipelines/374-multi-environment-pipeline.md)

**Q. Tricky interview question**

Why is "build once, deploy many" better than building from the same commit in each environment?

**A.** Two builds from the same commit can differ (new base-image patch, a dependency resolved differently, build-time env vars). Then what you tested in staging is not what runs in production. A single immutable image, with config injected at runtime, guarantees the tested artifact is the deployed artifact.

**Q1. What are GitHub Environments?**

**A.** Named deployment targets with their own secrets, variables, protection rules, and deployment history.

**Q2. Where does environment-specific config live?**

**A.** Outside the image: env vars, mounted files, secret managers, per environment.

**Q3. How do you roll back?**

**A.** Redeploy a previous immutable tag (the rollback job), possibly with DB backward compatibility.

**Q4. Trunk-based or branch-per-environment?**

**A.** Trunk-based promotion of artifacts is preferred; branch-per-env invites drift and merge pain.

**Q5. How do you stop two deploys colliding?**

**A.** `concurrency` group with `cancel-in-progress: false`.

## [375. Multi-Region Deploy Pipeline](../../devops-notes/15-real-pipelines/375-multi-region-deploy-pipeline.md)

**Q. Tricky interview question**

Your pipeline deployed Mumbai fine, but Singapore deploy fails with "image not found". Re-running works 2 minutes later. Why, and how do you fix it permanently?

**A.** ECR replication is asynchronous. The image was pushed to Mumbai a few seconds ago and had not reached Singapore when the second job started. Fix: add a wait/retry loop that polls `aws ecr describe-images` in the destination region before updating the service (the Mumbai deploy time usually hides this, but not always), or push directly to both registries from the build job.

**Q1. Why build once and not once per region?**

**A.** Same artifact in all regions guarantees identical behavior, saves build time, and avoids drift caused by different base-image pulls at different times.

**Q2. Active-active vs active-passive?**

**A.** Active-active: both regions serve traffic (Route 53 latency/weighted routing). Active-passive: secondary only takes over on failover. Active-active needs a multi-region data plan.

**Q3. How does Route 53 know a region is down?**

**A.** Health checks against an endpoint (e.g. `/health` of the ALB). On repeated failure, the record is removed from answers and traffic goes to the other region.

**Q4. How do you roll back a multi-region release?**

**A.** Re-run the deploy with the previous SHA tag (images are immutable), region by region, or use ECS deployment circuit breaker to auto-rollback per region.

**Q5. How to keep secrets per region?**

**A.** AWS Secrets Manager / SSM Parameter Store are regional. Replicate secrets with Secrets Manager replication or create them in each region; task definitions reference region-local ARNs.
