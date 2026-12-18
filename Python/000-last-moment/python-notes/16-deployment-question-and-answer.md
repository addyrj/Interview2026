# Deployment Q&A

## Important scenario Q&A

**Q. A service works locally but startup fails in the new image. What do you compare?**

**A.** Compare runtime version, installed packages, environment and startup command. Reproduce using the built image and only approved fixture configuration.

## [436. Deploying FastAPI on VPS](../../python-notes/16-deployment/436-deploying-fastapi-on-vps.md)

**Q1. Why not run uvicorn directly on port 80/443?**

**A.** Needs root for ports below 1024, has no TLS management, no buffering of slow clients, no static file serving, no rate limit. Nginx handles those and forwards to uvicorn on localhost. Also you can restart the app without dropping the public port.

**Q2. How do you make the app survive reboots and crashes?**

**A.** Run it as a systemd service with `Restart=on-failure` and `systemctl enable`. systemd starts it at boot and restarts it after a crash; `journalctl -u` gives the logs.

**Q3. How many workers?**

**A.** Start with `2 x CPU cores + 1` for sync-heavy apps; for async FastAPI, `CPU cores` is often enough because each worker handles many concurrent requests. Measure with a load test; memory (each worker loads the whole app) is usually the limit on a small VPS.

**Q4. How do you deploy with zero or low downtime?**

**A.** `gunicorn` reloads workers gracefully on `SIGHUP` (`systemctl reload`). For true zero downtime, run two app instances behind Nginx and restart one at a time, or use blue/green with a symlink switch.

**Q5. How do you secure a fresh VPS?**

**A.** SSH keys only, no root login, `ufw`/security group with 22/80/443, `fail2ban`, automatic security updates (`unattended-upgrades`), non-root app user, secrets outside git, and database port not exposed.

**Q. Tricky interview question**

```python
# What will this output? (APP_ENV is NOT set in the environment)
import os
env = os.getenv("APP_ENV", "dev")
debug = os.getenv("DEBUG", False)
print(env, debug, bool(os.getenv("DEBUG", "False")))
# Now imagine DEBUG=False is set in the systemd EnvironmentFile
```

**A.** With nothing set it prints `dev False True`. The third value is `True` even though the default text says "False": `os.getenv` returns the **string** `"False"`, and `bool("False")` is `True` because any non-empty string is truthy. The same happens if `DEBUG=False` is written in the systemd EnvironmentFile, so debug mode turns ON in production. Always parse booleans explicitly (`value.lower() in {"1","true","yes"}`) or let Pydantic Settings do it, since Pydantic converts `"False"` to the real `False`.

## [437. Gunicorn + Uvicorn — Production Deployment](../../python-notes/16-deployment/437-gunicorn-uvicorn.md)

**Q1. What is the difference between WSGI and ASGI?**

**A.** WSGI** (Web Server Gateway Interface): synchronous Python web standard. One request handled at a time per worker. Django, Flask. **ASGI** (Asynchronous Server Gateway Interface): async Python web standard. One worker handles multiple concurrent requests via async/await. FastAPI, Django 3.1+ Channels, Starlette. WSGI workers: block during DB I/O. ASGI workers: await I/O, handle other requests meanwhile. For async FastAPI: must use ASGI server (Uvicorn, Hypercorn, Daphne) — not WSGI (Gunicorn alone).

**Q2. Why use Gunicorn + Uvicorn together instead of just Uvicorn?**

**A.** Uvicorn alone is single-process — can't use multiple CPU cores. Gunicorn spawns multiple Uvicorn worker processes, enabling parallel CPU usage. Gunicorn also handles: graceful restarts (zero-downtime deploys), worker crash recovery (auto-respawn), max request limits (force-restart workers to prevent memory leaks), signal handling (SIGTERM/HUP). Alternative: `uvicorn --workers 4` (Uvicorn 0.12+) — similar but fewer management features. In Kubernetes: often use single Uvicorn process per pod + horizontal pod autoscaling instead.

**Q3. How do you do a zero-downtime deploy of a FastAPI app?**

**A.** Gunicorn supports graceful restarts: `kill -HUP $(cat gunicorn.pid)` — spawns new workers, old workers finish in-flight requests, then exit. In Docker/Kubernetes: rolling deploy — new pods start before old pods terminate. `SIGTERM` → Gunicorn sends each worker a graceful shutdown signal → workers finish current requests → exit. `graceful_timeout=30` gives workers 30 seconds. Key: `lifespan` handler in FastAPI for startup/shutdown logic. Kubernetes: `terminationGracePeriodSeconds: 60` > Gunicorn's graceful_timeout.

**Q4. What is the `HEALTHCHECK` in Dockerfile and why is it important?**

**A.** `HEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1` tells Docker/Kubernetes whether the container is healthy. Docker: only starts traffic after health check passes. Kubernetes: readinessProbe stops sending traffic to unhealthy pods; livenessProbe restarts hung pods. Your `/health` endpoint should check: can process requests (app is up), can reach DB (connection pool ok), can reach Redis. Return 200 for healthy, 503 for unhealthy. Without it: Kubernetes sends traffic to pods still starting up → 502 errors during deploys.

**Q5. What are environment variables best practices for production Python apps?**

**A.** (1) Never hardcode secrets — use env vars: `os.environ["API_KEY"]`. (2) Use Pydantic Settings: `class Settings(BaseSettings): api_key: str = Field(...)` — auto-reads from env, validates types, raises on missing. (3) `.env` file for development: `python-dotenv` loads it. Never commit `.env` to git — add to `.gitignore`. (4) In Docker: pass via `--env-file .env` or `environment:` in compose. (5) In Kubernetes: use Secrets (not ConfigMaps) for sensitive values — mounted as env vars or files. (6) Distinguish between config (DB URL, feature flags) and secrets (API keys, passwords).

**Q. Tricky interview question**

**Q**: If you have 4 CPU cores, how many Gunicorn workers should you run? What's the formula and why?

**A.** `(2 × num_cores) + 1 = 9 workers`** for 4 cores. The formula comes from Gunicorn's docs. The `2×` accounts for workers waiting on I/O (DB queries, HTTP calls) — while one worker waits for a DB response, others can process other requests. The `+1` is a buffer. For **I/O-heavy apps** (FastAPI + async): you might use fewer workers but more async tasks per worker. For **CPU-bound apps**: match workers to cores (GIL means extra workers don't help for CPU work). In containers: limit by memory too — each worker ~50-100MB for a FastAPI app.

## [438. Nginx + FastAPI Setup](../../python-notes/16-deployment/438-nginx-fastapi-setup.md)

**Q1. What is the difference between a forward proxy and a reverse proxy?**

**A.** A forward proxy sits in front of clients and hides them from servers (corporate proxy, VPN). A reverse proxy sits in front of servers and hides them from clients (Nginx before FastAPI). It gives TLS, load balancing, caching and one public entry point.

**Q2. Why must WebSockets or streaming need extra Nginx config?**

**A.** WebSockets need an HTTP/1.1 Upgrade handshake, so add `proxy_set_header Upgrade $http_upgrade;` and `proxy_set_header Connection "upgrade";`. For streaming/SSE responses add `proxy_buffering off;` so chunks reach the client immediately.

**Q3. How do you do load balancing in Nginx?**

**A.** Put several servers in an `upstream` block (`server 10.0.0.1:8000; server 10.0.0.2:8000;`). Default is round-robin; `least_conn` and `ip_hash` are alternatives. Add `max_fails` and `fail_timeout` for passive health checks.

**Q4. How do you get free HTTPS?**

**A.** Install certbot (`certbot --nginx -d api.example.com`). It obtains a Let's Encrypt certificate, edits the Nginx config and sets a systemd timer for automatic renewal every 60 days or so.

**Q5. How do you debug a 502 Bad Gateway?**

**A.** 502 means Nginx could not get a valid answer from upstream: the app is down, listens on a different port, or crashed. Check `systemctl status orders-api`, `curl 127.0.0.1:8000/health` on the server, and `/var/log/nginx/error.log`. A 504 means the app answered too slowly (raise `proxy_read_timeout` or fix the slow code).

**Q. Tricky interview question**

```python
# What will this output? (Nginx adds X-Forwarded-For: client, and the app is behind TWO proxies)
xff = "9.9.9.9, 10.0.0.5, 10.0.0.6"      # header value received by the app
parts = [p.strip() for p in xff.split(",")]
print(parts[0])
print(parts[-1])
```

**A.** It prints `9.9.9.9` and then `10.0.0.6`. Each proxy appends the address it received the request from, so the header is a chain. The **leftmost** entry is whatever the first client claimed, which an attacker can fake by sending their own `X-Forwarded-For`. The **rightmost** entry is the address of the last proxy's peer and cannot be spoofed by the client. Safe logic: walk from the right, skip addresses of your own trusted proxies, and take the first untrusted one. That is why uvicorn only reads the header when the direct peer is in `--forwarded-allow-ips`.

## [439. Supervisor Setup](../../python-notes/16-deployment/439-supervisor-setup.md)

**Q1. Supervisor vs systemd?**

**A.** Both restart services. systemd is built into the OS, handles boot order, sockets and cgroup limits, so it is the default on servers. Supervisor is portable, has simple INI config and `supervisorctl`, and works inside Docker. Using systemd to start Supervisor is also common.

**Q2. What do `autostart`, `autorestart` and `startsecs` mean?**

**A.** `autostart` starts the program when supervisord starts. `autorestart` (true/false/unexpected) decides if it is restarted after exit. `startsecs` is how long it must run to count as successfully started.

**Q3. How do you run many identical workers?**

**A.** Set `numprocs=4` and use `process_name=%(program_name)s_%(process_num)02d`, otherwise the names collide. Ports must differ per process if they bind sockets (use `%(process_num)d`), or use gunicorn which already manages workers.

**Q4. Why `stopasgroup` and `killasgroup`?**

**A.** A program that spawns children (gunicorn master and workers) leaves orphans if only the parent receives the signal. These options send the signal to the whole process group.

**Q5. How do you restart without losing in-flight requests?**

**A.** Use `stopsignal=TERM` with a generous `stopwaitsecs`; uvicorn/gunicorn finish running requests on TERM. For zero downtime, run two instances behind Nginx and restart one at a time.

**Q. Tricky interview question**

```python
# Supervisor config says: startsecs=5, startretries=3, autorestart=true
# Your app crashes with an exception 1 second after every start.
# What status does `supervisorctl status` finally show, and why?
import time

def app() -> None:
    time.sleep(1)               # runs only 1 second
    raise RuntimeError("boom")  # then crashes
```

**A.** `FATAL`. A process must stay alive for `startsecs` (5 s) to be considered successfully started. Each crash before that is a failed start, so Supervisor shows `BACKOFF`, waits a growing delay, retries up to `startretries` (3) times, then gives up with `FATAL`. `autorestart=true` only applies to processes that already reached `RUNNING`. The fix is to read `stderr_logfile` (the real error), fix the bug, then `supervisorctl start api`. Also, an app that legitimately takes 10 s to boot needs `startsecs` below that or it will wrongly flip to BACKOFF.

## [440. Docker + Python Setup](../../python-notes/16-deployment/440-docker-python-setup.md)

**Q1. Image vs container?**

**A.** An image is a read-only template made of layers (like a class). A container is a running instance of it with a thin writable layer (like an object). Many containers can run from one image.

**Q2. Why order Dockerfile lines carefully?**

**A.** Each instruction is a cached layer. Once a layer changes, all later layers rebuild. Put rarely-changing steps (OS packages, `requirements.txt` install) first and frequently-changing steps (code copy) last.

**Q3. `CMD` vs `ENTRYPOINT`?**

**A.** `ENTRYPOINT` is the fixed executable; `CMD` gives default arguments that `docker run` can override. A common pattern is `ENTRYPOINT ["uvicorn"]` with `CMD ["main:app", ...]`, or just `CMD` alone for apps. Use the exec (JSON) form for both.

**Q4. How do you keep Python images small?**

**A.** Use `-slim`, `--no-cache-dir`, a `.dockerignore`, multi-stage builds (next topic), and no build tools in the final stage. A typical FastAPI image lands around 150-250 MB.

**Q5. How does data persist?**

**A.** Containers are disposable; the writable layer is deleted with the container. Use volumes (`-v pgdata:/var/lib/postgresql/data`) or external services (RDS, S3) for state.

**Q. Tricky interview question**

```dockerfile
# Dockerfile
FROM python:3.13-slim
WORKDIR /app
RUN echo "v1" > version.txt
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "-c", "print(open('/app/version.txt').read())"]
```
```python
# Question: you change only a comment in main.py and rebuild. Which steps are rebuilt, and what happens
# if you instead edit requirements.txt? Then: docker run is started with `-v $(pwd)/data:/app`
# - what does the container print?
```

**A.** Changing `main.py` invalidates the cache at `COPY . .`, so that layer and everything after it (`pip install`, `CMD` metadata) rebuild; the earlier layers are cached. Here pip reinstalls everything on every code change, which is the mistake from above. Changing `requirements.txt` also rebuilds from `COPY . .` on. With `-v $(pwd)/data:/app`, the bind mount **hides** the image's `/app` directory, so `version.txt` from the image is invisible and Python raises `FileNotFoundError` (unless `data/version.txt` exists on the host). A mount replaces the path inside the container, it does not merge with it.

## [441. Multi-Stage Docker Build](../../python-notes/16-deployment/441-multi-stage-docker-build.md)

**Q1. What does `COPY --from=builder` do?**

**A.** It copies files from an earlier stage (or even an external image like `--from=nginx:latest`) into the current stage. Only those files end up in the final image.

**Q2. How much smaller will the image be?**

**A.** It depends on dependencies. When compilers and build caches are removed, 40-70% is common (for example 900 MB to 250 MB). A pure-Python app with only wheels gains little; use `-slim` and `--no-cache-dir` anyway.

**Q3. How do stages and BuildKit caching interact?**

**A.** BuildKit builds independent stages in parallel and skips unused ones. You can add cache mounts: `RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt` to keep pip's download cache between builds without storing it in a layer.

**Q4. Slim vs alpine vs distroless for Python?**

**A.** Slim (Debian) is the safe default because manylinux wheels work. Alpine (musl) often forces source builds and can be slower. Distroless (`gcr.io/distroless/python3`) is smallest and has no shell, which is secure but harder to debug.

**Q5. How do you run tests in a stage?**

**A.** Add a `test` stage that includes dev dependencies and runs pytest, build it in CI with `--target test`, and build the default (runtime) stage for deployment so test tools never ship.

**Q. Tricky interview question**

```dockerfile
FROM python:3.13-slim AS builder
RUN pip install --no-cache-dir --prefix=/install fastapi
FROM python:3.13-slim
CMD ["python", "-c", "import fastapi"]
```
Question: the image builds, but `docker run` prints `ModuleNotFoundError: No module named 'fastapi'`. Why?

**A.** The final stage is a brand-new image. Nothing from `builder` is present unless you copy it: there is no `COPY --from=builder /install /usr/local`. The packages were installed in a stage whose layers are not part of the final image. Add the COPY line. Also remember that `--prefix=/install` creates `/install/lib/python3.13/site-packages/...` and `/install/bin/...`, so copying to `/usr/local` merges them into the standard locations on Python's path, and the Python minor version must be the same in both stages.

## [442. Docker Compose + FastAPI + DB](../../python-notes/16-deployment/442-docker-compose-fastapi-db.md)

**Q1. How do containers in Compose find each other?**

**A.** Compose creates a default bridge network for the project. Each service gets a DNS name equal to its service name, and containers on that network reach each other on the container port (e.g. `db:5432`), not the host-published port.

**Q2. `ports` vs `expose`?**

**A.** `ports: "8000:8000"` publishes a container port on the host. `expose` only documents/opens a port to other containers and is mostly informational, since services on the same network can already reach each other's ports.

**Q3. How do you handle secrets in Compose?**

**A.** Use a `.env` file kept out of git for dev. For production use Docker/Swarm secrets, or a platform secret manager (AWS Secrets Manager, Vault) and inject values at deploy time. Never bake them into the image or commit them.

**Q4. `volumes` vs bind mounts?**

**A.** A named volume is managed by Docker and is best for database data. A bind mount (`./app:/app`) maps a host folder, great for live code reload in development but not for production data.

**Q5. Is Compose good for production?**

**A.** Fine for a single server or small projects (with `restart: unless-stopped`). For multi-node, rolling updates and autoscaling use Kubernetes, ECS or Nomad. Compose files are still useful for local development and CI in those cases.

**Q. Tricky interview question**

```yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: old
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```
Question: you start the stack, then change `POSTGRES_PASSWORD` to `new` and run `docker compose up -d` again. Can you now log in with `new`?

**A.** No: you still need `old`. The `POSTGRES_*` variables are used only when the data directory is empty (first initialization). Once the `pgdata` volume contains a database, Postgres ignores them. Recreating the container (even with a new env value) keeps the same volume and the same password. To change it, run `ALTER USER app PASSWORD 'new'` inside the database, or (development only) delete the volume with `docker compose down -v` so initialization happens again, losing all data.

## [443. Deploy on AWS EC2](../../python-notes/16-deployment/443-deploy-on-aws-ec2.md)

**Q1. What is the difference between a Security Group and a Network ACL?**

**A.** A security group is a stateful firewall attached to the instance (return traffic is allowed automatically; allow rules only). A network ACL is a stateless firewall at the subnet level (rules for both directions, with allow and deny). Most apps use only security groups.

**Q2. How do you give an EC2 app access to S3 securely?**

**A.** Attach an IAM role with a least-privilege policy (for example `s3:PutObject` on one bucket) through an instance profile. The SDK reads temporary credentials from the instance metadata service. No access keys are stored anywhere.

**Q3. Public IP vs Elastic IP?**

**A.** A normal public IP is released when the instance stops. An Elastic IP is a static address you own until you release it and can re-attach to another instance. Behind a load balancer you do not need one on each instance.

**Q4. How would you scale this?**

**A.** Make the instance stateless (sessions in Redis, files in S3, DB in RDS), create an AMI or launch template, run several instances in an Auto Scaling Group behind an Application Load Balancer with `/health` checks, and scale on CPU or request count.

**Q5. EC2 vs Lambda vs ECS?**

**A.** EC2 gives full OS control and predictable cost for steady load but you patch and scale it. Lambda is pay-per-request with no servers but has time limits and cold starts. ECS/Fargate runs containers without managing servers and is the usual middle path.

**Q. Tricky interview question**

```python
# What will this output? (instance is t3.micro, you are in the CPU-credit "standard" mode)
import boto3
ec2 = boto3.client("ec2", region_name="ap-south-1",
                   aws_access_key_id="x", aws_secret_access_key="x")
print(ec2.meta.region_name)
print(type(ec2).__name__)
```

**A.** The first line prints `ap-south-1`; the second prints `EC2` because boto3 builds the client class dynamically from the service model (the class name is the service's, not `Client`). Creating the client makes **no network call**, so it works offline with dummy keys. The tricky AWS part in the comment: `t3`/`t2` instances are *burstable*. They earn CPU credits while idle and spend them under load. When credits run out in standard mode the CPU is throttled to the baseline (about 20% for t3.micro), so a load test that looks fine for 10 minutes can suddenly slow down. In t3 the default is "unlimited" mode, which keeps speed but bills extra.

## [444. Deploy on AWS Lambda](../../python-notes/16-deployment/444-deploy-on-aws-lambda.md)

**Q1. What is a cold start and how do you reduce it?**

**A.** The extra time to create a new environment, load the runtime and run module-level code. Reduce it with smaller packages, fewer imports (lazy-import rarely used modules), more memory (more CPU), a lighter runtime, provisioned concurrency (pre-warmed environments), or SnapStart where supported.

**Q2. What are Lambda's main limits?**

**A.** Timeout up to 15 minutes, memory 128 MB to 10 GB (CPU scales), zip package 50 MB (250 MB unzipped) or container image up to 10 GB, request/response payload about 6 MB for synchronous calls, and 1000 default concurrent executions per region (can be raised).

**Q3. How do you connect Lambda to a relational database safely?**

**A.** Put RDS Proxy in front to pool connections, cap concurrency, and create the engine at module scope with a small pool size (1-2). Alternatively use DynamoDB or an HTTP-based database.

**Q4. API Gateway REST vs HTTP API vs Function URL?**

**A.** HTTP API is cheaper and faster with simple features and payload v2. REST API has more features (API keys, usage plans, request validation, WAF integration). Function URL is a free built-in HTTPS endpoint for one function without gateway features.

**Q5. How are retries and failures handled?**

**A.** Synchronous (API Gateway): the caller sees the error and decides. Asynchronous (S3, EventBridge): Lambda retries twice and can send failures to a DLQ or on-failure destination. SQS: messages return to the queue after the visibility timeout; use batch item failures and a DLQ with a maximum receive count.

**Q. Tricky interview question**

```python
# What will this output on two consecutive WARM invocations?
counter = 0

def handler(event, context):
    global counter
    counter += 1
    return counter

# invocation 1 -> ?   invocation 2 (same environment) -> ?
# invocation 3 happens while 1 and 2 are still running at the same time -> ?
print(handler({}, None), handler({}, None))
```

**A.** Locally it prints `1 2`. In Lambda, invocation 1 and 2 return `1` and `2` only if they run in the **same** execution environment, because module-level variables survive between warm calls. One environment handles one request at a time, so if a third request arrives while the first two are running, AWS starts a **new** environment (a cold start) and that call returns `1` again. You cannot rely on globals as shared state or counters: use DynamoDB/Redis. Globals are only good as a cache for expensive objects (clients, config, loaded models).

## [445. Serverless Python (Mangum)](../../python-notes/16-deployment/445-serverless-python-mangum.md)

**Q1. What does Mangum do internally?**

**A.** It implements an ASGI client. For each Lambda event it builds an ASGI scope (type "http"), supplies the request body through `receive`, collects `send` messages from the app and returns a Lambda-formatted response. It can handle API Gateway v1/v2, ALB and Function URL events.

**Q2. Mangum vs AWS Lambda Web Adapter?**

**A.** Mangum is a Python library inside your code, so Lambda calls your handler directly. The Lambda Web Adapter is an extension (a layer or a binary in a container) that starts your normal web server (uvicorn) and forwards events to it as real HTTP, so any framework works with no code change, with a small extra overhead.

**Q3. Does FastAPI's lifespan work on Lambda?**

**A.** Yes with `lifespan="auto"` or `"on"`: startup runs on cold start. Shutdown rarely runs because Lambda just freezes or kills the environment, so do not rely on it for critical cleanup.

**Q4. How do you reduce cold start for a FastAPI Lambda?**

**A.** Slim dependencies (avoid pandas/numpy if you can), lazy imports, pre-built wheels for the Lambda architecture (arm64 is cheaper and often faster), higher memory, and provisioned concurrency for latency-sensitive endpoints. Avoid creating heavy objects (ML models) on every cold start; load them from `/tmp` or EFS, or use a container.

**Q5. What are limitations of FastAPI on Lambda?**

**A.** 6 MB synchronous response limit, no persistent WebSocket connections through plain HTTP events, 29 seconds API Gateway timeout (30 s for HTTP APIs), `/tmp` storage only (up to 10 GB), and DB connection management issues. For streaming or long tasks pick ECS/Fargate or use Lambda response streaming with a Function URL.

**Q. Tricky interview question**

```python
# What will this output?
from fastapi import FastAPI
from mangum import Mangum

app = FastAPI()

@app.get("/")
def root() -> dict[str, int]:
    return {"ok": 1}

handler = Mangum(app, lifespan="off")
event = {"httpMethod": "GET", "path": "/"}   # a stripped-down REST event
try:
    handler(event, None)
except Exception as e:
    print(type(e).__name__)
```

**A.** It prints `RuntimeError` (verified with Mangum 0.22.0). Mangum decides which handler class to use by inspecting the event keys. A real API Gateway REST event has `multiValueHeaders`, `requestContext` and more; the stripped-down dict matches no known event shape, so Mangum raises `RuntimeError: The adapter was unable to infer a handler to use for the event...`. Lesson: when unit-testing a Lambda handler, copy a full sample event from the AWS docs or from a real invocation log instead of inventing a short one, exactly like the advanced example does.

## [446. Deploy on Railway/Render](../../python-notes/16-deployment/446-deploy-on-railway-render.md)

**Q1. Why does my app work locally but the platform says the deploy failed health check?**

**A.** Usual causes: binding to 127.0.0.1, ignoring `$PORT`, a crash at import time (missing env var), a slow startup that exceeds the health-check timeout, or a health path that returns 404. Check the deploy logs first, since they print the traceback.

**Q2. Render vs Railway vs Heroku vs Fly.io?**

**A.** All are PaaS. Render has a simple free tier (with spin-down), Blueprints (`render.yaml`) and managed Postgres. Railway is developer-friendly with usage-based pricing and easy service linking. Heroku is the original, now paid only. Fly.io runs your Docker image on VMs near users. Pricing and free tiers change often, so verify before you decide.

**Q3. How do you run database migrations on deploy?**

**A.** Use a pre-deploy command (Render: `preDeployCommand: alembic upgrade head`; Railway: a pre-deploy step in config) so migrations run once before the new version takes traffic, rather than inside every app instance on startup.

**Q4. How do you handle background jobs and cron?**

**A.** Create separate services from the same repo: a worker (Celery/ARQ/RQ) with its own start command and a Redis instance, and cron jobs (Render Cron Job, Railway cron schedule). Do not rely on in-process threads in the web service.

**Q5. How do you move from PaaS to something bigger later?**

**A.** Keep the app twelve-factor: config in env, logs to stdout, stateless processes, a Dockerfile. Then the same container deploys to ECS, Cloud Run or Kubernetes with only the config changed.

**Q. Tricky interview question**

```python
# What will this output? (the platform sets PORT="10000")
import os
port = os.environ.get("PORT", 8000)
print(port, type(port).__name__)
print(port + 1)
```

**A.** It prints `10000 str`, and then `port + 1` raises `TypeError: can only concatenate str (not "int") to str`. Environment variables are always strings. The default `8000` is an `int`, so the same code returns an `int` locally (when PORT is unset) and a `str` on the platform, a bug that only appears in production. Always convert: `int(os.environ.get("PORT", "8000"))`, or use Pydantic Settings (`port: int = 8000`) which converts and validates for you.

## [447. CI/CD with GitHub Actions](../../python-notes/16-deployment/447-ci-cd-github-actions.md)

**Q1. What is the difference between CI, Continuous Delivery and Continuous Deployment?**

**A.** CI = automatically build and test every change. Continuous Delivery = every green build is ready to release, but a human clicks deploy. Continuous Deployment = every green build goes to production automatically.

**Q2. What is a `matrix` strategy?**

**A.** It runs the same job for each combination of values, for example Python 3.12 and 3.13 on ubuntu and windows. It catches version-specific bugs and saves writing the job many times.

**Q3. How do you keep secrets safe in Actions?**

**A.** Use repository or environment secrets, access them as `${{ secrets.X }}`, never echo them, give `GITHUB_TOKEN` minimal `permissions`, and pin third-party actions to a version (or commit SHA). Secrets are masked in logs and are not passed to workflows from forks.

**Q4. How do you speed up CI?**

**A.** Cache dependencies (`cache: pip`), use `concurrency` to cancel stale runs, run lint/type/test in parallel jobs, and use `pytest -n auto` or split tests.

**Q5. How do you roll back a bad deploy?**

**A.** Redeploy the previous tag/commit (a `workflow_dispatch` job taking a version input), or keep the previous Docker image tag and switch to it. Deploy artifacts must be versioned for this to work.

**Q. Tricky interview question**

**Q**: A step in your job fails, but the later `deploy` job still ran. Why, and what is the output of this local simulation?

```python
# Simulate `needs` and `if: always()`
def test_job() -> bool:
    return False  # tests failed

def deploy(needs_ok: bool, always: bool = False) -> str:
    return "deployed" if (needs_ok or always) else "skipped"

print(deploy(test_job()))
print(deploy(test_job(), always=True))
```

**A.**

```
skipped
deployed
```
By default a job with `needs:` is skipped when the needed job fails. If someone writes `if: always()` (or `if: ${{ !cancelled() }}`) on the deploy job, the implicit success check is removed and it runs anyway. So always use `if: success() && github.ref == ...`-style conditions on deploy jobs.

## [448. Environment Management](../../python-notes/16-deployment/448-environment-management.md)

**Q1. Why not keep secrets in code or config files in Git?**

**A.** Git history is permanent and widely copied. Anyone with repo access, including old forks, can read them. Use env vars injected at runtime plus a secrets manager.

**Q2. What is the order of precedence in pydantic-settings?**

**A.** Init arguments, then environment variables, then `.env` file, then secrets directory, then field defaults. Real env vars therefore override `.env`.

**Q3. What is a 12-factor app's config rule?**

**A.** "Store config in the environment." Config that changes between deploys must not be in code, so the same build artifact can run anywhere.

**Q4. How do you manage dev/staging/prod differences safely?**

**A.** A single `APP_ENV` plus per-environment values from the platform; separate databases and API keys per environment; validate at startup; keep prod secrets accessible only to the prod deploy job (GitHub Environments).

**Q5. How do you handle a leaked secret?**

**A.** Revoke and rotate it immediately, redeploy with the new value, check logs for misuse, and add secret scanning (GitHub push protection) to prevent repeats.

**Q. Tricky interview question**

**Q**: What does this print?

```python
import os
os.environ["APP_RETRIES"] = 3
```

**A.** `TypeError: str expected, not int`. Environment variables are strings only, so assign `"3"` and convert with `int()` on read. Related trap: `os.environ.get("X", 5)` returns the int `5` when X is missing but the string `"5"` when X is set to 5, so the type depends on whether the variable exists. Always give a string default and convert once.

## [449. Python Production Checklist](../../python-notes/16-deployment/449-python-production-checklist.md)

**Q1. What are the first things you check before deploying a Python API?**

**A.** Config and secrets from the environment, debug off, tests/lint/types green, pinned dependencies, DB migrations applied, health endpoints, logging/monitoring, backups, and a rollback plan.

**Q2. How many gunicorn workers should you run?**

**A.** A common starting point is `(2 x CPU cores) + 1` for sync workers; for `UvicornWorker` (async) start near the core count and load-test. Memory per worker and DB connection limits cap the number.

**Q3. Why log to stdout in containers?**

**A.** The platform (Docker, Kubernetes, systemd) collects stdout and ships it. Writing files inside a container needs rotation and is lost when the container dies.

**Q4. What is graceful shutdown?**

**A.** On SIGTERM the server stops accepting new requests, finishes in-flight ones, closes DB pools, and then exits within a timeout. Otherwise deploys cut customer requests in half.

**Q5. How do you handle dependency security?**

**A.** Pin versions with a lock file, run `pip-audit` in CI, enable Dependabot/Renovate, build from a slim base image and rebuild regularly.

**Q. Tricky interview question**

**Q**: Your FastAPI app is fast on one worker but returns random 401 errors after you scale to 4 workers. What is likely wrong?

```python
# Each worker is a separate process with its OWN memory
SESSIONS: dict[str, str] = {}   # module-level "session store"
```

**A.** State stored in process memory (dict, in-process cache, in-memory rate-limit counters) is not shared between workers or between containers. A login handled by worker 1 is unknown to worker 2, so requests land on a worker without the session. The fix: stateless auth (JWT) or a shared store like Redis/the database. The same applies to rate limits, caches and scheduled jobs that would otherwise run 4 times.

## [450. Health Checks in FastAPI](../../python-notes/16-deployment/450-health-checks-fastapi.md)

**Q1. What is the difference between liveness, readiness and startup probes?**

**A.** Liveness = should the container be restarted? Readiness = should it receive traffic right now? Startup = give slow-booting apps time before liveness begins. Liveness is cheap and internal; readiness checks dependencies.

**Q2. Why return 503 and not 500?**

**A.** 503 Service Unavailable means a temporary condition where the instance should not receive traffic; load balancers and probes treat any non-2xx as failing, but 503 communicates intent and may include `Retry-After`.

**Q3. Should the health endpoint be authenticated?**

**A.** Usually no for liveness (probes cannot easily send tokens), but keep it minimal and expose nothing sensitive. Detailed diagnostics belong on an internal-only or authenticated route.

**Q4. How do you handle a slow dependency in a readiness check?**

**A.** Wrap it in a timeout, run checks concurrently, and optionally cache results for a few seconds so a flood of probes does not overload the dependency.

**Q5. How do health checks support zero-downtime deploys?**

**A.** The new version starts, becomes ready, then receives traffic. The old version flips to "draining" (503 on readiness), finishes in-flight requests and exits. Traffic always has a ready target.

**Q. Tricky interview question**

**Q**: What does this return, and why is it a bug in a health check?

```python
import time
from fastapi import FastAPI
app = FastAPI()

@app.get("/health")
async def health():
    time.sleep(5)          # pretend "check the DB" with a blocking driver
    return {"status": "ok"}
```

**A.** It returns `{"status": "ok"}` after 5 seconds, but `time.sleep` blocks the whole event loop because the function is `async def`. During those 5 seconds the single-threaded loop of that worker serves no other request, so probes every 5 seconds can keep the worker busy and real traffic times out. Use `await asyncio.sleep` / an async driver, or declare the endpoint with plain `def` so FastAPI runs it in a thread pool.
