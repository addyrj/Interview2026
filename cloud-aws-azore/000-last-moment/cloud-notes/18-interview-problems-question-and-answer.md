# Interview Problems Q&A

## Start here for a five-year interview

**Q. How would you deploy a small React and FastAPI AI feature?**

**A.** Serve the frontend through a managed frontend host or CDN. Run the API on managed compute with workload identity and scoped network access. Use managed secrets and promote immutable artifacts. Test auth, streaming timeouts, traces and rollback on one cloud first.

**Q. How would you choose serverless versus containers for the API?**

**A.** Measure request duration, cold starts, streaming limits, concurrency and steady-state cost. Serverless can suit short bursty traffic. Managed containers can suit long-lived connections or sustained work. Queue tasks that outlive a request and persist job status.

## Important scenario Q&A

**Q. Your deployed API passes health checks but users report intermittent failures. What do you compare?**

**A.** Check user-visible metrics, request routing and dependency latency by cohort. Run a representative smoke test and verify the rollback path. [AWS reliability](https://docs.aws.amazon.com/wellarchitected/latest/framework/reliability.html) · [Azure reliability](https://learn.microsoft.com/en-us/azure/well-architected/reliability/)

**Q. A service needs release and runtime access in both AWS and Azure. How do you keep those boundaries clear?**

**A.** Use separate scoped deploy and runtime identities in each cloud. Verify the release can deploy but cannot read customer data, then test runtime access to required dependencies.

## [301. Design 3-Tier App on AWS](../../cloud-notes/18-interview-problems/301-design-3-tier-app-on-aws/notes.md)

**Q1. [Easy] Why separate subnets per tier?**

**A.** Different route tables and SGs; the DB has no internet route.

**Q2. [Medium] How does the app reach the internet for package pulls?**

**A.** Private subnet route to a NAT gateway in a public subnet (or VPC endpoints for AWS services).

**Q3. [Hard] How would you scale reads and survive an AZ failure?**

**A.** Multi-AZ standby for failover (automatic, same endpoint), read replicas for read scaling, app uses a separate reader endpoint; ASG spans AZs and ALB health checks replace instances.

## [302. Design Serverless API on AWS](../../cloud-notes/18-interview-problems/302-design-serverless-api-on-aws/notes.md)

**Q1. [Easy] Why HTTP API over REST API?**

**A.** Lower cost/latency and JWT auth built in; REST API adds usage plans, API keys, request validation, WAF integration.

**Q2. [Medium] What is a cold start and how do you reduce it?**

**A.** Init time for a new execution environment; use smaller packages, arm64, lazy imports, provisioned concurrency or SnapStart where supported.

**Q3. [Hard] How do you make writes idempotent and handle downstream failure?**

**A.** Client idempotency key with a DynamoDB conditional write, async paths via SQS with DLQ, retries with backoff, partial batch responses.

## [303. Design High Availability on AWS](../../cloud-notes/18-interview-problems/303-design-high-availability-on-aws/notes.md)

**Q1. [Easy] HA vs DR?**

**A.** HA handles component/AZ failure within a region automatically; DR recovers from a region loss or data disaster, often with manual steps.

**Q2. [Medium] How is composite availability computed?**

**A.** Serial dependencies multiply (0.999 x 0.999 = 0.998); redundant parallel components improve it.

**Q3. [Hard] An AZ fails; walk through what happens.**

**A.** ALB stops routing to unhealthy targets, ASG launches replacements in remaining AZ, DB fails over to the replica; capacity must already exist (headroom) because AZ launches may be contended.

## [304. Design Disaster Recovery](../../cloud-notes/18-interview-problems/304-design-disaster-recovery/notes.md)

**Q1. [Easy] Define RTO and RPO.**

**A.** RTO is the max acceptable downtime; RPO is the max acceptable data loss window.

**Q2. [Medium] Pilot light vs warm standby?**

**A.** Pilot light keeps only core data (DB replica) running; warm standby runs a scaled-down complete stack that can take traffic after scale-up.

**Q3. [Hard] Replication copied a corrupted/deleted record. How do you recover?**

**A.** Replication is not backup; use point-in-time recovery or versioned/object-locked backups in a separate account and restore to a new instance.

## [305. Design Auto Scaling Setup](../../cloud-notes/18-interview-problems/305-design-auto-scaling-setup/notes.md)

**Q1. [Easy] Target tracking vs step scaling?**

**A.** Target tracking keeps a metric near a target value automatically; step scaling uses explicit alarm thresholds and step sizes.

**Q2. [Medium] How do you autoscale a queue worker?**

**A.** Backlog per instance = ApproximateNumberOfMessages / running tasks, target e.g. acceptable latency / processing time.

**Q3. [Hard] Scaling out but DB melts. What now?**

**A.** Cap max size, add connection pooling (RDS Proxy/PgBouncer), cache reads, scale DB readers, and apply backpressure with queues.

## [306. Design Secure VPC](../../cloud-notes/18-interview-problems/306-design-secure-vpc/notes.md)

**Q1. [Easy] SG vs NACL?**

**A.** SG is stateful at the ENI and allow-only; NACL is stateless at the subnet and supports allow and deny with numbered rules.

**Q2. [Medium] How can private instances reach S3 without internet?**

**A.** S3 gateway endpoint via route table entry; add an endpoint policy to limit buckets.

**Q3. [Hard] How would you detect and contain a compromised instance?**

**A.** Flow Logs/GuardDuty alert, swap its SG to an isolation SG (no ingress/egress), snapshot for forensics, rotate credentials the role had.

## [307. Deploy Node.js to ECS](../../cloud-notes/18-interview-problems/307-deploy-nodejs-to-ecs/notes.md)

**Q1. [Easy] Task definition vs service?**

**A.** Task definition is the blueprint (image, CPU, env); a service keeps N copies running and handles deploys.

**Q2. [Medium] Execution role vs task role?**

**A.** Execution role is used by ECS agent (pull, logs, secret injection); task role is used by your code at runtime.

**Q3. [Hard] A deploy keeps failing health checks; how do you stop customer impact?**

**A.** Rolling update keeps old tasks until new ones are healthy; enable deployment circuit breaker with rollback, set health check grace period, check app logs and SG/port mapping.

## [308. Deploy FastAPI to Lambda](../../cloud-notes/18-interview-problems/308-deploy-fastapi-to-lambda/notes.md)

**Q1. [Easy] What does Mangum do?**

**A.** It is an ASGI adapter converting Lambda/API Gateway events to ASGI requests and back.

**Q2. [Medium] Zip vs container image?**

**A.** Zip is simpler and faster to cold start for small apps (50 MB zipped / 250 MB unzipped limits, approximate - check current docs); containers fit big dependencies like ML libs.

**Q3. [Hard] How do you handle WebSockets or long requests?**

**A.** API Gateway timeout and Lambda 15 min cap make long work unsuitable; use API Gateway WebSocket APIs, async jobs via SQS, or move to Fargate.

## [309. Setup S3 + CloudFront](../../cloud-notes/18-interview-problems/309-setup-s3-cloudfront/notes.md)

**Q1. [Easy] Why use CloudFront in front of S3?**

**A.** Caching, HTTPS with custom domain, lower latency, and the bucket can stay private.

**Q2. [Medium] OAC vs OAI?**

**A.** OAC is the newer mechanism using SigV4, supports SSE-KMS and all regions; OAI is legacy.

**Q3. [Hard] How do you ship a release with zero stale-asset errors?**

**A.** Content-hashed asset names uploaded before index.html, keep old assets for a while, invalidate only index.html.

## [310. Setup RDS + Elasticache](../../cloud-notes/18-interview-problems/310-setup-rds-elasticache/notes.md)

**Q1. [Easy] What is cache-aside?**

**A.** App checks the cache first, loads from DB on miss, then populates the cache.

**Q2. [Medium] What is a cache stampede and the fix?**

**A.** Many requests recompute a hot key after expiry; use TTL jitter, request coalescing/locks, or stale-while-revalidate.

**Q3. [Hard] Multi-AZ vs read replica?**

**A.** Multi-AZ is synchronous standby for failover, not readable (for classic RDS instance Multi-AZ); read replicas are asynchronous, scale reads and can lag.

## [311. Write GitHub Actions → AWS](../../cloud-notes/18-interview-problems/311-write-github-actions-to-aws/notes.md)

**Q1. [Easy] Why OIDC instead of access keys?**

**A.** Credentials are short-lived and scoped by token claims, nothing long-lived to leak.

**Q2. [Medium] Which claims should the trust policy check?**

**A.** `aud = sts.amazonaws.com` and `sub` such as `repo:org/repo:ref:refs/heads/main` or `repo:org/repo:environment:production`.

**Q3. [Hard] A pull request from a fork must not deploy; how?**

**A.** Deploy only on push to main/protected environments; fork PRs get no id-token and the trust `sub` does not match PR refs.

## [312. Setup CloudWatch Alarms](../../cloud-notes/18-interview-problems/312-setup-cloudwatch-alarms/notes.md)

**Q1. [Easy] What are the alarm states?**

**A.** OK, ALARM, INSUFFICIENT_DATA.

**Q2. [Medium] How do you alarm on application errors in logs?**

**A.** Metric filter on the log group produces a custom metric; alarm on that metric.

**Q3. [Hard] Design alerting to reduce fatigue.**

**A.** Page only on user-impact symptoms (5xx, latency SLO burn), ticket for capacity warnings, use composite alarms, M-of-N evaluation, runbook links.

## [313. Design Multi-region AWS](../../cloud-notes/18-interview-problems/313-design-multi-region-aws/notes.md)

**Q1. [Easy] Multi-AZ vs multi-region?**

**A.** Multi-AZ survives a datacenter failure inside a Region; multi-region survives a whole Region failure.

**Q2. [Medium] Active-passive vs active-active?**

**A.** Active-passive: secondary idle/warm, simpler, higher RTO. Active-active: both serve traffic, lower RTO, needs conflict handling and data design.

**Q3. [Hard] Primary region dies; what breaks that you did not replicate?**

**A.** Typical gaps: Regional KMS keys, secrets, ECR images, AMIs, parameter store, IAM-independent config, Route 53 TTL caching, DB promotion time, quotas in the DR Region.

## [314. Design Cost Optimized AWS](../../cloud-notes/18-interview-problems/314-design-cost-optimized-aws/notes.md)

**Q1. [Easy] Spot vs On-Demand?**

**A.** Spot is spare capacity at a discount but can be reclaimed on short notice; On-Demand is guaranteed at list price.

**Q2. [Medium] Savings Plan vs Reserved Instance?**

**A.** Both are commitments for a discount; Savings Plans commit to $/hour spend and are more flexible; RIs are tied to instance attributes.

**Q3. [Hard] Bill jumped 40% this month; how do you find it?**

**A.** Cost Explorer grouped by service then usage type/tag, check data transfer/NAT, new resources via CloudTrail, anomaly detection, then fix and add budget alerts.

## [315. Design Same App on Azure](../../cloud-notes/18-interview-problems/315-design-same-app-on-azure/notes.md)

**Q1. [Easy] ECS Fargate equivalent on Azure?**

**A.** Azure Container Apps (or ACI / AKS for more control).

**Q2. [Medium] How does the app authenticate to ACR without passwords?**

**A.** System/user-assigned managed identity with the AcrPull role, similar to an ECS task execution role.

**Q3. [Hard] Container Apps vs AKS vs App Service?**

**A.** App Service: simplest PaaS web apps. Container Apps: serverless containers, KEDA scaling, microservices. AKS: full Kubernetes control and ops burden.

## [316. Deploy to Azure App Service](../../cloud-notes/18-interview-problems/316-deploy-to-azure-app-service/notes.md)

**Q1. [Easy] What is an App Service plan?**

**A.** The compute (VM size, instance count) that one or more web apps share; it determines price and features.

**Q2. [Medium] How do you deploy with zero downtime?**

**A.** Deploy to a staging slot, warm it up, then swap slots; roll back by swapping again.

**Q3. [Hard] App is slow only after deploy; what do you check?**

**A.** Cold start / Always On off, slot warm-up, health check config, instance count, App Insights for dependency latency, memory limits of the plan.

## [317. Setup Azure CosmosDB](../../cloud-notes/18-interview-problems/317-setup-azure-cosmosdb/notes.md)

**Q1. [Easy] What is a Request Unit?**

**A.** A normalized cost of an operation (CPU, IO, memory); capacity and billing are in RUs.

**Q2. [Medium] How to choose a partition key?**

**A.** High cardinality, even distribution of storage and requests, present in common query filters.

**Q3. [Hard] Getting 429s although total RU/s is not exhausted?**

**A.** A hot logical/physical partition exceeds its share; fix the key design, add synthetic/hierarchical keys, and retry with backoff.

## [318. Write Azure Pipeline](../../cloud-notes/18-interview-problems/318-write-azure-pipeline/notes.md)

**Q1. [Easy] Stage vs job vs step?**

**A.** Stage groups jobs (e.g. Build/Deploy); a job runs on one agent; steps are tasks or scripts inside a job.

**Q2. [Medium] What is a deployment job?**

**A.** A special job that targets an environment with a strategy (runOnce, rolling, canary) and gets approvals/checks and deployment history.

**Q3. [Hard] Azure Pipelines vs GitHub Actions?**

**A.** Both YAML CI/CD. Pipelines has environments, mature release controls and Azure Boards integration; Actions has a larger marketplace and tighter GitHub integration. Pick by where code and governance live.

## [319. Cloud Migration Strategy](../../cloud-notes/18-interview-problems/319-cloud-migration-strategy/notes.md)

**Q1. [Easy] What are the 6 Rs?**

**A.** Rehost, Replatform, Refactor, Repurchase, Retire, Retain.

**Q2. [Medium] How do you migrate a live database with minimal downtime?**

**A.** Full load plus change data capture (DMS) to keep target in sync, then short write freeze, final catch-up, validate, switch.

**Q3. [Hard] Cutover failed validation at 2 AM; what now?**

**A.** Execute pre-agreed rollback (repoint DNS to source, source stays authoritative), investigate with captured logs, fix, reschedule; this is why reverse replication/rollback criteria are defined up front.

## [320. Cloud Cost Optimization](../../cloud-notes/18-interview-problems/320-cloud-cost-optimization/notes.md)

**Q1. [Easy] Name three quick wins.**

**A.** Delete unattached volumes/idle IPs, stop non-prod at night, right-size oversized instances.

**Q2. [Medium] Hidden costs besides compute?**

**A.** NAT gateway processing, cross-AZ/region/internet data transfer, CloudWatch logs ingestion, snapshots, idle load balancers.

**Q3. [Hard] How would you build FinOps culture?**

**A.** Tag standards and showback/chargeback, per-team budgets and anomaly alerts, monthly reviews, cost as an engineering metric in design reviews, automated cleanup with guardrails.
