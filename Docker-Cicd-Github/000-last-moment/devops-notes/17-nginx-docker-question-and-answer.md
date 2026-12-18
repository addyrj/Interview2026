# Nginx Docker Q&A

## Important scenario Q&A

**Q. Nginx serves the dashboard but its API returns 502. What do you test first?**

**A.** Read the proxy error and check upstream host, port and readiness from the proxy network. Verify the route before tuning timeouts.

## [401. Nginx in Docker](../../devops-notes/17-nginx-docker/401-nginx-in-docker.md)

**Q. Tricky interview question**

You mounted a new `default.conf` with a typo and ran `docker restart nginx`. The site is now down. What should you have done differently?

**A.** `restart` stops the container and starts it again; the master process fails to parse the broken config and exits, so every request fails. `docker exec nginx nginx -t` would have caught the error, and `nginx -s reload` is safer: if the new config is invalid, the old workers keep serving traffic and the reload is rejected. Best of all, run `nginx -t` in CI against the exact image tag so a typo never reaches the server.

**Q1. Why does the official Nginx image log to stdout?**

**A.** It symlinks `/var/log/nginx/access.log` to `/dev/stdout` and `error.log` to `/dev/stderr`. Docker then collects them, so `docker logs`, log drivers and tools like Loki or CloudWatch work without file handling.

**Q2. Bake config into the image or mount it?**

**A.** Mount for flexibility (change config without rebuild), bake (`COPY`) for immutability and for registries/Kubernetes where the image alone must be deployable. Many teams bake in CI and mount only secrets.

**Q3. How do you validate config without a running server?**

**A.** `docker run --rm -v ./nginx:/etc/nginx:ro nginx:1.27-alpine nginx -t`. It parses and exits with a non-zero code on error, perfect for CI.

**Q4. Why alpine vs debian variant?**

**A.** Alpine is much smaller (fewer CVEs, faster pulls) but uses musl libc; the Debian image is larger but more compatible with extra modules. For plain proxy/static serving alpine is fine.

**Q5. Can a non-root user run Nginx in Docker?**

**A.** Yes. Use `nginxinc/nginx-unprivileged`, which listens on 8080 and writes only to writable temp paths. You then map `80:8080` on the host. It is a good hardening option.

## [402. Nginx as Reverse Proxy in Docker](../../devops-notes/17-nginx-docker/402-nginx-as-reverse-proxy-in-docker.md)

**Q. Tricky interview question**

Nginx starts, then 502 Bad Gateway appears right after `docker compose up`, but works after 20 seconds. Why, and how do you fix it?

**A.** `depends_on` only orders container start, not readiness. Nginx resolves `api` at startup (if the container is not in DNS yet Nginx may even fail with "host not found in upstream") and the Node process is still booting, so the first requests get connection refused (502). Fix: add a healthcheck and `depends_on: condition: service_healthy`, use `restart: unless-stopped`, and where needed use `resolver 127.0.0.11 valid=10s;` with a variable in `proxy_pass` so DNS is re-resolved at request time.

**Q1. Forward proxy vs reverse proxy?**

**A.** A forward proxy sits in front of clients (hides clients, e.g. corporate proxy). A reverse proxy sits in front of servers (hides and protects servers, adds TLS/caching/balancing).

**Q2. Why use the service name and not an IP?**

**A.** Container IPs change on every recreate. Compose gives each service a DNS name on the network via Docker's embedded DNS.

**Q3. What does `proxy_set_header Host $host` do?**

**A.** Preserves the client's original Host header; otherwise Nginx sends `Host: api:3000` and the backend generates wrong URLs/virtual-host matches.

**Q4. How do you proxy WebSockets?**

**A.** Use HTTP/1.1 and forward `Upgrade` and `Connection` headers (the `map` shown above), and increase `proxy_read_timeout`.

**Q5. 502 vs 504?**

**A.** 502 means Nginx could not get a valid response (backend down/refused/crashed). 504 means the backend did not answer within the timeout.

## [403. Nginx Load Balancer in Docker](../../devops-notes/17-nginx-docker/403-nginx-load-balancer-in-docker.md)

**Q. Tricky interview question**

You scaled `api` from 2 to 5 replicas but Nginx still shows traffic on only the first two. Why?

**A.** Nginx resolves hostnames in an `upstream` block (or a constant `proxy_pass`) once at startup/reload and caches the IPs. New containers have new IPs Nginx never learned. Fix with `nginx -s reload` after scaling, or use `resolver 127.0.0.11 valid=5s;` with a variable `proxy_pass` so lookup is repeated. Also confirm clients are not pinned by `ip_hash` or long-lived keepalive connections.

**Q1. Name Nginx balancing algorithms.**

**A.** Round-robin (default), `least_conn`, `ip_hash`, generic `hash $key consistent`, `random`; weights via `weight=`.

**Q2. Active vs passive health checks?**

**A.** Passive: Nginx reacts to real request failures (`max_fails`). Active: it probes `/health` on a schedule (Nginx Plus or external tools). Open-source Nginx has passive only.

**Q3. Layer 4 vs Layer 7 balancing?**

**A.** L4 (`stream` module) forwards TCP/UDP without reading HTTP; L7 (`http`) understands URLs, headers, cookies and can route by path.

**Q4. How do you do weighted traffic, e.g. canary 10%?**

**A.** `server api_v1:3000 weight=9; server api_v2:3000 weight=1;`.

**Q5. What is a single point of failure left in this design?**

**A.** The Nginx/VPS itself. Mitigate with two nodes + floating IP/keepalived, a cloud LB in front, or auto-restart plus fast rebuild.

## [404. Nginx SSL in Docker](../../devops-notes/17-nginx-docker/404-nginx-ssl-in-docker.md)

**Q. Tricky interview question**

Certificates were renewed on the host but users still get the old expired certificate. Nginx container is running fine. Why?

**A.** Nginx loads certificates into memory at start/reload. The new file on disk is not used until `nginx -s reload`. Also if the cert was mounted as a single-file bind mount and replaced by a tool that swaps inodes, the container may still see the old file; mounting the parent directory avoids this. Fix: mount the directory and reload Nginx after every renewal (deploy hook).

**Q1. What is TLS termination?**

**A.** The proxy decrypts HTTPS and forwards plain HTTP to backends, centralising certificates and offloading crypto from apps.

**Q2. Should internal traffic also be encrypted?**

**A.** On a single private Docker network plain HTTP is usually accepted; for compliance or multi-host networks use mTLS or re-encryption (`proxy_pass https://...`).

**Q3. What is HSTS and its risk?**

**A.** A header telling browsers to use only HTTPS for a period. If you later break HTTPS, browsers will refuse HTTP fallback until it expires, so roll out with a small max-age first.

**Q4. Difference between `fullchain.pem` and `privkey.pem`?**

**A.** fullchain = your cert plus issuer chain (public). privkey = the secret key that proves you own it; never share.

**Q5. Why disable `ssl_session_tickets`?**

**A.** Tickets are encrypted with a long-lived server key; if leaked, past sessions can be decrypted, hurting forward secrecy.

## [405. Nginx Config Management in CI/CD](../../devops-notes/17-nginx-docker/405-nginx-config-management-in-ci-cd.md)

**Q. Tricky interview question**

CI is green (`nginx -t` OK), but after deploy the site returns 404 for every API call. How is that possible?

**A.** `nginx -t` checks syntax and file references, not behaviour. A wrong `location` order, a missing trailing slash in `proxy_pass`, or wrong upstream name is syntactically valid. Add post-deploy smoke tests (`curl` key endpoints), staging deploys, and config unit tests; and automate rollback when the smoke test fails.

**Q1. Why is `nginx -t` not enough?**

**A.** It validates syntax and includes, not routing correctness or upstream availability. Pair it with smoke tests.

**Q2. Template vs baked vs mounted config?**

**A.** Templates (envsubst) handle per-environment values; baked images give immutability and easy rollback by tag; mounts give quick changes without rebuild.

**Q3. How do you roll back?**

**A.** Redeploy the previous Git commit/image tag, or restore the saved `nginx.prev` directory and reload. Automated on smoke-test failure.

**Q4. How do you stop two pipelines racing?**

**A.** `concurrency` group in GitHub Actions and an `environment` with approval.

**Q5. What security checks can run in CI?**

**A.** Gixy for misconfigurations, secret scanning (gitleaks), checking no `autoindex on`, TLS versions, and required headers via grep rules.

## [406. Let's Encrypt in Docker](../../devops-notes/17-nginx-docker/406-lets-encrypt-in-docker.md)

**Q. Tricky interview question**

Certbot renewal succeeds in the logs, yet users see an expired certificate after 90 days. Name two likely reasons.

**A.** (1) Nginx was never reloaded, so it keeps the old certificate in memory. (2) Nginx and Certbot use different volumes (or Nginx mounts a single file that was replaced via symlink swap), so Nginx reads stale files. Note `/etc/letsencrypt/live/<domain>/` holds symlinks to `archive/`; mount the whole `/etc/letsencrypt` directory, not individual files.

**Q1. What is the ACME protocol?**

**A.** Automatic Certificate Management Environment: the standard by which a client proves domain control to a CA and receives certificates automatically.

**Q2. HTTP-01 vs DNS-01?**

**A.** HTTP-01 serves a token over port 80 (simple, no wildcards). DNS-01 creates a TXT record (works behind firewalls and supports wildcards, but needs DNS API credentials).

**Q3. How long do Let's Encrypt certs last?**

**A.** 90 days; renew at about 60 days. Short life limits damage from key compromise and forces automation.

**Q4. What is `--dry-run`?**

**A.** Simulates renewal against the staging CA without saving real certs; used to test the pipeline.

**Q5. Can the same cert cover multiple domains?**

**A.** Yes, with several `-d` flags (SAN certificate), up to 100 names per certificate.

## [407. Certbot + Nginx + Docker](../../devops-notes/17-nginx-docker/407-certbot-nginx-docker.md)

**Q. Tricky interview question**

Why does `docker compose up` fail on a fresh server with "cannot load certificate /etc/letsencrypt/live/..."? How do you break the cycle without self-signed hacks?

**A.** Nginx validates all referenced certificate files at startup. On a fresh server they do not exist yet, so Nginx exits. Break the cycle in phases: start with an HTTP-only config that serves the ACME path, obtain the cert via webroot, then switch to the HTTPS config and reload. The alternative is creating a temporary self-signed cert at the expected path, starting Nginx, then replacing it (what many bootstrap scripts do).

**Q1. Why mount certs `:ro` in Nginx?**

**A.** Nginx only needs to read; if it is compromised it cannot alter keys or certificates.

**Q2. Where does Certbot store the files?**

**A.** `/etc/letsencrypt/live/<domain>/` has symlinks to `archive/<domain>/` versions; also `renewal/` configs and account keys.

**Q3. How do you check the expiry date?**

**A.** `echo | openssl s_client -connect app.example.com:443 -servername app.example.com 2>/dev/null | openssl x509 -noout -dates`.

**Q4. What if the domain changes?**

**A.** Run certbot again with new `-d` or `--expand`, update `server_name` and cert paths, reload.

**Q5. How do you monitor renewal failures?**

**A.** Certbot emails the registered address; also monitor expiry with Prometheus blackbox exporter or an uptime check.

## [408. Nginx + Node.js in Docker Compose](../../devops-notes/17-nginx-docker/408-nginx-nodejs-in-docker-compose.md)

**Q. Tricky interview question**

Nginx rate limit is set to 10 r/s per IP, yet all users get 503 together during a small spike. What happened?

**A.** `$binary_remote_addr` is the IP that connected to Nginx. If Nginx itself sits behind another proxy/CDN (Cloudflare, ALB), every request shows the proxy's IP, so all users share one bucket. Fix with the `realip` module: `set_real_ip_from <proxy range>; real_ip_header X-Forwarded-For;` (only trusted ranges), or key the limit on a verified header.

**Q1. `expose` vs `ports`?**

**A.** `expose` documents the port for other containers on the network only; `ports` publishes it on the host.

**Q2. Why is `depends_on` not enough?**

**A.** It only orders startup; use `condition: service_healthy` with a healthcheck for readiness.

**Q3. Why exec-form CMD?**

**A.** The process becomes PID 1 and receives SIGTERM directly, enabling graceful shutdown.

**Q4. Should Nginx serve static files or Node?**

**A.** Nginx; it is far more efficient. Node handles dynamic API logic only.

**Q5. How to do zero-downtime updates here?**

**A.** Run 2+ replicas with health checks and update one at a time, or use blue/green (412).

## [409. Nginx + FastAPI in Docker Compose](../../devops-notes/17-nginx-docker/409-nginx-fastapi-in-docker-compose.md)

**Q. Tricky interview question**

Swagger UI at `/ml/docs` shows a blank page behind Nginx, though `/docs` works directly on the container. Why?

**A.** Swagger builds the OpenAPI URL as `/openapi.json` relative to the server root, but the public path is `/ml/openapi.json`. Because Nginx strips `/ml`, FastAPI does not know the prefix. Pass `root_path="/ml"` (or `uvicorn --root-path /ml`) so docs request `/ml/openapi.json`, and make sure Nginx allows that path.

**Q1. uvicorn vs gunicorn?**

**A.** uvicorn is the ASGI server; gunicorn is a process manager that can run multiple uvicorn workers for CPU use and restarts. Either is fine behind Nginx; use workers for CPU-bound or multi-core.

**Q2. What does `--proxy-headers` do?**

**A.** Makes uvicorn honour `X-Forwarded-For/Proto` so `request.client` and URL scheme reflect the real client; trust only from known proxies.

**Q3. How many workers?**

**A.** Start with `(2 x cores) + 1` for sync-heavy code; for async I/O-bound apps fewer workers suffice. Each worker loads the model in RAM, so watch memory.

**Q4. Sync vs async endpoints?**

**A.** `async def` must not block; CPU-heavy code goes to threadpool (`def`) or a task queue (Celery/RQ) so the event loop stays responsive.

**Q5. How to stream or upload large files?**

**A.** Raise `client_max_body_size`, consider `proxy_request_buffering off`, and stream to S3 rather than memory.

## [410. Nginx + React in Docker](../../devops-notes/17-nginx-docker/410-nginx-react-in-docker.md)

**Q. Tricky interview question**

After deployment some users see a white screen with "Loading chunk 123 failed" while others are fine. Why?

**A.** Old tabs still run the old `index.html` which requests hashed chunks (`123.abc.js`) that no longer exist after the new deploy replaced the files, and the SPA fallback may return `index.html` instead, causing a parse error. Fixes: keep previous assets for some time (do not delete old files immediately), return real 404s for `/assets/`, never cache `index.html`, and make the app reload on chunk-load errors.

**Q1. Why multi-stage?**

**A.** The build stage needs Node and dev dependencies; the runtime needs only static files. Multi-stage drops hundreds of MB and reduces vulnerabilities.

**Q2. How to inject runtime config?**

**A.** Build-time variables are baked in. For runtime use a small `config.js` generated at container start (envsubst in `/docker-entrypoint.d/`) and loaded by `index.html`, or use relative URLs.

**Q3. Why `immutable` caching is safe?**

**A.** Filenames include a content hash, so a changed file gets a new name; the old URL never changes content.

**Q4. CORS here?**

**A.** Same-origin `/api` proxy avoids CORS entirely; otherwise configure allowed origins on the API.

**Q5. nginx or `serve`/node for static files?**

**A.** Nginx; faster, mature caching, compression, and smaller image.

## [411. Deploy Nginx Config via CI/CD](../../devops-notes/17-nginx-docker/411-deploy-nginx-config-via-ci-cd.md)

**Q. What is the main interview takeaway from Deploy Nginx Config via CI/CD?**

**A.** Validate Nginx configuration before deploying it. Keep the active config and deployed revision identifiable so failure is reversible.

**Q. How can you practise or verify this topic?**

**A.** Stage a corrected config, run nginx -t in the target runtime, reload, then verify the expected response.

## [412. Zero Downtime with Nginx](../../devops-notes/17-nginx-docker/412-zero-downtime-with-nginx.md)

**Q. What is the main interview takeaway from Zero Downtime with Nginx?**

**A.** A graceful reload can preserve established connections while workers switch configuration. Application rollout still needs readiness and compatible upstreams.

**Q. How can you practise or verify this topic?**

**A.** Send requests during a staging reload and measure transport errors, latency and backend health.

## [413. Nginx Reload vs Restart in Docker](../../devops-notes/17-nginx-docker/413-nginx-reload-vs-restart-in-docker.md)

**Q. What is the main interview takeaway from Nginx Reload vs Restart in Docker?**

**A.** Reload replaces worker configuration while the container remains running. Restart replaces the container process; use it for image or runtime changes.

**Q. How can you practise or verify this topic?**

**A.** Compare worker and container IDs across a config reload and a restart.

## [414. Nginx Health Checks](../../devops-notes/17-nginx-docker/414-nginx-health-checks.md)

**Q. Tricky interview question**

Your container shows `healthy`, yet users get 502 for `/api`. How is that possible?

**A.** The Docker healthcheck only tested `/healthz`, which Nginx answers itself. It proves Nginx is alive, not that the upstream works. Fix: add a readiness probe through the proxy (`/api/health`) for monitors, use `max_fails`/`proxy_next_upstream`, and alert on 5xx rate. Also remember `restart: unless-stopped` does NOT restart an `unhealthy` container in plain Compose; only a crash triggers restart (Swarm/Kubernetes act on health).

**Q1. What is the difference between liveness and readiness?**

**A.** Liveness = process is alive (restart if not). Readiness = it can serve traffic (remove from pool if not). Nginx `/healthz` is liveness; `/api/health` with DB ping is readiness.

**Q2. What does `start_period` do?**

**A.** Failures during that grace window are not counted toward `retries`, so slow-booting apps are not marked unhealthy early.

**Q3. How does passive health checking work in open-source Nginx?**

**A.** When a request to a server fails `max_fails` times within `fail_timeout`, Nginx marks it unavailable for `fail_timeout` and skips it. It learns from real traffic, no probe requests.

**Q4. Why `127.0.0.1` and not `localhost` in alpine?**

**A.** `localhost` may resolve to IPv6 `::1` while Nginx listens only on IPv4, so the probe fails. `127.0.0.1` is explicit.

**Q5. How do you see health status?**

**A.** `docker ps` (STATUS column) or `docker inspect --format '{{json .State.Health}}' web`.

## [415. Nginx Logs in Docker](../../devops-notes/17-nginx-docker/415-nginx-logs-in-docker.md)

**Q. Tricky interview question**

After you changed the daemon `log-opts` max-size, existing containers still grow without limit. Why?

**A.** Logging driver settings are fixed at container creation. `daemon.json` changes affect only new containers, and Docker needs a restart to read them. You must recreate containers (`docker compose up -d --force-recreate`). Also `docker logs` shows only what the driver keeps, so rotation deletes old lines.

**Q1. Why log to stdout in containers?**

**A.** Containers are disposable; stdout lets the platform collect and rotate logs independently, matching the twelve-factor "logs as streams" rule.

**Q2. How does the Nginx image make `access.log` go to stdout?**

**A.** The Dockerfile creates symlinks `/var/log/nginx/access.log -> /dev/stdout` and `error.log -> /dev/stderr`.

**Q3. How to find the slowest requests?**

**A.** Add `$request_time` and `$upstream_response_time` to the log format, then sort or query (jq, Loki `| json | req_time > 2`).

**Q4. Difference between `json-file` and `local` driver?**

**A.** `local` stores in an optimised binary-ish format with default rotation and compression; `json-file` is plain JSON, rotation is off unless configured.

**Q5. How to reload log files after rotation with file logs?**

**A.** Send `USR1`: `docker exec web nginx -s reopen`.
