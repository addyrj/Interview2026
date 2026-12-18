# Deployment Q&A

## Important scenario Q&A

**Q. A rolling restart returns intermittent gateway errors. What lifecycle is missing?**

**A.** Stop accepting new traffic before draining, keep readiness separate and finish in-flight requests within a deadline. Test under a representative rollout load.

## [258. Deploying Node.js on VPS](../12-deployment/258-deploying-nodejs-on-vps.md)

**Q1. Why use nvm instead of installing Node.js via `apt install nodejs`?**

**A.** The OS package manager (`apt`) often ships an outdated Node.js version and ties the Node version to the OS's release cycle, making upgrades painful and sometimes requiring sudo for every change. `nvm` (Node Version Manager) lets you install and switch between multiple Node versions as a regular user, matches exactly what your app was developed/tested against (important since Node has breaking changes between major versions), and makes upgrading or rolling back trivial (`nvm install 22`, `nvm use 20`) without touching system packages.

**Q2. What is the difference between using PM2 and using systemd directly to manage a Node.js process?**

**A.** systemd** is Linux's native service manager — works for ANY process (not just Node), very reliable, integrates deeply with OS boot sequence, but configuring cluster mode / zero-downtime reloads / log management requires writing more boilerplate unit files and extra tooling. **PM2** is Node-specific — built-in cluster mode (`-i max` spreads across CPU cores using Node's cluster module), zero-downtime reloads (`pm2 reload`), built-in log management and monitoring dashboard (`pm2 monit`), and simpler commands for common Node workflows. Many teams use PM2 ON TOP of systemd — `pm2 startup` actually generates a systemd service that starts the PM2 daemon on boot, combining both.

**Q3. Why should you run the Node.js app on a non-privileged port like 3000 instead of directly on port 80/443?**

**A.** Ports below 1024 (including 80 for HTTP, 443 for HTTPS) are "privileged ports" on Linux and historically require root privileges to bind to — running your app as root is a major security risk since any vulnerability gives an attacker root access. Instead, Node runs on an unprivileged port (3000, 5000, etc.) as a non-root user, and a reverse proxy like Nginx (covered in the next topic) binds to 80/443 (it can do so safely with capability-based permissions) and forwards traffic internally to the Node process.

**Q4. What's the security benefit of disabling SSH password authentication in favor of SSH keys?**

**A.** Password authentication is vulnerable to brute-force attacks — bots constantly scan the internet trying common username/password combos against port 22. SSH keys use asymmetric cryptography (a private key you keep locally, a public key on the server) — there's no password to guess, and brute-forcing a 2048+ bit key is computationally infeasible. Disabling `PasswordAuthentication` in `/etc/ssh/sshd_config` means even if someone knows (or guesses) a valid username, they cannot get in without the actual private key file.

**Q5. What's the risk of NOT setting `max_memory_restart` or similar memory limits in a PM2 production config?**

**A.** If the Node app has a memory leak (e.g., an unbounded cache, event listeners not cleaned up, or a growing array never cleared), its memory usage climbs indefinitely until it either crashes the process (`Out of Memory` kill by the OS) or, worse, starves OTHER processes on the same VPS (the OS's OOM killer might kill an unrelated critical process like the database or Nginx instead). Setting `max_memory_restart: '300M'` in PM2's ecosystem config makes PM2 proactively restart the worker once it crosses that threshold, trading a brief restart for preventing system-wide instability.

**Q. Tricky interview question**

**Q: You deployed with `pm2 start server.js --name app`, it works fine, but after the VPS reboots for a scheduled maintenance update, the app is DOWN and nobody restarted it manually. What went wrong, and what's the single command that would have prevented this?**

```bash
pm2 start server.js --name app   # app is running... until reboot
# (reboot happens)
# pm2 list  →  shows NOTHING. The app is gone!
```

**A.** `pm2 start` only keeps the app running while PM2's own daemon is alive — but PM2 itself is NOT automatically configured to start on boot by default. You need to run `pm2 startup` (which generates and installs a systemd service for PM2 itself, tied to your OS) AND `pm2 save` (which snapshots the CURRENT list of running processes so that when PM2 restarts after reboot, via systemd, it knows to resurrect exactly these apps). Forgetting `pm2 save` after `pm2 startup` is the most common gotcha — `pm2 startup` alone just means PM2's daemon restarts after reboot, but with an EMPTY process list, so your app still doesn't come back unless you'd saved the list beforehand.

## [259. Nginx + Node.js Setup](../12-deployment/259-nginx-and-nodejs-setup.md)

**Q1. Why shouldn't Node.js be exposed directly to the internet in production?**

**A.** Binding to privileged ports (80/443) typically requires root, a security risk for any app vulnerability. Node's single-threaded event loop isn't optimized for raw TLS handshake overhead, serving large static files efficiently, or absorbing many slow/malicious connections — a dedicated reverse proxy like Nginx (written in C, highly optimized, battle-tested against DoS-style attacks) handles all of that far better, letting Node focus purely on application logic. It also centralizes SSL/TLS management and makes horizontal scaling (multiple Node instances) trivial via load balancing.

**Q2. What does `proxy_pass` do in an Nginx config, and what headers should typically accompany it?**

**A.** `proxy_pass` tells Nginx to forward the matched request to a specified backend address (e.g., `http://localhost:3000`) and relay the response back to the client — this is the core mechanism of a reverse proxy. It should typically be accompanied by: `proxy_set_header Host $host` (preserve the original domain for the app), `proxy_set_header X-Real-IP $remote_addr` and `X-Forwarded-For` (preserve the real client IP since the app now only sees Nginx's connection), and `X-Forwarded-Proto $scheme` (tells the app whether the original request was HTTP or HTTPS, important for redirect logic and `req.secure`).

**Q3. How does Nginx achieve SSL/TLS termination, and why is it beneficial to do this at Nginx rather than in Node?**

**A.** SSL/TLS termination means the HTTPS connection (encryption/decryption, certificate handling) ends at Nginx — Nginx decrypts incoming HTTPS traffic and forwards PLAIN HTTP internally to Node on `localhost` (safe since it never leaves the machine). Benefits: Node's code stays simpler (no certificate/cipher config in app code), certificate renewal (via certbot/Let's Encrypt) is centralized and automated without touching the app, and Nginx's C-based TLS implementation is typically faster/more optimized than doing it in a Node process, freeing Node's event loop for actual business logic.

**Q4. How do you load-balance across multiple Node.js instances with Nginx, and what load-balancing strategies are available?**

**A.** Define an `upstream` block listing multiple backend addresses (different ports for PM2 cluster workers, or different servers entirely), then use `proxy_pass http://upstream_name` in the server block instead of a single address. Strategies: **round-robin** (default — cycles through servers evenly), **least_conn** (routes to whichever backend currently has the fewest active connections — better when request durations vary a lot), and **ip_hash** (routes the same client IP consistently to the same backend — useful for maintaining in-memory session affinity, though stateless JWT-based apps usually don't need this).

**Q5. Why serve static files (images, CSS, JS bundles) via Nginx directly instead of through Node's `express.static()`?**

**A.** Nginx is written in C and highly optimized for raw file I/O and serving static content efficiently, with built-in support for things like `sendfile` syscalls, byte-range requests, and gzip/brotli compression, often faster than Node's JS-based static file serving. More importantly, it offloads that work from Node's single-threaded event loop entirely — every static file request handled by Nginx is one less request competing for Node's limited concurrency for actual dynamic/API logic, improving overall throughput for the application that matters most: your business logic.

**Q. Tricky interview question**

**Q: Users report that after you added Nginx in front of your Node app, all requests show the SAME client IP in your logs (Nginx's own IP), breaking your rate-limiter which was working fine before. What's the fix, and why did this happen?**

```javascript
// server.js — rate limiter using req.ip BEFORE adding Nginx
const rateLimit = require('express-rate-limit');
app.use(rateLimit({ windowMs: 60000, max: 100, keyGenerator: (req) => req.ip }));
// Before Nginx: req.ip was the real client IP (direct connection).
// After Nginx: req.ip is now 127.0.0.1 for EVERY request!
```

**A.** Before Nginx, Node received TCP connections directly from clients, so `req.ip` (derived from the raw socket) correctly showed each visitor's real IP. After adding Nginx as a reverse proxy, every connection Node sees now comes from Nginx itself (`127.0.0.1` or the proxy's internal IP) — the original client's IP is only available in the `X-Forwarded-For` HTTP header that Nginx adds. Express doesn't automatically trust/parse that header for security reasons (a malicious client could forge `X-Forwarded-For` otherwise) — you must explicitly opt in with `app.set('trust proxy', 1)`, which tells Express "there is exactly 1 trusted proxy in front of me (Nginx), parse `X-Forwarded-For` from it." Setting the wrong trust proxy count (or omitting it) is a very common production bug that silently breaks IP-based rate limiting, geo-blocking, and audit logging.

## [260. PM2 — Complete Guide](../12-deployment/260-pm2-complete-guide.md)

**Q1. What is the difference between PM2's `fork` mode and `cluster` mode?**

**A.** Fork mode** (`pm2 start server.js`) runs exactly one instance of your app as a single process — simplest, but uses only one CPU core. **Cluster mode** (`pm2 start server.js -i max` or `-i 4`) spawns multiple Node.js processes under Node's built-in `cluster` module, with PM2 acting as a master that load-balances incoming TCP connections (round-robin) across the worker processes. Cluster mode uses all available CPU cores, giving much higher throughput for CPU-bound or high-concurrency apps. Cluster mode requires your app to be stateless (or use external storage) since each worker has separate memory.

**Q2. How does PM2 achieve zero-downtime deploys with `pm2 reload`?**

**A.** `pm2 reload` performs a **rolling restart**: it stops and restarts cluster instances one at a time, waiting for each new instance to be "ready" (listening) before moving to the next. At every moment, at least N-1 instances are serving traffic, so incoming requests are never dropped. This is different from `pm2 restart`, which kills all instances simultaneously and briefly causes complete downtime while they all come back up.

**Q3. What does `pm2 startup` + `pm2 save` actually do under the hood?**

**A.** `pm2 startup` detects your OS/init system (systemd on most Linux distros) and generates + installs a service unit file that calls `pm2 resurrect` on boot. `pm2 save` serializes PM2's current in-memory process list (app name, script path, cluster instances, env vars) into `~/.pm2/dump.pm2`. On the next server boot, systemd starts the PM2 daemon, which runs `pm2 resurrect`, reading that dump file and restarting every app exactly as configured — without any manual intervention.

**Q4. If a Node.js app has a memory leak, how does PM2 help mitigate it in production?**

**A.** Using `--max-memory-restart <size>` (e.g., `300M`), PM2 monitors each process's memory usage and automatically restarts any instance that exceeds the threshold — before it can consume all server RAM and crash the entire machine (including other apps/services on it). This doesn't fix the leak, but it contains the blast radius and keeps the service available while the actual leak is investigated and patched.

**Q5. Why might you choose PM2 over Docker/Kubernetes for a small production app, and when would you outgrow it?**

**A.** PM2 is much simpler to set up — no containers, no orchestration layer, just SSH into one EC2 box, install PM2, and run the app with cluster mode and auto-restart. It's great for a single-server or small-team setup (startups, side projects, early-stage products). You outgrow PM2 when you need: scaling across **multiple machines** (not just multiple cores on one box), rolling deploys across a fleet with automated health-check-gated traffic shifting, auto-scaling based on load, or isolation between services with different dependencies — that's when Docker + ECS/Kubernetes becomes the better fit.

**Q. Tricky interview question**

**Q: You run `pm2 start server.js -i max` on a 4-core machine. Inside `server.js` you have `let counter = 0;` at the top level, incremented on every request. Will `counter` be shared across all requests?**

```javascript
// server.js
let counter = 0;
app.get('/inc', (req, res) => {
  counter++;
  res.json({ counter, pid: process.pid });
});
```

**A.** No. In cluster mode, PM2 spawns **4 separate OS processes**, each with its own V8 memory space and its own copy of `counter`. A request load-balanced to instance #2 only increments instance #2's `counter` — instance #0's `counter` is unaffected. Hitting `/inc` repeatedly will show the counter looping low values across different `pid`s, not one steadily growing number. For shared state across cluster workers, you need an external store like **Redis**, not in-memory variables — this is the same reason sessions/caches must live outside the process in a clustered/multi-instance deployment.

## [261. PM2 Ecosystem File](../12-deployment/261-pm2-ecosystem-file.md)

**Q1. What's the difference between `env`, `env_staging`, and `env_production` blocks in an ecosystem file?**

**A.** `env` holds default environment variables applied when PM2 starts the app with no `--env` flag. `env_staging` and `env_production` (or any custom name you choose) are additional blocks merged ON TOP of `env` when you pass the matching `--env <name>` flag — e.g., `pm2 start ecosystem.config.js --env production` merges `env_production` values over the base `env` values, letting you keep shared defaults and override only what differs per environment (like `DATABASE_URL`, `PORT`, log levels).

**Q2. How does the `deploy` section in ecosystem.config.js differ from running PM2 commands manually over SSH?**

**A.** The `deploy` section automates the entire git-based deployment workflow from your local machine: `pm2 deploy production setup` SSHes in, clones the repo, and sets up the directory structure once; `pm2 deploy production update` SSHes in, does `git fetch` + `git reset` to the target ref, runs the `post-deploy` hook (typically `npm install && pm2 reload`), all without you manually SSH-ing in and typing each command yourself. It standardizes deploys so every team member deploys the exact same way.

**Q3. Why would you put a worker process and an API server in the same ecosystem.config.js instead of separate files?**

**A.** Keeping them in one file under the `apps` array means a single `pm2 start ecosystem.config.js --env production` command brings up the entire service topology correctly configured and consistently — there's one source of truth for how all related processes should run together, version-controlled alongside the code. You can still target just one app with `--only <app-name>` when you need to restart/reload a single service without touching the others.

**Q4. What does `cron_restart` do in an app's config, and when would you use it instead of a system crontab?**

**A.** `cron_restart: '0 2 * * *'` tells PM2 to restart that specific app on a cron schedule (here, 2 AM daily) — useful for apps that are meant to run once and exit, like a nightly reconciliation job. Using PM2's `cron_restart` instead of a plain OS crontab entry means the job's logs, restart history, and failure monitoring are unified with the rest of your PM2-managed services (visible in `pm2 list`, `pm2 logs`), rather than scattered across separate cron logs.

**Q5. If you change `instances` from 2 to 4 in the ecosystem file, does simply re-running `pm2 start ecosystem.config.js` apply the change to an already-running app?**

**A.** Yes — PM2 detects the app is already running under that name and applies the new config, scaling the cluster to the new instance count (this effectively does a reload-like operation). However, best practice is to explicitly use `pm2 reload ecosystem.config.js --env production` after config changes so it's clear you're doing a controlled rolling update, and to follow with `pm2 save` so the new instance count is captured in the resurrection snapshot for the next server reboot.

**Q. Tricky interview question**

**Q: You define `instances: 'max'` in the base app config but also set `instances: 8` inside `env_production`. You run `pm2 start ecosystem.config.js --env staging` on an 8-core machine, and staging has no `instances` override. How many instances actually start?**

```javascript
module.exports = {
  apps: [{
    name: 'api',
    script: './server.js',
    instances: 'max',                 // base-level setting
    env_staging: { NODE_ENV: 'staging' },         // no instances override here
    env_production: { NODE_ENV: 'production', instances: 8 },  // overrides base
  }],
};
```

**A.** With `--env staging`, PM2 merges the base app config with the `env_staging` block. Since `env_staging` doesn't override `instances`, the base-level `instances: 'max'` applies — so it starts **8 instances** (one per core on an 8-core machine) purely by coincidence matching the production override value, but for a different reason: `'max'` dynamically detects CPU count, while production's `instances: 8` is a hard-coded number that only applies when `--env production` is used. This distinction matters — if the production server had 16 cores instead, `'max'` would use all 16, but the hardcoded `env_production.instances: 8` would still cap it at 8 regardless of actual core count.

## [262. Zero Downtime Deployment](../12-deployment/262-zero-downtime-deployment.md)

**Q1. What is the difference between `pm2 restart` and `pm2 reload`?**

**A.** `pm2 restart` stops and restarts ALL cluster instances at (roughly) the same time — there's a brief window where no instance is serving traffic, causing real downtime. `pm2 reload` restarts cluster instances ONE AT A TIME in a rolling fashion — PM2 waits for each new instance to be up before moving to the next, so at every moment at least N-1 of N instances are serving requests, achieving zero downtime. `reload` only works in cluster mode, not fork mode.

**Q2. What is Blue-Green deployment and how does it differ from PM2's rolling reload?**

**A.** Blue-Green maintains two FULLY SEPARATE, identical production environments — "Blue" (currently live) and "Green" (new version). You deploy the new version entirely to Green while Blue keeps serving all live traffic, run tests against Green, then switch the load balancer/DNS to route 100% of traffic to Green instantly. If something's wrong, you switch back to Blue immediately (instant rollback). PM2 reload, in contrast, does a rolling restart WITHIN the same environment/fleet, instance by instance — it's simpler and needs less infrastructure (no duplicate environment), but rollback means reloading again with the old code, which is slower than a Blue-Green instant switch.

**Q3. Why is a graceful shutdown handler for SIGTERM/SIGINT essential for zero-downtime deployment?**

**A.** Without it, `process.exit()` (or the default Node behavior on receiving a kill signal) terminates the process immediately, abruptly cutting off any request currently being processed — the client gets a connection reset error. A graceful shutdown handler calls `server.close()`, which stops accepting NEW connections but lets existing in-flight requests complete normally before the process actually exits. This ensures no user-facing request is lost during a restart, which is the core requirement of zero-downtime deployment.

**Q4. How do health checks gate traffic during a deployment, and what happens if you skip them?**

**A.** A health check (`/health` endpoint) tells the load balancer or orchestrator whether an instance is ready to receive traffic. During a deploy, the LB only routes requests to instances that report healthy; a newly-started instance that hasn't finished initializing (e.g., still connecting to the DB) will fail its health check and get no traffic until it's actually ready. Skipping health checks means the LB might send live user traffic to an instance that's still starting up or mid-shutdown, causing connection errors, timeouts, and partial failures exactly during the riskiest moment — the deploy itself.

**Q5. How does a Kubernetes rolling deployment compare conceptually to PM2's cluster reload?**

**A.** Both follow the same core principle — replace instances/pods gradually while keeping enough healthy ones running to serve all traffic, using health checks to gate the switch. Kubernetes does this at a larger scale and across multiple machines: it uses `readinessProbe` to decide when a new pod can receive traffic and `livenessProbe` to restart unhealthy pods, with the deployment controller managing how many old vs new pods exist at once (`maxUnavailable`/`maxSurge`). PM2 reload does the equivalent within cluster-mode instances on a SINGLE machine. Kubernetes additionally handles scheduling pods across nodes, auto-scaling, and self-healing across an entire fleet — capabilities PM2 alone doesn't provide.

**Q. Tricky interview question**

**Q: Your app has graceful shutdown code using `server.close()`, but during `pm2 reload`, you still see a handful of failed requests in your logs. What's the most likely missing piece?**

```javascript
process.on('SIGINT', () => {
  server.close(() => process.exit(0));   // closes server immediately on SIGINT
});
```

**A.** The missing piece is usually the **load balancer not knowing yet** that the instance is shutting down. `server.close()` stops accepting *new* TCP connections right away, but the load balancer (Nginx/ALB) might still be routing new requests to this instance for a brief window — until its next health check cycle notices the instance is gone. The fix is to mark the instance "unhealthy" via the `/health` endpoint FIRST, wait a few seconds for the load balancer to notice and stop routing (its health-check interval, e.g. 2-5s), and only THEN call `server.close()`. This two-phase approach — "announce unhealthy, wait, then actually close" — is the real pattern behind true zero-downtime deploys, not just closing the server immediately on signal.

## [263. Deploy on AWS EC2](../12-deployment/263-deploy-on-aws-ec2.md)

**Q1. What is a Security Group in AWS, and how is it different from a traditional firewall?**

**A.** A Security Group is a virtual, stateful firewall attached to EC2 instances (or other resources) at the network interface level. It controls inbound and outbound traffic via allow-rules (there's no explicit "deny" rule needed — anything not allowed is denied by default). "Stateful" means if you allow inbound traffic on a port, the corresponding outbound response is automatically allowed too, without a separate rule. Unlike a traditional on-prem firewall that's a single shared physical/software appliance, each EC2 instance (or group of instances) can have its own Security Group(s), making per-service network isolation easy to configure.

**Q2. Why should Node.js not be directly exposed to the internet, with Nginx in front of it instead?**

**A.** Nginx handles things Node.js doesn't do well or at all out of the box: TLS/SSL termination (HTTPS), serving static files efficiently, request buffering against slow clients, rate limiting, gzip/brotli compression, and acting as a single stable entry point if you later run multiple Node processes or need to proxy to different services by path. It also adds a layer of isolation — if Node crashes or misbehaves, Nginx can serve a maintenance page or route around it, and the Node process never needs root privileges to bind to privileged ports (80/443), since Nginx handles those and proxies internally to Node's unprivileged port.

**Q3. What's the difference between scaling up (vertical) and scaling out (horizontal) on EC2, and which does an ALB help with?**

**A.** Scaling up (vertical)** means moving to a bigger EC2 instance type (e.g., `t3.medium` → `t3.xlarge`) — more CPU/RAM on the same single machine, but there's a ceiling, and it usually requires a brief restart. **Scaling out (horizontal)** means adding MORE EC2 instances running the same app, splitting traffic between them — this is what an Application Load Balancer enables, distributing requests across multiple instances and allowing near-unlimited scaling, plus redundancy (if one instance dies, others keep serving).

**Q4. What happens to an EC2 instance's public IP address when you stop and start it, and why does that matter for deployment?**

**A.** By default, AWS releases the instance's public IPv4 address when you stop it, and assigns a brand new one when you start it again — unless you've attached an Elastic IP. This matters because your domain's DNS record (or any client hardcoded with the IP) would point to a now-invalid address after a stop/start cycle. An Elastic IP is a static public IP you allocate and associate with the instance; it stays the same regardless of stop/start, so your DNS configuration remains valid.

**Q5. What are the main cost/scaling tradeoffs of deploying on raw EC2 instances versus using a managed service like AWS Lambda or ECS Fargate?**

**A.** Raw EC2 gives maximum control (choose OS, install anything, SSH access) and can be cost-effective for steady, predictable load, but YOU are responsible for patching the OS, scaling logic (or configuring Auto Scaling Groups yourself), high availability setup, and you pay for the instance whether it's busy or idle. Managed services like Lambda (pay per invocation, scales to zero) or ECS Fargate (pay per container task, no OS to manage) remove most operational burden and can be cheaper for spiky/intermittent workloads, but you give up some control (can't SSH into a Lambda function) and may pay a premium per-unit-of-compute compared to a fully-utilized EC2 instance under constant heavy load.

**Q. Tricky interview question**

**Q: You have two EC2 instances behind an Application Load Balancer. One instance's PM2 process crashes but the EC2 instance itself (the VM) stays running. Will the ALB automatically stop sending it traffic?**

**A.** Yes — but only because of the **health check**, not because the ALB inspects PM2 or the OS directly. The ALB's target group periodically calls the configured health check path (e.g., `/health`) over HTTP. If the Node process crashed, nothing is listening on that port anymore — the health check request fails (connection refused / timeout), and the ALB marks that target "unhealthy" after the configured threshold of consecutive failures. It then stops routing new traffic to that instance until health checks start passing again. Meanwhile, PM2 (if configured with auto-restart, which is default) should restart the crashed process within seconds — once it's back up and `/health` responds 200 again, the ALB marks it healthy and resumes sending traffic. This is exactly why BOTH PM2 (process-level recovery) and ALB health checks (traffic-level routing decisions) matter together — PM2 heals the process, the ALB protects users from the window while it's down.

## [264. Deploy on AWS ECS + Docker](../12-deployment/264-deploy-on-aws-ecs-and-docker.md)

**Q1. What is the difference between the ECS Fargate launch type and the EC2 launch type?**

**A.** With the **Fargate** launch type, AWS manages the underlying compute entirely — you specify CPU/memory per task and AWS provisions the infrastructure behind the scenes; you never see or manage an EC2 instance, and you pay per vCPU/memory-second each task actually uses. With the **EC2 launch type**, YOU provision and manage a fleet of EC2 instances (an "ECS cluster" of EC2 instances running the ECS agent), and ECS schedules containers ("tasks") onto those instances, similar to how Kubernetes schedules pods onto nodes. EC2 launch type gives more control and can be cheaper at high, sustained utilization (since you're not paying Fargate's per-task premium), but you're back to managing instance patching and capacity.

**Q2. Why use a multi-stage Dockerfile instead of a single-stage one?**

**A.** A multi-stage build separates the "build environment" (which needs devDependencies, compilers, source files, build tools) from the "runtime environment" (which only needs the compiled output and production dependencies). The final stage only copies what's needed to RUN the app (`COPY --from=builder`), discarding everything else. This produces a significantly smaller final image (faster to push/pull/deploy), reduces the attack surface (no dev tools or source maps in production), and keeps build-time secrets/tools out of the shipped image entirely.

**Q3. What is ECR and why do you need it before deploying to ECS?**

**A.** ECR (Elastic Container Registry)** is AWS's private Docker image registry — similar to Docker Hub but integrated with AWS IAM permissions and within your AWS account/region. ECS task definitions reference a container image by its registry URL, so you must build your Docker image, tag it with your ECR repository's URI, and `docker push` it to ECR before ECS can pull and run it. Using ECR (vs a public registry) keeps your proprietary application images private and benefits from fast, same-region image pulls.

**Q4. How does ECS auto-scaling work, and how is it different from EC2 Auto Scaling Groups?**

**A.** ECS Service Auto Scaling adjusts the **number of running tasks (containers)** for a service based on a target-tracking metric (e.g., keep average CPU utilization at 50% — scale out if above, scale in if below), or based on custom CloudWatch metrics like ALB request count per target. This operates at the container/task level. EC2 Auto Scaling Groups, in contrast, adjust the number of underlying EC2 INSTANCES (virtual machines) based on similar metrics. On Fargate, you only need ECS Service Auto Scaling since there's no EC2 fleet to manage. On the EC2 launch type, you may need BOTH — an EC2 Auto Scaling Group to ensure enough instance capacity exists, AND ECS Service Auto Scaling to decide how many task copies to run on that capacity.

**Q5. What's the main operational difference between deploying on raw EC2 (topic 263) versus ECS + Docker?**

**A.** On raw EC2, you SSH in, manually install Node/PM2/Nginx, and manage the OS and runtime environment directly on a persistent server — you own patching, dependency management, and process supervision (PM2). With ECS + Docker, the application and its entire runtime environment are packaged into an immutable image; ECS handles scheduling, restarting failed containers, rolling deployments, and (with Fargate) removes the underlying server entirely from your responsibility. The tradeoff is added complexity (Dockerfiles, ECR, task definitions, services) in exchange for consistency ("works the same everywhere"), easier horizontal scaling, and less day-to-day server maintenance.

**Q. Tricky interview question**

**Q: You update your ECS service's task definition with a new image and run `aws ecs update-service --force-new-deployment`. During the deploy, do all old tasks get killed before new ones start, like a naive EC2 restart?**

**A.** No — by default, ECS performs a **rolling deployment** governed by the service's `deploymentConfiguration` (`minimumHealthyPercent` and `maximumPercent`). With typical defaults (`minimumHealthyPercent: 100`, `maximumPercent: 200`), ECS first launches NEW tasks with the updated task definition (potentially doubling task count temporarily), waits for them to pass their health checks and register as healthy in the target group, and only THEN starts draining and stopping the OLD tasks — one batch at a time. This means, just like PM2's `reload` or a Kubernetes rolling deployment, there is no moment where zero healthy tasks are serving traffic, as long as your health check endpoint is correctly configured and your app handles `SIGTERM` gracefully to drain in-flight requests during the old task's shutdown.

## [265. AWS Lambda + Node.js](../12-deployment/265-aws-lambda-and-nodejs.md)

**Q1. What is a "cold start" in AWS Lambda and how do you reduce it?**

**A.** A cold start happens when AWS must create a brand-new execution environment for a function — downloading code, starting the runtime, and running top-level (outside-handler) code before the handler itself executes. This adds latency (hundreds of ms to a few seconds). Reduce it by: keeping the deployment package small, moving SDK/DB client initialization outside the handler, using a lighter runtime, avoiding unnecessary npm packages, and using Provisioned Concurrency for latency-critical functions.

**Q2. What are the key limits of AWS Lambda you must design around?**

**A.** Max execution timeout: 15 minutes. Max memory: 10,240 MB (CPU scales with memory). Max deployment package: 50 MB zipped (250 MB unzipped) directly, or up to 10 GB via container images. Max payload (sync invocation, e.g. API Gateway): 6 MB request/response. Max /tmp storage: up to 10 GB (ephemeral, wiped between cold starts). Concurrent executions: default soft limit (often 1,000) shared across the account/region, can be raised. These limits mean Lambda is unsuited for long-running jobs, huge file processing in a single call, or very large payloads without chunking.

**Q3. When would you choose Lambda over a traditional Express server on EC2?**

**A.** Choose Lambda for: bursty/unpredictable traffic (auto-scales instantly without pre-provisioning), event-driven tasks (S3 upload processing, queue consumers, scheduled cron jobs), low-traffic APIs where paying for 24/7 EC2 is wasteful, and teams wanting zero server/OS maintenance. Choose a traditional server when: you need WebSocket/long-lived connections, consistently high sustained traffic (EC2/containers become cheaper than per-invocation billing at scale), need for sub-10ms predictable latency without any cold-start risk, or heavy in-memory caching across requests (Lambda environments are ephemeral and not shared reliably).

**Q4. How does API Gateway + Lambda work together for an HTTP API?**

**A.** API Gateway acts as the HTTP front door — it receives the HTTP request, matches it against configured routes/methods, and transforms it into a Lambda "event" object (containing path, query params, headers, body, etc.) via the Lambda proxy integration. It invokes the Lambda function synchronously, waits for the response, and expects a specific shape back (`{statusCode, headers, body}`), which it translates into the actual HTTP response sent to the client. This lets you build a full REST/HTTP API without running any server process yourself.

**Q5. What are some common event-driven triggers for Lambda besides API Gateway, and give a real use case for each?**

**A.** S3** — trigger on object upload, e.g. auto-resize a Swiggy restaurant's uploaded dish photo. **SQS** — process queued jobs asynchronously, e.g. sending order confirmation emails without blocking the main checkout request. **DynamoDB Streams** — react to table changes in real time, e.g. sync an order status change to a search index or send a push notification. **EventBridge (CloudWatch Events)** — scheduled/cron-like triggers, e.g. a nightly Lambda that generates a sales report. **SNS** — fan-out notifications, e.g. notify multiple downstream services when a payment is confirmed.

**Q. Tricky interview question**

**Q: Why does the SAME Lambda function sometimes respond in 5ms and sometimes take 800ms, for identical requests?**

```javascript
// server.js (same file every time)
exports.handler = async (event) => {
  const start = Date.now();
  const client = new DynamoDBClient({ region: 'ap-south-1' }); // outside? inside? matters!
  const result = await doWork(client, event);
  console.log(`Took ${Date.now() - start}ms`);
  return { statusCode: 200, body: JSON.stringify(result) };
};
```

**A.** This is the **cold start vs. warm start** problem. On a **cold start**, AWS has to: provision a new execution environment (micro-VM/container), download your code, start the Node.js runtime, run all the code OUTSIDE the handler (imports, DB client creation), and only then run the handler body — this can take 200ms-1s+ depending on package size and language runtime. On a **warm start**, AWS reuses an already-initialized environment from a previous invocation (if it hasn't been idle too long) — the handler runs immediately with everything already set up, giving 5-50ms responses. Mitigations: (1) keep deployment package small (fewer dependencies = faster init), (2) initialize DB clients/SDK objects OUTSIDE the handler so they're reused on warm starts, (3) use **Provisioned Concurrency** to keep a fixed number of environments pre-warmed for latency-sensitive APIs, (4) avoid bundling unused packages.

## [266. Serverless Framework](../12-deployment/266-serverless-framework.md)

**Q1. What problem does the Serverless Framework solve that raw AWS Lambda console deployment doesn't?**

**A.** It turns infrastructure into version-controlled code (`serverless.yml`) instead of manual console clicks. This enables code review via git PRs, repeatable deployments across stages (dev/staging/prod) with one command, easy rollback, and onboarding a new teammate in minutes (`git clone` + `serverless deploy`) instead of them manually recreating dozens of console settings.

**Q2. How does `serverless deploy` actually work under the hood?**

**A.** The CLI packages your function code into zip files, uploads them to an S3 bucket it manages, converts your `serverless.yml` into an AWS CloudFormation template (defining Lambda functions, IAM roles, API Gateway routes, event source mappings, and any custom `resources`), and submits that template to CloudFormation. CloudFormation then creates or updates the actual AWS resources as a single tracked "stack," computing a diff against the previous version so only changed resources are touched.

**Q3. What is `serverless-offline` and why is it useful?**

**A.** It's a plugin that emulates API Gateway and Lambda locally, letting you run `serverless offline` and hit your routes (e.g. `http://localhost:3000/orders/123`) exactly as they'd behave in AWS — without deploying anything or incurring any cloud cost. This massively speeds up the development loop since you don't need to redeploy to test every change; it's the serverless equivalent of running `node server.js` locally.

**Q4. How does Serverless Framework compare to AWS SAM and AWS CDK?**

**A.** All three are IaC tools for deploying serverless resources, differing mainly in authoring style and vendor lock-in. **Serverless Framework**: YAML-based, multi-cloud capable (AWS/Azure/GCP with plugins), large plugin ecosystem, easiest learning curve. **AWS SAM**: YAML-based but AWS-native only, tightly integrated with AWS CLI/console, good if you're all-in on AWS tooling. **AWS CDK**: define infrastructure in actual programming languages (TypeScript/Python/etc.) that compile down to CloudFormation — most powerful/flexible for complex logic-driven infra, but steeper learning curve. Teams often choose Serverless Framework for simplicity and quick iteration, CDK for large complex infra needing real programming constructs (loops, conditionals, reusable constructs).

**Q5. How do you manage different environments (dev, staging, prod) in one serverless.yml?**

**A.** Use the `stage` variable (`${opt:stage, 'dev'}`) throughout the config to parameterize resource names, environment variables, and settings — e.g. `orders-${self:provider.stage}` becomes `orders-dev` or `orders-prod`. Each `serverless deploy --stage <name>` creates a completely separate CloudFormation stack with its own isolated resources, so dev and prod never collide or interfere with each other, even though they're defined by the same file.

**Q. Tricky interview question**

**Q: You run `serverless deploy` twice in a row with no code changes — does it re-create all the AWS resources both times?**

```bash
serverless deploy --stage prod   # first deploy
serverless deploy --stage prod   # run again immediately, same code
```

**A.** No. Serverless Framework compiles `serverless.yml` into an AWS **CloudFormation** template and submits it as a "stack" update. CloudFormation compares the new template against the existing stack's current state and computes a **diff** — if nothing changed, it reports "no changes to deploy" (or performs a no-op update) rather than tearing down and recreating resources. This is what makes repeated deploys safe: CloudFormation only creates/modifies/deletes the specific resources that actually differ between template versions, not the entire stack. This also means a bad deploy can be mitigated with `serverless rollback`, since CloudFormation keeps a history of stack versions.

## [267. Deploy on Railway / Render](../12-deployment/267-deploy-on-railway-render.md)

**Q1. What's the fundamental workflow difference between deploying to Railway/Render versus deploying to EC2/Lambda?**

**A.** Railway/Render use a **git-push-to-deploy** model: connect a GitHub repo once, and every push to the configured branch triggers an automatic build + deploy — no SSH, no manual server commands, no IaC files required (though optional config files like `render.yaml` exist). EC2 requires manual server provisioning, SSH access, and typically a CI/CD pipeline you build yourself (e.g. GitHub Actions + SSH deploy script). Lambda requires packaging code as functions and using a deploy tool (Serverless Framework/SAM/CDK) to push to AWS. Railway/Render abstract away almost all of the underlying infrastructure decisions.

**Q2. How do environment variables and secrets work differently on Railway/Render compared to a traditional server?**

**A.** On a traditional VPS, you typically SSH in and manually create/edit a `.env` file on the server, or `scp` it over — error-prone and hard to audit who changed what. On Railway/Render, env vars are set through a web dashboard (or an IaC file like `render.yaml` with `sync: false` for secrets), are injected into `process.env` at container runtime, are never committed to git, and changes trigger an automatic restart with the new values — giving a clean audit trail and no risk of secrets leaking into source control.

**Q3. What are managed database add-ons, and why are they valuable for a startup/side project?**

**A.** Managed add-ons (Postgres, Redis, MySQL) are databases provisioned and maintained by the platform itself — automatic backups, patching, and a connection string handed to your app via an env var, with zero manual installation or server maintenance. For a startup/side project, this eliminates the need for a DevOps-savvy person to configure replication, backups, and security patches manually, letting a small team focus entirely on product code instead of infrastructure upkeep.

**Q4. When would you choose Railway/Render over AWS for a real production business, and when would you outgrow it?**

**A.** Choose PaaS (Railway/Render) for: early-stage startups/MVPs validating product-market fit, side projects, small teams without dedicated DevOps, and apps with moderate, predictable traffic where simplicity matters more than fine-grained control. Outgrow it when: you need complex networking (VPCs, multi-region failover), fine-grained auto-scaling policies, compliance requirements needing specific AWS certifications, very high traffic where AWS's granular pricing/reserved instances become cheaper, or deep integration with other AWS services (S3, SQS, Lambda) that's more natural to manage directly on AWS.

**Q5. How does the "build command" and "start command" concept work on these platforms, and why does it matter?**

**A.** The **build command** (e.g. `npm install`, or `npm run build` for apps with a compile step like TypeScript/webpack) prepares the app for execution — installing dependencies and generating any build artifacts. The **start command** (e.g. `npm start`, which maps to `scripts.start` in `package.json`) is what actually runs the long-lived server process after the build succeeds. Getting these wrong is a common deploy failure: e.g. forgetting a build step for a TypeScript app means the platform tries to run uncompiled `.ts` files directly, or a missing/incorrect start command leaves the platform unsure how to keep the app running.

**Q. Tricky interview question**

**Q: Your Express app works perfectly on `localhost:3000`, but after deploying to Railway, the dashboard shows "deployed" yet the public URL returns a connection error. What's the most likely cause?**

```javascript
// server.js
const PORT = 3000; // hardcoded!
app.listen(PORT, () => console.log('Server started'));
```

**A.** The app is listening on a **hardcoded port (3000)** instead of the port Railway dynamically assigns via `process.env.PORT`. PaaS platforms like Railway and Render route external HTTPS traffic to a container-internal port THEY choose at runtime (often different each deploy) and expect your app to bind to it via this environment variable — if your app ignores it and listens on a different port, the platform's reverse proxy can't find a process to route traffic to, resulting in connection errors even though the container itself "deployed successfully" (the process started, it just isn't listening where traffic arrives). Fix: `const PORT = process.env.PORT || 3000;` and `app.listen(PORT, '0.0.0.0', ...)`.

## [268. CI/CD with GitHub Actions](../12-deployment/268-ci-cd-with-github-actions.md)

**Q1. What is the difference between Continuous Integration and Continuous Deployment?**

**A.** Continuous Integration (CI)** is the practice of automatically building and testing code every time it's pushed or a PR is opened — catching integration bugs early by merging small changes frequently and verifying them immediately. **Continuous Deployment (CD)** extends this by automatically deploying code to production (or staging) once it passes CI, with no manual approval step. Some teams use **Continuous Delivery** instead — code is automatically prepared for release but a human clicks "deploy" — as a middle ground between full automation and manual control.

**Q2. How do GitHub Actions secrets work, and why are they safer than storing credentials in code?**

**A.** Secrets are set in repo (or organization) settings, encrypted at rest by GitHub, and only decrypted into the workflow's environment at run time — they're referenced via `${{ secrets.NAME }}` and are never visible in the repo's code or in workflow file history. GitHub also automatically masks secret values in logs (replacing them with `***`) even if a script accidentally prints them. This is safer than hardcoding credentials because code is visible to anyone with repo read access and lives forever in git history, while secrets are scoped, auditable, and rotatable without touching code.

**Q3. What is a matrix build and why is it useful for Node.js projects?**

**A.** A matrix build runs the same job multiple times with different parameter combinations — e.g. testing against Node 18, 20, and 22 simultaneously. This catches version-specific bugs (a feature available in Node 20 but not 18, or a dependency behaving differently across versions) before they reach production, especially important for npm packages that must support multiple Node versions, or teams migrating between LTS versions. Each matrix combination runs as a fully independent parallel job, so it doesn't slow down the pipeline — it just reports multiple results.

**Q4. How would you design a GitHub Actions pipeline that deploys to production only after manual approval?**

**A.** Use GitHub **Environments** — define a "production" environment with "required reviewers" configured in repo settings. In the workflow, set the deploy job's `environment: production`; GitHub Actions will then pause that job after `needs: test` succeeds and wait for a designated reviewer to approve it in the Actions UI before actually running the deploy steps. This gives Continuous Delivery (automated up to the release gate) while keeping a human decision point before production changes go live — useful for regulated industries like Razorpay/Paytm-style fintech deployments.

**Q5. Why is `npm ci` preferred over `npm install` in a CI/CD pipeline?**

**A.** `npm ci` deletes the existing `node_modules` and installs EXACTLY the versions locked in `package-lock.json`, failing immediately if `package.json` and the lockfile are out of sync — this guarantees the CI environment matches what every other developer and production actually run. `npm install` can silently update the lockfile and install slightly different transitive dependency versions, leading to "it worked in CI but broke in prod" discrepancies. `npm ci` is also generally faster in CI because it skips the dependency-resolution step that `npm install` performs.

**Q. Tricky interview question**

**Q: This workflow has a `deploy` job with `needs: test`, yet it still ran and deployed even though the `test` job failed. Why?**

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    continue-on-error: true   # <-- the clue
    steps:
      - run: npm test

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - run: ./deploy.sh
```

**A.** `continue-on-error: true` on the `test` job tells GitHub Actions to mark the job as **successful overall** even if individual steps inside it fail — the job's final status becomes "success (with a failed step)" rather than "failure." Since `deploy` uses `needs: test`, it only checks whether the `test` job's overall conclusion was success — and because of `continue-on-error`, it was, despite `npm test` actually failing. This is a real-world gotcha: `continue-on-error` is meant for genuinely optional steps (e.g. a flaky linter you don't want blocking merges yet), but if accidentally left on a critical test step, it silently defeats the entire purpose of `needs:` as a quality gate. Fix: remove `continue-on-error` from steps that must actually gate deployment.

## [269. Environment Variables in Production](../12-deployment/269-environment-variables-in-production.md)

**Q1. Why shouldn't `.env` files be used in production containers/platforms?**

**A.** `.env` files are a local-development convenience loaded by `dotenv`. In production (Docker, Kubernetes, PM2, Railway, AWS ECS), the orchestration platform injects env vars directly into the process environment through its own secret-management system (AWS Secrets Manager, Docker `--env-file`/secrets, Kubernetes Secrets). Baking a `.env` file into a Docker image means secrets are embedded in the image layer — anyone who gets the image gets the secrets. Platform-injected vars are not part of the image and can be rotated without rebuilding.

**Q2. How do you handle different configs for dev/staging/production?**

**A.** Use `NODE_ENV` to branch logic + separate `.env.development`, `.env.staging`, `.env.production` files locally (loaded conditionally), but in real staging/production deployments the actual values come from the platform's env var settings (not files). Keep a single `config.js` that reads from `process.env` with sensible defaults, so the rest of the app never checks `NODE_ENV` directly — it reads from the centralized config.

**Q3. What's the risk of logging `process.env` directly?**

**A.** `console.log(process.env)` dumps EVERY environment variable including secrets like `JWT_SECRET`, `DATABASE_URL` (which often contains the password), cloud credentials, etc. into logs — and logs are often shipped to third-party services (Datadog, CloudWatch) or stored in plaintext files. Always mask or whitelist specific non-sensitive vars (`PORT`, `NODE_ENV`) when logging config at startup.

**Q4. How do secret managers (AWS Secrets Manager, HashiCorp Vault) improve on plain env vars?**

**A.** Plain env vars are static — once set, they sit in the process memory and container spec. Secret managers add: (1) encryption at rest, (2) automatic rotation (e.g. DB password changes every 30 days without code changes), (3) fine-grained IAM access control over who/what can read a secret, (4) audit logs of every access. Node apps typically fetch secrets from the manager at startup via an SDK call, then populate `process.env` or an in-memory config object — avoiding ever writing the raw secret to disk.

**Q5. What happens if two conflicting env vars are set — one in `.env` and one in the shell?**

**A.** Shell/platform-injected environment variables take precedence over `.env` file values when using `dotenv`, because `dotenv.config()` by default does NOT override already-set `process.env` keys. This is intentional — it lets platform-level overrides win over local defaults. Pass `{ override: true }` to `dotenv.config()` if you explicitly want `.env` to win, but this is rarely desired in production-like setups.

**Q. Tricky interview question**

```javascript
// What does this print?
process.env.PORT = 3000;
console.log(typeof process.env.PORT);
console.log(process.env.PORT + 1);
```

**A.** `string` then `30001`. ALL values in `process.env` are strings, regardless of what you assign — Node.js coerces them. `process.env.PORT + 1` does string concatenation (`"3000" + 1` → `"30001"`), not numeric addition. This is why `Number(process.env.PORT)` or `+process.env.PORT` is required before doing any math or comparisons (e.g. `if (process.env.PORT > 1000)` would compare strings lexically, giving wrong results for some values).

## [270. SSL Setup with Let's Encrypt](../12-deployment/270-ssl-setup-with-lets-encrypt.md)

**Q1. What is the difference between SSL and TLS?**

**A.** SSL (Secure Sockets Layer) is the predecessor protocol, now deprecated due to vulnerabilities (POODLE attack, etc.). TLS (Transport Layer Security) is its modern successor — TLS 1.2 and 1.3 are what's actually used today. "SSL certificate" is the common colloquial term, but the actual protocol running is TLS. Let's Encrypt issues X.509 certificates usable with TLS.

**Q2. What is the ACME protocol?**

**A.** ACME (Automated Certificate Management Environment) is the protocol Let's Encrypt uses to automate certificate issuance. The client (Certbot) proves domain control via a "challenge": HTTP-01 (places a file at a specific URL path on your domain for Let's Encrypt to fetch) or DNS-01 (creates a specific TXT DNS record). Once verified, Let's Encrypt's ACME server issues the signed certificate — the entire process is scriptable with zero human interaction, enabling full automation.

**Q3. Should Node.js handle SSL directly, or should it sit behind a reverse proxy?**

**A.** In almost all production setups, Node.js sits behind a reverse proxy (Nginx, HAProxy, or a cloud load balancer like AWS ALB) that terminates SSL. Reasons: (1) Nginx is more battle-tested and efficient at TLS handshakes, (2) certificate renewal/reload is handled at the infra layer without touching app code, (3) you can run multiple Node processes behind one Nginx instance, (4) Nginx can also do gzip compression, static file serving, and rate limiting before traffic reaches Node.

**Q4. What is HSTS and why does it matter alongside Let's Encrypt?**

**A.** HSTS (HTTP Strict Transport Security) is a response header (`Strict-Transport-Security: max-age=31536000`) that tells browsers "always use HTTPS for this domain, never fall back to HTTP, even if a link or bookmark uses http://". Without HSTS, a man-in-the-middle could intercept the initial HTTP request before the 301 redirect to HTTPS happens. Combined with Let's Encrypt certs, HSTS closes this gap. Payment-related apps (Razorpay, Paytm) always set HSTS with long max-age and `includeSubDomains`.

**Q5. How would you set up SSL for a wildcard subdomain (e.g. *.myapp.com) with Let's Encrypt?**

**A.** Wildcard certs require the DNS-01 challenge (HTTP-01 can't prove ownership of a wildcard since there's no single URL path covering all subdomains). Use `certbot certonly --manual --preferred-challenges dns -d "*.myapp.com"` or an automated DNS plugin (`certbot-dns-cloudflare`, `certbot-dns-route53`) that programmatically creates the required TXT record via your DNS provider's API, then Let's Encrypt verifies it and issues the wildcard cert covering all subdomains.

**Q. Tricky interview question**

**Q: Why does Let's Encrypt issue certificates valid for only 90 days, while commercial CAs often offer 1-2 years?**

**A.** Short lifetimes (90 days) FORCE automation — if renewal must happen every 90 days, operators are compelled to build automated renewal (Certbot cron/systemd timer) rather than relying on manual processes that get forgotten. This also limits the damage window if a certificate's private key is ever compromised (a leaked cert is only dangerous for up to 90 days, not years). It's a deliberate security design choice: automation-by-necessity reduces both human error and the blast radius of key compromise.

## [271. Domain + DNS Setup](../12-deployment/271-domain-and-dns-setup.md)

**Q1. What's the difference between an A record and a CNAME record?**

**A.** An **A record** maps a domain directly to an IPv4 address (`yourdomain.com → 13.234.56.78`). A **CNAME record** maps a domain to ANOTHER domain name, not an IP (`www.yourdomain.com → yourdomain.com`, or `api.yourdomain.com → my-alb-123.us-east-1.elb.amazonaws.com`). CNAMEs are preferred when the target's IP can change (load balancers, CDNs) since you only need to update one place. CNAMEs cannot be used at the zone apex (bare domain) per DNS spec — use an A record or provider-specific ALIAS record there instead.

**Q2. What is TTL in DNS and why does it matter for deployments?**

**A.** TTL (Time To Live) tells resolvers how long (in seconds) to cache a DNS record before re-querying. High TTL (e.g. 86400s/24h) reduces DNS query load but means changes propagate slowly. Low TTL (e.g. 60s) propagates changes fast but increases query volume/cost. Before planned infrastructure migrations (new server IP, switching load balancers), lower the TTL days in advance so the eventual cutover propagates quickly.

**Q3. How does Let's Encrypt's HTTP-01 challenge depend on DNS being correctly configured?**

**A.** HTTP-01 challenge requires Let's Encrypt's servers to reach `http://yourdomain.com/.well-known/acme-challenge/<token>` — this only works if the domain's A/CNAME record already points to the server running Certbot. If DNS isn't propagated yet, the challenge request either times out or hits the wrong server, and certificate issuance fails with a DNS/connection error.

**Q4. What are MX and TXT records used for?**

**A.** MX (Mail Exchange)** records specify which mail servers handle email for the domain (e.g. pointing to Google Workspace or SendGrid's servers) — critical for `support@yourdomain.com` to work. **TXT** records hold arbitrary text, commonly used for: domain ownership verification (Google Search Console, SSL DNS-01 challenges), SPF records (anti-spam, specifying which servers can send email as your domain), and DKIM/DMARC email authentication.

**Q5. How would you set up a multi-region Node.js deployment using DNS?**

**A.** Use DNS-based load balancing/failover: Route 53 (or Cloudflare) supports **latency-based routing** (directs users to the nearest region) or **health-check-based failover** (if the primary region's health check fails, DNS automatically starts resolving to the secondary region's IP/ALB). Each region runs its own Node.js app behind its own load balancer; the Node app code itself needs no awareness of this — it's purely a DNS/infra-layer concern, though apps should expose a reliable `/health` endpoint that the DNS provider's health checker polls.

**Q. Tricky interview question**

```javascript
// What's the catch with this code if run right after changing DNS records?
const dns = require('dns');
dns.lookup('yourdomain.com', (err, address) => {
  console.log(address); // might print the OLD IP even hours after the DNS change!
});
```

**A.** `dns.lookup` uses the OS-level resolver, which respects caching at multiple layers — your OS's DNS cache, your router, your ISP's resolver, and the TTL set on the DNS record itself. If the old record had `TTL=86400` (24 hours), resolvers that already cached it won't re-query until that TTL expires, even though the authoritative DNS server now has the new value. This is why `dig +trace yourdomain.com` or `dig @8.8.8.8 yourdomain.com` (querying a specific resolver directly, bypassing local cache) is used to check the ACTUAL current state, and why lowering TTL BEFORE a planned migration (to e.g. 60 seconds) minimizes propagation delay.

## [272. Node.js Production Checklist](../12-deployment/272-nodejs-production-checklist.md)

**Q1. What's the difference between `process.exit(1)` in an error handler vs letting the process hang?**

**A.** `process.exit(1)` terminates the process immediately with a non-zero exit code, signaling failure to the process manager (PM2, systemd, Kubernetes), which then restarts it — this is the SAFE behavior after an uncaught exception, because the app may be in a corrupted/unknown state. Letting the process "hang" (not exiting) after a critical error means it keeps accepting requests in a broken state, which is worse — it may serve wrong responses or leak memory indefinitely. Always exit cleanly and let the orchestrator restart.

**Q2. Why is `app.disable('x-powered-by')` considered a security best practice?**

**A.** By default, Express sends an `X-Powered-By: Express` header on every response. This leaks information about your tech stack to attackers, who can then target known Express/Node vulnerabilities more precisely. It's a minor "defense in depth" measure — disabling it doesn't stop a determined attacker (response timing/headers can still fingerprint Express) but removes easy reconnaissance. `helmet()` also disables this automatically.

**Q3. What should a `/health` endpoint actually check?**

**A.** A good health check verifies the app can actually serve traffic, not just that the process is alive. Shallow check: just return 200 if the process responds (used for basic liveness probes). Deep check: also verify DB connectivity (`SELECT 1`), Redis connectivity, and critical downstream dependencies — but with a timeout, since a hanging health check can cause the load balancer to wrongly mark ALL instances unhealthy. Many teams expose `/health/live` (shallow, for restart decisions) and `/health/ready` (deep, for traffic-routing decisions) separately — matching Kubernetes' liveness/readiness probe pattern.

**Q4. How does connection pooling prevent production outages?**

**A.** Without a pool, each DB query might open a new connection — under load, you exhaust the database's max connection limit (e.g. Postgres default 100), causing new queries to fail with "too many connections" errors, cascading into total outage. A pool (e.g. `pg.Pool` with `max: 20`) reuses a fixed number of connections across all requests, queuing excess requests briefly rather than overwhelming the DB. Tuning pool size correctly (based on DB capacity ÷ number of app instances) is a critical pre-launch checklist item.

**Q5. What's the role of `npm audit` in a production checklist, and its limitations?**

**A.** `npm audit` scans `package-lock.json` against a vulnerability database and flags known CVEs in dependencies (and their transitive dependencies), categorized by severity. It should run in CI and block deploys on high/critical findings (`npm audit --audit-level=high`). Limitation: it only catches KNOWN, publicly disclosed vulnerabilities — zero-days or logic bugs in your own code aren't caught. It's one layer of defense, not a complete security review; should be paired with dependency pinning, minimal dependency count, and periodic manual review of critical packages.

**Q. Tricky interview question**

```javascript
// This "works" in dev. What's wrong with it in production?
app.get('/api/user/:id', async (req, res) => {
  const user = await db.findUser(req.params.id);
  res.json(user);
});
// No try/catch, no error middleware call
```

**A.** If `db.findUser` throws (e.g. DB connection lost), this is an async function — the rejection becomes an unhandled promise rejection UNLESS caught. In Express 4.x, errors thrown inside async route handlers are NOT automatically passed to `next(err)` — they crash the process (if you have strict `unhandledRejection` handlers) or hang the request (if you don't). The fix: wrap in try/catch and call `next(err)`, or use `express-async-errors` / Express 5's native async error handling, or wrap routes in a helper: `const wrap = fn => (req, res, next) => fn(req, res, next).catch(next);`. This is one of the most common production incidents in Express apps — a single DB blip takes down the entire server instead of just failing that one request.
