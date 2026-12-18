# Cd Pipeline Q&A

## Start here for a five-year interview

**Q. How do you promote a release while keeping rollback dependable?**

**A.** Build and test once, record the immutable image digest, and promote the same artifact. Smoke-test the user path and check the running version. Make schema changes backward compatible so the old app can still serve during rollback.

**Q. CI is green but users see errors. What is your first move?**

**A.** Stop further promotion and identify the version or cohort affected. Check gateway and app health, traces and schema compatibility. Restore a known compatible version if impact persists, then verify through a smoke test and user-facing metrics.

## Important scenario Q&A

**Q. Rolling back the app would leave it incompatible with the schema. How do you release next time?**

**A.** Expand schema compatibly, migrate with checks, switch reads and retire old fields after the rollback window.

**Q. How do you decide whether to roll back or continue a canary?**

**A.** Compare error rate, latency and a critical user outcome against the control group. Stop on a defined threshold, verify compatibility and confirm recovery after changing traffic.

## [331. CD Pipeline — Complete Guide](../../devops-notes/14-cd-pipeline/331-cd-pipeline-complete-guide.md)

**Q. Tricky interview question**

**Q:** What is the difference between Continuous Delivery and Continuous Deployment, and which should a payments company choose?

**A.** Delivery keeps the pipeline always releasable but requires a human approval before production; Deployment removes that gate and ships every green commit. A payments company usually chooses Delivery for the production step (approval, change windows, audit trail) while keeping staging fully automated, plus strong automated tests and instant rollback to limit risk either way.

**Q1. What is an immutable artifact and why does CD use it?**

**A.** A build output that never changes (a Docker image identified by a SHA). It guarantees what you tested is exactly what you ship.

**Q2. Where do secrets live in CD?**

**A.** GitHub environment secrets (scoped to staging/production), never in the repo, and only exposed to jobs that reference that environment.

**Q3. How do you roll back?**

**A.** Redeploy the previous image tag (workflow_dispatch with an older SHA); database changes should be backward compatible (expand/contract migrations) so code rollback is safe.

**Q4. How do you get zero downtime on a single VPS?**

**A.** Blue/green with two compose services and an Nginx upstream switch, or `docker compose up -d --wait` with healthchecks plus a quick reload; with one container expect a brief restart.

**Q5. Push vs pull deployment?**

**A.** Push: CI SSHes into the server. Pull: an agent on the server (Watchtower, Argo CD, Flux) fetches changes. Pull needs no inbound credentials in CI but adds a component to run.

## [332. Deploy on Push to Main](../../devops-notes/14-cd-pipeline/332-deploy-on-push-to-main.md)

**Q. Tricky interview question**

**Q:** Someone force-pushes a revert to main, and the deploy workflow runs. Two quick merges also happen. How do you stop old code from overwriting new code?

**A.** Use a `concurrency` group with `cancel-in-progress: false`, which queues runs in order, and deploy by immutable SHA tag so each run deploys exactly its own commit. For stricter safety, in the deploy job compare `github.sha` with the current `main` HEAD (`git ls-remote`) and skip if a newer commit exists. Also disable force-push on main via branch protection.

**Q1. Does merging a PR trigger `push` or `pull_request`?**

**A.** A `push` event on the target branch (main). `pull_request` ran on the PR before merging.

**Q2. How do you avoid deploying on README changes?**

**A.** `paths-ignore` (or `paths`) under the `push` trigger.

**Q3. How do you stop deploying code that failed tests?**

**A.** Make the deploy depend on CI: `needs` within one workflow, or `workflow_run` with `conclusion == 'success'`.

**Q4. Why `cancel-in-progress: false` for deploys?**

**A.** Cancelling mid-deploy can leave a half-updated server. Queue runs instead.

**Q5. How do you allow a manual redeploy?**

**A.** Add `workflow_dispatch` (optionally with an input for the SHA to deploy).

## [333. Manual Approval Gates](../../devops-notes/14-cd-pipeline/333-manual-approval-gates.md)

**Q. Tricky interview question**

**Q:** The approval takes 6 hours. Does the job's `timeout-minutes: 10` fail the run, and are runner minutes billed while waiting?

**A.** No on both. While waiting for approval the job has not started on a runner, so it uses no runner minutes and the job timeout clock starts only after approval. The pending run itself expires if not approved within 30 days. The trap is concurrency: a waiting run still holds the concurrency group, so with `cancel-in-progress: false` later runs queue behind it (only one pending is kept; older pending ones may be cancelled).

**Q1. How do you require approval before production deploy?**

**A.** Create an environment with Required reviewers and reference it with `environment:` in the deploy job.

**Q2. Who can approve?**

**A.** Users or teams you list (up to 6), who must have access to the repo; with "Prevent self-review" the user who triggered the run cannot approve.

**Q3. Are environment secrets available before approval?**

**A.** No. Secrets of a protected environment are released to the job only after the protection rules pass.

**Q4. Approval vs branch protection?**

**A.** Branch protection controls what merges into a branch; environment approval controls whether a specific deployment runs.

**Q5. Can approval be automated?**

**A.** You can use deployment protection rule apps (custom rules via GitHub Apps) to approve based on external checks like change tickets or monitoring status.

## [334. Environment Protection Rules](../../devops-notes/14-cd-pipeline/334-environment-protection-rules.md)

**Q. Tricky interview question**

**Q:** You restricted the `production` environment to the `main` branch. A release tag `v1.4.0` workflow run now fails with "branch not allowed". Why?

**A.** The deployment branch policy matches only branch refs named in the policy. A run triggered by a tag push has `github.ref` of `refs/tags/v1.4.0`, which is not `main`. Add a custom policy of type tag (pattern `v*`) in "Deployment branches and tags". The trap is thinking tags count as the branch they point to.

**Q1. Name the protection rules available for environments.**

**A.** Required reviewers, wait timer, deployment branches and tags restrictions, and custom deployment protection rules via GitHub Apps. (Administrators can optionally be allowed to bypass.)

**Q2. What is the difference between `secrets.X` at repo level and at environment level?**

**A.** Environment secrets are released only to jobs that reference the environment and pass its rules; repo secrets are available to any job in the repository (subject to fork rules).

**Q3. What is the wait timer for?**

**A.** A forced delay (up to 30 days) before the job starts, giving time to abort a bad release or wait for a change window.

**Q4. How do environment variables (`vars`) differ from secrets?**

**A.** `vars` are plain, visible configuration (URLs, region); secrets are encrypted and masked in logs.

**Q5. Are these features available for private repos on free plans?**

**A.** Environment protection rules are generally limited on private repos for free plans (need Pro, Team or Enterprise); public repos have them. Check current GitHub documentation for your plan.

## [335. Deployment Environments (dev, staging, production)](../../devops-notes/14-cd-pipeline/335-deployment-environments-dev-staging-production.md)

**Q. Tricky interview question**

**Q:** Staging passes every test, yet production fails right after deploy with "relation does not exist". The same image was used. What differs?

**A.** Not the code but state. Most likely the database migration was run in staging manually (or staging DB was created from a newer schema) and was never applied in production because the pipeline did not run migrations there. Fix: run migrations as an explicit, versioned deploy step in every environment, keep migrations backward compatible, and rehearse them on a staging copy of production data.

**Q1. Why not just dev and production?**

**A.** Staging is the last realistic rehearsal: same infrastructure and versions, so config, migration and integration issues appear before users see them.

**Q2. What should differ between environments?**

**A.** Secrets, URLs, database instances, scale, log levels and feature flags. Not the code or the image.

**Q3. What is "config drift"?**

**A.** Environments slowly diverging (different package versions, manual server edits). Prevent with infrastructure-as-code and containers.

**Q4. How do GitHub Environments help?**

**A.** They scope secrets/vars per environment, add protection rules, and record deployment history and URLs on the repo.

**Q5. What are preview environments?**

**A.** Temporary environments per pull request (own URL), destroyed on merge or close, great for design and QA review.

## [336. Build Docker Image (in CI/CD)](../../devops-notes/14-cd-pipeline/336-build-docker-image.md)

**Q. Tricky interview question**

Your build takes 9 minutes on CI but 40 seconds locally. Why, and how do you fix it?

**A.** GitHub-hosted runners are **ephemeral**, so the local Docker layer cache does not exist. Fix: use Buildx with `cache-from/cache-to type=gha` (or a registry cache `type=registry`), order Dockerfile layers from least to most frequently changed, and add `.dockerignore`. Also check that `mode=max` is used so intermediate stages of a multi-stage build are cached, not just the final one.

**Q1. Why use Buildx instead of plain `docker build`?**

**A.** Buildx uses BuildKit: parallel stages, cache export/import, multi-platform builds (amd64/arm64), build secrets and provenance/SBOM attestations.

**Q2. Why not push from pull requests?**

**A.** PRs from forks have no access to secrets, and pushing untrusted code to your registry is a supply-chain risk. Build only, push on `main`.

**Q3. What does `cache-to: type=gha,mode=max` do?**

**A.** It exports all layers, including those of intermediate stages, to the GitHub Actions cache, so later runs reuse them. `mode=min` stores only final-image layers.

**Q4. Why tag by commit SHA?**

**A.** SHA tags are immutable and traceable; you can map any running container back to a commit and roll back precisely. `latest` is a moving pointer.

**Q5. How do you keep the image small and safe?**

**A.** Multi-stage build, slim/alpine base, non-root `USER`, only prod dependencies, pinned base tags (or digests), and a Trivy scan that fails on HIGH/CRITICAL.

## [337. Push to Docker Hub](../../devops-notes/14-cd-pipeline/337-push-to-docker-hub.md)

**Q. Tricky interview question**

The workflow log says "pushed", yet the server still runs old code after `docker compose up -d`. Why?

**A.** The compose file uses a mutable tag (`latest`) and the server already has a local `latest`; `up -d` does not re-pull. You need `docker compose pull` first (or `--pull always`), and better, deploy an immutable SHA/digest tag so a changed tag forces a new pull.

**Q1. Why use an access token rather than a password?**

**A.** Tokens are scoped, revocable and bypass 2FA prompts safely; a leaked token does not expose the account.

**Q2. What is the difference between a tag and a digest?**

**A.** A tag is a movable label; a digest (`sha256:...`) is the content hash and never changes. Pinning by digest guarantees the exact image.

**Q3. How do you avoid Docker Hub rate limits?**

**A.** Authenticate pulls, cache base images, mirror to ECR/GHCR, or use a pull-through cache.

**Q4. Why `if: github.ref == 'refs/heads/main'` before login?**

**A.** Secrets are unavailable to fork PRs and you never want PR code publishing images.

**Q5. What does multi-arch (`platforms`) give you?**

**A.** One tag works on amd64 servers and arm64 (Graviton, Apple Silicon); the registry serves the right manifest per client.

## [338. Push to GitHub Container Registry (GHCR)](../../devops-notes/14-cd-pipeline/338-push-to-github-container-registry.md)

**Q. Tricky interview question**

Push works for the first run but fails with 403 on a later run from a different repo. Why?

**A.** The package was created and is owned/linked to the first repo. A workflow in another repo has no write access to that package unless you add that repo under Package settings > "Manage Actions access". Also, packages first pushed are private by default.

**Q1. Why is `GITHUB_TOKEN` safer than a PAT?**

**A.** It is auto-generated per job, scoped by `permissions`, and expires when the job ends.

**Q2. Can PRs from forks push to GHCR?**

**A.** No. Fork PRs get a read-only token, which is by design.

**Q3. How do you make a GHCR image public?**

**A.** Package settings > Change visibility. Public images can be pulled anonymously.

**Q4. GHCR vs Docker Hub vs ECR?**

**A.** GHCR: tied to GitHub permissions. Docker Hub: largest public ecosystem, rate limits. ECR: IAM auth, best on AWS.

**Q5. How do you clean old images?**

**A.** Use `actions/delete-package-versions` or retention rules to remove untagged and old SHA versions.

## [339. Push to AWS ECR](../../devops-notes/14-cd-pipeline/339-push-to-aws-ecr.md)

**Q. Tricky interview question**

`docker login` to ECR worked locally this morning and fails in the deploy script in the evening. Why?

**A.** The ECR authorization token is valid only **12 hours**. Scripts must fetch a fresh token each run (`aws ecr get-login-password`), and long-running hosts (Kubernetes nodes outside EKS) need a refresh mechanism.

**Q1. Why OIDC instead of access keys?**

**A.** No long-lived secret; the role is assumed with a short-lived token tied to repo/branch claims.

**Q2. What does the `sub` claim contain?**

**A.** `repo:<owner>/<repo>:ref:refs/heads/<branch>` (or `environment:<name>`), used in the trust policy condition.

**Q3. Which IAM actions are needed to push?**

**A.** `ecr:GetAuthorizationToken` (on `*`) and, on the repo, `BatchCheckLayerAvailability`, `InitiateLayerUpload`, `UploadLayerPart`, `CompleteLayerUpload`, `PutImage`.

**Q4. ECR vs Docker Hub?**

**A.** ECR: IAM, private by default, no pull limits within AWS, scanning, lifecycle. Docker Hub: public ecosystem, rate limits.

**Q5. How does ECS pull from ECR?**

**A.** The task execution role has `AmazonECSTaskExecutionRolePolicy`, which includes the ECR pull permissions.

## [340. Deploy to VPS (SSH)](../../devops-notes/14-cd-pipeline/340-deploy-to-vps-ssh.md)

**Q. Tricky interview question**

The workflow is green but users still see the old version. Name three causes.

**A.** (1) `up -d` ran with an unchanged mutable tag and no `pull`; (2) the SSH command ran in the wrong directory/compose project, so another stack was updated; (3) Nginx or a CDN is caching, or Nginx still points at the old container IP because upstream is resolved only at startup. Verify with `docker ps` image IDs and a version endpoint.

**Q1. Why a dedicated deploy key?**

**A.** It limits blast radius and can be revoked independently of personal keys.

**Q2. How do you get zero-downtime on one VPS?**

**A.** Blue-green with two compose services behind Nginx upstream, switch after health passes; or `docker rollout`-style plugins.

**Q3. Why `set -euo pipefail` in the remote script?**

**A.** To stop immediately on error, on unset variables and on failed pipes, so a failed pull does not continue to restart.

**Q4. How to keep secrets (DB URL) safe?**

**A.** Keep `.env` on the server with chmod 600; the pipeline sends only the image tag.

**Q5. Biggest risk of SSH deploys?**

**A.** A leaked CI key gives server access. Mitigate with a restricted user, firewall allow-list, environment approvals and key rotation.

## [341. SSH Deploy Action](../../devops-notes/14-cd-pipeline/341-ssh-deploy-action.md)

**Q. Tricky interview question**

Is it safe to give a third-party action your SSH private key?

**A.** It is a trust decision. The action runs with your key, so a compromised version could steal it. Reduce risk: pin to a full commit SHA, review the source, restrict the key to a low-privilege user and source IP, use environment-scoped secrets with required reviewers, and consider a plain `ssh` step (your own code) for high-value servers.

**Q1. ssh-action vs plain ssh?**

**A.** The action is shorter and has options (timeouts, fingerprint, proxy). Plain ssh has zero third-party trust but more boilerplate.

**Q2. How do you pass dynamic values?**

**A.** `envs:` for environment variables, or inline `${{ }}` expressions in `script` (careful with injection from untrusted inputs).

**Q3. How to deploy to several servers?**

**A.** `host: "ip1,ip2"` (comma list, check README), or a matrix job with one host per run.

**Q4. Why `fingerprint`?**

**A.** It pins the server's host key to prevent man-in-the-middle during the connection.

**Q5. How to reach a private server?**

**A.** Use `proxy_host` (bastion), a VPN/Tailscale step, or a self-hosted runner inside the network.

## [342. Deploy to AWS EC2](../../devops-notes/14-cd-pipeline/342-deploy-to-aws-ec2.md)

**Q. Tricky interview question**

`send-command` returns success but the deployment failed. How?

**A.** `send-command` only means the command was **accepted**. The execution status is separate; you must wait (`aws ssm wait command-executed`) and inspect the invocation `Status` and output. Also with multiple targets, one instance can fail while others succeed.

**Q1. SSM vs SSH?**

**A.** SSM needs no inbound port or key, uses IAM and CloudTrail, and works on private subnets. SSH needs key management and an open port.

**Q2. How do you do rolling deploy on many instances?**

**A.** SSM `--max-concurrency 1` and `--max-errors 0`, or CodeDeploy with an ALB.

**Q3. How does EC2 pull a private ECR image?**

**A.** The instance role has ECR read; the script runs `aws ecr get-login-password | docker login`.

**Q4. What is an instance profile?**

**A.** A container that attaches an IAM role to an EC2 instance, providing temporary credentials via metadata.

**Q5. Why IMDSv2?**

**A.** It blocks SSRF-based credential theft by requiring a session token.

## [343. Deploy to AWS ECS](../../devops-notes/14-cd-pipeline/343-deploy-to-aws-ecs.md)

**Q. Tricky interview question**

The deployment hangs for 30 minutes then fails, with tasks starting and stopping repeatedly. What do you check?

**A.** Look at the service Events and stopped-task reason: usually (1) the container exits (bad env/secret, crash), (2) ALB health check path/port mismatch, (3) task cannot pull the image (no NAT/VPC endpoint or missing execution role permission), (4) not enough CPU/memory or subnet IPs. Fix, and enable the circuit breaker so failures roll back quickly instead of looping.

**Q1. Task definition vs service?**

**A.** Task definition is the blueprint (image, CPU, env); service keeps desired count running and handles deployments.

**Q2. Fargate vs EC2 launch type?**

**A.** Fargate is serverless (no instances to manage, per-task billing); EC2 gives control and can be cheaper at steady high load.

**Q3. What do minimumHealthyPercent and maximumPercent do?**

**A.** They bound capacity during rolling updates: 100/200 means start new tasks first, then stop old, giving zero downtime.

**Q4. ECS vs EKS?**

**A.** ECS is simpler and AWS-specific; EKS is managed Kubernetes with portability and a bigger ecosystem but more complexity.

**Q5. How do you do blue/green on ECS?**

**A.** Use the CodeDeploy deployment controller with two target groups and traffic shifting.

## [344. Deploy to AWS Lambda](../../devops-notes/14-cd-pipeline/344-deploy-to-aws-lambda.md)

**Q. Tricky interview question**

After deploy, the alias points to version 12 but the function still behaves like version 11 for some requests. Why?

**A.** Existing execution environments (warm containers) of the old version can still serve in-flight and queued invocations, and an alias with **weighted routing** sends a share to the previous version. Also, provisioned concurrency is bound to a version/alias and must be moved. Check the alias routing config and provisioned concurrency.

**Q1. What is a cold start and how to reduce it?**

**A.** Initialization of a new execution environment. Reduce with smaller packages, lighter runtimes, provisioned concurrency, SnapStart (Java), and keeping init code light.

**Q2. Version vs alias?**

**A.** A version is an immutable snapshot; an alias is a movable pointer to a version.

**Q3. Zip vs container image?**

**A.** Zip: simple, fast for small functions. Image: larger deps (ML libs), same Docker tooling, up to 10 GB.

**Q4. How do you do canary deploys?**

**A.** Alias weighted routing or CodeDeploy with Canary/Linear configs and alarms.

**Q5. What are Lambda's limits that affect design?**

**A.** 15-minute max duration, memory 128 MB to 10 GB, payload limits, and concurrency quotas.

## [345. Deploy to Kubernetes](../../devops-notes/14-cd-pipeline/345-deploy-to-kubernetes.md)

**Q. Tricky interview question**

`kubectl rollout status` says success but users get 502 errors. How?

**A.** Rollout success only means pods are Ready per the readiness probe. If the probe is weak (e.g. TCP only) or points to a path that does not exercise dependencies, pods can be "ready" yet broken. Other causes: Ingress/Service selector mismatch, targetPort wrong, or connection draining missing (no `preStop` sleep) so in-flight requests die on termination.

**Q1. Deployment vs StatefulSet?**

**A.** Deployment for stateless interchangeable pods; StatefulSet for stable identity and storage (databases).

**Q2. How does a rolling update work?**

**A.** A new ReplicaSet scales up while the old scales down within `maxSurge`/`maxUnavailable`.

**Q3. Push vs pull (GitOps) deploys?**

**A.** Push: CI runs kubectl. Pull: Argo CD/Flux inside the cluster sync from git; CI only commits the new tag. Pull avoids giving CI cluster credentials.

**Q4. How to roll back?**

**A.** `kubectl rollout undo deployment/api` (or `--to-revision=N`), or revert the git commit in GitOps.

**Q5. Helm vs Kustomize?**

**A.** Helm templates plus releases and values; Kustomize patches plain YAML overlays without templating.

## [346. Deploy to Vercel](../../devops-notes/14-cd-pipeline/346-deploy-to-vercel.md)

**Q. Tricky interview question**

The preview works but production shows an old API URL. Why?

**A.** Environment variables are scoped per environment (Development/Preview/Production) and are baked into the frontend at **build time**. Changing a variable does not affect existing deployments; you must redeploy. Also confirm `vercel pull --environment=production` was used in CI.

**Q1. Why `--prebuilt`?**

**A.** Build runs in your CI (cached, with your tests and secrets), and Vercel only uploads the output; deployments are reproducible and the build is auditable.

**Q2. How does rollback work?**

**A.** Each deployment is immutable; promote an earlier one to production (`vercel rollback` / dashboard).

**Q3. Serverless limits on Vercel?**

**A.** Function duration, size and region limits depend on plan; long jobs and WebSockets belong on your own backend.

**Q4. Git integration vs Actions?**

**A.** Git integration is zero config; Actions gives gating (tests, approvals, scans) before deploy.

**Q5. How is a custom domain set up?**

**A.** Add the domain in the project, then create DNS records (A / CNAME) as shown; Vercel issues the TLS certificate.

## [347. Deploy to Netlify](../../devops-notes/14-cd-pipeline/347-deploy-to-netlify.md)

**Q. Tricky interview question**

Your `--prod` deploy succeeded but the site shows an old page. Why?

**A.** Common causes: browser/service-worker cache serving the old `index.html`; deploying to a different site ID; publishing the wrong directory (an old folder); or the "Production deploys" being locked/stopped auto-publishing in the Netlify UI (deploy exists but is not published). Check the deploy list for the published one and add `Cache-Control: no-cache` for `index.html`.

**Q1. Draft deploy vs production deploy?**

**A.** Draft gets a unique unlisted URL; `--prod` publishes to the main domain.

**Q2. What are Netlify Functions?**

**A.** Serverless functions (AWS Lambda under the hood) in a configured directory, called at `/.netlify/functions/<name>`.

**Q3. How do you roll back?**

**A.** Deploys are immutable; click "Publish deploy" on an older one.

**Q4. Netlify vs Vercel?**

**A.** Very similar. Vercel is optimized for Next.js features; Netlify has forms, identity, and a broader static/JAMstack focus. Choose by features and pricing.

**Q5. How to keep tokens safe?**

**A.** Store in GitHub secrets, use an environment with approvals for production, and rotate tokens.

## [348. Deploy to Railway](../../devops-notes/14-cd-pipeline/348-deploy-to-railway.md)

**Q. Tricky interview question**

The deploy builds fine, yet it is marked failed, and the old version keeps running. Why?

**A.** Railway only switches traffic after the new instance passes its healthcheck. If the app binds to `localhost` or the wrong port, the endpoint returns non-200, or startup (migrations) takes longer than `healthcheckTimeout`, the deploy fails and the previous deployment stays live. That is the safety feature working; fix the bind address/port or raise the timeout.

**Q1. PaaS vs IaaS?**

**A.** PaaS (Railway, Heroku) hides servers and gives deploy-by-push; IaaS (EC2, VPS) gives full control and requires you to run everything.

**Q2. How are secrets handled?**

**A.** Environment variables per service/environment in Railway; reference variables between services; never commit them.

**Q3. How do you roll back?**

**A.** Redeploy a previous successful deployment from the dashboard.

**Q4. Risks of PaaS?**

**A.** Vendor lock-in, cost growth with usage, limited low-level control, and dependence on the vendor's reliability.

**Q5. Database migrations in this flow?**

**A.** Run them as a pre-deploy/start command (e.g. `npm run migrate && node dist/main.js`) and make migrations backward compatible.

## [349. Deploy Next.js](../../devops-notes/14-cd-pipeline/349-deploy-nextjs.md)

**Q. Tricky interview question**

After deploy, the site shows the old API URL even though you changed the GitHub variable and redeployed. Why?

**A.** `NEXT_PUBLIC_*` values are replaced at build time. If Docker reused a cached layer for `npm run build`, or if the variable was set only at runtime, the old value stays in the bundle. Pass it as a build arg (changing an ARG invalidates the layer that uses it) and rebuild. For truly runtime config, fetch it from a server route or use server-side environment variables instead.

**Q1. Why use `output: 'standalone'`?**

**A.** It traces the files the server needs and copies them to `.next/standalone` with a minimal `server.js`, cutting the image from over 1 GB to roughly 100-200 MB and speeding up pulls and deploys.

**Q2. Where should secrets like database passwords live?**

**A.** Only as runtime environment variables on the server (or a secrets manager), read in server-side code. Never in `NEXT_PUBLIC_*` and never baked into image layers.

**Q3. How do you avoid downtime while the container is replaced?**

**A.** With one container there is a few seconds of gap. Use blue-green or two replicas behind Nginx upstream, or at least a health check plus quick `up -d`. Covered in topics 351 and 353.

**Q4. Why tag images with the commit SHA instead of only `latest`?**

**A.** A SHA is immutable and traceable, which makes rollback exact (redeploy the previous SHA). `latest` moves and hides which code is running.

**Q5. How do you cache static assets correctly?**

**A.** Files under `/_next/static/` are content-hashed, so serve them with `immutable` long cache headers via Nginx or a CDN; HTML stays short-lived.

## [350. Deploy FastAPI](../../devops-notes/14-cd-pipeline/350-deploy-fastapi.md)

**Q. Tricky interview question**

You scale Gunicorn to 8 workers and the app starts opening too many Postgres connections and failing. Why, and what do you do?

**A.** Each worker process has its own SQLAlchemy pool. With `pool_size=10`, 8 workers can open 80 connections, exceeding Postgres `max_connections` (default 100) when combined with other services. Reduce the per-worker pool, use PgBouncer, and size workers to the CPU count rather than "more is better".

**Q1. Uvicorn vs Gunicorn - why both?**

**A.** Uvicorn is the ASGI server; Gunicorn is a process manager that supervises multiple Uvicorn workers and restarts crashed ones. Uvicorn alone also supports `--workers`, so either is acceptable.

**Q2. How many workers should I run?**

**A.** A common start is `2 x CPU cores + 1` for sync apps; for async FastAPI start near the core count and measure, as memory and DB connections are the real limit.

**Q3. How do you do zero-downtime deploys?**

**A.** Run two replicas or blue-green behind Nginx, use a graceful shutdown timeout, and ensure migrations are backward compatible (see 351 and 355).

**Q4. Where does Alembic run?**

**A.** As a separate step or one-off container before switching traffic, using the new image so the migrations match the new code.

**Q5. How do you keep `/docs` safe?**

**A.** Disable it in production (`docs_url=None`), or protect it with auth or an Nginx IP allowlist.

## [351. Blue-Green Deployment](../../devops-notes/14-cd-pipeline/351-blue-green-deployment.md)

**Q. Tricky interview question**

Blue-green gives instant rollback, but the new version already ran a migration that added a NOT NULL column. Can you still roll back safely?

**A.** Not necessarily. The old code does not know the new column and its inserts will fail on NOT NULL. That is why you add columns as nullable (or with a default) first, deploy code, and only enforce constraints in a later release. The rollback speed of blue-green is only as good as the database compatibility.

**Q1. What is the main advantage over rolling deployment?**

**A.** Instant, atomic switch and instant rollback, with the new version fully tested before it gets real traffic.

**Q2. What is the main cost?**

**A.** Double the infrastructure during the release, and the extra work of keeping the shared database compatible.

**Q3. How is it different from canary?**

**A.** Blue-green switches all traffic at once; canary sends a small percentage first and increases gradually.

**Q4. How does Nginx reload avoid dropped requests?**

**A.** `reload` starts new workers with the new config and lets old workers finish in-flight requests before exiting.

**Q5. How do you do it on AWS?**

**A.** ALB with two target groups, or ECS/CodeDeploy blue-green; shift the listener weight to the new group and keep the old group for rollback.

## [352. Canary Deployment](../../devops-notes/14-cd-pipeline/352-canary-deployment.md)

**Q. Tricky interview question**

Your canary at 5% shows the same error rate as stable, but after going to 100% errors spike. What could have been missed?

**A.** Load-dependent problems: connection pool exhaustion, database locks, cache stampedes, or rate limits that only appear at full traffic. Also, 5% may have excluded an affected user segment (specific region, device or tenant). Use staged steps with soak time, segment-aware canaries, and capacity checks, not just one early reading.

**Q1. Canary vs blue-green?**

**A.** Blue-green flips everything at once; canary exposes a small percentage first and grows gradually, giving real-traffic validation with lower blast radius.

**Q2. What metrics define success?**

**A.** Error rate (4xx/5xx), p95/p99 latency, saturation (CPU, DB connections), and business KPIs like checkout rate.

**Q3. How do you keep a user on the same version?**

**A.** Sticky hashing (client IP, cookie, or user id) in the load balancer.

**Q4. How is canary done on AWS?**

**A.** Weighted ALB target groups, Route 53 weighted DNS, or CodeDeploy canary configs for ECS/Lambda.

**Q5. What makes automatic rollback possible?**

**A.** A metrics source with thresholds plus a controller (Flagger, Argo Rollouts, CodeDeploy alarms) that sets canary weight to zero when alarms fire.

## [353. Rolling Deployment](../../devops-notes/14-cd-pipeline/353-rolling-deployment.md)

**Q. Tricky interview question**

During a rolling update, a user gets a page from v2 that loads a JavaScript file which then calls an API that lands on a v1 replica, and it fails. Why, and how do you prevent it?

**A.** During the rollout both versions serve traffic, and requests of one page can be spread across them. If v2 front-end calls an endpoint that only v2 backend has, a v1 replica returns 404. Prevent it with backward/forward-compatible API changes (deploy backend first, frontend after), versioned APIs, or version affinity routing, and keep old static assets available.

**Q1. Rolling vs recreate?**

**A.** Recreate stops everything first (downtime); rolling replaces gradually and keeps the service available.

**Q2. What do `maxSurge` and `maxUnavailable` mean?**

**A.** `maxSurge` is how many extra pods may exist above the desired count; `maxUnavailable` is how many may be missing. They control rollout speed and capacity.

**Q3. How do you roll back a rolling update?**

**A.** In Kubernetes `kubectl rollout undo deployment/api`; elsewhere redeploy the previous image tag using the same rolling procedure.

**Q4. Why is a readiness probe essential?**

**A.** It prevents sending traffic to a pod that is up but not ready, which would cause errors during the rollout.

**Q5. Main drawback?**

**A.** Two versions run at once, rollback is slower than blue-green, and compatibility must be managed.

## [354. Feature Flags Deploy](../../devops-notes/14-cd-pipeline/354-feature-flags-deploy.md)

**Q. Tricky interview question**

The feature flag is OFF in production, yet a database migration shipped with the feature broke production. How can a flag not protect you?

**A.** Flags protect code paths, not shared resources. Migrations, new dependencies, startup code and schema changes run regardless of the flag. Ship migrations in a backward-compatible way (expand/contract), keep risky initialization lazy, and treat the flagged code and its data changes separately.

**Q1. Feature flag vs canary?**

**A.** A canary routes traffic to a different build; a flag switches behavior inside the same build. They combine well.

**Q2. What are the types of flags?**

**A.** Release flags (short-lived), experiment flags (A/B), ops flags (kill switches), and permission flags (long-lived).

**Q3. What is flag debt?**

**A.** Old flags left in the code, creating dead branches and complexity; fix by removal tickets and expiry dates.

**Q4. Where should flag evaluation happen?**

**A.** On the server for anything sensitive; the client only receives the final decision.

**Q5. How does trunk-based development use flags?**

**A.** Incomplete work merges to main behind OFF flags, so branches stay short and main is always deployable.

## [355. Database Migrations in CD](../../devops-notes/14-cd-pipeline/355-database-migrations-in-cd.md)

**Q. Tricky interview question**

Your pipeline runs the migration, then the app deploy fails its health check and you roll back the code. Is the rollback safe?

**A.** Only if the migration was backward compatible. The old code now runs against the new schema. If the migration only added nullable columns or tables, yes. If it dropped or renamed something, the old code breaks, and you would need a restore or a downgrade, which may lose data. That is why rollback safety is designed in the migration, not in the deploy tool.

**Q1. Why run migrations before the new code?**

**A.** New code usually expects the new schema. With expand-only changes, old code tolerates the new schema, so the order "migrate then deploy" works for both.

**Q2. What is expand/contract?**

**A.** Expand by adding new structures compatibly, migrate data and code, then contract by removing old structures in a later release.

**Q3. How do you prevent two pipelines migrating at once?**

**A.** Use a lock (`flock`, advisory lock in the DB, or the tool's own lock) and a GitHub `concurrency` group.

**Q4. Should migrations be reversible?**

**A.** Write `downgrade` where practical, but plan for roll-forward fixes; destructive downgrades can lose data.

**Q5. How do you migrate a huge table without downtime?**

**A.** Add columns nullable, backfill in batches, create indexes concurrently, and use online schema-change tools (pt-osc, gh-ost for MySQL).

## [356. Rollback Strategy](../../devops-notes/14-cd-pipeline/356-rollback-strategy.md)

**Q. Tricky interview question**

Is "roll back" always better than "fix forward"?

**A.** No. Rollback is best for fast recovery when the change is the clear cause and the data is compatible. Fix forward is better when a migration is not reversible, the old version has a security hole, or the bug is a one-line fix that can ship faster than coordinating a rollback. Mature teams define the rule in advance: for example "if not recovered within 10 minutes, roll back".

**Q1. What is the fastest rollback mechanism?**

**A.** A feature-flag kill switch (seconds), then a traffic flip in blue-green, then redeploying a previous image.

**Q2. Why immutable image tags?**

**A.** They guarantee the exact bits you tested are what you redeploy; `latest` can change under you.

**Q3. How do you roll back a database migration?**

**A.** Prefer backward-compatible migrations so no DB rollback is needed. For emergencies use a downgrade script or restore from backup, accepting possible data loss for writes since the backup.

**Q4. How do you trigger automatic rollback?**

**A.** Post-deploy health checks and alarms (CloudWatch, Prometheus) that call a rollback script, or controllers like Argo Rollouts and CodeDeploy.

**Q5. What metrics matter?**

**A.** MTTR, change failure rate, deployment frequency and lead time (DORA metrics).

## [357. Deployment Notifications (Slack, Email, Teams)](../../devops-notes/14-cd-pipeline/357-deployment-notifications.md)

**Q. Tricky interview question**

Your Slack notify step is the last step of the deploy job, but when the deploy fails you never get a message. Why?

**A.** By default a step runs only if all previous steps succeeded (`if: success()`). When an earlier step fails, later steps are skipped. Add `if: failure()` or `if: always()` to the notify step, or better, use a separate job with `needs` and `if: always()`, and check the `needs.<job>.result`. Note that a cancelled workflow is not a failure; use `cancelled()` when you want that case too.

**Q1. What do `success()`, `failure()`, `always()` and `cancelled()` do?**

**A.** They are status check functions for `if:`; `always()` runs regardless, `failure()` when a previous step failed, `cancelled()` when the run was cancelled.

**Q2. How do you send the result of a job to another job?**

**A.** Use `needs.<job_id>.result` or job outputs.

**Q3. Webhook vs a marketplace action?**

**A.** A `curl` webhook has no dependencies and no supply-chain risk; actions add convenience but should be pinned to a version or SHA.

**Q4. Where would you send critical alerts?**

**A.** To a paging tool (PagerDuty, Opsgenie) for on-call; Slack for information.

**Q5. How do you avoid leaking secrets in notifications?**

**A.** Never include env dumps, tokens or full logs; GitHub masks secrets in logs but not in text you reformat.

## [358. Deployment Status Badge](../../devops-notes/14-cd-pipeline/358-deployment-status-badge.md)

**Q. Tricky interview question**

Your README shows "CI passing" but production is broken. How is that possible?

**A.** The badge reflects the result of one workflow run on one branch, not the health of production. Tests may not cover the failure, the deploy may be a different workflow, or an infrastructure fault (database, certificate, disk) happened after a successful deploy. Use separate badges and real monitoring (uptime checks, alerts) to track runtime health.

**Q1. What is the URL format of a GitHub Actions badge?**

**A.** `https://github.com/<owner>/<repo>/actions/workflows/<file>.yml/badge.svg`, with optional `?branch=` and `?event=` parameters.

**Q2. Can a badge show the deployed version?**

**A.** Yes, with Shields.io dynamic or endpoint badges reading JSON from your API or a gist.

**Q3. Does a green badge mean the code is safe?**

**A.** No, it means that the workflow's checks passed; coverage and quality depend on the tests.

**Q4. What happens with a private repo?**

**A.** Badge images require authentication, so they show only to people with access in the browser.

**Q5. Which workflow trigger keeps a badge relevant?**

**A.** Run on `push` to the main branch (and schedule if you want periodic checks), then filter the badge by `branch=main`.

## [359. Release Notes Generation](../../devops-notes/14-cd-pipeline/359-release-notes-generation.md)

**Q. Tricky interview question**

You pushed tag `v1.4.0` but the workflow did not run. Why?

**A.** Common reasons: the workflow file did not exist on the commit the tag points to (the workflow definition is read from the tagged commit), the tag pattern does not match (`v*` vs `1.4.0`), the tag was created by a workflow using `GITHUB_TOKEN` (events from that token do not trigger new workflows, use a PAT or GitHub App), or Actions is disabled for the repo.

**Q1. Difference between a tag and a release?**

**A.** A tag is a Git pointer to a commit; a GitHub Release is a page built on a tag with notes and assets.

**Q2. How does `--generate-notes` work?**

**A.** GitHub lists merged PRs and contributors between the previous release tag and the new one, grouped using `.github/release.yml` if present.

**Q3. Why semantic versioning?**

**A.** MAJOR.MINOR.PATCH signals impact: breaking, feature, fix, so consumers know how risky an upgrade is.

**Q4. How do you release only when tests pass?**

**A.** Make the release job `needs:` a test job, or protect `main` and only tag commits whose CI is green.

**Q5. What is a pre-release?**

**A.** A release marked as not production-ready (rc, beta), shown differently and not counted as "latest".

## [360. Changelog Automation](../../devops-notes/14-cd-pipeline/360-changelog-automation.md)

**Q. Tricky interview question**

A developer pushes `fix: patch login` that actually changes an API response format, breaking mobile clients. The tool released a PATCH version. Whose fault is it, and how do you prevent it?

**A.** Automation trusts the commit message, so it is a process failure: the commit should have been `fix!:` or carried a `BREAKING CHANGE:` footer, marking a MAJOR bump. Prevent it with PR review that checks the type, contract tests or OpenAPI diff checks in CI that fail on breaking changes, and API versioning for external clients.

**Q1. What are Conventional Commits?**

**A.** A convention `type(scope): description` with `!` or a `BREAKING CHANGE:` footer for breaking changes, readable by humans and tools.

**Q2. release-please vs semantic-release?**

**A.** release-please opens a reviewable Release PR and releases when merged; semantic-release releases directly on every qualifying push with no human gate.

**Q3. How is the next version chosen?**

**A.** Highest impact since the last release wins: breaking => MAJOR, any feat => MINOR, else fix/perf => PATCH.

**Q4. What is the benefit of a Release PR?**

**A.** A human checkpoint with the changelog diff visible before anything is published.

**Q5. What about monorepos?**

**A.** Configure per-package paths and components, each with its own version, tag and changelog (release-please manifest or changesets).
