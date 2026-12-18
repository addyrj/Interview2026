# Aws Docker Gha Q&A

## Start here for a five-year interview

**Q. How should GitHub Actions authenticate to AWS or Azure?**

**A.** Use OIDC workload federation and a least-privilege role or identity. Bind trust to the approved repository and ref or protected environment. Limit token minting to deployment jobs and verify an unauthorized branch is denied. [GitHub Actions OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)

## Important scenario Q&A

**Q. OIDC deployment works from main but fails inside a protected environment. What differs?**

**A.** Compare actual token subject and audience with role trust and job environment. Verify one allowed and one denied fixture.

## [376. AWS ECR — Complete Guide](../../devops-notes/16-aws-docker-gha/376-aws-ecr-complete-guide.md)

**Q. Tricky interview question**

`docker push` to ECR fails with "no basic auth credentials" even though `aws ecr get-login-password` worked a moment ago. Why?

**A.** The token is per registry and per region. You probably logged in to `ap-south-1` but pushed to a `us-east-1` URL (or the login used a different profile/account). Check that `--region`, the account id in the URL and the credentials match.

**Q1. ECR vs Docker Hub?**

**A.** ECR is private by default, IAM integrated, no pull rate limit for in-AWS pulls, near your compute. Docker Hub is bigger public ecosystem and easier to share.

**Q2. How does ECS authenticate to ECR?**

**A.** The task execution role has `AmazonECSTaskExecutionRolePolicy` (includes ECR pull permissions). No docker login is needed in the task.

**Q3. Basic vs enhanced scanning?**

**A.** Basic uses the open-source Clair-style database on push. Enhanced uses Amazon Inspector for continuous scanning of OS and language packages.

**Q4. What is tag immutability?**

**A.** A pushed tag cannot be overwritten. Guarantees `:v1.2.3` always means the same bytes; rollback is reliable.

**Q5. How to reduce ECR pull cost and latency in private subnets?**

**A.** Create VPC interface endpoints for `ecr.api`, `ecr.dkr` and a gateway endpoint for S3, so pulls avoid the NAT gateway.

## [377. Authenticate to ECR](../../devops-notes/16-aws-docker-gha/377-authenticate-to-ecr.md)

**Q. Tricky interview question**

Your cron job refreshes the ECR login every 12 hours, yet pulls fail at hour 12 sharp for a few minutes. Why and how to fix?

**A.** The token lifetime is exactly 12 hours, and the cron fires at the same instant the token expires; a pull in that gap uses an expired token. Refresh more often (every 6 hours) or use the credential helper, which fetches a fresh token per request.

**Q1. Why is the username always AWS?**

**A.** ECR ignores the username identity; the token already encodes who you are. `AWS` is a fixed placeholder.

**Q2. Which IAM permission is needed for login only?**

**A.** `ecr:GetAuthorizationToken`, which must be on resource `*`.

**Q3. OIDC vs access keys in CI?**

**A.** OIDC gives short-lived credentials bound to repo and branch, nothing to rotate or leak. Keys are long-lived and often over-privileged.

**Q4. How does an ECS task authenticate?**

**A.** The task execution role (not the task role) is used by the ECS agent to pull from ECR and write logs.

**Q5. Can you log in to another account's registry?**

**A.** Yes if that repo's policy allows your principal, and you log in against that account's registry host.

## [378. Push Image to ECR](../../devops-notes/16-aws-docker-gha/378-push-image-to-ecr.md)

**Q. Tricky interview question**

With tag immutability ON, your pipeline re-runs after a flaky test and fails at push with "tag invalid: the tag already exists". How do you handle this safely?

**A.** The first run already pushed that SHA, so the second push is rejected. Do not disable immutability. Either check first (`aws ecr describe-images` for the tag) and skip build/push if it exists, or make the re-run reuse the existing image. Same commit = same image is exactly what immutability enforces.

**Q1. Tag vs digest?**

**A.** A tag is a movable label (unless immutable). A digest (`@sha256:...`) is the content hash and can never change. Pin digests in prod for exact reproducibility.

**Q2. Why was my second push very fast?**

**A.** Layer deduplication. Unchanged layers already exist in ECR and are skipped.

**Q3. Why use multi-stage builds before pushing?**

**A.** Smaller image, fewer packages (smaller attack surface), faster pull and cheaper storage.

**Q4. How to push multi-arch (arm64 for Graviton)?**

**A.** `docker buildx build --platform linux/amd64,linux/arm64 --push`. ECR stores a manifest list; the correct arch is pulled automatically.

**Q5. Where does the max image size limit come from?**

**A.** Layers have a size limit per layer; check current ECR quotas in AWS docs (values change). Keep images small anyway.

## [379. Pull Image from ECR](../../devops-notes/16-aws-docker-gha/379-pull-image-from-ecr.md)

**Q. Tricky interview question**

A Fargate task in a public subnet with no public IP assigned fails with `CannotPullContainerError: ... dial tcp ... i/o timeout`. The execution role is correct. Why?

**A.** Pulling needs network reach to ECR and S3. A public subnet task without a public IP (and no NAT/VPC endpoints) has no route out. Fix by enabling `assignPublicIp: ENABLED`, using a NAT gateway, or adding the VPC endpoints.

**Q1. What does ECS pull on each task start?**

**A.** Only missing layers; Fargate has no cache between tasks, so each new task pulls everything. Small images matter.

**Q2. How to speed up Fargate startup?**

**A.** Smaller images, fewer layers, same-region ECR, VPC endpoints, and SOCI (seekable OCI) lazy loading for big images.

**Q3. Why is a digest more secure than a tag?**

**A.** Tags can be re-pointed (if mutable). A digest is a content hash: an attacker cannot swap the image under you.

**Q4. How to pull from another AWS account?**

**A.** Add a repository policy allowing that account's principal, and give its role the pull actions.

**Q5. What are ECR pull-through cache rules?**

**A.** ECR can proxy and cache images from upstream registries (Docker Hub, Quay, etc.), avoiding Docker Hub rate limits. Set up per upstream; Docker Hub needs credentials in Secrets Manager.

## [380. ECR Lifecycle Policies](../../devops-notes/16-aws-docker-gha/380-ecr-lifecycle-policies.md)

**Q. Tricky interview question**

Your policy keeps the last 10 images. A service you have not deployed for 3 months suddenly fails to scale: image not found. The service's image was fine until now. What happened?

**A.** Other pushes (e.g. other branches or rebuilds) made the old running image fall outside "last 10", so it was expired. The running tasks kept working because they had already pulled it, but new tasks cannot. Fix: separate rules by tag prefix per environment, keep the deployed tag in a protected prefix (e.g. `release-`), and use age + count rules carefully.

**Q1. imageCountMoreThan vs sinceImagePushed?**

**A.** Count rule keeps N newest images; age rule expires images older than N days. Count suits tagged releases; age suits untagged/PR images.

**Q2. Does lifecycle delete images in use by ECS?**

**A.** ECR does not check usage. It deletes by rule, which can break scaling or rollback. You must design rules around what you deploy.

**Q3. How are rules evaluated?**

**A.** In priority order; an image is acted on by the first rule that matches it.

**Q4. Where does an untagged image come from?**

**A.** Re-pushing a mutable tag leaves the old image without a tag, also multi-arch manifest children and cancelled pushes.

**Q5. Do lifecycle policies work with immutable tags?**

**A.** Yes, they are independent. Immutable tags prevent overwrites; lifecycle handles deletion.

## [381. AWS ECS — Complete Guide](../../devops-notes/16-aws-docker-gha/381-aws-ecs-complete-guide.md)

**Q. Tricky interview question**

Your ECS service shows desired 3, running 0, and events say "service was unable to place a task because no container instance met all requirements". Fargate is not used. What is wrong?

**A.** The service uses the EC2 launch type and the cluster has no registered instances with enough free CPU/memory (or the instance AZ/attribute constraints fail). Add capacity (Auto Scaling group via a capacity provider), reduce task size, or switch to Fargate.

**Q1. Task vs service vs task definition?**

**A.** Task definition = blueprint (versioned). Task = one running instance of it. Service = keeps N tasks running and handles deployments and load balancing.

**Q2. ECS vs EKS?**

**A.** ECS is AWS-native, simpler, no control-plane fee. EKS is managed Kubernetes: portable, bigger ecosystem, more complexity and a control-plane cost.

**Q3. What are the two IAM roles?**

**A.** Execution role (ECS agent: pull from ECR, send logs, read secrets). Task role (your code's AWS permissions, e.g. S3).

**Q4. What is awsvpc network mode?**

**A.** Each task gets its own ENI and private IP, with its own security group. Required for Fargate.

**Q5. How does autoscaling work?**

**A.** Application Auto Scaling changes the service's desired count based on target tracking (CPU, memory, ALB requests per target) or schedules.

## [382. ECS Task Definition](../../devops-notes/16-aws-docker-gha/382-ecs-task-definition.md)

**Q. Tricky interview question**

Task keeps stopping with exit code 137 about a minute after start. CPU is low. What is it?

**A.** 137 = SIGKILL, typically the container exceeded its memory limit (OOM kill; check `OutOfMemoryError: Container killed due to memory usage`). Node/Python used more than the task or container memory. Raise `memory`, set Node's `--max-old-space-size` below the limit, or fix a leak. Alternatively failing health checks cause ECS to kill it, which also shows in stopped reason.

**Q1. Why does each change create a new revision?**

**A.** Revisions are immutable; it gives audit trail, atomic rollback, and safe rollout.

**Q2. `memory` vs `memoryReservation`?**

**A.** `memory` is a hard limit (container killed above it). `memoryReservation` is a soft limit used for placement. On Fargate the task-level memory is the bound.

**Q3. How do two containers talk inside a task?**

**A.** Via `localhost` in awsvpc mode (shared network namespace), or `links`/volumes for files.

**Q4. What does `essential: true` mean?**

**A.** If that container stops, ECS stops the whole task. Sidecars like log routers may be `false`.

**Q5. How do you update only the image in CI?**

**A.** Describe the current definition, change `containerDefinitions[].image`, strip read-only fields, register, update service (see topic 386).

## [383. ECS Service](../../devops-notes/16-aws-docker-gha/383-ecs-service.md)

**Q. Tricky interview question**

You deploy a new task definition. The service shows running count 3 but users get 502 errors for a minute. Old tasks were stopped quickly. What went wrong?

**A.** Likely the deregistration delay and health check settings. New tasks registered but were not yet healthy while old ones were stopped (minimum healthy too low), or the app lacks SIGTERM handling so in-flight requests were cut. Fix: min healthy 100%, a correct grace period and health check, `deregistration_delay` matching request time, and graceful shutdown in the app.

**Q1. Service types?**

**A.** REPLICA (N copies, default) and DAEMON (one per EC2 container instance, EC2 only).

**Q2. Deployment controllers?**

**A.** ECS (rolling), CODE_DEPLOY (blue/green) and EXTERNAL. ECS now also supports built-in blue/green in newer API versions (check current docs).

**Q3. What does `forceNewDeployment` do?**

**A.** Starts a new deployment using the same task definition, for pulling a re-pushed tag or restarting tasks.

**Q4. How are tasks spread?**

**A.** Placement strategies (EC2) like spread by AZ; Fargate spreads across the given subnets automatically.

**Q5. What is service discovery?**

**A.** Cloud Map or ECS Service Connect gives tasks DNS names so services talk without a load balancer (internal microservices).

## [384. ECS Cluster](../../devops-notes/16-aws-docker-gha/384-ecs-cluster.md)

**Q. Tricky interview question**

The EC2-backed cluster has plenty of total free memory across instances, but a task that needs 4 GB cannot be placed. Why?

**A.** Free resources are fragmented per instance. Each task must fit on one instance, so four instances with 1 GB free each cannot host a 4 GB task. Use managed scaling to add instances, binpack placement, bigger instance types or Fargate.

**Q1. Is a cluster regional?**

**A.** Yes, regional. Tasks run in the VPC subnets you specify in that region.

**Q2. What is a capacity provider?**

**A.** A link between the cluster and compute (Fargate, Fargate Spot, or an ASG), with a strategy of base and weight.

**Q3. Base vs weight?**

**A.** Base = minimum number of tasks on that provider first. Weight = ratio for the remaining tasks.

**Q4. What is the ECS container agent?**

**A.** A process on each EC2 instance that talks to ECS, starts containers and reports state. Fargate runs it for you.

**Q5. How do you drain an instance for patching?**

**A.** Set the container instance to DRAINING; ECS moves its tasks elsewhere before you terminate it.

## [385. Fargate vs EC2 Launch Type](../../devops-notes/16-aws-docker-gha/385-fargate-vs-ec2-launch-type.md)

**Q. Tricky interview question**

Traffic is steady, 24x7, 100 tasks of 1 vCPU/2 GB. Finance says Fargate is 20-30% more expensive than EC2. Should you move everything to EC2?

**A.** Not automatically. EC2 is cheaper at high utilisation only if you pack instances well (80%+) and use Savings Plans or Reserved Instances; add engineer time for patching and scaling. Also Fargate Savings Plans / Compute Savings Plans can discount Fargate. Often a hybrid works: steady baseline on discounted EC2, bursts on Fargate. Decide with measured utilisation, not assumptions.

**Q1. Which supports GPU?**

**A.** EC2 launch type (as of this writing Fargate has no GPU support; verify current docs).

**Q2. Which gives better isolation?**

**A.** Fargate: each task runs in its own micro-VM, not sharing a kernel with other customers' tasks.

**Q3. Which is faster to scale?**

**A.** Fargate scales per task with no instance provisioning (limited by pull time). EC2 needs instances (minutes) unless there is spare capacity.

**Q4. Where do logs and secrets differ?**

**A.** Same mechanisms (awslogs, secrets). EC2 additionally allows host-level agents and daemon services.

**Q5. Can the same task definition run on both?**

**A.** Yes, if `requiresCompatibilities` lists both, and settings are valid for both (awsvpc mode, valid CPU/memory).

## [386. Deploy to ECS with GitHub Actions](../../devops-notes/16-aws-docker-gha/386-deploy-to-ecs-with-github-actions.md)

**Q. Tricky interview question**

The workflow is green, but the app in production still runs the old code. The service shows the new task definition revision. What do you check?

**A.** Check whether the new tasks actually became healthy and the old ones were replaced: the deployment may have been rolled back by the circuit breaker while the job was not waiting (no `wait-for-service-stability`), so the service points back to the old revision. Also verify the image tag in the revision, that the ALB points to the new tasks, and CloudFront or browser caching for frontend assets.

**Q1. Why render a task definition file instead of editing via jq?**

**A.** The official action is maintained, keeps the definition in git (reviewable), and avoids fragile scripting. jq works but you own the read-only-field cleanup.

**Q2. How to do approvals before prod?**

**A.** GitHub environments with required reviewers; the job waits for an approver.

**Q3. How do you roll back?**

**A.** Re-run the workflow on the previous commit, or `aws ecs update-service --task-definition api:<old>`. Circuit breaker rolls back automatically on failed deploys.

**Q4. How does the workflow know the deploy succeeded?**

**A.** `wait-for-service-stability` polls until running count equals desired with the new revision primary and old tasks stopped, within a timeout (default 30 minutes; adjustable).

**Q5. Secrets in the pipeline?**

**A.** App secrets live in Secrets Manager/SSM referenced by the task definition. GitHub only holds non-secret IDs (role ARN is not secret), so nothing sensitive is stored there.

## [387. ECS Rolling Update](../../devops-notes/16-aws-docker-gha/387-ecs-rolling-update.md)

**Q. Tricky interview question**

A deployment with 100/200 gets stuck at 4 old + 2 new tasks for 20 minutes with no errors. What could cause it?

**A.** Usually not enough resources for the surge: Fargate account vCPU quota reached, no free IPs in the subnets (awsvpc uses one IP per task), EC2 capacity short, or the new tasks are pending image pull/health failing slowly. Check service events, subnet free IPs and quotas.

**Q1. What do minimumHealthyPercent and maximumPercent mean?**

**A.** Minimum: lowest percentage of desiredCount that must be healthy/running during deploy. Maximum: upper bound of tasks (running+pending) as a percentage of desiredCount.

**Q2. How does the circuit breaker decide to fail?**

**A.** If tasks repeatedly fail to reach steady state (threshold scales with desired count, minimum 3 and maximum 200 failures), the deployment is marked FAILED and rolled back if enabled.

**Q3. Rolling vs blue/green?**

**A.** Rolling mixes versions in one fleet and is simple. Blue/green runs two fleets and shifts traffic atomically with fast rollback but costs more and is more complex.

**Q4. Does rolling keep API compatibility problems away?**

**A.** No. During rollout, v1 and v2 run together, so DB migrations and APIs must be backward compatible.

**Q5. What is the connection draining?**

**A.** ALB stops sending new requests to a deregistering task and waits `deregistration_delay` for in-flight requests to finish.

## [388. ECS Blue-Green Deploy](../../devops-notes/16-aws-docker-gha/388-ecs-blue-green-deploy.md)

**Q. Tricky interview question**

Your blue-green deploy succeeded, but 10 minutes later users report a bug. CodeDeploy already terminated blue after 5 minutes. What are your options, and how would you have avoided this?

**A.** CodeDeploy rollback only works while the deployment is in progress or within the termination wait window. After that, rollback = deploy the previous task definition revision again (a new deployment, takes minutes). To avoid it, set `terminationWaitTimeInMinutes` longer (30-60 min for critical services), keep alarms on business metrics (order success rate, not only 5xx), and keep the previous image in ECR (do not expire it with a lifecycle rule too early).

**Q1. Why does ECS blue-green need two target groups?**

**A.** Blue tasks stay registered in one group while green tasks register in the other. CodeDeploy changes the listener rule to point at the other group, which is the "switch". One group cannot hold both versions separately.

**Q2. Blue-green vs rolling update, when do you choose which?**

**A.** Rolling is cheap and simple (no extra capacity) and fine for backward-compatible changes. Blue-green needs 2x capacity during deploy but gives instant rollback and pre-traffic testing. Choose blue-green for risky or revenue-critical services.

**Q3. What is a canary deployment config in CodeDeploy?**

**A.** It shifts a small percent (for example 10%) of traffic first, waits a set time (5 min), then shifts the rest. Linear shifts equal steps every N minutes. AllAtOnce shifts 100% immediately.

**Q4. What are lifecycle hooks in ECS CodeDeploy?**

**A.** Points like `BeforeInstall`, `AfterInstall`, `AfterAllowTestTraffic`, `BeforeAllowTraffic`, `AfterAllowTraffic` where a Lambda function runs checks and returns Succeeded or Failed. A failed hook stops and rolls back the deploy.

**Q5. How does the GitHub Action know the deploy failed?**

**A.** With `wait-for-service-stability: true` the action waits for the CodeDeploy deployment to finish; rollback or failure makes the step (and the job) fail.

## [389. AWS EC2 Deploy with GitHub Actions](../../devops-notes/16-aws-docker-gha/389-aws-ec2-deploy-with-github-actions.md)

**Q. Tricky interview question**

Your SSH deploy step succeeded (exit code 0), but the site is down. How is that possible and how do you prevent it?

**A.** `docker compose up -d` returns 0 as soon as containers are *started*, not when the app is *healthy*. The Node process may crash at boot (missing env var, DB unreachable) a second later. Prevent it with a `healthcheck` plus `docker compose up -d --wait` (Compose v2.1+), and with a post-deploy `curl --fail` smoke test in the workflow.

**Q1. SSH vs SSM for deployment, what is the difference?**

**A.** SSH needs an inbound port 22 and key management. SSM uses an agent that calls out to AWS, authorised by IAM, so no inbound port, full audit in CloudTrail, and no key rotation.

**Q2. How does EC2 pull images from ECR without credentials?**

**A.** Attach an IAM instance profile with ECR read permissions; `aws ecr get-login-password` then uses the instance role automatically.

**Q3. How do you deploy to many EC2 instances without downtime?**

**A.** Put them behind an ALB, deploy one at a time (`--max-concurrency 1`), and rely on health checks to take each out of rotation during restart; or use CodeDeploy (topic 390).

**Q4. How do you roll back?**

**A.** Re-run the deploy with the previous commit SHA (workflow_dispatch input) because every image is tagged by SHA and still in ECR.

**Q5. Where do runtime secrets live?**

**A.** Not in the repo or image. Use `.env.prod` on the server, Secrets Manager or Parameter Store fetched at start (topics 395/396).

## [390. AWS CodeDeploy Basics](../../devops-notes/16-aws-docker-gha/390-aws-codedeploy-basics.md)

**Q. Tricky interview question**

A CodeDeploy deployment fails on `ApplicationStop` for the new revision, even though your new scripts are fine. Why?

**A.** CodeDeploy runs `ApplicationStop` from the **previously successful revision's** scripts (the one on the instance), not the new bundle. If the old stop script was buggy, the new revision can never deploy until you fix the old file on the instance or deploy with "ignore ApplicationStop failures". That is why stop scripts must be simple and idempotent.

**Q1. What is a deployment group?**

**A.** A set of target instances (by EC2 tags, Auto Scaling groups) plus settings: deployment config, load balancer, alarms, rollback rules.

**Q2. In-place vs blue/green on EC2 with CodeDeploy?**

**A.** In-place updates existing instances (cheaper, brief per-instance downtime handled by LB). Blue/green launches a fresh Auto Scaling group with the new revision and shifts the ALB, then terminates the old group.

**Q3. Which deployment configs exist?**

**A.** `OneAtATime`, `HalfAtATime`, `AllAtOnce` for EC2; canary/linear presets for Lambda and ECS. You can also define a custom minimum-healthy-hosts config.

**Q4. How do new Auto Scaling instances get the app?**

**A.** CodeDeploy hooks into the ASG; a new instance gets the last successful revision automatically.

**Q5. How is the CI job notified of failure?**

**A.** `aws deploy wait deployment-successful` exits non-zero if the deployment fails or is stopped.

## [391. AWS Lambda Deploy](../../devops-notes/16-aws-docker-gha/391-aws-lambda-deploy.md)

**Q. Tricky interview question**

You published version 12 and moved alias `prod` to it. The function now fails, you point the alias back to 11, but errors continue for a minute. Why?

**A.** Existing warm execution environments of version 12 may still be serving in-flight and already-routed requests; also event sources like SQS may have retries/batches in progress, and clients may cache DNS/connection. Alias updates are quick but not an instant kill of running invocations. Also if both versions write to the same DB schema, bad data from v12 may still cause errors in v11. So rollback is fast, not instantaneous; use canary weights to limit exposure.

**Q1. What is the difference between a version and an alias?**

**A.** A version is an immutable snapshot of code + config. An alias is a named pointer (`prod`) to one version, or to two with weights, so triggers never change when you deploy.

**Q2. What is a cold start and how do you reduce it?**

**A.** The time to create a new execution environment and init your code. Reduce with a smaller package, fewer imports, provisioned concurrency, SnapStart (Java), or ARM (Graviton) runtimes.

**Q3. Zip vs container image?**

**A.** Zip is simpler and starts faster for small functions (limit 250 MB unzipped). Image allows up to 10 GB and your own base/tools, good for Python ML or FastAPI.

**Q4. How do you do gradual deployment?**

**A.** Alias `routing-config` weights manually (as above), or AWS CodeDeploy for Lambda with `Canary10Percent5Minutes` / `Linear10PercentEvery1Minute` and alarms.

**Q5. How do you deploy environment variables safely?**

**A.** Config in function environment (non-secret), secrets fetched from Secrets Manager/SSM at runtime or via encrypted env vars with KMS; never in git.

## [392. Serverless Framework + GitHub Actions](../../devops-notes/16-aws-docker-gha/392-serverless-framework-github-actions.md)

**Q. Tricky interview question**

`serverless deploy` shows "No changes to deploy" although you changed an environment variable in the GitHub secret used by `${env:...}`. Why, and how do you deal with it?

**A.** Variables are resolved at deploy time on the runner, but the CLI also compares package hashes; if only an externally resolved value changed and the template hash is the same, it may skip, or the cached package is reused. Use `--force` for a redeploy, and better, avoid baking config in the template: read config at runtime from SSM/Secrets Manager so a change needs no redeploy.

**Q1. What does Serverless Framework generate?**

**A.** A CloudFormation template (`.serverless/cloudformation-template-update-stack.json`) plus zip artifacts uploaded to a deployment S3 bucket.

**Q2. `serverless deploy` vs `serverless deploy function -f name`?**

**A.** The first updates the whole stack through CloudFormation (safe, slower). The second only uploads one function's code (fast, for dev; it bypasses CloudFormation, so not for prod).

**Q3. How do you deal with multiple environments?**

**A.** `--stage`, stage-specific variables (`${self:custom.x.${self:provider.stage}}`), separate AWS accounts per environment with separate OIDC roles.

**Q4. Serverless Framework vs SAM vs CDK?**

**A.** Serverless: simple YAML, many plugins, multi-cloud history. SAM: AWS official, CloudFormation extension. CDK: real programming language, broader than serverless apps.

**Q5. How do you roll back a bad release?**

**A.** CloudFormation auto-rolls back failed deploys. For a successful but bad release, redeploy the previous git commit (`serverless deploy` is idempotent) or use `serverless rollback --timestamp ...` (uses the S3 artifacts).

## [393. AWS IAM for GitHub Actions](../../devops-notes/16-aws-docker-gha/393-aws-iam-for-github-actions.md)

**Q. Tricky interview question**

Your pipeline role can only `ecs:UpdateService`. A developer with write access to the repo adds a step that registers a task definition running as an admin role. Can they escalate privileges?

**A.** Only if the CI role has `iam:PassRole` to a powerful role (and `ecs:RegisterTaskDefinition`/`RunTask`). `PassRole` is the classic privilege escalation path. With PassRole restricted to the app's own task role (and nothing else), the pipeline cannot hand a stronger role to a task. Also use branch protection and environments, so an arbitrary branch cannot assume the deploy role.

**Q1. Trust policy vs permissions policy?**

**A.** Trust policy = who can assume the role (principal + conditions). Permissions policy = what the role can do once assumed. Both must be correct.

**Q2. IAM user vs IAM role for CI?**

**A.** User means long-lived access keys that can leak. Role gives temporary credentials (STS), automatically expiring, tied to conditions. Prefer roles with OIDC.

**Q3. What is an explicit deny and where does it help?**

**A.** `Effect: Deny` always wins over Allow. Use it (or Service Control Policies) as guardrails, e.g. deny `iam:*` and `s3:DeleteBucket` for CI roles.

**Q4. What is a permissions boundary?**

**A.** A cap on the maximum permissions a role can ever have, so even if someone attaches a wide policy, the boundary limits the effective permissions.

**Q5. How do you debug AccessDenied?**

**A.** Read the error (it names the action and resource), check CloudTrail for the denied event, use the IAM Policy Simulator, and confirm there is no SCP or boundary blocking it.

## [394. OIDC Authentication (No Long-lived Keys)](../../devops-notes/16-aws-docker-gha/394-oidc-authentication-no-long-lived-keys.md)

**Q. Tricky interview question**

With OIDC, an attacker opens a pull request from a fork that modifies the workflow to run `aws s3 rm --recursive`. Does AWS give them credentials?

**A.** By default, workflows triggered by `pull_request` from forks run with a read-only token and do not get `id-token: write`, so no OIDC token is issued. The real risks are `pull_request_target` (runs trusted workflow with secrets and a token on untrusted code) and a trust policy that allows too much. Defences: never check out and run PR code under `pull_request_target` with credentials, require environment approvals, and pin `sub` to protected branches/environments.

**Q1. Why is OIDC better than access keys?**

**A.** No stored secret, credentials are short-lived, can be scoped by repo/branch/environment, and every session is attributable in CloudTrail.

**Q2. What does the `sub` claim contain?**

**A.** Examples: `repo:ORG/REPO:ref:refs/heads/main`, `repo:ORG/REPO:environment:production`, `repo:ORG/REPO:pull_request`, `repo:ORG/REPO:ref:refs/tags/v1.0`. The format can be customised at repo/org level.

**Q3. How long do the credentials last?**

**A.** Default session is 1 hour (role max session can be changed). The action's `role-duration-seconds` can shorten it.

**Q4. Does the token itself get stored?**

**A.** No. It is minted per job request, valid for minutes, and cannot be reused elsewhere because `aud` and signature are validated.

**Q5. How do you migrate from keys?**

**A.** Create provider + role, switch one workflow, verify with `get-caller-identity`, then delete the secrets and deactivate the IAM user keys.

## [395. AWS Secrets in GitHub Actions](../../devops-notes/16-aws-docker-gha/395-aws-secrets-in-github-actions.md)

**Q. Tricky interview question**

GitHub masks secrets in logs. A teammate says "so printing a secret in base64 is safe." Is it?

**A.** No. Masking is a string match on the exact stored value. `echo $SECRET | base64` outputs a different string that is not masked, so the secret is trivially recoverable from the log. The same holds for splitting, reversing or URL-encoding. Treat logs as public to everyone with read access, never print secrets in any form, and rotate if it happened.

**Q1. GitHub Secrets vs AWS Secrets Manager?**

**A.** GitHub Secrets: simple, tied to CI, no rotation or audit of reads. Secrets Manager: central vault, automatic rotation, fine-grained IAM, CloudTrail audit, usable by runtime workloads, costs money.

**Q2. Where should a running app get its secrets?**

**A.** From the platform at runtime with its own role (ECS `secrets`, Lambda env from SSM, SDK call at boot), not from files baked into images or pushed from CI.

**Q3. Are secrets available to workflows from forked PRs?**

**A.** No, not for `pull_request` from forks. `pull_request_target` does expose them, which is dangerous when combined with untrusted code checkout.

**Q4. What is secret rotation and why does it matter?**

**A.** Regularly replacing credentials (Secrets Manager can run a Lambda that changes the DB password). It limits damage from leaks and removes human handling.

**Q5. How do you detect committed secrets?**

**A.** GitHub secret scanning and push protection, plus tools like gitleaks/trufflehog in CI; rotate anything found, since git history is permanent.

## [396. Parameter Store in GitHub Actions](../../devops-notes/16-aws-docker-gha/396-parameter-store-in-github-actions.md)

**Q. Tricky interview question**

Your workflow reads 25 parameters by path, but only 10 show up in `.env`. No error was raised. Why?

**A.** `get-parameters-by-path` returns at most 10 parameters per call and gives a `NextToken` for more. The AWS CLI v2 normally paginates automatically, but a hand-written SDK call or `--no-paginate` returns only the first page. Also the path may not be `--recursive`, so nested paths like `/orders/prod/db/host` are skipped. Always paginate (SDK paginators) and set `--recursive` for nested trees.

**Q1. Parameter Store vs Secrets Manager?**

**A.** Parameter Store: free standard tier, hierarchical, good for config and simple secrets, no native rotation. Secrets Manager: paid, built-in rotation, cross-account sharing, replication; use for DB credentials needing rotation.

**Q2. Standard vs advanced parameters?**

**A.** Standard: up to 4 KB, 10,000 parameters, free. Advanced: up to 8 KB, more parameters, parameter policies (expiry), paid per parameter. Check current limits in AWS docs.

**Q3. How do you separate environments?**

**A.** Path prefix (`/app/prod/`, `/app/staging/`) with IAM policies on each prefix, and ideally separate AWS accounts.

**Q4. How can the app pick up changed values without redeploy?**

**A.** Read at runtime with a cache and a TTL, or trigger a restart through EventBridge on parameter change. Build-time injection needs a redeploy.

**Q5. Does GitHub mask SecureString values automatically?**

**A.** No, GitHub only masks registered secrets and values passed through `::add-mask::`. Mask values you fetch yourself.

## [397. S3 Deploy (Static Sites)](../../devops-notes/16-aws-docker-gha/397-s3-deploy-static-sites.md)

**Q. Tricky interview question**

After a deploy, some users see a blank page with "ChunkLoadError: Loading chunk 482 failed". What happened and how do you prevent it?

**A.** Those users loaded the old `index.html` (cached or open in a tab) which references old hashed chunks; your `sync --delete` removed them, so the browser gets 404 (or the SPA fallback returns HTML for a JS URL). Prevent by keeping previous assets available for a while (do not delete immediately; clean up older than N days via lifecycle rules), no-cache on `index.html`, and a client-side handler that reloads the page on chunk load errors.

**Q1. Why not serve directly from S3?**

**A.** S3 website endpoints are HTTP only, public, single-region, and slow for global users. CloudFront adds HTTPS, caching at the edge, compression, WAF and keeps the bucket private.

**Q2. OAC vs OAI?**

**A.** Both let CloudFront access a private bucket. OAC is the newer recommended one (supports SSE-KMS, all regions, short-term credentials); OAI is legacy.

**Q3. What does `aws s3 sync` compare?**

**A.** By default size and last-modified time, not content. Use `--exact-timestamps` or `--size-only` carefully; for builds, hashed names make this reliable.

**Q4. How do you do preview environments?**

**A.** One bucket prefix or separate bucket per PR (`s3://previews/pr-142/`), CloudFront function to route, delete on PR close.

**Q5. How do you keep deploys fast with large sites?**

**A.** Use `sync` (only changed files), parallel transfers (CLI default), gzip/brotli at CloudFront, and keep build output small.

## [398. CloudFront Invalidation](../../devops-notes/16-aws-docker-gha/398-cloudfront-invalidation.md)

**Q. Tricky interview question**

You invalidated `/index.html` and it shows "Completed", yet some users still see the old page. Name three possible reasons.

**A.** (1) Browser or ISP/proxy caches: invalidation affects only CloudFront edges, and `index.html` had `max-age` instead of `no-cache`. (2) Query strings or different cache keys: `/index.html?v=1` and `/` (default root object) are separate cache entries; you invalidated only one path. (3) Origin returned stale content when edges refetched (S3 replication or the upload finished after the invalidation). Fix with correct headers, invalidate `/` and `/index.html`, and sequence upload before invalidation.

**Q1. How much does invalidation cost?**

**A.** First 1,000 paths per month are free; after that a small charge per path (check pricing). A wildcard path counts as one path.

**Q2. Invalidation vs versioned file names?**

**A.** Versioned names (content hash) are instant, free, and safer, so use them for assets. Invalidate only for fixed-name files such as `index.html`, `robots.txt`, `sitemap.xml`.

**Q3. How long does it take?**

**A.** Usually under a couple of minutes, not guaranteed. Use `wait invalidation-completed` and do not rely on instant effect.

**Q4. What is a CloudFront cache key?**

**A.** The set of request parts (path, selected query strings, headers, cookies) that identify a cached object. Different keys mean different cache entries, so invalidate every variant you serve.

**Q5. Can you automate invalidation from S3 events?**

**A.** Yes, with S3 event to Lambda calling `CreateInvalidation`, but a CI step is simpler and more predictable.

## [399. AWS CDK Basics](../../devops-notes/16-aws-docker-gha/399-aws-cdk-basics.md)

**Q. Tricky interview question**

You renamed a construct id from `'Bucket'` to `'SiteBucket'` in code and `cdk diff` shows "destroy old bucket, create new bucket". Why is this dangerous and what do you do?

**A.** The logical ID of a CloudFormation resource is derived from the construct path; changing the id changes the logical ID, so CloudFormation sees a new resource and replaces the old (data loss if DeletionPolicy is Delete). Never rename ids of stateful resources casually. Fix by reverting the id or using `bucket.node.defaultChild.overrideLogicalId('OldLogicalId')`, and keep `RemovalPolicy.RETAIN`.

**Q1. What are L1, L2, L3 constructs?**

**A.** L1 (`CfnBucket`) maps 1:1 to CloudFormation. L2 (`s3.Bucket`) adds sensible defaults and helper methods (`grantRead`). L3 (patterns, e.g. `ApplicationLoadBalancedFargateService`) wires many resources for a use case.

**Q2. CDK vs Terraform?**

**A.** CDK uses general languages and compiles to CloudFormation (AWS only, state handled by CloudFormation). Terraform uses HCL, multi-cloud, own state file/backend (topic 400). Choose based on team skills and multi-cloud needs.

**Q3. What does `cdk synth` output?**

**A.** CloudFormation templates and assets in `cdk.out/`. It runs your code, so any language error appears here; it makes no AWS changes.

**Q4. What is bootstrapping?**

**A.** Creating the helper resources CDK needs (S3 staging bucket, ECR repository, IAM roles for deployment) in each target account/region.

**Q5. How do you manage multiple environments?**

**A.** One stack class instantiated per environment with props (`new Stack(app, 'Api-prod', {env: prodEnv})`), different accounts, and context values or config files.

## [400. Terraform + GitHub Actions](../../devops-notes/16-aws-docker-gha/400-terraform-github-actions.md)

**Q. Tricky interview question**

Two merges happen a minute apart and both start `terraform apply`. What prevents corrupted state, and what if the first job gets cancelled mid-apply?

**A.** State locking (S3 lockfile or DynamoDB) lets only one run hold the lock; the second waits or fails with "Error acquiring the state lock". `concurrency` in GitHub Actions with `cancel-in-progress: false` queues runs and avoids killing an apply. If a job is killed, the lock may remain; check that no apply is running, then `terraform force-unlock <ID>`. A half-applied change is fine in principle because Terraform records what it created; the next plan shows what remains.

**Q1. What is Terraform state and why does it matter?**

**A.** A mapping between your code and real resources (IDs, attributes). Terraform uses it to compute diffs. Lose it and Terraform wants to recreate everything; leak it and secrets inside may be exposed, so encrypt and restrict.

**Q2. `plan` vs `apply`?**

**A.** `plan` computes and shows the diff without changing anything. `apply` executes changes. Applying a saved plan file guarantees you apply exactly what was reviewed.

**Q3. What is drift and how do you handle it?**

**A.** Real infra changed outside Terraform. Detect with scheduled `terraform plan -detailed-exitcode` (exit code 2 means changes). Fix by reverting the manual change or updating the code, or `terraform import` for resources made by hand.

**Q4. `count` vs `for_each`?**

**A.** `count` indexes by number (removing item 0 shifts the others and may recreate them). `for_each` keys by name/map key, which is safer for stable identity.

**Q5. Terraform vs CloudFormation/CDK?**

**A.** Terraform is cloud-agnostic with its own state and a large provider ecosystem. CloudFormation/CDK are AWS-native with state managed by AWS and tight service coverage. Teams choose based on multi-cloud needs and skills.
