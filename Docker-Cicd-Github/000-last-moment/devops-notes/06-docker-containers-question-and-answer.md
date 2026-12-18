# Docker Containers Q&A

## Important scenario Q&A

**Q. A container exits immediately but the binary runs by hand. What differs?**

**A.** Read exit status and logs, then compare entry point, working directory, user, mounts and environment under the actual runtime.

## [131. Container Lifecycle](../../devops-notes/06-docker-containers/131-container-lifecycle.md)

**Q. Tricky interview question**

You run `docker stop api` and it takes exactly 10 seconds every time, and the exit code is 137. Why, and how do you fix it?

**A.** 137 = 128 + 9 (SIGKILL). The app ignores SIGTERM, so Docker waits the full 10s grace period and then kills it. Typical cause: shell-form CMD (sh is PID 1) or Node without a SIGTERM handler. Fix by using exec-form CMD, adding a SIGTERM handler (or `init: true`), and if shutdown legitimately needs longer, raise `-t`/`stop_grace_period`.

**Q1. What is the difference between `docker create`, `start` and `run`?**

**A.** `create` builds the container but does not run it; `start` runs an existing container; `run` does create + start (and attaches unless `-d`).

**Q2. Does stopping a container delete its data?**

**A.** No. The writable layer survives `stop` and `start`. It is deleted only on `docker rm`. Volumes survive even `rm` unless removed explicitly.

**Q3. What signal does `docker stop` send and what happens after?**

**A.** SIGTERM to PID 1, waits 10 seconds by default (configurable with `-t`), then SIGKILL.

**Q4. What does `docker pause` do differently from `stop`?**

**A.** It freezes processes with the cgroup freezer; no signal is sent, memory stays allocated, and `unpause` resumes exactly where it was. `stop` terminates the process.

**Q5. What does `--rm` do?**

**A.** Removes the container automatically when it exits, good for one-off tasks like migrations or builds so they do not pile up.

## [132. Container States](../../devops-notes/06-docker-containers/132-container-states.md)

**Q. Tricky interview question**

A container shows `Up 3 minutes` but users get 502 from Nginx. Is the state wrong?

**A.** The state is correct but incomplete. "running" only means PID 1 exists. The app inside may be deadlocked, still booting, or listening on 127.0.0.1 inside the container instead of 0.0.0.0. A HEALTHCHECK distinguishes running from healthy, and you debug with `docker exec`/`docker logs`.

**Q1. List the container states.**

**A.** created, running, paused, restarting, exited, removing, dead.

**Q2. What is the difference between `exited` and `dead`?**

**A.** Exited = process ended normally or crashed and the container can be started again. Dead = Docker failed to remove it fully (for example a busy mount); it cannot be restarted, only removed.

**Q3. What does exit code 137 mean?**

**A.** 128 + 9, the process got SIGKILL, commonly from `docker kill`, stop timeout, or the kernel OOM killer. Check `.State.OOMKilled`.

**Q4. How do you list only crash-looping containers?**

**A.** `docker ps -a --filter status=restarting`.

**Q5. How do you get a container's state in a script?**

**A.** `docker inspect -f '{{.State.Status}}' NAME`.

## [133. docker run Flags (-d, -p, -v, -e, --name, --network)](../../devops-notes/06-docker-containers/133-docker-run-flags.md)

**Q. Tricky interview question**

`docker run -d -p 8080:80 nginx` works. Then `docker run -d -p 8080:80 nginx` again fails. Why, and what if you drop `-p` on the second?

**A.** A host port can be bound by only one container; the second fails with "port is already allocated". Without `-p` the container runs but is unreachable from the host (still reachable by other containers on the same network, using its IP or name on user-defined networks). Use a different host port, or a reverse proxy.

**Q1. Difference between `-d` and `-it`?**

**A.** `-d` detaches and runs in the background; `-it` keeps stdin open with a terminal for interactive shells.

**Q2. What does `-v` do vs `--mount`?**

**A.** Both mount storage. `-v` is short syntax; `--mount type=bind,src=...,dst=...` is explicit and errors if the host path is missing (while `-v` silently creates a directory).

**Q3. `-e` vs `--env-file`?**

**A.** `-e KEY=VAL` sets one variable inline; `--env-file` loads many from a file, keeping them out of shell history.

**Q4. Why use `--name`?**

**A.** Predictable name for scripts, logs, and DNS on user-defined networks; otherwise Docker generates names like `eager_turing`.

**Q5. Why a custom network instead of default bridge?**

**A.** User-defined bridges give automatic DNS by container name and better isolation.

## [134. Port Mapping (-p)](../../devops-notes/06-docker-containers/134-port-mapping.md)

**Q. Tricky interview question**

Container A calls container B on the same user-defined network. Do you need `-p` on B?

**A.** No. Containers on the same network reach each other directly via `B_name:CONTAINER_PORT`, no publishing needed. `-p` is only for traffic from the host or outside. Publishing B anyway would needlessly expose it. Also note: use the container port, not the host port, in A's connection URL.

**Q1. What does `-p 8080:80` mean?**

**A.** Traffic to host port 8080 is forwarded to port 80 in the container.

**Q2. Difference between `-p` and `-P`?**

**A.** `-p` maps specific ports; `-P` maps all EXPOSEd ports to random high host ports.

**Q3. What does `EXPOSE` do?**

**A.** Metadata/documentation only (and used by `-P`); it does not open ports.

**Q4. How do you make a port reachable only from the host?**

**A.** Bind to the loopback: `-p 127.0.0.1:8080:80`.

**Q5. Why can Docker ports ignore UFW?**

**A.** Docker inserts its own iptables rules (nat and filter) ahead of UFW's chains, so published ports can be open even if UFW denies them.

## [135. Environment Variables in Container](../../devops-notes/06-docker-containers/135-environment-variables-in-container.md)

**Q. Tricky interview question**

You changed `DB_HOST` in `.env`, ran `docker compose restart api`, and the app still uses the old value. Why?

**A.** `restart` stops and starts the same container, whose environment was set at creation. Compose reads `.env` only when creating containers. Run `docker compose up -d` (it recreates when config changed) or `--force-recreate`. Also check precedence: a value in `environment:` overrides `env_file:`, and a variable exported in your shell overrides the `.env` file used for `${}` substitution.

**Q1. How do you pass env variables to a container?**

**A.** `-e KEY=VAL`, `--env-file file`, Dockerfile `ENV` defaults, or Compose `environment:`/`env_file:`.

**Q2. `ENV` vs `ARG` in a Dockerfile?**

**A.** `ENV` persists into the running container; `ARG` exists only at build time (but still appears in image history, so not for secrets).

**Q3. Are env variables a safe place for secrets?**

**A.** Acceptable for small setups but visible via inspect and /proc. Better: Docker/Compose secrets, Kubernetes secrets, or AWS Secrets Manager.

**Q4. How do you inspect the env of a running container?**

**A.** `docker exec NAME env` or `docker inspect -f '{{.Config.Env}}' NAME`.

**Q5. Why do React env vars not hide secrets?**

**A.** They are substituted into static JS at build time and shipped to every browser.

## [136. Container Naming](../../devops-notes/06-docker-containers/136-container-naming.md)

**Q. Tricky interview question**

Why can't two containers on the same host have the same name even if one is stopped?

**A.** Names are reserved for as long as the container exists, in any state, because the name maps to the container record, not to a running process. A stopped container named `web` still blocks `--name web`. You must `docker rm` it (or `rename` it) first. This is why `--rm` or cleanup steps matter in deploy scripts.

**Q1. How does Docker name containers by default?**

**A.** Randomly from adjective_surname (e.g. `eager_turing`); Compose uses `project-service-number`.

**Q2. Can I use a name instead of an ID in commands?**

**A.** Yes, names, full IDs and unique ID prefixes all work.

**Q3. Can you rename a running container?**

**A.** Yes, `docker rename old new`, with no restart.

**Q4. Does container name equal DNS name?**

**A.** On user-defined networks yes (plus network aliases and Compose service names). On the default bridge there is no automatic DNS.

**Q5. Why avoid `container_name` in Compose?**

**A.** It prevents scaling (`--scale`) and can clash between projects on the same host.

## [137. Container Restart Policies](../../devops-notes/06-docker-containers/137-container-restart-policies.md)

**Q. Tricky interview question**

You run `docker stop web` on a container with `--restart always`, then reboot the server. Does `web` come back? And with `unless-stopped`?

**A.** With `always`, yes, it starts again after the daemon starts (manual stop is forgotten on daemon restart). With `unless-stopped`, no, because you explicitly stopped it. (Note: while the daemon keeps running, a manually stopped container is not restarted under either policy.)

**Q1. List the restart policies.**

**A.** `no` (default), `on-failure[:max-retries]`, `always`, `unless-stopped`.

**Q2. Which policy for a production API on one VPS?**

**A.** `unless-stopped`, since it recovers from crashes and reboots while honouring deliberate stops.

**Q3. What is the restart back-off?**

**A.** Delay starts at 100ms and doubles up to 1 minute; it resets after the container runs for 10 seconds.

**Q4. Can you change a policy without recreating the container?**

**A.** Yes: `docker update --restart=unless-stopped NAME`.

**Q5. Does `on-failure` restart on exit code 0?**

**A.** No, only for non-zero exits (and daemon restarts do not restart it if it exited cleanly).

## [138. Resource Limits (--memory, --cpus)](../../devops-notes/06-docker-containers/138-resource-limits.md)

**Q. Tricky interview question**

Your container is limited to 512 MB, the app uses only 300 MB of heap, yet it is OOM killed. Why?

**A.** Container memory counts more than heap: page cache, native/off-heap buffers, thread stacks, child processes, tmpfs files (`/tmp` in RAM counts too) and memory-mapped files. A 300 MB heap can sit on top of 250 MB of other memory. Also a short spike between `docker stats` samples can hit the limit. Fix: measure RSS via cgroup stats, lower the heap cap, raise the limit, or fix leaks (buffers, unbounded caches).

**Q1. How does Docker enforce limits?**

**A.** Through Linux cgroups (control groups); Docker just writes the values.

**Q2. What happens when a container exceeds its memory limit?**

**A.** The kernel OOM-kills a process in it; usually PID 1 dies, exit code 137, `OOMKilled=true`.

**Q3. What happens when it exceeds its CPU limit?**

**A.** It is throttled (slowed), not killed.

**Q4. `--memory` vs `--memory-reservation`?**

**A.** `--memory` is the hard limit; `--memory-reservation` is a soft limit that applies under memory pressure.

**Q5. What does `--cpus 1.5` mean?**

**A.** The container may use up to 1.5 CPU cores worth of time in total.

## [139. Container Logging](../../devops-notes/06-docker-containers/139-container-logging.md)

**Q. Tricky interview question**

The app logs to a file `/app/logs/app.log` and `docker logs` is empty. How do you fix it without changing the code?

**A.** Make the file a symlink to the stream: `RUN ln -sf /dev/stdout /app/logs/app.log` (and `/dev/stderr` for errors), exactly what the official Nginx image does. Alternatively mount a volume and ship the file with a sidecar/agent. Long term, change the app to log to stdout.

**Q1. Where does Docker read container logs from?**

**A.** The stdout and stderr of the container's main process (PID 1 and its children writing to the same streams).

**Q2. What is the default log driver and where are logs stored?**

**A.** `json-file`, in `/var/lib/docker/containers/<id>/<id>-json.log`.

**Q3. How do you stop logs from filling the disk?**

**A.** `max-size` and `max-file` in `daemon.json` or per container; or use a remote driver.

**Q4. Why log to stdout instead of files?**

**A.** It is the twelve-factor way: no files to rotate, works with any driver and orchestrator, and logs survive independent of the container's filesystem (until removal for json-file).

**Q5. Are logs preserved after `docker rm`?**

**A.** With json-file, no, the file is deleted with the container. Remote drivers keep them externally.

## [140. Log Drivers](../../devops-notes/06-docker-containers/140-log-drivers.md)

**Q. Tricky interview question**

You switched a container to `--log-driver syslog` and `docker logs api` now says "configured logging driver does not support reading". Is it broken?

**A.** No. Older engines can read logs only from `json-file`, `local` and `journald`. With a remote driver the data lives in the external system. Docker 20.10+ added "dual logging": a local cache lets `docker logs` still work for remote drivers (disable with `cache-disabled`). So check the engine version and use the log backend (CloudWatch, Loki) as the source of truth.

**Q1. What is the default log driver and its biggest risk?**

**A.** `json-file`. It has no rotation by default, so logs can fill the disk.

**Q2. json-file vs local?**

**A.** `local` uses a compact binary format, compresses rotated files and has sane default rotation (20 MB x 5). `json-file` is human-readable JSON per line and easier for external tools to tail.

**Q3. How do you change the driver for all containers?**

**A.** `log-driver` and `log-opts` in `/etc/docker/daemon.json`, then restart the daemon and recreate containers.

**Q4. Blocking vs non-blocking mode?**

**A.** Blocking: the app write waits for the driver, so no loss but possible stalls. Non-blocking: writes go into a memory ring buffer (`max-buffer-size`), the app never stalls but lines can be dropped if the buffer fills.

**Q5. Why log to stdout and not a file inside the container?**

**A.** Files vanish with the container, grow the writable layer, and need extra rotation. stdout is captured uniformly by the driver and fits twelve-factor logging.

## [141. docker logs Options](../../devops-notes/06-docker-containers/141-docker-logs-options.md)

**Q. Tricky interview question**

`docker logs -f api` shows nothing even though the app is running and serving requests. Name three causes.

**A.** (1) The app writes to a file (e.g. `/var/log/app.log`), not stdout/stderr, so Docker captures nothing; (2) the log driver is `none` or a remote driver without a local cache; (3) stdout is block-buffered because it is not a TTY (Python prints appear in bursts, fix with `PYTHONUNBUFFERED=1` or `python -u`). Another cause: the process is a shell wrapper that did not `exec` the app, or logs were rotated away. Diagnose with `docker inspect` for driver and `docker exec api ls -l /proc/1/fd` to see where fd 1 points.

**Q1. How do you see logs of a stopped container?**

**A.** `docker logs <name>` works as long as the container still exists (not removed). Use `docker ps -a` to find it.

**Q2. Difference between `--since` and `--until`?**

**A.** `--since` returns logs after the given time or relative duration; `--until` returns logs before it. Combine them for a window.

**Q3. Why does `docker logs -f` keep running after the container exits?**

**A.** In many versions, `-f` ends when the container stops; if it restarts (restart policy) the stream may end and need re-running. Use `docker compose logs -f` which reattaches more gracefully, or a log shipper.

**Q4. How can you get timestamps if the app does not print them?**

**A.** `docker logs -t` adds Docker's receive time to each line.

**Q5. How do you view logs for multiple services at once?**

**A.** `docker compose logs -f service1 service2`; the output is prefixed with service names and interleaved.

## [142. Container Health Checks](../../devops-notes/06-docker-containers/142-container-health-checks.md)

**Q. Tricky interview question**

`docker compose up` with `depends_on: [db]` still gives "ECONNREFUSED" from the API on boot. Why, and how do you fix it without sleep loops?

**A.** Short-form `depends_on` only waits for the db container to be started, not ready. Postgres needs seconds to initialise. Add a `healthcheck` to db with `pg_isready` and use `depends_on: db: condition: service_healthy`. Also make the app retry its DB connection with backoff, because the DB can restart later anyway; ordering alone is not resilience.

**Q1. What are the three health statuses?**

**A.** `starting` (within start_period or before first success), `healthy`, `unhealthy`.

**Q2. What exit codes does a health command use?**

**A.** 0 success, 1 failure. 2 is reserved. Any other code is treated as failure.

**Q3. Liveness vs readiness?**

**A.** Liveness asks "should I restart this?" (process stuck). Readiness asks "can it take traffic now?" (dependencies ready). Docker has one check; Kubernetes has separate probes.

**Q4. Where do you disable a Dockerfile health check from Compose?**

**A.** `healthcheck: disable: true` in the service.

**Q5. Does a health check affect performance?**

**A.** Slightly; each probe spawns a process. Keep it cheap, with sensible intervals, and avoid expensive queries.

## [143. Exec into Container](../../devops-notes/06-docker-containers/143-exec-into-container.md)

**Q. Tricky interview question**

You `docker exec -it web sh` and run `kill 1` to restart nginx, but nothing happens. Why?

**A.** PID 1 inside a container is special. The kernel ignores signals sent from within the PID namespace to PID 1 unless that process has installed a handler for that signal (`SIGKILL` and `SIGSTOP` from inside the namespace are also ignored). So `kill 1` does nothing for processes without handlers. To stop or restart the container use `docker restart web` or `docker stop web` from the host; for Nginx config reload use `nginx -s reload`. Running with `init: true` also changes who PID 1 is.

**Q1. `docker exec` vs `docker attach`?**

**A.** `exec` starts a NEW process in the container; exiting it does not affect the container. `attach` connects to the main process's stdin/stdout; Ctrl+C or exit can stop the container.

**Q2. `docker exec` vs `docker run`?**

**A.** `exec` uses an existing running container. `run` creates a new container from an image, then starts it.

**Q3. Can you exec into a stopped container?**

**A.** No. Start it first, or use `docker run --rm -it --entrypoint sh <image>`, or `docker cp` to copy files out of the stopped container.

**Q4. Is exec a security risk?**

**A.** Yes. Whoever has Docker socket access can exec as root into any container and read secrets. Restrict the `docker` group, audit access, and in Kubernetes limit the `pods/exec` RBAC verb.

**Q5. How to debug a distroless image with no shell?**

**A.** Use `docker debug` (Docker Desktop/Pro feature), `kubectl debug` with an ephemeral container, or build a `:debug` variant of the image with busybox.

## [144. Container Debugging](../../devops-notes/06-docker-containers/144-container-debugging.md)

**Q. Tricky interview question**

A container shows `Up 2 seconds` again and again, and `docker logs` is empty. What do you check?

**A.** `Up 2 seconds` repeating means a restart loop (check `docker inspect` for `RestartCount` and `restart: always`). Empty logs mean the process died before printing anything or the entrypoint failed: wrong `ENTRYPOINT` path, missing exec bit (exit 126), missing binary (exit 127), or CRLF line endings in `entrypoint.sh` (`bad interpreter`). Override the entrypoint: `docker run --rm -it --entrypoint sh image` and run the command by hand. Also check `docker events` and the host `journalctl -u docker`.

**Q1. What does exit code 137 mean?**

**A.** The process got SIGKILL (128 + 9). Most often the kernel OOM killer, or `docker kill`/`docker stop` timeout. Confirm with `docker inspect -f '{{.State.OOMKilled}}'`.

**Q2. How do you debug a container that has no shell?**

**A.** Use `docker cp` for files, `docker logs`, and a sidecar: `docker run --network container:app --pid container:app nicolaka/netshoot`. In Kubernetes the equivalent is `kubectl debug` with an ephemeral container.

**Q3. Difference between `docker logs` and `docker events`?**

**A.** `logs` shows the **app's** stdout/stderr. `events` shows **daemon-level** actions (create, start, die, oom, health_status).

**Q4. How do you see why a container is slow?**

**A.** `docker stats` for CPU/mem/IO, `docker top` for processes, check limits in `docker inspect` (`HostConfig.Memory`, `NanoCpus`), and throttling in cgroup `cpu.stat`.

**Q5. A container works on your laptop but fails on the server. First step?**

**A.** Compare environment: image digest (`docker image inspect`), env vars, mounted files, architecture (arm64 vs amd64 gives `exec format error`), and network/DNS from inside the container.

## [145. Container Networking Basics](../../devops-notes/06-docker-containers/145-container-networking-basics.md)

**Q. Tricky interview question**

Two containers run on the same host with `docker run` (no `--network`). `ping db` fails from `api`, but pinging its IP works. Why?

**A.** Both are on the **default bridge**, which has no embedded DNS for container names (only legacy `--link`). Create a user-defined bridge (`docker network create appnet`) and attach both; then Docker's DNS server at 127.0.0.11 resolves names. IPs also change on restart, so never hardcode them.

**Q1. What are Docker's default network drivers?**

**A.** `bridge`, `host`, `none` exist by default; `overlay` and `macvlan` are created by you. Compose projects get their own bridge.

**Q2. `EXPOSE` vs `-p`?**

**A.** `EXPOSE` is only documentation/metadata. `-p host:container` actually publishes the port via DNAT.

**Q3. How does a container reach the internet?**

**A.** Through the bridge, with iptables MASQUERADE (source NAT) using the host's IP.

**Q4. How does a container reach a service running on the host?**

**A.** Use the bridge gateway IP (e.g. 172.17.0.1) or `host.docker.internal` (Docker Desktop; on Linux add `--add-host=host.docker.internal:host-gateway`).

**Q5. What is a veth pair?**

**A.** A virtual Ethernet cable with two ends: one in the container's namespace (eth0), the other attached to the bridge on the host.

## [146. Container DNS](../../devops-notes/06-docker-containers/146-container-dns.md)

**Q. Tricky interview question**

`nslookup db` works from the `api` container but your app throws `EAI_AGAIN` randomly in production. What could be happening?

**A.** Intermittent `EAI_AGAIN` is a DNS timeout. Causes: the upstream DNS is overloaded or blocked (Security Group/firewall blocking UDP 53 to the VPC resolver), Alpine/musl resolver quirks with `search` domains and `ndots`, a burst of lookups per request (no connection pooling or caching), or conntrack table limits dropping UDP packets. Fix with keep-alive connections, a local caching resolver, reducing `search` domains, and checking `dmesg` for conntrack drops.

**Q1. What IP does Docker's embedded DNS listen on?**

**A.** 127.0.0.11 inside the container's network namespace on user-defined networks.

**Q2. Why does `--link` still appear in old docs?**

**A.** It was the old way to get names on the default bridge. It is deprecated; use user-defined networks.

**Q3. How do you make one container reachable by two names?**

**A.** Network aliases: `docker network connect --alias` or `aliases:` in Compose.

**Q4. How do you point containers to a company DNS?**

**A.** `--dns` per container, `dns:` in Compose, or `"dns"` in `/etc/docker/daemon.json` for all.

**Q5. What does a name with multiple containers return?**

**A.** Multiple A records in rotating order (DNS round-robin), a basic load balancing; it is not health-aware.

## [147. Container vs Host Network](../../devops-notes/06-docker-containers/147-container-vs-host-network.md)

**Q. Tricky interview question**

Your app container uses `--network host` and listens on 3000. You also start a second replica of the same container on the same machine. What happens?

**A.** The second one fails with `EADDRINUSE` (port already in use), because both share the host's single port space. Bridge mode avoids this since each container has its own namespace and only the published host port must be unique. For replicas in host mode you must change the app's port per replica (`PORT=3001`) and balance with Nginx - which is exactly the manual work bridge networking saves.

**Q1. Does host network mode give better performance?**

**A.** Slightly lower latency and CPU because no NAT/veth/userland proxy. For typical web APIs the difference is negligible; it matters for very high packet rates.

**Q2. Why can't I use `-p` with host mode?**

**A.** There is no separate namespace to map into. The container already uses host ports directly, so Docker ignores/warns.

**Q3. How do you get a container's published port to show the real client IP?**

**A.** With bridge, the source IP is usually preserved for external traffic on Linux when using iptables DNAT, but through the userland proxy or Docker Desktop it can show the gateway IP. Use proxy headers at Nginx for certainty.

**Q4. What is `--network none`?**

**A.** Container gets only loopback; no network at all. Good for offline batch jobs processing sensitive files.

**Q5. Can one container share another container's network?**

**A.** Yes: `--network container:<name>`. They share IP and ports (this is how Kubernetes pods and debug sidecars work).

## [148. Inter-Container Communication](../../devops-notes/06-docker-containers/148-inter-container-communication.md)

**Q. Tricky interview question**

Containers A and B are in different Compose projects on the same host. A calls `http://b:3000` and fails. Both work in their own project. Fix it?

**A.** Each project has its own default network, so `b` does not resolve from A. Create an **external** shared network (`docker network create shared`) and attach both via `networks: shared: external: true`; then names resolve. Alternatively merge the projects. Note that with a shared network, **all** members see each other, so share only the services that must talk (use a dedicated network just for that pair).

**Q1. How do containers on the same host communicate?**

**A.** Over a Docker network (bridge) using Docker DNS names and internal ports.

**Q2. Do you need `ports:` for container-to-container calls?**

**A.** No. `ports:` is for outside access; `expose:` is just documentation.

**Q3. How to stop two containers from talking?**

**A.** Put them on different networks, or use an `internal` network plus firewall rules; do not rely on `--icc=false`.

**Q4. `depends_on` guarantees the DB is ready?**

**A.** No, only start order. Use `condition: service_healthy` with a healthcheck, and retry in the app.

**Q5. How would you share a network between two projects?**

**A.** Create the network once, mark it `external: true` in both compose files.

## [149. Container Security](../../devops-notes/06-docker-containers/149-container-security.md)

**Q. Tricky interview question**

You set `USER node` in the Dockerfile, but a security scan still flags "container runs as root". Why?

**A.** The runtime can override the image user (`docker run -u 0`, Compose `user: root`, Kubernetes `runAsUser: 0`). Another cause: the final stage in a multi-stage build never set `USER` (only the build stage did). Also a user namespace remap or an entrypoint script that does `su`/`sudo` could matter. Verify with `docker exec api id` and `docker inspect -f '{{.Config.User}}'`, and enforce policy (Kubernetes `runAsNonRoot: true`, admission control).

**Q1. Why is running as root in a container risky if it is isolated?**

**A.** Container root is uid 0 on the host kernel. With a kernel bug, mounted sensitive paths, or extra capabilities it can escape; even inside, root can modify everything writable.

**Q2. What are Linux capabilities?**

**A.** Split-up root powers (e.g. NET_ADMIN, SYS_ADMIN, CHOWN). Docker grants a default subset; `--cap-drop ALL` plus selective `--cap-add` follows least privilege.

**Q3. What does `no-new-privileges` do?**

**A.** Sets a kernel flag so processes cannot gain privileges through setuid binaries or file capabilities.

**Q4. How to handle secrets properly?**

**A.** Not in image layers or `ENV` (visible in `docker inspect`/`history`). Use runtime injection, Docker/Swarm secrets, AWS Secrets Manager/SSM, or BuildKit secret mounts for build time.

**Q5. What are seccomp and AppArmor?**

**A.** Kernel filters limiting syscalls (seccomp) and file/network access (AppArmor). Docker applies default profiles; never disable them with `unconfined` without strong reason.

**Q6. How does image choice affect security?**

**A.** Fewer packages mean fewer CVEs and fewer attacker tools. Distroless/alpine/slim are smaller; scan with Trivy/Scout.

## [150. Privileged Mode — Risks](../../devops-notes/06-docker-containers/150-privileged-mode-risks.md)

**Q. Tricky interview question**

What is the difference between `--privileged` and `--cap-add=SYS_ADMIN`? Is the second safe?

**A.** `--privileged` = all capabilities + all devices + no seccomp/AppArmor + writable sysfs. `--cap-add=SYS_ADMIN` adds one capability but keeps seccomp/AppArmor (the default seccomp profile still blocks `mount` unless SYS_ADMIN is present, which then allows it) and device restrictions. It is narrower but **still very dangerous**: SYS_ADMIN is called "the new root" and enables many escapes (mounting, cgroup `release_agent` tricks on older setups). Treat it as nearly privileged.

**Q1. Why is privileged mode dangerous?**

**A.** It removes the isolation protections: all capabilities, all devices, no seccomp/AppArmor. An attacker can mount the host disk, load modules or manipulate the kernel and escape.

**Q2. Name legitimate uses of privileged containers.**

**A.** Docker-in-Docker CI builders, node-level agents (CNI, storage drivers in Kubernetes DaemonSets), low-level hardware tooling. Even these should be isolated on dedicated nodes.

**Q3. Alternatives to privileged for Docker builds?**

**A.** Kaniko, rootless BuildKit, `buildx` with a remote builder, Podman, or hosted CI runners.

**Q4. How do you find privileged containers on a host?**

**A.** `docker inspect -f '{{.HostConfig.Privileged}}'` over `docker ps -q`, or Kubernetes: check `securityContext.privileged` and enforce Pod Security Admission "restricted".

**Q5. How does Fargate handle it?**

**A.** Privileged mode is not supported; this removes the risk by design.
