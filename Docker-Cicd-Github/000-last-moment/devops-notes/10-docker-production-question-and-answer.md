# Docker Production Q&A

## Important scenario Q&A

**Q. A container ignores shutdown and drops requests. What do you check?**

**A.** Inspect PID 1 and signal handling. Drain requests within the grace period and test termination under load.

## [211. Production Docker Checklist](../../devops-notes/10-docker-production/211-production-docker-checklist.md)

**Q. Tricky interview question**

**Q:** Your image is scanned clean and runs as non-root, yet the host got compromised through the container. Name three things the checklist may have missed.

**A.** (1) The container was started with `--privileged` or the Docker socket mounted, so root-equivalent access existed anyway. (2) A writable bind mount of a host directory such as `/etc` or `~/.ssh`. (3) Kernel-level escape because the host kernel was unpatched (containers share the host kernel), or capabilities like `SYS_ADMIN` were added. A clean image scan only covers packages inside the image, not how it is run.

**Q1. Why pin image tags and even digests?**

**A.** Tags are mutable; `node:20` changes over time. A digest (`image@sha256:...`) is immutable, guaranteeing the exact bytes, which helps reproducibility and supply-chain security. Trade-off: you must update deliberately (Dependabot/Renovate).

**Q2. What are restart policies and which do you use?**

**A.** `no`, `on-failure[:N]`, `always`, `unless-stopped`. For servers use `unless-stopped` (restarts after reboot/crash, but respects a manual `docker stop`).

**Q3. Where should secrets live?**

**A.** Not in the Dockerfile, image layers or git. Use runtime injection: Docker/Compose secrets (files), env from a secret manager (AWS Secrets Manager/SSM), or orchestrator secrets. Remember env vars are visible in `docker inspect`.

**Q4. How do you keep images small and why?**

**A.** Multi-stage builds, alpine/slim/distroless bases, `--omit=dev`, cleaning package caches. Smaller means faster pulls and fewer CVEs.

**Q5. What must you monitor for containers?**

**A.** Restart count, OOM kills, CPU/memory against limits, healthcheck status, disk usage (images, volumes, logs), and application error rates.

## [212. Docker Security Hardening](../../devops-notes/10-docker-production/212-docker-security-hardening.md)

**Q. Tricky interview question**

**Q:** The container runs as non-root. Can an attacker still become root on the host?

**A.** Yes, in several cases: the container is privileged or has dangerous capabilities (`SYS_ADMIN`, `SYS_PTRACE`); docker.sock is mounted (the attacker can start a new privileged container mounting `/`); a sensitive host path is bind-mounted writable; or a kernel/runc vulnerability allows escape. Non-root reduces risk but is one layer. Also, UID 0 inside maps to UID 0 on the host unless user namespaces/rootless Docker are used, so a root process that escapes is root on the host.

**Q1. Containers vs VMs, security-wise?**

**A.** VMs have their own kernel behind a hypervisor (strong isolation). Containers share the host kernel and rely on namespaces, cgroups, capabilities and seccomp, so the attack surface is the kernel syscall interface. Hence layered hardening.

**Q2. What is rootless Docker or userns-remap?**

**A.** The daemon and containers run as an unprivileged host user, or container root maps to a high host UID. Even if an attacker escapes as "root", they are an unprivileged user on the host.

**Q3. What does `no-new-privileges` do?**

**A.** Sets a kernel flag so the process and children cannot gain extra privileges through setuid/setgid binaries or file capabilities.

**Q4. How do you handle vulnerabilities found by Trivy in the base image?**

**A.** Update the base/rebuild, switch to a slimmer/distroless base, check if the vulnerable package is even used, and document exceptions (`.trivyignore`) with an expiry. Prioritise fixable CRITICAL/HIGH.

**Q5. Why avoid `latest` and unknown public images?**

**A.** Supply-chain risk. Use official or verified images, pin versions/digests, and consider signing with cosign and verifying in CI.

## [213. Non-Root User Setup](../../devops-notes/10-docker-production/213-non-root-user-setup.md)

**Q. Tricky interview question**

You added `USER app`, but `docker exec -u 0 api sh` still gives you root. Is the non-root setup broken?

**A.** No. `USER` sets the default user for the main process only. The Docker admin can still exec as root, because anyone who can talk to the Docker daemon is effectively root on the host. The protection is against a compromised app inside the container. Also remember that a user in the `docker` group is equivalent to root, so restrict that group.

**Q1. Why use a numeric UID in `USER`?**

**A.** Orchestrators like Kubernetes can verify `runAsNonRoot` only if the user is numeric; names require reading `/etc/passwd`.

**Q2. What does `--chown` do in `COPY`?**

**A.** Sets file ownership at copy time without an extra `RUN chown` layer (which would duplicate the data).

**Q3. What is user namespace remapping?**

**A.** A daemon feature (`userns-remap`) that maps container root to an unprivileged host UID, so even container root is harmless on the host. Rootless Docker goes further by running the daemon itself as non-root.

**Q4. Can non-root users bind port 80?**

**A.** Not by default (ports under 1024 are privileged), except with a sysctl `net.ipv4.ip_unprivileged_port_start` change or capability `NET_BIND_SERVICE`. Better to use a high port.

**Q5. How do you check a running container's user?**

**A.** `docker exec <c> id` or `docker inspect --format '{{.Config.User}}'`.

## [214. Read-Only Root Filesystem](../../devops-notes/10-docker-production/214-read-only-root-filesystem.md)

**Q. Tricky interview question**

The container is `read_only: true` but you can still write to `/tmp`. Did read-only fail?

**A.** No. `/tmp` is a `tmpfs` mount (or a volume) and mounts are independent of the root filesystem flag. That is intentional: you whitelist exactly the writable places. If `/tmp` should not allow executables add `noexec,nosuid`. If you find `/tmp` writable without having configured it, check for an image with a VOLUME instruction on that path, because VOLUME creates a writable anonymous volume.

**Q1. What error does an app see?**

**A.** `EROFS: read-only file system` (errno 30).

**Q2. tmpfs vs volume for writable paths?**

**A.** tmpfs lives in RAM and is wiped on stop (good for temp, sockets, pid). Volumes persist (good for uploads, DB data).

**Q3. Does read-only stop all attacks?**

**A.** No. Memory-only malware, network attacks and writes to volumes are still possible; it limits persistence and tool dropping.

**Q4. How do you find out what to allow?**

**A.** Run once normally, use `docker diff`, check startup errors, and test every code path including log files and uploads.

**Q5. How does Kubernetes express this?**

**A.** `securityContext.readOnlyRootFilesystem: true` with `emptyDir` volumes for writable paths.

## [215. Dropping Linux Capabilities](../../devops-notes/10-docker-production/215-dropping-linux-capabilities.md)

**Q. Tricky interview question**

A container has `cap_drop: [ALL]`, but the Nginx image still starts and binds port 80. How, if `NET_BIND_SERVICE` was dropped?

**A.** Binding to ports below 1024 normally needs `NET_BIND_SERVICE` in the container's network namespace. If it truly were dropped, bind to 80 would fail with EPERM. Two realistic explanations: the Compose file also re-added it with `cap_add`, or the image is `nginx-unprivileged` listening on 8080 and the host port map (`80:8080`) is done by Docker's proxy outside the container. Also note that modern Docker sets `net.ipv4.ip_unprivileged_port_start=0` inside containers in recent versions, which lets any process bind low ports in the container namespace; so the capability may not be required at all there. (Version-dependent: check `docker exec c cat /proc/sys/net/ipv4/ip_unprivileged_port_start`.)

**Q1. What is a capability?**

**A.** A fine-grained slice of root privilege, checked by the kernel for each privileged operation.

**Q2. Which dangerous capabilities should never be granted?**

**A.** `SYS_ADMIN`, `SYS_PTRACE`, `SYS_MODULE`, `NET_ADMIN` (unless required), `DAC_READ_SEARCH`; and the `--privileged` flag grants all.

**Q3. How do you find the capabilities an app needs?**

**A.** Start with drop ALL, read EPERM errors, use `strace -f` or run in a test environment, and add back one at a time.

**Q4. What does `no-new-privileges` do?**

**A.** It sets a kernel flag so execve cannot gain extra privileges via setuid/setgid binaries or file capabilities.

**Q5. How does this relate to seccomp?**

**A.** Capabilities restrict which privileged actions are allowed; seccomp restricts which system calls can be made at all. They are complementary (next topic).

## [216. Seccomp Profiles](../../devops-notes/10-docker-production/216-seccomp-profiles.md)

**Q. Tricky interview question**

**Q:** Your container works on your laptop but crashes on the production server with "Operation not permitted" after you added a custom seccomp profile. CPU architecture differs (Mac M1 vs EC2 x86). What do you check?

**A.** Syscall names and numbers differ by architecture, and some syscalls exist on one but not the other (for example `open` exists on x86_64 but arm64 only has `openat`). If the profile lists only one architecture in `architectures`, calls on the other are denied by `defaultAction`. Check `architectures`, use the `openat` family, and look at `dmesg` / audit log to see which syscall number was denied. Test the profile on the same architecture as production.

**Q1. What is seccomp and how is it different from capabilities?**

**A.** Capabilities split root's powers into pieces (e.g. NET_ADMIN). Seccomp filters individual system calls. They work together: capabilities say "what privileged things you may do", seccomp says "which syscalls you may call at all".

**Q2. Does Docker apply seccomp by default?**

**A.** Yes. Since Docker 1.10 a default profile is applied to every container, blocking about 44 syscalls. It is disabled only by `seccomp=unconfined` or `--privileged`.

**Q3. How would you create a minimal profile for your app?**

**A.** Run the app with a tracing tool (`strace -c -f`, or the OCI `oci-seccomp-bpf-hook`) during tests, collect all syscalls used, generate an allow-list with `defaultAction: SCMP_ACT_ERRNO`, and test in CI.

**Q4. What is the difference between SCMP_ACT_ERRNO and SCMP_ACT_KILL?**

**A.** ERRNO makes the syscall return an error and the process continues (easier to debug). KILL terminates the process immediately. LOG only logs. Use ERRNO or LOG while learning, KILL for strict cases.

**Q5. How does Kubernetes use seccomp?**

**A.** Set `securityContext.seccompProfile.type: RuntimeDefault` (runtime's default) or `Localhost` (custom file). Since v1.27 `--seccomp-default` can make RuntimeDefault the cluster default.

## [217. AppArmor in Docker](../../devops-notes/10-docker-production/217-apparmor-in-docker.md)

**Q. Tricky interview question**

**Q:** The app is root inside the container, and AppArmor denies writing to `/etc/shadow`. Can root inside the container bypass it with `chmod`?

**A.** No. AppArmor is mandatory access control: it is checked in addition to normal Unix permissions and is enforced by the kernel based on the profile attached to the process, not on the user ID. Even root cannot change its own profile unless it has the right capability (`mac_admin`), and Docker drops that. So `chmod` does not help; access is still denied.

**Q1. What is the difference between AppArmor and seccomp?**

**A.** Seccomp filters syscalls (what calls can be made). AppArmor controls resources (which files, network, capabilities). Use both: they cover different attack paths.

**Q2. What is docker-default?**

**A.** A profile Docker generates and loads automatically. It allows normal container behaviour but denies writes to `/proc/sys`, `/sys`, mounting, and ptrace of other profiles.

**Q3. AppArmor vs SELinux?**

**A.** AppArmor is path-based, simpler, used on Ubuntu/Debian/SUSE. SELinux is label-based, more granular but more complex, used on RHEL/Fedora/Amazon Linux. Docker supports either, one at a time per host.

**Q4. How do you debug a denied operation?**

**A.** Check `dmesg | grep DENIED` or `journalctl -k`, find the path and operation, then add a rule or use `aa-logprof` to generate rules from logs.

**Q5. Does AppArmor work inside Docker Desktop on Mac?**

**A.** Docker Desktop runs a Linux VM with its own kernel; behaviour is limited and not representative of your Ubuntu server. Test on the same OS as production.

## [218. Docker Bench Security](../../devops-notes/10-docker-production/218-docker-bench-security.md)

**Q. Tricky interview question**

**Q:** Docker Bench shows all PASS for section 5, yet a pentester got root on the host through a container. How is that possible?

**A.** Docker Bench checks configuration at the time it runs, against a fixed checklist. It does not find vulnerable software (an outdated kernel or runc), application bugs, leaked secrets, or runtime behaviour after the scan. A container could also have been created after the scan with `--privileged`. Bench is a baseline, not a guarantee. Combine it with image scanning, patching, runtime monitoring (Falco) and admission policies.

**Q1. What is the CIS Docker Benchmark?**

**A.** A consensus document from the Center for Internet Security listing recommended secure settings for the Docker host, daemon, images and containers. Docker Bench automates checking it.

**Q2. What do PASS, WARN, INFO, NOTE mean?**

**A.** PASS: compliant. WARN: not compliant, should fix. INFO: needs manual review. NOTE: advisory only.

**Q3. Why is mounting docker.sock into a container flagged?**

**A.** Whoever controls the socket controls the Docker daemon, which is root on the host. A compromised container with the socket can start a privileged container and take over the host.

**Q4. How do you integrate it in CI/CD?**

**A.** Run on provisioning (Ansible), on a schedule, parse the JSON log, fail or alert if WARN count exceeds a threshold, store the report as an artifact.

**Q5. What are alternatives?**

**A.** Trivy (CVE scan), Dockle (image lint on CIS), Falco (runtime), Lynis (host audit), kube-bench for Kubernetes.

## [219. Resource Limits in Production](../../devops-notes/10-docker-production/219-resource-limits-in-production.md)

**Q. Tricky interview question**

**Q:** You set `--cpus 0.5` but `docker stats` shows 100% CPU for the container. Is the limit broken?

**A.** No. `docker stats` CPU% is relative to ONE core (can go above 100% on multi-core). With `--cpus 0.5` the maximum shown is about 50%. If you see 100%, you probably have `--cpus 1`. Also, CPU limit uses CFS quota: the container can burst to full speed for part of each 100 ms period and then gets throttled, so check `cpu.stat` throttled_time to see throttling. Memory behaves differently: it is not throttled, it is killed.

**Q1. Difference between CPU limits and memory limits behaviour?**

**A.** CPU is compressible: exceeding it only slows the container. Memory is incompressible: exceeding it triggers OOM kill.

**Q2. What is exit code 137?**

**A.** 128 + 9 (SIGKILL). It means the process was killed, often by OOM killer or `docker kill` / grace period expiry. Confirm with `OOMKilled=true`.

**Q3. `limits` vs `reservations`?**

**A.** Limits are the maximum allowed. Reservations are the minimum guaranteed or used for scheduling (Swarm/Kubernetes requests). In plain Compose, memory reservation is a soft limit.

**Q4. Why does a container sometimes see host memory in `free -m`?**

**A.** Tools like `free`, `top` read /proc which shows host values. Check `/sys/fs/cgroup/memory.max` (cgroup v2) for the real limit. Modern Node (v12+) and Java detect cgroup limits.

**Q5. How do you pick limit values?**

**A.** Load-test, measure peak with `docker stats` or Prometheus cAdvisor, set limit = peak + 25%, set reservation = typical usage, and review monthly.

## [220. Health Checks in Production](../../devops-notes/10-docker-production/220-health-checks-in-production.md)

**Q. Tricky interview question**

**Q:** Your database goes down for 30 seconds. All API containers have health checks hitting `/health` which runs `SELECT 1`, and your orchestrator restarts unhealthy containers. What happens, and how do you fix the design?

**A.** Every API container becomes unhealthy at the same moment and the orchestrator restarts all of them (restart storm). They come back, hit the still-recovering DB with many new connections (thundering herd), and the outage gets longer. The app was fine; it only needed to wait. Fix: liveness must not check dependencies; readiness may check DB, but failing readiness only removes the pod/task from the load balancer and does not restart it. Add retries/backoff for DB reconnection inside the app.

**Q1. HEALTHCHECK exit codes?**

**A.** 0 healthy, 1 unhealthy, 2 reserved (do not use). Any other code is treated as unhealthy-ish but should be avoided.

**Q2. Healthcheck vs depends_on?**

**A.** `depends_on` alone only orders start. With `condition: service_healthy` it waits until the dependency's health check passes.

**Q3. Liveness vs readiness vs startup probes?**

**A.** Liveness: restart if dead. Readiness: send traffic only if ready. Startup (Kubernetes): give slow apps time before liveness begins. Docker has one HEALTHCHECK plus `start_period`.

**Q4. How to disable an inherited HEALTHCHECK?**

**A.** `HEALTHCHECK NONE` in the Dockerfile, or `healthcheck: disable: true` in Compose.

**Q5. Does the health check run on the host?**

**A.** No, inside the container, so the tool (wget/curl) must exist in the image and the app must listen on 127.0.0.1 or 0.0.0.0.

## [221. Graceful Shutdown in Docker](../../devops-notes/10-docker-production/221-graceful-shutdown-in-docker.md)

**Q. Tricky interview question**

**Q:** Your app handles SIGTERM perfectly in local tests, but in production users still get a few 502 errors on every deploy. Why?

**A.** Shutdown starts at the same instant the proxy still believes the instance is healthy. Nginx or the ALB keeps sending a few new requests (or reuses keep-alive connections) to a server that has just closed its listener, so they fail with connection refused/reset. The fix is ordering: first make the instance "not ready" (or deregister it) and wait a short delay, then stop accepting connections, then drain. Also set the proxy's upstream keep-alive timeout lower than the app's, and use the ALB deregistration delay.

**Q1. What happens when `docker stop` is called?**

**A.** SIGTERM to PID 1, wait `stop_grace_period` (10s default), then SIGKILL. `docker stop -t 30` changes the wait.

**Q2. Why use `init: true`?**

**A.** It runs tini as PID 1, which forwards signals and reaps zombie processes. Useful when your app spawns child processes.

**Q3. How is graceful shutdown tested?**

**A.** Start a long request (`curl /slow`), run `docker stop`, and check that the request completes and the exit code is 0. In CI, run it as an integration test.

**Q4. What about WebSockets and long jobs?**

**A.** Notify clients to reconnect (close frame with code 1001), stop consuming from the queue, finish or requeue the current job, and extend the grace period for jobs.

**Q5. Exit code 143 vs 137?**

**A.** 143 = 128+15, ended by SIGTERM unhandled. 137 = 128+9, SIGKILL (grace period ran out or OOM). Seeing 137 on every deploy means shutdown is too slow or ignored.

## [222. Signals in Docker (SIGTERM)](../../devops-notes/10-docker-production/222-signals-in-docker-sigterm.md)

**Q. Tricky interview question**

**Q:** Your Node.js container takes exactly 10 seconds to stop on every deploy and the exit code is 137. Logs show no "shutting down" message. The Dockerfile has `CMD npm start`. What is going on and how do you fix it?

**A.** `CMD npm start` is shell form, so `/bin/sh -c "npm start"` is PID 1, and npm spawns node as a child. SIGTERM goes to the shell/npm, which does not forward it to node. Node never sees the signal, so Docker waits the 10 s grace period and sends SIGKILL (137 = 128 + 9). Fix: use exec form `CMD ["node","server.js"]`, add a SIGTERM handler, and optionally `init: true`.

**Q1. What does `docker stop` do exactly?**

**A.** It sends SIGTERM (or the image's `STOPSIGNAL`) to PID 1, waits the timeout (default 10 s, `-t` to change), then sends SIGKILL. `docker kill` sends SIGKILL (or any signal with `-s`) immediately.

**Q2. Why is PID 1 special in a container?**

**A.** The kernel gives PID 1 no default signal actions: a signal with no handler is ignored. PID 1 also must reap orphaned child processes (zombies). Use an init such as tini (`docker run --init` or Compose `init: true`).

**Q3. Difference between shell form and exec form of CMD/ENTRYPOINT?**

**A.** Shell form (`CMD node app.js`) wraps in `/bin/sh -c`, shell is PID 1 and signals are not forwarded. Exec form (`CMD ["node","app.js"]`) runs the binary directly as PID 1.

**Q4. What exit codes tell you how a container stopped?**

**A.** 0 = clean exit, 143 = terminated by SIGTERM (128+15) without a handler, 137 = SIGKILL (128+9), often after grace timeout or OOM kill.

**Q5. How do you pick a good `stop_grace_period`?**

**A.** Slightly above your longest normal request or job (e.g. 30 s for APIs, minutes for workers), and keep the app's own force-exit timer lower than it. Also align with load balancer deregistration delay.

## [223. Container Orchestration Need](../../devops-notes/10-docker-production/223-container-orchestration-need.md)

**Q. Tricky interview question**

**Q:** "We have Docker Compose with `restart: always` on one server. Why do we need an orchestrator at all?"

**A.** `restart: always` only restarts a container on the same machine. If the machine dies (hardware, kernel panic, region outage), everything is gone. It also cannot schedule across nodes, scale based on load, do health-aware rolling updates or roll back automatically, and has no cluster-wide service discovery or secrets. The orchestrator is about the **cluster**: reschedule workloads to healthy nodes, keep N replicas, and update safely. If your uptime needs are modest and one server is acceptable, Compose is perfectly valid.

**Q1. What problems does an orchestrator solve?**

**A.** Scheduling, self-healing, scaling, rolling updates/rollbacks, service discovery and load balancing, secrets/config management, and resource limits across many hosts.

**Q2. What is "desired state"?**

**A.** You declare what you want (image, replicas, resources). A control loop continuously compares it with actual state and takes action to converge. This is declarative management, unlike imperative `docker run` scripts.

**Q3. Name popular orchestrators and one line on each.**

**A.** Kubernetes (industry standard, rich ecosystem, complex), Docker Swarm (simple, built into Docker), AWS ECS (AWS-native, Fargate removes servers), HashiCorp Nomad (simple, runs non-container workloads too).

**Q4. How does service discovery work in an orchestrator?**

**A.** Each service gets a stable DNS name and virtual IP; the cluster DNS resolves it and load-balances across healthy replicas, so containers never hardcode IPs.

**Q5. When would you NOT use an orchestrator?**

**A.** Single server, small team, low traffic, or tolerable downtime. The operational complexity and cost outweigh the benefits.

## [224. Docker Swarm Basics](../../devops-notes/10-docker-production/224-docker-swarm-basics.md)

**Q. Tricky interview question**

**Q:** You published port 80 for service `web` which has 2 replicas running only on node A and B. A request hits node C's public IP. Does it work?

**A.** Yes. The **ingress routing mesh** listens on the published port on every node in the swarm. Node C forwards the request (IPVS) to a healthy task on A or B over the overlay network. Use `mode: host` publishing if you want the port only on nodes that run the task (and then you lose mesh balancing and must handle client IP preservation differently).

**Q1. Difference between a service, a task and a stack?**

**A.** A service is the desired state of one image with replicas; a task is one running container (plus its scheduling slot) of that service; a stack is a group of services deployed from one Compose file.

**Q2. How does Swarm keep manager state consistent?**

**A.** Managers use the Raft consensus algorithm; the leader writes changes, a majority (quorum) must agree. With N managers you tolerate (N-1)/2 failures, so use 3 or 5.

**Q3. What are Swarm's rolling update options?**

**A.** `update_config`: `parallelism`, `delay`, `order` (start-first / stop-first), `failure_action` (pause / continue / rollback), `monitor`, `max_failure_ratio`.

**Q4. How do you manage secrets in Swarm?**

**A.** `docker secret create`, referenced in the service's `secrets:`. They are encrypted in the Raft log and mounted as in-memory files at `/run/secrets/<name>` only on nodes running that service.

**Q5. What is the routing mesh?**

**A.** Ingress load balancing: published ports are open on all nodes and traffic is forwarded to any healthy task, regardless of which node it is on.

## [225. Docker Swarm vs Kubernetes](../../devops-notes/10-docker-production/225-docker-swarm-vs-kubernetes.md)

**Q. Tricky interview question**

**Q:** Your company runs 4 services on 3 nodes with Swarm and the CTO says "move to Kubernetes". What do you ask before answering?

**A.** Ask what problem we have. Do we need autoscaling, multiple teams with RBAC and namespaces, GitOps, service mesh, or cloud integration? Are current deploys unreliable? What is the operating cost (people and money for EKS control plane about $73/month plus nodes)? If the answer is "no concrete pain", migrating adds risk without benefit; a measured plan could be: containerize cleanly, adopt health checks and 12-factor config (portable to both), pilot one service on k3s/EKS, then decide. Migration should follow a business need.

**Q1. Main architectural difference?**

**A.** Swarm: managers with Raft, tasks/services, simple model, Compose-based. Kubernetes: API server + etcd + controllers, many object types (Pod, ReplicaSet, Deployment, Service, Ingress...), declarative reconciliation loops.

**Q2. How does service discovery differ?**

**A.** Swarm: DNS by service name plus a VIP and routing mesh. Kubernetes: CoreDNS with Services (ClusterIP, NodePort, LoadBalancer) and Ingress for HTTP routing.

**Q3. Autoscaling?**

**A.** Swarm has none built-in (scale manually or with custom scripts). Kubernetes has HPA (pods), VPA (resources), Cluster Autoscaler or Karpenter (nodes).

**Q4. Which is easier for stateful apps (DB)?**

**A.** Kubernetes has StatefulSets, PVCs and operators, but running databases in either is risky. On AWS prefer RDS and treat the cluster as stateless.

**Q5. What are lighter Kubernetes options?**

**A.** k3s (single binary, great for VPS/edge), kind/minikube for local, managed EKS/GKE/AKS for production.

## [226. Container Registry in Production](../../devops-notes/10-docker-production/226-container-registry-in-production.md)

**Q. Tricky interview question**

**Q:** You pushed `myapp:1.4.2` yesterday. Today a teammate fixes a bug and pushes `myapp:1.4.2` again. Some servers run the old image and others the new one, with the same tag. How did this happen and how do you prevent it?

**A.** Tags are mutable pointers. Servers that pulled yesterday keep the old image locally and do not re-pull unless forced (`pull_policy: always` or `docker pull`); new servers pull the new content. Prevention: make tags immutable (ECR `IMMUTABLE`), use a unique tag per build (git SHA), and deploy by digest (`image@sha256:...`) which can never change. Pair with a promotion process.

**Q1. Tag vs digest?**

**A.** A tag is a human-friendly, movable label. A digest is a SHA-256 hash of the manifest: content-addressed and immutable.

**Q2. How does the CI authenticate to ECR securely?**

**A.** GitHub OIDC to an IAM role with a trust policy for your repo/branch. Short-lived credentials, nothing stored in secrets.

**Q3. What is a pull-through cache?**

**A.** A registry proxy that fetches from an upstream (Docker Hub) once and serves later pulls locally; avoids rate limits. ECR supports pull-through cache rules.

**Q4. How do you secure the supply chain?**

**A.** Scan images (Trivy/ECR scanning), sign them (cosign), generate SBOMs, restrict who can push, pin base images by digest, and verify signatures at deploy.

**Q5. Self-hosted vs managed registry?**

**A.** Managed (ECR/GHCR) = no ops, HA built-in, pay per GB. Self-hosted (Harbor) = more control and on-prem, but you handle storage, TLS, backup, upgrades.

## [227. Image Promotion Strategy](../../devops-notes/10-docker-production/227-image-promotion-strategy.md)

**Q. Tricky interview question**

**Q:** Your React frontend uses `VITE_API_URL` and you "build once, promote". After promotion to production, the app still calls the staging API. Why, and what is the fix?

**A.** Vite/CRA replace `VITE_*` variables at build time, so the value is literally inside the JavaScript bundle. Promoting the same image therefore carries the staging URL. Fixes: (1) generate `config.js` at container start from runtime env and load it before the app; (2) use relative URLs (`/api`) and let Nginx proxy to the right backend per environment; (3) as a last resort, build per environment, but then you lose "same artifact" guarantees and must test the production build too.

**Q1. Why promote instead of rebuild?**

**A.** Identical artifact tested and deployed, faster pipeline, easy rollback, audit trail, reduced "works in staging" surprises.

**Q2. How do you make sure two tags are the same image?**

**A.** Compare digests via `docker buildx imagetools inspect` or `crane digest`. Same digest = same bytes.

**Q3. Where does environment-specific config live?**

**A.** Outside the image: env vars, mounted files, Secrets Manager/SSM, Kubernetes ConfigMaps/Secrets, GitHub Environments.

**Q4. How do you roll back?**

**A.** Redeploy the previous digest/`sha-` tag (kept by lifecycle rules). Database migrations should be backward compatible so rollback is safe.

**Q5. Single registry with tags or one registry per environment?**

**A.** Both work. Tags in one registry are simple. Separate registries/accounts (dev vs prod) improve isolation: CI copies the image with `crane copy` or ECR replication after approval.

## [228. Blue-Green with Docker](../../devops-notes/10-docker-production/228-blue-green-with-docker.md)

**Q. Tricky interview question**

**Q:** You switch traffic to green, then roll back to blue after 10 minutes. Some users are now logged out and a few orders are missing. What went wrong?

**A.** State was not shared or not compatible. If sessions lived in blue's memory, users lose login on every flip. If green wrote data in a new format (or a new column / enum value) that blue cannot read, blue misbehaves after rollback; orders created in the window may be mishandled. Blue-green only swaps stateless code. Fix: externalize sessions (Redis/JWT), make DB changes backward and forward compatible, use feature flags for risky behaviour, and treat the DB as a shared dependency that migrates separately.

**Q1. Blue-green vs rolling update?**

**A.** Blue-green switches all traffic at once between two full environments (fast rollback, double resources). Rolling replaces instances gradually (less resource, mixed versions during rollout, slower rollback).

**Q2. Blue-green vs canary?**

**A.** Canary sends a small percentage of users to the new version first; blue-green is all-or-nothing, though you can test green before switching.

**Q3. How do you handle database schema changes?**

**A.** Expand-contract pattern with backward-compatible migrations; run migrations before the switch; never drop or rename in the same release.

**Q4. How do you implement it in Kubernetes?**

**A.** Two Deployments (`app-blue`, `app-green`) and a Service whose selector `version:` label you flip; or use Argo Rollouts blue/green strategy.

**Q5. Downsides?**

**A.** Double resource cost during release, complex DB handling, long-lived connections (WebSockets) are cut at switch, and cache warm-up on the new side.

## [229. Rolling Updates with Docker](../../devops-notes/10-docker-production/229-rolling-updates-with-docker.md)

**Q. Tricky interview question**

**Q:** During a rolling update from v1 to v2 your users randomly see errors like "unknown field" and logout loops, but both versions pass their tests individually. Why?

**A.** During rollout a single user's consecutive requests can hit v1 and v2 alternately (no sticky version). If v2 changed the session format, token structure, cache keys or API contract, v1 cannot read what v2 wrote and vice versa. Each version is correct alone, but not compatible with the other. Fix: make every change backward and forward compatible for one release (two-phase deploy: first release reads both formats, next release starts writing the new one), use versioned cache keys, and consider canary or blue-green with session pinning if compatibility is impossible.

**Q1. What does `order: start-first` do?**

**A.** Starts the new task before stopping the old one, avoiding a capacity dip. `stop-first` (default) stops the old task first.

**Q2. Rolling vs recreate strategy?**

**A.** Recreate stops everything then starts new: simple, with downtime. Rolling replaces gradually without downtime.

**Q3. How does Kubernetes do rolling updates?**

**A.** Deployment `strategy.rollingUpdate` with `maxSurge` and `maxUnavailable`; readiness probes gate progress; `kubectl rollout undo` reverts.

**Q4. How to pause or undo?**

**A.** Swarm: `docker service rollback`, K8s: `kubectl rollout pause|undo`. Always keep previous image tags in the registry.

**Q5. How do you minimise request loss on each replacement?**

**A.** Readiness gating, SIGTERM handling, graceful drain, load balancer deregistration delay, and `proxy_next_upstream` retries for idempotent requests.

## [230. Canary Deployment with Docker](../../devops-notes/10-docker-production/230-canary-deployment-with-docker.md)

**Q. Tricky interview question**

**Q:** Your canary at 5% shows the same error rate as stable, so you go to 100% and the site crashes. What did the 5% canary fail to reveal?

**A.** Canary tests correctness under small load, not capacity. A memory leak, connection-pool exhaustion, DB lock contention or a cache-stampede appears only when the new version carries full traffic. Also 5% of traffic may not touch a rarely used feature (checkout with coupons) or a time-based job. Mitigation: step up gradually with soak time at each step, watch saturation metrics (CPU, memory, DB connections, queue depth) not only errors, load-test the canary separately, and ensure a fast rollback path.

**Q1. Canary vs blue-green?**

**A.** Canary shifts traffic gradually and tests with real users in small doses. Blue-green switches all at once after pre-testing. Canary reduces blast radius; blue-green gives faster full rollback and simpler state.

**Q2. Canary vs A/B testing?**

**A.** Canary is about release safety (is it technically healthy?). A/B testing is about product decisions (which design converts better?). The routing mechanism looks the same.

**Q3. What metrics do you check?**

**A.** The golden signals: error rate, latency, traffic, saturation, plus business KPIs and logs/traces tagged by version.

**Q4. How do you do canary in Kubernetes?**

**A.** Two Deployments behind one Service (replica ratio gives approximate %), or Ingress canary annotations, or Argo Rollouts / Flagger / Istio traffic splitting for exact weights and automated analysis.

**Q5. How to make users sticky?**

**A.** Hash a stable key (user ID, cookie, IP) with `split_clients`, cookie set by the proxy, or a consistent-hash balancer.
