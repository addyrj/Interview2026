# Deployment Q&A

## Important scenario Q&A

**Q. Queue age doubles after a model deployment. What do you roll back?**

**A.** Compare provider and service timings, then route to the compatible baseline. Check that old queued work still runs.

## [541. Dockerizing AI Apps](../../ai-engineer-notes/20-deployment/541-dockerizing-ai-apps.md)

**Q. Tricky interview question**

**Q**: "Your container works locally but the deployed one is killed after startup without errors in the app logs. What do you check?"

**A.** Likely OOM kill: loading a big model/index exceeds the memory limit (check `docker inspect` for OOMKilled, or exit code 137). Other causes: failing health check so orchestrator restarts it, slow startup beyond the timeout, wrong CPU architecture (built on ARM Mac, deployed on x86; use `--platform` or buildx). Fix by raising memory, lazy loading, adjusting probe timeouts, and building for the target platform.

**Q1. Image vs container?**

**A.** An image is a read-only template. A container is a running instance of it.

**Q2. Why a `.dockerignore`?**

**A.** Exclude `.git`, `.env`, venvs, data and caches. Faster builds, smaller images, no secrets copied.

**Q3. Why use a slim base image?**

**A.** Smaller download and attack surface. Alpine can break some wheels (musl), so `-slim` Debian images are the common choice for Python.

**Q4. Why run as non-root?**

**A.** Limits damage if the app is compromised. Add `RUN useradd` and `USER app`.

**Q5. (Hard) How do you handle large model files?**

**A.** Do not bake multi-GB weights into every image layer unless needed. Download at startup into a mounted volume or cache, or use a separate model-serving service. Trade-offs: baked image is self-contained and starts predictable but is slow to pull; runtime download starts slow but keeps images small. For API-based LLMs (OpenAI, Anthropic) there are no weights, so images stay small.

## [542. Docker for FastAPI + LangChain](../../ai-engineer-notes/20-deployment/542-docker-for-fastapi-langchain.md)

**Q. Tricky interview question**

**Q**: "You set `--workers 4` and the container memory doubles, then gets killed. Why?"

**A.** Each uvicorn worker is a separate process and loads its own copy of the app: vector index, tokenizers, caches. Memory scales with the number of workers, and copy-on-write sharing helps only partly in Python. Reduce workers, lazy load, keep big indexes in an external vector DB, or scale with more small containers instead.

**Q1. Why `PYTHONUNBUFFERED=1`?**

**A.** It sends Python output straight to stdout so container logs appear immediately.

**Q2. Why a health check?**

**A.** The orchestrator uses it to restart unhealthy containers and to know when to send traffic.

**Q3. One process or many per container?**

**A.** Prefer one uvicorn process per container and scale containers. Use multiple workers only when memory allows and you need simple vertical scaling.

**Q4. How do you give the container the API key?**

**A.** At runtime: `docker run --env-file`, Compose secrets, or the cloud secret manager. Never `ENV OPENAI_API_KEY=...` in the Dockerfile.

**Q5. (Hard) How do you achieve zero-downtime deploys with slow LLM requests?**

**A.** Rolling or blue/green deploy with readiness probes, `--timeout-graceful-shutdown` and orchestrator stop timeout longer than the max request time, load balancer connection draining, and streaming or async job patterns for very long tasks so requests do not depend on one container lifetime.

## [543. Multi-Stage Build for AI](../../ai-engineer-notes/20-deployment/543-multi-stage-build-for-ai.md)

**Q. Tricky interview question**

**Q**: "You switched to a multi-stage build and the image shrank, but the app crashes at startup with `ModuleNotFoundError` for a package that exists in the builder stage. What happened?"

**A.** The final stage only has what you copied. Typical causes: (1) packages were installed into the system site-packages in the builder, but you copied only `/opt/venv`; (2) the venv's Python path points to an interpreter location that differs in the runtime stage (use the same base image version in both stages); (3) a package needs a system shared library (for example a `libpq` or `libgomp`) installed in the builder but not in the runtime stage, so you must install the runtime library in the final stage; (4) `PATH` not set to the venv in the final stage. Fix by installing into one venv, using the same Python base in both stages, adding only the needed runtime libs, and testing with `docker run --rm image python -c "import yourpkg"` in CI.

**Q1. What is a Docker layer?**

**A.** Each Dockerfile instruction creates a cached layer. If an instruction and its inputs are unchanged, Docker reuses the cached layer, which makes builds fast.

**Q2. Why copy `requirements.txt` before the code?**

**A.** Dependencies change rarely and code changes often. Putting the slow `pip install` layer before the code layer means it stays cached across code edits.

**Q3. Slim vs alpine base images for Python AI apps?**

**A.** `-slim` (Debian) usually works best because most wheels (numpy etc.) are built for glibc. Alpine uses musl, which often forces slow source builds or breaks packages, so images may not even be smaller.

**Q4. What goes in `.dockerignore` and why?**

**A.** `.git`, `.env`, caches, virtualenvs, data and notebooks. It makes the build context small and prevents secrets from entering the image.

Q5 (Hard): Your AI service needs a local embedding model (about 400 MB). Where should the weights live?
A5: Not in the code layer. Options: bake into a dedicated, separately cached layer (simple, but large image and slower pulls), download at startup into a mounted volume or cache (smaller image, slower first start, needs network), or serve the model from a separate inference service so the API image stays small. For autoscaling, prefer a shared volume or a model registry download with a warm cache, plus a readiness probe that waits until the model is loaded. Pin the model version for reproducibility.

## [544. Docker Compose for AI Stack](../../ai-engineer-notes/20-deployment/544-docker-compose-for-ai-stack.md)

**Q. Tricky interview question**

**Q**: "`docker compose down` and `up` again, and all your vectors are gone. Another teammate says it never happens to them. What is different?"

**A.** The teammate probably has a named volume (or bind mount) for the vector DB storage path, while yours writes into the container's writable layer, which is deleted when the container is removed. Note also that `docker compose down -v` deletes named volumes, so check for that flag. Fix: mount a volume at the exact data path the database uses (check the image docs: for Qdrant `/qdrant/storage`), and use `down` without `-v` unless you intend a reset. Also keep a snapshot/backup process: volumes are not backups.

**Q1. What is Docker Compose for?**

**A.** Defining and running multi-container applications with one YAML file and one command. Best for local development, tests and small single-host deployments.

**Q2. How do containers talk to each other in Compose?**

**A.** Compose creates a default network where each service is reachable by its service name through built-in DNS.

**Q3. Volume vs bind mount?**

**A.** A named volume is managed by Docker and is good for persistent data (databases). A bind mount maps a host folder into the container and is good for live-editing source code in development.

**Q4. How do you manage secrets in Compose?**

**A.** Use `env_file` with a git-ignored `.env` for development, or Compose `secrets` (mounted as files) for sensitive values; in production use your platform's secret manager. Never hardcode keys in the YAML.

Q5 (Hard): When should you stop using Compose and move to Kubernetes or a managed service?
A5: When you need multi-node scheduling, autoscaling on load, rolling or canary deployments, self-healing across machines, or strict resource isolation. Compose runs on one host, so that host is a single point of failure. A common path: Compose for dev/CI, managed containers (ECS, Cloud Run) or Kubernetes for production, with the same images.

## [545. Environment Variables for AI](../../ai-engineer-notes/20-deployment/545-environment-variables-for-ai.md)

**Q. Tricky interview question**

**Q**: "You changed `TARIFF_LLM_MODEL` in your deployment config but the running pods still use the old model. Why?"

**A.** Environment variables are read when the process starts, and your code caches settings (for example with `lru_cache` or module-level constants). Changing the config of a running container does nothing; you need a new rollout (restart) so processes start with the new environment. In Kubernetes, changing a ConfigMap does not restart pods automatically when it is used as env vars (mounted files can update, env vars cannot); trigger a rollout (`kubectl rollout restart`) or include a config hash annotation in the deployment. If you need live changes without restart, use a feature-flag or config service with polling instead.

**Q1. What is an environment variable?**

**A.** A key-value setting provided by the operating system or container to a process. In Python read it with `os.environ` or `os.getenv`.

**Q2. Why not hardcode the API key?**

**A.** Code gets shared, committed and logged. A leaked key lets others spend your money. Keep keys outside code and rotate them if exposed.

**Q3. What does `.env.example` do?**

**A.** It documents which variables the app needs, with fake values, and is safe to commit. New developers copy it to `.env`.

**Q4. Why fail fast on missing config?**

**A.** A clear startup error is better than an obscure failure at the first request in production, at 2 am.

Q5 (Hard): Design config management for dev, staging and prod with secrets, feature flags and auditability.
A5: Non-secret config as typed settings from environment variables, versioned in git as per-environment manifests (ConfigMaps or task definitions) and applied by CI/CD. Secrets in a secret manager with IAM-scoped access, injected at runtime, rotated, and never logged. Feature flags in a flag service so they change without redeploy and have targeting and audit logs. Validate everything at startup (pydantic), expose a redacted `/config` for debugging, and log the config version or hash with each deploy so you can reproduce incidents.

## [546. Secrets in AI Deployment](../../ai-engineer-notes/20-deployment/546-secrets-in-ai-deployment.md)

**Q. Tricky interview question**

**Q**: "Your LLM bill jumps 20x overnight. No deploy happened and error rates are normal. What do you do and what would have prevented it?"

**A.** Likely a leaked or abused API key. Immediate steps: check the provider's usage dashboard by key and time, **revoke or rotate the key now** (stop the spend first, investigate after), issue a new key into the secret manager, restart or reload services, and find the leak source (public repo, CI logs, client-side code, a shared notebook). Prevention: keys only server-side, per-service and per-environment keys, provider spend caps and usage alerts, secret scanning in CI and pre-commit, short rotation periods, per-tenant rate limits in your own API, and anomaly alerts on tokens per minute.

**Q1. What is a secret manager?**

**A.** A service that stores secrets encrypted, controls who can read them with IAM, audits access, and supports rotation and versions. Examples: AWS Secrets Manager, GCP Secret Manager, Azure Key Vault, HashiCorp Vault.

**Q2. Why are env vars not perfect for secrets?**

**A.** They can leak through crash dumps, process listings, `docker inspect`, debug pages and child processes. They are convenient and common, but a secret manager with runtime injection (or mounted files) is safer.

**Q3. What is key rotation and why do it?**

**A.** Replacing a secret with a new one on a schedule or after exposure. It limits how long a stolen key remains useful. Support two valid keys during the switch to avoid downtime.

**Q4. How do you stop secrets entering git?**

**A.** `.gitignore` for `.env`, pre-commit hooks and CI scanning (gitleaks, trufflehog, GitHub secret scanning), and developer education. If one slips in, revoke immediately.

Q5 (Hard): Design secret handling for a multi-tenant platform where tenants bring their own LLM API keys.
A5: Encrypt tenant keys with envelope encryption: a per-tenant data key protected by a master key in a KMS; store only ciphertext in your database. Decrypt in memory just-in-time for each call, never log or return it, and restrict the decrypt permission to the gateway service role. Offer key validation on submit, masked display (last 4 characters), rotation and delete endpoints, audit logs for each use, and per-tenant rate limits. Isolate by tenant so one bug cannot read another's key, and consider letting enterprise tenants use their own KMS key.

## [547. AWS EC2 for AI Apps](../../ai-engineer-notes/20-deployment/547-aws-ec2-for-ai-apps.md)

**Q. Tricky interview question**

**Q**: "Your EC2 FastAPI app is fine at 9 AM, but at peak every stream drops after 60 seconds and CPU is only 20%. Why?"

**A.** CPU is not the limit. The ALB idle timeout defaults to 60 s, and LLM streams that go quiet longer get cut. Raise the ALB idle timeout, send SSE keep-alive comments, and check Nginx `proxy_read_timeout` and `proxy_buffering off`. Also check uvicorn worker count and the OS file-descriptor limit.

**Q1. What is an AMI?**

**A.** Amazon Machine Image: a template (OS + preinstalled software) used to launch instances.

**Q2. Why attach an IAM role instead of access keys?**

**A.** Role credentials are temporary and auto-rotated, never stored on disk, and cannot leak through git or snapshots.

**Q3. When EC2 vs Lambda for an LLM API?**

**A.** EC2 for long streams, steady traffic, local models, sidecar DBs. Lambda for spiky, short, low-volume calls where cold starts are fine.

**Q4. How do you make an EC2 deployment highly available?**

**A.** Multiple instances across AZs in an Auto Scaling Group behind an ALB with health checks; stateless app, state in RDS/Redis.

**Q5. How would you cut EC2 cost for a GPU inference service?**

**A.** Right-size, use Savings Plans for the baseline, Spot instances for batch/fault-tolerant work, schedule scale-down off-hours, quantize the model to fit a smaller GPU, and move simple traffic to a hosted API.

## [548. AWS ECS for AI Apps](../../ai-engineer-notes/20-deployment/548-aws-ecs-for-ai-apps.md)

**Q. Tricky interview question**

**Q**: "You deploy a new image and ECS keeps starting and killing tasks forever. The container runs fine locally. What do you check?"

**A.** Usually the ALB or container health check fails, so ECS kills the task and starts another (a crash loop). Causes: (1) app binds to `127.0.0.1` instead of `0.0.0.0`; (2) health check path wrong or requires auth; (3) startup is slow (loading a model or index) and the `healthCheckGracePeriodSeconds` is too short; (4) the task runs out of memory and is OOM-killed (check stopped reason). Fix the root cause and keep the deployment circuit breaker on, so a bad release rolls back automatically.

**Q1. What is the difference between a task definition and a service in ECS?**

**A.** A task definition is the blueprint (image, CPU, memory, ports, env). A service keeps a desired number of tasks running from that blueprint and replaces failed ones.

**Q2. What is Fargate?**

**A.** A serverless compute mode for ECS: you pay per vCPU and memory per second and do not manage EC2 instances.

**Q3. When would you choose ECS on EC2 over Fargate for AI?**

**A.** When you need GPUs, very large memory, or cheaper steady capacity (reserved or spot instances). Fargate does not offer GPUs, so local model inference usually goes to ECS on EC2 GPU nodes or SageMaker.

**Q4. How do you do a zero-downtime deploy on ECS?**

**A.** Rolling update with `minimumHealthyPercent=100`, `maximumPercent=200`, ALB health checks, connection draining, and a deployment circuit breaker with rollback.

**Q5. Design secure, cost-efficient ECS hosting for a tariff LLM API with spiky traffic.**

**A.** Private subnets for tasks, ALB in public subnets, NAT or VPC endpoints for egress, Secrets Manager for keys, task IAM role with least privilege, target-tracking autoscaling on CPU and ALB request count per target, Fargate Spot for non-critical workers, CloudWatch alarms on 5xx and latency, and a token budget per request to bound LLM cost.

## [549. AWS Lambda for AI (Light)](../../ai-engineer-notes/20-deployment/549-aws-lambda-for-ai-light.md)

**Q. Tricky interview question**

**Q**: "Your Lambda LLM function works but p99 latency spikes to 6 seconds a few times an hour. Why and what do you do?"

**A.** Cold starts: a new execution environment must download the package, start the runtime, and run init code (imports of LangChain, SDK clients). Fix: keep the package small, lazy-import heavy libs, increase memory (this also gives more CPU), use provisioned concurrency for the latency-critical path, or move to ECS if traffic is steady. Also check whether the LLM provider itself is slow; compare Lambda `Init Duration` in logs with the LLM call time.

**Q1. What is the maximum run time of a Lambda function?**

**A.** 15 minutes.

**Q2. What is a cold start?**

**A.** The extra delay when Lambda creates a new execution environment, loads code, and runs init code before the first request.

**Q3. Why is Lambda a poor fit for streaming LLM responses to end users?**

**A.** Classic API Gateway buffers responses; streaming requires Function URLs with response streaming and a supported runtime, and connection time still counts toward the timeout. Long chats are better on ECS.

**Q4. How do you avoid reprocessing messages when only some SQS records fail?**

**A.** Enable `ReportBatchItemFailures` and return `batchItemFailures` with the failed message IDs, plus a dead-letter queue.

**Q5. When does Lambda cost more than ECS for an LLM service?**

**A.** When the function waits a long time on the LLM (you pay for the whole duration at full memory price) at high steady volume. Compute: 1 GB x 10 s waiting per request across millions of requests exceeds a small always-on Fargate task that handles many concurrent requests via async.

## [550. AWS Bedrock Basics](../../ai-engineer-notes/20-deployment/550-aws-bedrock-basics.md)

**Q. Tricky interview question**

**Q**: "Locally your Bedrock code works, but in ECS it returns AccessDeniedException. Same code, same model. Why?"

**A.** Locally you used your own admin credentials; in ECS the **task role** (not the execution role) is used. The task role lacks `bedrock:InvokeModel` (or `InvokeModelWithResponseStream`) on that model ARN, or the model access was never enabled in that account and region. Also check any service control policies and VPC endpoint policies. Fix: grant least-privilege permission on the specific model ARN to the task role.

**Q1. What is Amazon Bedrock?**

**A.** A managed service giving API access to multiple foundation models, with IAM security, guardrails and no infrastructure to manage.

**Q2. What is the difference between `bedrock` and `bedrock-runtime` clients?**

**A.** `bedrock` is for management (list models, customization jobs); `bedrock-runtime` is for inference (`converse`, `invoke_model`).

**Q3. Why use `converse` instead of `invoke_model`?**

**A.** `converse` has one request/response shape across models, so switching models is a config change; `invoke_model` needs each model's own body format.

**Q4. What are Bedrock Guardrails?**

**A.** Configurable filters for denied topics, harmful content, PII masking and grounding checks applied to inputs and outputs.

**Q5. Compare Bedrock with calling the provider API directly for a regulated customer.**

**A.** Bedrock keeps traffic in AWS (VPC endpoints/PrivateLink), uses IAM instead of shared keys, gives CloudTrail audit, and consolidates billing. Direct APIs may release new features earlier and sometimes cost differently. For regulated data, Bedrock usually wins; for newest features, direct may.

## [551. AWS SageMaker Basics](../../ai-engineer-notes/20-deployment/551-aws-sagemaker-basics.md)

**Q. Tricky interview question**

**Q**: "SageMaker endpoint is healthy but 20% of requests time out under load. Instances look idle. Why?"

**A.** Real-time endpoints have a 60 second invocation limit and the container may have too few worker processes, so requests queue inside the container while GPU/CPU metrics look average. Also a long generation (`max_new_tokens` large) holds the worker. Fix: use the latency and `InvocationsPerInstance` metrics for autoscaling, enable response streaming or async inference for long outputs, tune container concurrency (e.g. continuous batching in the serving framework), and cap output tokens.

**Q1. What is a SageMaker endpoint?**

**A.** A managed, always-on HTTPS service that serves a model on chosen instances.

**Q2. Name the endpoint types.**

**A.** Real-time, serverless (scale to zero, no GPU), asynchronous (queue plus S3 output for large or slow jobs), and batch transform for offline bulk scoring.

**Q3. When choose SageMaker over Bedrock?**

**A.** When you need your own fine-tuned or open model, special hardware, custom containers, or full control of the serving stack.

**Q4. How do you scale a SageMaker endpoint?**

**A.** Application Auto Scaling target-tracking on `SageMakerVariantInvocationsPerInstance`, with min and max instance counts and cooldowns.

**Q5. How do you roll out a new model version safely?**

**A.** Create a new endpoint config and update the endpoint with a blue/green deployment policy, canary traffic shifting, CloudWatch alarms and automatic rollback.

## [552. Deploy on Railway (Easy)](../../ai-engineer-notes/20-deployment/552-deploy-on-railway-easy.md)

**Q. Tricky interview question**

**Q**: "Your Railway app costs ten times more than expected, although traffic is low. Why?"

**A.** Usage-based billing charges for memory and CPU time while the service runs, so an app that loads a large model or embeddings into memory, keeps many worker processes, or has a runaway background loop costs a lot even with little traffic. Also LLM API tokens are billed separately by the provider, and a retry loop on errors can multiply calls. Fix: reduce workers and memory, check usage metrics, add rate limits and `max_tokens`, set spend limits in the dashboard and at the LLM provider, and consider sleeping or scaling down non-production environments.

**Q1. Why must the app bind to `0.0.0.0` and use `$PORT`?**

**A.** The platform's proxy forwards traffic to the container on the port it assigns; `127.0.0.1` is reachable only inside the container.

**Q2. How do you keep secrets safe on Railway?**

**A.** Use the Variables tab (or shared and sealed variables), never commit them, and rotate keys if leaked.

**Q3. How do you do database migrations on deploy?**

**A.** Run them in a pre-deploy command (for example `alembic upgrade head`) so a failed migration stops the release before traffic moves.

**Q4. How does Railway handle a bad deploy?**

**A.** A healthcheck failure keeps the old deployment active, and you can roll back to a previous deployment from the dashboard.

**Q5. When should you move from Railway to AWS ECS?**

**A.** When you need VPC/private networking, compliance, fine-grained IAM, GPUs, regional control, or much cheaper cost at scale. Keep a Dockerfile and 12-factor config from day one so the move is only a deployment change.

## [553. Deploy on Render](../../ai-engineer-notes/20-deployment/553-deploy-on-render.md)

**Q. Tricky interview question**

**Q**: "After every deploy your users see 502 errors for a few seconds, even though Render does zero-downtime deploys. Why?"

**A.** Zero-downtime only works if the new instance passes the health check and the old one drains. Common causes: no `healthCheckPath` (traffic is sent before the app is ready, for example while loading an index), the app ignoring SIGTERM so in-flight requests are cut, or very slow startup. Fix: add a readiness-style `/health`, lazy or fast startup, handle SIGTERM gracefully (finish requests), and keep a retry on the client side.

**Q1. What is a Render Blueprint?**

**A.** A `render.yaml` file that defines services, databases and env vars as code.

**Q2. Web service vs background worker?**

**A.** A web service receives HTTP and has a public URL; a background worker runs continuously without HTTP, for queue consumers.

**Q3. How do you keep secrets out of `render.yaml`?**

**A.** Use `sync: false` so the value is set in the dashboard, or environment groups and secret files.

**Q4. How can you test pull requests?**

**A.** Preview environments create a temporary copy of the Blueprint services per PR.

**Q5. Compare Render and Railway for an AI API.**

**A.** Both are PaaS with Git deploys and managed Postgres. Render is strong on Blueprints, background workers, cron jobs and predictable instance-based pricing; Railway on speed and usage-based pricing. Choice depends on pricing model, team familiarity and needed features; neither offers GPUs the way SageMaker does (check current offerings).

## [554. Nginx for AI API](../../ai-engineer-notes/20-deployment/554-nginx-for-ai-api.md)

**Q. Tricky interview question**

**Q**: "Streaming works locally and in Docker, but in production the answer appears all at once after 20 seconds. Nothing is wrong in code. What is it?"

**A.** Something between the app and the browser is buffering: Nginx `proxy_buffering on` (default), a CDN, or gzip compression holding chunks. Check each hop. Fix: `proxy_buffering off` for the route or send `X-Accel-Buffering: no`, disable gzip for `text/event-stream`, and check that the load balancer or CDN supports streaming (and idle timeouts are large enough).

**Q1. What is a reverse proxy?**

**A.** A server that receives client requests and forwards them to backend servers, hiding them and adding TLS, caching, limits and balancing.

**Q2. Why use Nginx in front of uvicorn?**

**A.** TLS termination, protection from slow clients, rate limiting, static files, multiple upstreams and better logging.

**Q3. Which timeout breaks long LLM calls?**

**A.** `proxy_read_timeout` (default 60 s): the time between two reads from the upstream. Raise it for slow answers.

**Q4. How do you rate limit by IP in Nginx?**

**A.** `limit_req_zone $binary_remote_addr zone=perip:10m rate=10r/s;` plus `limit_req zone=perip burst=20 nodelay;` in the location.

**Q5. How do you make Nginx upstream failover work well for non-idempotent LLM POST calls?**

**A.** By default Nginx does not retry non-idempotent requests (POST) on other servers after they were sent, which protects against duplicate LLM spend. Keep that, or set `proxy_next_upstream` deliberately with `error timeout` only and use idempotency keys in the app, because a retry doubles token cost.

## [555. Load Balancer for AI](../../ai-engineer-notes/20-deployment/555-load-balancer-for-ai.md)

**Q. Tricky interview question**

**Q**: "Four instances show 25% CPU each but users still see slow responses and 504s on one instance. Why?"

**A.** Round robin ignores request cost. One instance may have received several very long prompts, so its event loop and its LLM connections are saturated even though the average CPU is low (the work is mostly waiting on I/O). Use least outstanding requests, limit per-instance concurrency (semaphore), scale on request count per target or latency instead of CPU, and put long jobs on a queue.

**Q1. What does a load balancer do?**

**A.** Distributes requests across healthy backend instances for availability and even load.

**Q2. Layer 4 vs layer 7 load balancing?**

**A.** L4 (NLB) forwards TCP/UDP without reading HTTP; L7 (ALB) understands HTTP, so it can route by path/header and do health checks per route.

**Q3. Why is round robin poor for LLM workloads?**

**A.** Request cost varies widely (tokens, tool calls), so equal counts do not mean equal load. Least outstanding requests adapts.

**Q4. What is connection draining?**

**A.** When an instance is removed, the LB stops sending new requests but lets in-flight ones finish within the deregistration delay.

**Q5. How would you design load balancing across multiple LLM providers with rate limits?**

**A.** A gateway layer (LiteLLM-style or custom) with per-provider rate-limit tracking, weighted routing, retry with backoff on 429/5xx, fallback order, circuit breakers, and logs of tokens and cost per provider; keep idempotency in mind so retries do not double-bill.

## [556. Auto Scaling for AI](../../ai-engineer-notes/20-deployment/556-auto-scaling-for-ai.md)

**Q. Tricky interview question**

**Q**: "Traffic doubles suddenly. Autoscaling adds tasks, but errors continue for 3 minutes. Why, and how do you fix it?"

**A.** Scaling is not instant: metrics are aggregated per minute, new tasks must be provisioned, pull the image and load models or indexes, and pass health checks. Meanwhile existing tasks are overloaded. Fix: scale out aggressively and scale in slowly, keep headroom (target ~50-60% of capacity), smaller images and faster startup, scheduled pre-warming for known peaks, load shedding with 503 and Retry-After, and a queue for non-interactive work. Also check that the LLM provider rate limit is not the real bottleneck.

**Q1. What is horizontal vs vertical scaling?**

**A.** Horizontal adds more instances; vertical makes one instance bigger. Autoscaling usually means horizontal.

**Q2. What is target tracking?**

**A.** A policy that keeps a metric (like requests per target) near a target value by adding or removing capacity automatically.

**Q3. Why are cooldowns used?**

**A.** To avoid flapping: scaling again before the previous change has taken effect.

**Q4. Why not scale on CPU for LLM API apps?**

**A.** They mostly wait on network I/O, so CPU stays low while requests queue; use concurrency, request count or latency.

**Q5. How do you scale a GPU-hosted model endpoint?**

**A.** Scale on invocations per instance or GPU utilisation, account for slow startup (loading weights can take minutes), keep a minimum warm, use batching in the server to raise throughput per GPU, and consider queue-based async inference for bursts. Costs are high per instance, so scale-in must be careful but not too slow.

## [557. Health Checks for AI](../../ai-engineer-notes/20-deployment/557-health-checks-for-ai.md)

**Q. Tricky interview question**

**Q**: "After a deploy, the new pods are 'healthy' but the first 30 requests all time out. Health checks pass. What happened?"

**A.** The check only proved the process was up, not that the model/index/cache was warm. Fix with a readiness gate that flips only after the index is loaded and a warm-up query ran, plus a startup probe so liveness does not kill a slow-loading pod, and `maxUnavailable: 0` rolling updates.

**Q1. Liveness vs readiness?**

**A.** Liveness = should I restart this? Readiness = should I send traffic to this?

**Q2. What status code means "not ready"?**

**A.** 503 Service Unavailable.

**Q3. Why cache the readiness result for a few seconds?**

**A.** Many probers (LBs, K8s, monitors) can hit it often; caching avoids dependency pings multiplying under load.

**Q4. How do you detect LLM provider outages without paying per probe?**

**A.** Background canary with a tiny prompt every few minutes, plus circuit breaker on real traffic errors; expose status in a degraded field.

**Q5. Design health for a RAG service with an optional reranker.**

**A.** Required deps (vector DB, LLM config) gate readiness; optional deps (reranker) only mark "degraded" and the code falls back to plain retrieval, so you do not drop out of rotation for a non-critical component.

## [558. Graceful Shutdown for AI](../../ai-engineer-notes/20-deployment/558-graceful-shutdown-for-ai.md)

**Q. Tricky interview question**

**Q**: "You added graceful shutdown, but users still see errors during deploys. Why?"

**A.** Race between SIGTERM and the load balancer. The LB may keep sending requests for a few seconds after the pod is told to stop. Fix: flip readiness to 503 first, sleep a few seconds (or use a `preStop` hook) before closing the listener, and set the LB deregistration delay. Also make sure the proxy (Nginx) does not buffer or cut streams.

**Q1. What signal does Kubernetes/ECS send first?**

**A.** SIGTERM, then SIGKILL after the grace period.

**Q2. Why can't you catch SIGKILL?**

**A.** The kernel kills the process directly; no handler runs.

**Q3. How do you avoid losing a long background job?**

**A.** Checkpoint progress, make jobs idempotent, and use a queue (SQS/Celery/Redis) so another worker retries.

**Q4. Why re-raise `CancelledError`?**

**A.** Swallowing it breaks asyncio cancellation and the task never really stops.

**Q5. Design deploys for a streaming chat product with zero cut streams.**

**A.** Rolling or blue-green deploy, readiness flips first, long preStop/drain (longer than the max stream), sticky nothing, clients auto-reconnect with `Last-Event-ID` and server-side conversation state in Redis so a reconnect continues.

## [559. CI/CD for AI Apps](../../ai-engineer-notes/20-deployment/559-cicd-for-ai-apps.md)

**Q. Tricky interview question**

**Q**: "All your tests pass in CI but production accuracy drops after a deploy. Nothing in code changed except a dependency bump. How can this happen and how do you prevent it?"

**A.** LLM apps depend on non-code behaviour: a transitive bump (tokenizer, text splitter, embedding library) can change chunk boundaries or embeddings, shifting retrieval. Unit tests with mocks do not see this. Prevent with: pinned/locked dependencies (`uv.lock`/`requirements.txt` with hashes), an eval gate on a golden set that exercises real retrieval, and canary rollout with live quality metrics and auto-rollback.

**Q1. What does CI stand for and do?**

**A.** Continuous Integration: automatically build and test each change.

**Q2. Why tag Docker images with the commit SHA?**

**A.** Traceability and easy rollback.

**Q3. How do you test LLM code without paying for API calls?**

**A.** Mock or fake the model for logic tests; use a small, cached real eval for quality.

**Q4. What is an eval gate?**

**A.** A CI step running a fixed dataset and failing if a metric (accuracy, faithfulness, cost per query) drops below a threshold or regresses vs baseline.

**Q5. Design a CI/CD pipeline for a RAG app where prompts change daily.**

**A.** Prompts in version control; PR triggers lint, unit, then eval on golden set with metric thresholds and a cost-per-query cap; merge builds an immutable image; staging smoke test; canary 5% to prod with online metrics; auto-rollback via previous SHA; secrets from a vault, never in the repo.

## [560. GitHub Actions for AI](../../ai-engineer-notes/20-deployment/560-github-actions-for-ai.md)

**Q. Tricky interview question**

**Q**: "Your Actions eval job is flaky: sometimes accuracy is 0.84, sometimes 0.90 on the same commit. How do you fix the gate?"

**A.** LLM output is non-deterministic. Set `temperature=0` and a seed where supported, increase the eval set so one case moves the score less, run each case several times and use the mean, gate on a tolerance versus baseline (e.g. drop > 2 points) instead of an absolute line, and cache model responses for unchanged inputs. Do not retry until green, because that hides real regressions.

**Q1. Where do workflow files live?**

**A.** `.github/workflows/*.yml`.

**Q2. How do you store API keys?**

**A.** Repository/Environment secrets, referenced as `${{ secrets.NAME }}`.

**Q3. Why use OIDC for AWS?**

**A.** Short-lived tokens, no stored access keys to leak or rotate.

**Q4. How do you stop paid evals from running on unrelated changes?**

**A.** `paths` filters, path-based conditional jobs, and `workflow_dispatch` for manual runs.

**Q5. Design a workflow where prompt changes need evals but docs changes do not, with approval for prod.**

**A.** Trigger on `pull_request` with path filters; eval job gated on prompt/retrieval paths; deploy job `needs: eval`, uses `environment: production` with required reviewers; `concurrency` group serializes deploys; artifacts store eval results for comparison.

## [561. Testing AI Apps in CI](../../ai-engineer-notes/20-deployment/561-testing-ai-apps-in-ci.md)

**Q. Tricky interview question**

**Q**: "You set `temperature=0` but your CI eval still varies between runs. Why, and does it matter?"

**A.** temperature=0 reduces but does not guarantee determinism: GPU floating-point ordering, batching, silent model updates by the provider, and tool/retrieval nondeterminism (ANN search ties, changing index) all introduce drift. It matters for gating, so use a tolerance band, larger sample, pin the model snapshot version, fix a seed where offered, and keep retrieval fixtures frozen.

**Q1. Why mock the LLM in unit tests?**

**A.** Speed, zero cost, determinism, and no dependence on network or rate limits.

**Q2. What is a contract test for LLM output?**

**A.** Validating the response against a schema (Pydantic/JSON schema) rather than exact text.

**Q3. How do you test retrieval?**

**A.** Fixed small corpus plus labelled queries; measure recall@k/MRR and assert thresholds.

**Q4. How do you test for prompt injection?**

**A.** Adversarial cases in the suite (e.g. "ignore previous instructions") asserting the output still follows the schema and does not leak the system prompt.

**Q5. Design a CI test strategy that keeps cost under $1 per PR.**

**A.** Mock-heavy unit layer (free); a 30-case eval on a small model with response caching and path filters; budgets enforced by counting tokens and failing above a cap; nightly bigger eval instead of per-PR; LLM-as-judge only for sampled cases.

## [562. Model Version Management](../../ai-engineer-notes/20-deployment/562-model-version-management.md)

**Q. Tricky interview question**

**Q**: "Provider announces deprecation of your pinned model in 60 days. Embeddings are from the same provider. What is your plan?"

**A.** Treat chat and embeddings separately. Chat: eval candidates on the golden set, compare cost/latency, canary, then switch via config. Embeddings: new model means new vector space, so build a parallel collection (re-embed all docs, budget the token cost), evaluate retrieval recall on the new index, dual-read or shadow-test, then flip an alias. Keep the old index until confidence is high. Start early because re-embedding millions of chunks takes time and money.

**Q1. Why pin model versions?**

**A.** Reproducible behaviour and costs; avoid surprise changes.

**Q2. Why log the model id with each request?**

**A.** To correlate quality or cost changes to a model switch and to debug.

**Q3. How do you roll back a bad model change quickly?**

**A.** Model id lives in config/flags, so flip it back without a redeploy; keep the old version available.

**Q4. What is shadow testing?**

**A.** Send real traffic also to the candidate, discard its output to users, compare offline.

**Q5. How to keep prompts and models consistent across versions?**

**A.** Version prompt+model+params as one release unit, store eval results per unit, and promote the unit together; different models often need prompt tweaks.

## [563. Prompt Version Control](../../ai-engineer-notes/20-deployment/563-prompt-version-control.md)

**Q. Tricky interview question**

**Q**: "You rolled back the prompt to v3 but users still see v4 behaviour for several minutes. Why, and how do you fix it?"

**A.** The app caches prompts with a TTL, and each replica has its own cache. Rollback moved the alias in the store, but replicas keep the old text until the TTL expires. Fixes: short TTL (30-60 s), cache invalidation via pub/sub or a version-poll endpoint, or include the version in the cache key and read the alias version cheaply on each request. Also confirm no in-flight conversation pinned itself to v4 (sticky versions per session are sometimes intentional).

**Q1. Why version prompts at all?**

**A.** Prompts change model behaviour as much as code does. Versioning gives history, review, rollback, reproducibility and A/B testing.

**Q2. What is a prompt alias?**

**A.** A movable name like `production` or `staging` that points to a specific immutable version. Deploy and rollback are just alias moves.

**Q3. Where should prompts live: code repo or a registry?**

**A.** Repo (Git) gives review and CI but needs redeploy. A registry or DB allows fast changes and rollback but needs access control and audit. Many teams keep prompts in Git, run evals in CI, and sync to a registry for runtime.

**Q4. How do you test a new prompt version safely?**

**A.** Run it on a golden eval set (with LLM-as-judge or exact-match metrics), then shadow traffic or a canary (5-10%), compare quality, latency and cost, and only then promote.

**Q5. (Hard) How do you handle prompts that depend on a specific model version?**

**A.** Store model name and parameters (temperature, max_tokens) in the version metadata, treat (prompt, model, params) as one deployable unit, and re-run evals whenever the provider updates the model. Pin dated model snapshots where available so behaviour does not drift silently.

## [564. Blue-Green AI Deployment](../../ai-engineer-notes/20-deployment/564-blue-green-ai-deployment.md)

**Q. Tricky interview question**

**Q**: "Green passes all tests and the flip goes fine, yet two days later accuracy drops. Blue is gone. What went wrong?"

**A.** Offline evals and short canaries miss slow drifts: new document types, seasonal queries, the provider silently updating an unpinned model alias, or rate-limit/cache effects at full load. Mitigation: keep Blue for a defined soak period, pin model snapshot versions, run continuous online evals (sampled LLM-as-judge) on production, track quality metrics per version, and keep infra as code so Blue can be rebuilt quickly.

**Q1. What is blue-green deployment?**

**A.** Two identical environments; one serves users, the other holds the new release. Traffic switches in one step and can switch back.

**Q2. Blue-green vs canary?**

**A.** Blue-green flips all traffic at once (fast rollback, needs double capacity). Canary shifts traffic gradually (limits blast radius, slower). Often combined: green receives canary traffic first.

**Q3. What counts as an "environment" in an AI app?**

**A.** App code, model + parameters, prompt version, retriever/vector index, tool configs, and guardrails. All should change together and be versioned.

**Q4. What is shadow traffic and why is it useful for LLMs?**

**A.** Real requests are copied to green; its answers are only logged and compared. LLM outputs are non-deterministic, so compare with semantic similarity or a judge, not exact match.

**Q5. (Hard) Costs double during shadowing. How do you control that?**

**A.** Sample (e.g. 5-10%) of traffic, shadow only a representative slice, use cheaper judge models, cache repeated queries, and limit shadow time to a few hours. The cost of a bad release usually exceeds it.

## [565. Monitoring in Production](../../ai-engineer-notes/20-deployment/565-monitoring-in-production.md)

**Q. Tricky interview question**

**Q**: "Dashboards are all green (latency, errors), but support says answers got worse this week. What do you check?"

**A.** Green infra metrics do not measure quality. Check: provider model alias changed silently, prompt or index version changed (log versions), retrieval hit-rate and chunk scores dropped, input distribution shifted (new product categories), context truncation (token counts near limit), and user feedback trends. Replay a golden set against production nightly and alert on score regression. Add online sampling with LLM-as-judge.

**Q1. What are the three pillars of observability?**

**A.** Metrics, logs, and traces.

**Q2. Why p95 instead of average latency?**

**A.** Averages hide the slow tail. p95 means 95% of requests are faster than this value, which reflects user pain better.

**Q3. What LLM-specific metrics matter?**

**A.** Tokens in/out, cost per request, time to first token (streaming), tool-call failure rate, retrieval hit rate, guardrail triggers, hallucination/judge scores, cache hit rate.

**Q4. How do you monitor quality without labelled data?**

**A.** Sample production traffic, score with LLM-as-judge against rubrics, collect user feedback, track proxy signals (retries, rephrased questions, thumbs down), and compare versions on the same sample.

**Q5. (Hard) How do you avoid privacy risk while debugging with traces?**

**A.** Redact PII before logging, store full traces short-term with access control, hash user IDs, keep retention limits, and let engineers view raw text only via audited tooling. Consider on-prem tracing for sensitive data.

## [566. Cost Monitoring in Production](../../ai-engineer-notes/20-deployment/566-cost-monitoring-in-production.md)

**Q. Tricky interview question**

**Q**: "Your per-request cost looks flat, but the monthly bill doubled. Why?"

**A.** Volume or hidden multipliers. Check: retries (failures billed too in some cases), agent loops producing more calls per request, a background job (re-embedding, evals) not tagged to a feature, cache hit rate falling (prompt prefix changed), longer conversation histories (cost per turn grows with context), and output length growth. Track cost per business event (per classification, per resolved ticket) and per feature, not just per call.

**Q1. How is LLM API cost calculated?**

**A.** input_tokens x input price + output_tokens x output price, usually per 1M tokens. Some providers discount cached input tokens.

**Q2. Where do you get token counts in production?**

**A.** From the provider response `usage` field (authoritative). Use a tokenizer such as tiktoken only for pre-call estimates.

**Q3. What dimensions should costs be tagged with?**

**A.** Tenant, user, feature/endpoint, model, prompt version, environment, and request ID.

**Q4. How do you enforce a budget without breaking user experience?**

**A.** Soft limit alerts first, then graceful degradation (cheaper model, shorter outputs, cached answers, queue for batch), and only then hard block with a clear message.

**Q5. (Hard) Design a cost-control system for a multi-tenant AI SaaS.**

**A.** Gateway that counts tokens per tenant in Redis (atomic), pre-checks budgets using estimated tokens, post-records actual usage, supports plan-based quotas, anomaly detection (spend 3x of the 7-day average), per-feature dashboards, automatic model routing by difficulty, and monthly invoices built from the usage table. Include idempotency so retries do not double-count.

## [567. Rate Limiting AI API](../../ai-engineer-notes/20-deployment/567-rate-limiting-ai-api.md)

**Q. Tricky interview question**

**Q**: "You limit users to 10 req/min, but the provider still returns 429 during peaks. Why?"

**A.** Your per-user limits do not bound the aggregate. 1,000 users x 10 req/min = 10,000 req/min, above the provider's organisation limit (and TPM is often hit before RPM). You need a global limiter (outbound) in front of the provider plus a queue with priorities, backoff with jitter, multiple provider keys/regions or fallback models, and capacity planning. Also streaming and long outputs hold tokens-per-minute budget longer than expected.

**Q1. Why do AI APIs need rate limits?**

**A.** To control cost, prevent abuse, keep fairness among users, and stay within provider quotas.

**Q2. What do RPM and TPM mean?**

**A.** Requests per minute and tokens per minute: the two limits most LLM providers enforce.

**Q3. Compare fixed window, sliding window, and token bucket.**

**A.** Fixed window is simple but allows bursts at window edges (2x). Sliding window is smoother but costs more memory. Token bucket allows controlled bursts and a steady refill rate, which is the common choice.

**Q4. What HTTP status and headers do you return when limited?**

**A.** 429 Too Many Requests with `Retry-After`, and often `X-RateLimit-Limit/Remaining/Reset` headers.

**Q5. (Hard) How do you rate limit tokens when output length is unknown before the call?**

**A.** Reserve an estimate (prompt tokens + `max_tokens`) up front, then refund or charge the difference after the response using actual usage. Setting `max_tokens` bounds the worst case. For streaming, account as chunks arrive or on completion.

## [568. AI API Security](../../ai-engineer-notes/20-deployment/568-ai-api-security.md)

**Q. Tricky interview question**

**Q**: "You added a filter that blocks the phrase 'ignore previous instructions'. Attackers still succeed. Why?"

**A.** Blocklists are trivially bypassed (paraphrase, other languages, encodings, instructions hidden in documents or images). Prompt injection cannot be fully solved by filtering text. Use defence in depth: least-privilege tools, tenant-scoped data access enforced outside the model, schema-validated outputs, separate untrusted data from instructions, human approval for side effects, output scanning, monitoring, and assume the model can be tricked, so make the damage limited.

**Q1. What is prompt injection?**

**A.** Malicious text that makes the model follow attacker instructions instead of the developer's. Direct: typed by the user. Indirect: hidden in documents, web pages, or emails the app retrieves.

**Q2. Why must API keys be hashed or kept in a secret manager?**

**A.** A database or repo leak would otherwise expose them. Store hashes of customer keys; keep provider keys in a vault or environment, never in client code.

**Q3. How do you stop one tenant seeing another's data in RAG?**

**A.** Enforce tenant filters in the retrieval layer using the authenticated tenant ID (metadata filter or separate indexes/namespaces), not in the prompt.

**Q4. What is excessive agency?**

**A.** Giving an LLM agent more tool power than needed (write access, payments). Limit with allowlists, scoped credentials, read-only defaults, and approval steps.

**Q5. (Hard) Design defences for an agent that reads emails and can send emails.**

**A.** Treat email content as untrusted; no send tool without human approval or strict recipient allowlist; separate read-only and send contexts; strip hidden content; output checks for exfiltration (URLs, addresses); rate limit sends; log and alert; test with red-team prompts. Assume injection succeeds and restrict blast radius.

## [569. GDPR for AI Apps](../../ai-engineer-notes/20-deployment/569-gdpr-for-ai-apps.md)

**Q. Tricky interview question**

**Q**: "A user asks to be forgotten, but their data was used to fine-tune your model. What do you do?"

**A.** Erasing from the dataset is easy; removing influence from trained weights is hard (machine unlearning is not a solved, routine process). Practical approach: avoid training on identifiable data in the first place (anonymise or use consent), keep dataset lineage so you know which models used whose data, retrain/refresh on a schedule excluding erased users, and document the approach with legal counsel. Prefer RAG for personal data, since deleting a document row/vector truly removes it from future answers.

**Q1. What counts as personal data in an AI app?**

**A.** Anything that identifies or can identify a person: name, email, phone, IP, device ID, location, and free text in chats that reveals identity. Embeddings derived from personal text can also be personal data.

**Q2. What is data minimisation?**

**A.** Collect and send only the data needed for the purpose. Example: send the product description to the LLM, not the importer's name.

**Q3. Which user rights matter most for AI apps?**

**A.** Access, rectification, erasure, portability, objection, and rights about solely automated decisions with significant effects.

**Q4. Is sending data to an LLM provider allowed?**

**A.** Possibly, if you have a lawful basis, a DPA, appropriate transfer safeguards (e.g. SCCs or EU region) and settings that prevent training on your data. Check each provider's current terms with legal counsel.

**Q5. (Hard) How do you design RAG so erasure is reliable?**

**A.** Put `user_id`/`tenant_id` and `source_id` in metadata on every chunk, record ingestion lineage, delete by filter, invalidate caches (semantic cache keys), purge traces/logs by retention policy, and verify with a post-deletion search test. Keep an inventory of all stores.

## [570. AI Production Checklist](../../ai-engineer-notes/20-deployment/570-ai-production-checklist.md)

**Q. Tricky interview question**

**Q**: "Everything on your checklist is green and you launch. Within an hour, answers are subtly wrong for a new product category. What did the checklist miss?"

**A.** Checklists cover known risks; evals only cover the distribution you tested. This is a distribution shift. Add: production sampling with LLM-judge scoring, feedback buttons, alerts on low retrieval scores and low-confidence rate, "unknown category" detection, fast human escalation, and a loop that turns production failures into new eval cases. A checklist is a floor, not a guarantee, which is why post-launch monitoring and a rollback path are on it.

**Q1. Name five things to verify before launching an LLM app.**

**A.** Eval pass, timeouts and fallbacks, auth and tenant isolation, cost caps, and monitoring with rollback.

**Q2. What is a fallback and when is it used?**

**A.** A secondary model or a degraded response used when the primary fails or times out. Example: switch to a backup model, or return cached/human-review result.

**Q3. Liveness vs readiness probe?**

**A.** Liveness says the process is alive (restart if not). Readiness says it can serve traffic (dependencies OK); failing readiness removes it from the load balancer without restarting.

**Q4. Why set `max_tokens`?**

**A.** It bounds output cost and latency, and prevents runaway generation.

**Q5. (Hard) How would you build a quality gate in CI for prompt changes?**

**A.** Keep a versioned golden dataset, run candidate prompt/model on it in CI, compute metrics (exact match, schema validity, judge score, token count, latency), compare against the production baseline, fail the build on regression beyond a margin, and publish a diff report. Fix random seeds/temperature 0 where possible and run multiple trials for noisy tasks.
