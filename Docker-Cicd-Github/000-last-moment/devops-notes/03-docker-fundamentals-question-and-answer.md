# Docker Fundamentals Q&A

## Important scenario Q&A

**Q. A container works on the laptop and fails on ARM. Where do you look?**

**A.** Check image platforms and native dependencies, build for the target architecture and confirm with a target smoke test.

## [41. What is Docker + Why Use It](../../devops-notes/03-docker-fundamentals/041-what-is-docker-why-use-it.md)

**Q. Tricky interview question**

"Docker containers are lightweight VMs, right? If I delete a container, do I lose my image and my data?"

**A.** No to both parts. A container is **not** a VM: it shares the host kernel and is just an isolated process, so it starts in milliseconds and uses MBs. Deleting a container does not delete the image (image is the read-only template, stored separately). The container's own writable layer **is** deleted, so data written there is lost unless it lives in a volume or bind mount.

**Q1. What problem does Docker solve?**

**A.** Environment inconsistency ("works on my machine"), dependency conflicts, slow server setup, and difficult scaling. It packages app + dependencies as an immutable image.

**Q2. Image vs container?**

**A.** Image = read-only template (like a class). Container = running instance of it (like an object). Many containers can come from one image.

**Q3. Does Docker virtualize hardware?**

**A.** No. It uses OS-level virtualization: Linux namespaces for isolation and cgroups for resource limits, sharing the host kernel.

**Q4. Why is Docker good for CI/CD?**

**A.** Build once, run anywhere. CI builds an image, tests it, pushes it to a registry, and the exact same artifact is deployed, so staging and production match.

**Q5. Is Docker secure by default?**

**A.** Reasonably isolated, but not a security boundary like a VM. Run as non-root, drop capabilities, use read-only filesystems, scan images, never expose `/var/run/docker.sock`, and keep the host patched.

## [42. Docker vs Virtual Machine](../../devops-notes/03-docker-fundamentals/042-docker-vs-virtual-machine.md)

**Q. Tricky interview question**

"Your container runs Ubuntu 22.04 inside, but the host runs kernel 5.15 from Ubuntu 20.04. Which kernel does the app see, and can you run a container that needs kernel 6.x features?"

**A.** The app always sees the **host's** kernel (5.15). The image only supplies userland (libc, binaries, files). So you cannot get kernel 6.x features by choosing a different image. You would upgrade the host kernel, or use a VM with a newer kernel. This is also why Linux containers cannot natively run Windows binaries.

**Q1. Main difference between Docker and a VM?**

**A.** VM virtualizes hardware and has its own OS kernel via a hypervisor; a container virtualizes the OS and shares the host kernel.

**Q2. Why do containers start faster?**

**A.** No OS boot. It is just starting a process in new namespaces with a mounted filesystem.

**Q3. Which gives stronger isolation?**

**A.** VMs, because the attack surface is the hypervisor rather than the whole shared kernel syscall interface.

**Q4. Can you run containers inside VMs?**

**A.** Yes, and it is the norm: EC2 VM -> Docker -> containers. It combines VM isolation between tenants with container density within one tenant.

**Q5. Image size comparison?**

**A.** Typical VM images are GBs (full OS); container images are tens to hundreds of MB (alpine ~5 MB, node:20-slim ~200 MB).

## [43. Containers vs VMs — Deep Dive](../../devops-notes/03-docker-fundamentals/043-containers-vs-vms-deep-dive.md)

**Q. Tricky interview question**

"A container has `--memory=512m`, the app is a Node.js server that keeps getting `Killed` (exit code 137) while `free -m` inside the container shows 3 GB free. Why?"

**A.** `free`, `top` and `/proc/meminfo` inside a container (without lxcfs) report the **host** memory, not the cgroup limit. The real ceiling is the cgroup `memory.max`, so the kernel OOM-killed the process at 512 MB (exit 137 = 128 + SIGKILL 9). Check `docker inspect ... .State.OOMKilled`, read `/sys/fs/cgroup/memory.max`, lower V8's heap, or raise the limit.

**Q1. What are namespaces and cgroups?**

**A.** Namespaces limit what a process can *see* (PID, net, mount, UTS, IPC, user, cgroup). Cgroups limit what it can *use* (CPU, memory, IO, PIDs).

**Q2. What is overlayfs / union filesystem?**

**A.** Stacks read-only image layers with one writable layer on top and shows a merged view. Copy-on-write: a file is copied up to the writable layer only when modified.

**Q3. Why can't containers run a different OS kernel?**

**A.** They have no kernel of their own; they call the host kernel's syscalls. Only the userland (distro files) differs.

**Q4. What is a microVM and why exists?**

**A.** Firecracker/Kata launch a tiny VM per workload (~125 ms boot) to get VM-grade isolation with container-like speed. AWS Lambda and Fargate use Firecracker.

**Q5. Name container hardening measures.**

**A.** Non-root user, read-only fs, drop capabilities, seccomp/AppArmor, resource limits, no-new-privileges, image scanning, rootless mode, no docker.sock mount.

## [44. Docker Architecture](../../devops-notes/03-docker-fundamentals/044-docker-architecture.md)

**Q. Tricky interview question**

"You run `docker stop` on the VPS and the `dockerd` service crashes/restarts. Do your running containers stop? How would you avoid downtime during Docker upgrades?"

**A.** By default restarting dockerd stops containers (without `live-restore`). With `"live-restore": true` in `daemon.json`, containers keep running while the daemon is down or being upgraded, since containerd-shim owns the processes. (Not all changes are supported with live-restore, e.g. major version upgrades might still require a restart.) Also use `restart: unless-stopped` so containers return after reboot.

**Q1. Describe Docker's architecture.**

**A.** Client (CLI) -> REST API -> daemon (dockerd) -> containerd -> runc -> container; images in registries; objects: images, containers, networks, volumes.

**Q2. What is containerd and runc?**

**A.** containerd is the high-level runtime managing container lifecycle and images; runc is the low-level OCI runtime that actually creates the container via kernel features.

**Q3. What is the OCI?**

**A.** Open Container Initiative: open specs for image format and runtime so tools (Docker, Podman, Kubernetes) interoperate.

**Q4. Can client and daemon be on different machines?**

**A.** Yes: `DOCKER_HOST` or `docker context` with ssh:// or tcp:// (TLS).

**Q5. What is the docker.sock and why is it dangerous?**

**A.** Unix socket for the daemon API. Mounting it into a container lets that container start privileged containers and mount the host disk = full host takeover.

## [45. Docker Engine](../../devops-notes/03-docker-fundamentals/045-docker-engine.md)

**Q. Tricky interview question**

"`docker ps` works but a teammate gets `permission denied while trying to connect to the Docker daemon socket`. You fix it with `sudo chmod 666 /var/run/docker.sock`. Is that right?"

**A.** It works but is a security hole: any local user or compromised process can now control Docker, which is root-equivalent. The socket is `root:docker 660` by design. Correct fix: add the trusted user to the `docker` group (they must log in again), or use `sudo`, or rootless Docker. The permission also resets when the daemon restarts, so it is not even a stable fix.

**Q1. Docker Engine vs Docker Desktop?**

**A.** Engine is the Linux server runtime (CLI + dockerd). Desktop is a GUI app for Mac/Windows that runs Engine in a lightweight VM and adds Kubernetes/extension features; it has licensing terms for larger companies.

**Q2. Where does Docker store data?**

**A.** `/var/lib/docker` (images, containers, volumes, overlay2 layers). Config in `/etc/docker/daemon.json`.

**Q3. What is the storage driver?**

**A.** The layer implementation (overlay2 is the default and recommended). `docker info` shows it.

**Q4. How do you make containers survive reboot?**

**A.** `systemctl enable docker` plus `restart: unless-stopped` (or `always`) on containers.

**Q5. What is rootless mode?**

**A.** Run dockerd and containers as a non-root user using user namespaces, so a container escape lands as an unprivileged user. Trade-offs: some features (low ports, some network modes) are limited.

## [46. Docker Daemon](../../devops-notes/03-docker-fundamentals/046-docker-daemon.md)

**Q. Tricky interview question**

"Your containers have `restart: always`, yet after a server reboot none came back. The daemon works when started manually. What did you forget?"

**A.** The daemon is not enabled in systemd (`systemctl enable docker`), so it did not start at boot and nobody applied the restart policies. (Also check: containers manually stopped before reboot are not restarted by `unless-stopped`; `always` restarts them.) The restart policy is enforced by the daemon, not by the kernel.

**Q1. What does dockerd do vs containerd?**

**A.** dockerd handles API, images, builds, networks, volumes, plugins. containerd manages container lifecycle and image storage at a lower level and calls runc.

**Q2. Where are daemon logs?**

**A.** `journalctl -u docker` on systemd hosts (or `/var/log/syslog`). Container logs are separate: `docker logs`.

**Q3. What is live-restore?**

**A.** Option that keeps containers running when dockerd stops/restarts; daemon re-attaches on start.

**Q4. How can you debug a daemon that will not start?**

**A.** `journalctl -u docker -n 100`; validate daemon.json (invalid JSON or unknown keys are the top causes); run `dockerd -D` in the foreground for debug output.

**Q5. How do you secure the daemon?**

**A.** Keep it on the unix socket, restrict the docker group, use TLS or SSH for remote, rootless mode, user-namespace remap, patch regularly.

## [47. Docker Client](../../devops-notes/03-docker-fundamentals/047-docker-client.md)

**Q. Tricky interview question**

"You uninstall Docker Engine on your laptop but keep the `docker` binary. `docker ps` fails, yet `docker --version` works. Why? And how can `docker ps` still work without a local engine?"

**A.** `--version` is answered by the client itself; `ps` needs a daemon. The error is "Cannot connect to the Docker daemon at unix:///var/run/docker.sock". It can work if `DOCKER_HOST` or a `docker context` points to a remote daemon (ssh:// or tcp://), because the client is only an API caller.

**Q1. What is the Docker client?**

**A.** The CLI (and SDKs/UI) that sends API requests to the daemon; it holds no containers itself.

**Q2. How does it know which daemon to use?**

**A.** Order: `--host`/`-H`, `DOCKER_HOST`, active `docker context` (or `DOCKER_CONTEXT`), then the default unix socket.

**Q3. Where are registry credentials stored?**

**A.** `~/.docker/config.json`, either base64 (plain, weak) or via a credential helper (keychain). Prefer helpers; in CI use short-lived tokens.

**Q4. What does `docker build .` send to the daemon?**

**A.** The build context (the directory as a tar, minus `.dockerignore` entries) and the Dockerfile.

**Q5. Name Docker client alternatives.**

**A.** Docker SDKs (Python `docker`, Node `dockerode`), Portainer, `curl` to the API, Podman CLI (compatible commands).

## [48. Docker Registry](../../devops-notes/03-docker-fundamentals/048-docker-registry.md)

**Q. Tricky interview question**

"You pushed `myapp:1.0`, later pushed a different build to the same tag `myapp:1.0`. Server A (pulled before) and server B (pulled after) behave differently. What happened and how do you prevent it?"

**A.** Tags are mutable pointers; digests are immutable. A still has the old manifest digest and `docker compose up` does not re-pull an existing tag unless told to; B got the new one. Prevent with unique tags per build (commit SHA / semver), deploy by digest, enable tag immutability (ECR "immutable tags" setting, GHCR retention rules), and use `pull_policy: always` or explicit `docker compose pull`.

**Q1. Registry vs repository vs image?**

**A.** Registry is the server; repository is a collection of versions of one image name; image is one specific tag/digest in it.

**Q2. What is a manifest and a digest?**

**A.** Manifest is JSON listing layer digests and config; digest is the sha256 of content, an immutable ID.

**Q3. Public vs private registries?**

**A.** Public (Docker Hub) for open images; private (ECR, GHCR private, Harbor) for company code, with auth and scanning. Docker Hub applies pull-rate limits to anonymous/free users (check current limits).

**Q4. How does ECR auth work?**

**A.** `aws ecr get-login-password` yields a token valid ~12 hours; on ECS/EC2, the IAM role authenticates automatically.

**Q5. How can you speed up pulls and avoid rate limits?**

**A.** Registry mirror / pull-through cache (`registry-mirrors`, ECR pull-through cache), smaller images, shared layers, authenticated pulls.

## [49. Docker Hub](../../devops-notes/03-docker-fundamentals/049-docker-hub.md)

**Q. Tricky interview question**

"`docker pull nginx` and `docker pull myuser/nginx` and `docker pull ghcr.io/myuser/nginx` - which registries and repositories do they hit?"

**A.** First: `docker.io/library/nginx:latest` (Docker Hub, official namespace `library`). Second: `docker.io/myuser/nginx:latest` (Hub, user namespace). Third: GitHub Container Registry because the first path component contains a dot (`ghcr.io`), which the client treats as a registry host. Rule: if the first segment has a `.` or `:` or is `localhost`, it is a registry hostname; otherwise Docker Hub is assumed.

**Q1. What is Docker Hub and what are Official Images?**

**A.** Default public registry. Official Images are curated, reviewed, regularly updated repos (nginx, node, postgres) in the `library` namespace.

**Q2. Docker Hub vs GHCR vs ECR?**

**A.** Hub: biggest public catalog, rate limits for pulls. GHCR: integrated with GitHub permissions/Actions. ECR: AWS, IAM-integrated, immutable tags, scanning, pairs with ECS/EKS.

**Q3. How do you avoid Hub rate limits?**

**A.** Authenticate, use a paid plan, configure registry mirror / pull-through cache, or host base images yourself.

**Q4. What is an access token for?**

**A.** A revocable, scoped credential replacing the password for CLI/CI; supports read-only, read/write, or admin scopes.

**Q5. How do you verify an image is trustworthy?**

**A.** Use official/verified images, pin digests, scan (Docker Scout/Trivy), check Dockerfile source, use Docker Content Trust or cosign signatures.

## [50. Docker Objects Overview](../../devops-notes/03-docker-fundamentals/050-docker-objects-overview.md)

**Q. Tricky interview question**

"You delete a container that used an anonymous volume (`-v /var/lib/mysql`) and recreate it with the same command. The data is gone. The volume still exists in `docker volume ls`. Why?"

**A.** Anonymous volumes get a random name; recreating the container makes a *new* anonymous volume, so the old one is orphaned ("dangling"), still holding the data under a random ID. Use named volumes (`-v mysqldata:/var/lib/mysql`) so the same volume is re-attached. Recover by mounting the orphaned volume by its ID.

**Q1. List Docker objects.**

**A.** Images, containers, volumes, networks, plus build cache, plugins, and Swarm services/secrets/configs.

**Q2. Named volume vs bind mount vs tmpfs?**

**A.** Named volume: managed by Docker, portable, best for DB data. Bind mount: host path mapped in, good for config/dev code. tmpfs: in-memory, non-persistent, good for secrets/temp.

**Q3. Dangling image?**

**A.** An untagged image layer set (`<none>:<none>`), typically left after rebuilding the same tag; removed by `docker image prune`.

**Q4. What is lost when a container is deleted?**

**A.** Its writable layer, and its anonymous volumes only if removed with `docker rm -v`. Images and named volumes are kept.

**Q5. How do containers find each other?**

**A.** On a user-defined network Docker's embedded DNS resolves service/container names to IPs.

## [51. Docker Image — What it is](../../devops-notes/03-docker-fundamentals/051-docker-image-what-it-is.md)

**Q. Tricky interview question**

"Your image is 900 MB. You add `RUN rm -rf /app/big-data` at the end of the Dockerfile. The image is still 900 MB. Why, and how do you fix it?"

**A.** Layers are immutable and stacked: the `rm` creates a new layer that only *hides* the files; the earlier layer holding them still ships. Fix by never adding the data (use `.dockerignore`), doing download-use-delete in a single `RUN`, or using a multi-stage build where the final stage copies only what it needs. The same reason explains why deleted secrets remain recoverable from image layers.

**Q1. What is a Docker image?**

**A.** A read-only, layered, content-addressed bundle of filesystem + metadata used as a template to start containers.

**Q2. Tag vs digest vs image ID?**

**A.** Tag: movable label (`1.0`). Digest: sha256 of the manifest in a registry, immutable. Image ID: sha256 of the local image config.

**Q3. How does layer caching work?**

**A.** Each instruction's cache key includes the parent layer and its inputs (for COPY, file checksums). First miss invalidates all later layers, so put rarely-changing steps first.

**Q4. Base image options and trade-offs?**

**A.** `slim` (Debian minimal, good compatibility), `alpine` (tiny, musl libc may break some native modules), `distroless` (no shell, smallest attack surface, harder to debug), `scratch` (empty, for static binaries).

**Q5. How do you scan and sign images?**

**A.** Scan with Trivy/Docker Scout/ECR scanning in CI; sign with cosign; pin by digest; rebuild regularly for base-image patches.

## [52. Docker Container — What it is](../../devops-notes/03-docker-fundamentals/052-docker-container-what-it-is.md)

**Q. Tricky interview question**

"A container started with `docker run -d ubuntu` shows `Exited (0)` seconds later. Nothing crashed. Why, and how would you keep it alive correctly?"

**A.** A container runs only as long as its main process (PID 1). The ubuntu image's default CMD is `bash`, which exits immediately without a TTY/stdin, so the container exits with 0. Do not hack with `tail -f /dev/null` for production; run the real foreground service (`nginx -g 'daemon off;'`, `node server.js`). For debugging use `docker run -it ubuntu bash` or `docker exec` into a running container.

**Q1. Container vs image?**

**A.** Image is the immutable template; container is a runnable instance with a writable layer and runtime config.

**Q2. What happens on `docker stop`?**

**A.** SIGTERM to PID 1, wait `stop_grace_period` (default 10s), then SIGKILL. `docker kill` sends SIGKILL immediately.

**Q3. Restart policies?**

**A.** `no` (default), `on-failure[:max]`, `always`, `unless-stopped`. Difference: `always` also restarts containers you stopped manually after a daemon restart; `unless-stopped` respects the manual stop.

**Q4. Exit code 137 and 143?**

**A.** 137 = 128+9 (SIGKILL, often OOM-kill or grace timeout). 143 = 128+15 (SIGTERM). Check `docker inspect` for `OOMKilled`.

**Q5. `docker exec` vs `docker attach`?**

**A.** `exec` starts a new process inside a running container (shell, debug). `attach` connects to the main process's stdio; Ctrl+C may stop it.

## [053. Docker Volume — What it is](../../devops-notes/03-docker-fundamentals/053-docker-volume-what-it-is.md)

**Q. Tricky interview question**

You recreated your Postgres container with `docker compose up -d` and the old data is still there, but after changing `POSTGRES_PASSWORD` the old password still works. Why?

**A.** The `POSTGRES_*` variables are used only when the data directory is empty (first initialisation). Since the volume already holds an initialised cluster, the image skips init and ignores the new password. To change it, run `ALTER USER ... PASSWORD ...` inside the DB, or (only in dev) delete the volume so it re-initialises.

**Q1. What is the difference between a volume and a bind mount?**

**A.** A volume is created and managed by Docker under `/var/lib/docker/volumes`; a bind mount maps an exact host path you choose. Volumes are portable, easier to back up and safer; bind mounts depend on host folder layout and are mostly for development.

**Q2. Does `docker rm` delete named volumes?**

**A.** No. Named volumes stay. Anonymous volumes are removed only if you use `docker rm -v`. `docker compose down -v` removes the compose-declared volumes.

**Q3. How do you back up a volume?**

**A.** Run a temporary container that mounts the volume read-only plus a host folder and tars it: `docker run --rm -v pgdata:/data:ro -v $(pwd):/backup alpine tar czf /backup/pg.tgz -C /data .`. For databases prefer logical dumps (`pg_dump`) because file copies of a running DB can be inconsistent.

**Q4. Can multiple containers share one volume?**

**A.** Yes, but Docker gives no locking. Two databases writing the same files will corrupt them. Sharing is fine for read-mostly data (certs, static files).

**Q5. Where is volume data stored and how do you find it?**

**A.** On Linux under `/var/lib/docker/volumes/<name>/_data`. Use `docker volume inspect <name>` to see the `Mountpoint`. On Docker Desktop it is inside the Linux VM, not directly on your Mac/Windows disk.

## [054. Docker Network — What it is](../../devops-notes/03-docker-fundamentals/054-docker-network-what-it-is.md)

**Q. Tricky interview question**

UFW on your Ubuntu VPS denies port 8000, yet `curl http://VPS_IP:8000` reaches your container started with `-p 8000:8000`. Why?

**A.** Docker inserts its own iptables rules (DNAT in the `nat` table and rules in the `DOCKER` chain) that process traffic before UFW's rules, so UFW does not see it as ordinary INPUT traffic. Fix: bind to loopback (`127.0.0.1:8000:8000`), put filters in the `DOCKER-USER` chain, or block at the cloud Security Group.

**Q1. Difference between `EXPOSE` and `-p`?**

**A.** `EXPOSE` is only documentation of the port the app listens on. `-p host:container` actually publishes the port to the host. Containers on the same network can reach each other's ports without either.

**Q2. How do containers find each other?**

**A.** Docker's embedded DNS server (127.0.0.11) on user-defined networks resolves container names, service names and network aliases to current IPs.

**Q3. When would you use `--network host`?**

**A.** When you need maximum network performance or many ports without NAT, on Linux only. You lose isolation and port mapping; avoid for public-facing apps.

**Q4. How do you let two compose projects talk to each other?**

**A.** Create a network with `docker network create shared`, then declare it in both files with `external: true` and attach services to it.

**Q5. What does `internal: true` do?**

**A.** The network has no gateway to the outside, so containers on it cannot reach the internet and cannot be reached externally. Good for databases.

## [055. Installing Docker](../../devops-notes/03-docker-fundamentals/055-installing-docker.md)

**Q. Tricky interview question**

Your CI job on a VPS fails with `permission denied while trying to connect to the Docker daemon socket`, but `sudo docker ps` works. You added the user to the docker group an hour ago. What is wrong?

**A.** Group membership is read at login. The SSH session or running service started before the change still has the old groups. Start a new session (or restart the service/agent). Also check `/var/run/docker.sock` is `root:docker` with mode `660`. Remember the security cost: the docker group is root-equivalent.

**Q1. Why not use `apt install docker.io`?**

**A.** It is Ubuntu's repackaged, usually older build and may lack the latest Compose/Buildx plugins. Docker's own repository provides `docker-ce` with timely security fixes.

**Q2. What are the components installed?**

**A.** `docker-ce` (daemon), `docker-ce-cli` (client), `containerd.io` (container runtime), `docker-buildx-plugin` (BuildKit builds), `docker-compose-plugin` (`docker compose`).

**Q3. How do you run Docker without sudo, and what is the risk?**

**A.** Add the user to the `docker` group. Risk: any member can control the daemon, which equals root on the host. Alternative is rootless mode.

**Q4. How do you verify installation?**

**A.** `docker version` (client and server both appear), `docker info`, and `docker run --rm hello-world`.

**Q5. How do you make containers restart after a VPS reboot?**

**A.** Enable the service (`systemctl enable docker`) and use `restart: unless-stopped` (or `always`) in compose or `--restart unless-stopped` in `docker run`.

## [056. Docker Desktop vs Docker Engine](../../devops-notes/03-docker-fundamentals/056-docker-desktop-vs-docker-engine.md)

**Q. Tricky interview question**

Your image works on a teammate's Intel laptop and the VPS, but on your M2 Mac the same `docker run` of a pulled image prints `exec format error` or a platform warning. Why?

**A.** The image was built only for `linux/amd64` while your Mac is `arm64`. Desktop can emulate amd64 using QEMU/Rosetta (`--platform linux/amd64`) but it is slower and sometimes unstable. The proper fix is to publish multi-architecture images with `docker buildx build --platform linux/amd64,linux/arm64`.

**Q1. Can Docker Engine run natively on Mac or Windows?**

**A.** No. Containers need a Linux kernel, so a Linux VM is required. Docker Desktop provides and manages it (WSL 2 on Windows).

**Q2. What does Docker Desktop add over Engine?**

**A.** GUI dashboard, VM management, file sharing, Compose and Buildx preconfigured, optional single-node Kubernetes, extensions, Docker Scout integration, and automatic updates.

**Q3. Which one should be on a production server?**

**A.** Docker Engine (docker-ce) via apt, with systemd. Desktop adds VM overhead and licensing questions.

**Q4. What is a Docker context?**

**A.** A saved connection target (local socket, SSH host, TCP with TLS). `docker context use` switches which daemon the CLI controls.

**Q5. Name Desktop alternatives.**

**A.** Colima (Mac/Linux), Rancher Desktop, Podman Desktop, OrbStack (Mac), or plain Engine inside WSL 2.

## [057. Docker CLI — Complete Guide](../../devops-notes/03-docker-fundamentals/057-docker-cli-complete-guide.md)

**Q. Tricky interview question**

`docker run -d myapp` prints a container ID, yet `docker ps` shows nothing a second later. What do you check and why?

**A.** The container started and exited immediately. Run `docker ps -a` to see the exit code, then `docker logs <id>`. Typical reasons: the main process crashed (missing env var), the command finished (no long-running foreground process), or the app daemonised itself into the background so PID 1 exited. A container lives only as long as its main process (PID 1).

**Q1. `docker container ls` vs `docker ps`?**

**A.** Same thing. `docker ps` is the legacy shortcut; the grouped form `docker <object> <verb>` is the modern, consistent syntax.

**Q2. How does the CLI know which daemon to use?**

**A.** From `DOCKER_HOST`, `--host`, or the active context (`docker context use`). Default is the local unix socket.

**Q3. How do you format output for scripts?**

**A.** `--format` with Go templates (e.g. `docker ps --format '{{.Names}}'`) and `-q` for IDs only.

**Q4. Difference between `docker compose` and `docker-compose`?**

**A.** `docker compose` is the v2 plugin written in Go and bundled with Docker; `docker-compose` is the old standalone Python v1, end-of-life.

**Q5. How do you see what a command would do without running it?**

**A.** There is no global dry-run. Use `docker compose config` to validate/render compose files and `docker run --help`; test destructive commands (like prune) with filters or on staging first.

## [058. docker run — Complete Guide](../../devops-notes/03-docker-fundamentals/058-docker-run-complete-guide.md)

**Q. Tricky interview question**

You ran `docker run -d --restart always myapp`, then deliberately ran `docker stop myapp` for maintenance. The VPS reboots overnight and in the morning `myapp` is running again. Why, and how do you prevent it?

**A.** With `--restart always`, a container you stopped manually stays stopped only while the Docker daemon keeps running; when the daemon restarts (e.g. after a reboot) it starts the container again. With `--restart unless-stopped`, a manually stopped container stays stopped even after the daemon restarts. Use `unless-stopped` for predictable ops (change a live container with `docker update --restart unless-stopped myapp`). Note the health check in the advanced example needs `curl` inside the image.

**Q1. Difference between `docker run`, `docker create` and `docker start`?**

**A.** `create` makes the container without starting it; `start` starts an existing one; `run` does create + start (and pull if needed).

**Q2. What do `-p 8080:80` and `EXPOSE 80` mean?**

**A.** `-p` maps host port 8080 to container port 80 for outside access. `EXPOSE` only documents the port; it does not publish anything.

**Q3. How do you pass many env vars?**

**A.** `--env-file .env` (lines `KEY=value`, no `export`, no quotes handling like a shell). Remember values appear in `docker inspect`.

**Q4. What is PID 1 problem in containers?**

**A.** The main process is PID 1; it must handle signals and reap zombie processes. Shell-form `CMD` wraps in `sh -c` and may not forward SIGTERM. Use exec form and `--init` (tini) when needed.

**Q5. How to limit memory, and what happens when exceeded?**

**A.** `--memory 512m`. If the process exceeds it, the kernel OOM-killer kills it (exit code 137) and the restart policy may restart it.

## [059. docker ps + docker ps -a](../../devops-notes/03-docker-fundamentals/059-docker-ps-and-docker-ps-a.md)

**Q. Tricky interview question**

`docker ps -a` shows 200 old `Exited` containers and the disk is full, even though you only run 5 services. What happened and how do you fix it safely?

**A.** Containers started with `docker run` without `--rm` (CI jobs, cron tasks, one-off scripts) keep their writable layers and logs after exit. Remove them with `docker container prune` (add `--filter "until=24h"` to be careful) and use `--rm` for one-off commands in future. Also set log rotation, because huge `json-file` logs are another common disk eater. Check with `docker ps -as` and `docker system df`.

**Q1. Difference between `docker ps` and `docker ps -a`?**

**A.** Without `-a` only running containers; with `-a` also created, exited, paused and dead containers.

**Q2. What does exit code 137 mean?**

**A.** 128 + 9: the process received SIGKILL, commonly from the OOM killer or `docker kill`. Exit 143 is 128 + 15 (SIGTERM).

**Q3. How do you list only container names?**

**A.** `docker ps --format '{{.Names}}'`.

**Q4. How do you find containers using a given network, volume or image?**

**A.** `--filter network=...`, `--filter volume=...`, `--filter ancestor=image`.

**Q5. What is the difference between `docker ps` and `docker compose ps`?**

**A.** `docker compose ps` lists only containers of the current compose project (using compose labels); `docker ps` lists everything on the daemon.

## [060. docker stop + docker kill](../../devops-notes/03-docker-fundamentals/060-docker-stop-and-docker-kill.md)

**Q. Tricky interview question**

Every `docker stop` of your Python container takes exactly 10 seconds and the exit code is 137, even though the app handles SIGTERM when run locally. Why?

**A.** In the container, PID 1 is probably a shell (`CMD python app.py` shell form, or an entrypoint script that does not `exec`). The shell receives SIGTERM but does not pass it to Python, so Docker waits 10 seconds and sends SIGKILL (137). Also PID 1 gets no default signal handlers in Linux, so a process that does not install handlers ignores SIGTERM. Fix: exec-form CMD, `exec "$@"` in the entrypoint script, install handlers, or run with `--init`.

**Q1. Difference between `docker stop` and `docker kill`?**

**A.** `stop`: SIGTERM, then SIGKILL after the timeout. `kill`: SIGKILL right away (or the signal given with `-s`). Only SIGTERM can be handled by the app for cleanup.

**Q2. Why can SIGKILL not be handled?**

**A.** It is delivered by the kernel and cannot be caught, blocked or ignored; the process is removed immediately.

**Q3. How do you change the grace period?**

**A.** `docker stop -t N`, `docker run --stop-timeout N`, or `stop_grace_period` in Compose.

**Q4. What does exit code 143 vs 137 mean?**

**A.** 143 = 128+15 (terminated by SIGTERM); 137 = 128+9 (killed by SIGKILL).

**Q5. What happens to volumes when a container stops?**

**A.** Nothing; data in volumes and the container's writable layer remain until the container is removed (writable layer) or volumes are explicitly deleted.

## [061. docker rm + docker rmi](../../devops-notes/03-docker-fundamentals/061-docker-rm-and-docker-rmi.md)

**Q. Tricky interview question**

You ran `docker rmi myapi:1.0` and Docker printed only `Untagged: myapi:1.0`, and disk space did not shrink. Why?

**A.** The same image ID has another tag (for example `myapi:latest`) or is the parent of another image, so only that tag was removed. Layers are deleted only when no tag or container references the image. Remove all tags (`docker rmi myapi:latest`) or use `docker image prune -a`, and check with `docker images --digests` and `docker system df`.

**Q1. Difference between `docker rm` and `docker rmi`?**

**A.** `rm` removes containers; `rmi` removes images.

**Q2. What is a dangling image?**

**A.** An image with no tag (`<none>:<none>`), usually left over after rebuilding a tag. `docker image prune` removes dangling images; `-a` also removes unused tagged images.

**Q3. Does `docker rm` delete data stored in a named volume?**

**A.** No. Named volumes remain; `-v` removes only anonymous volumes of that container.

**Q4. How do you make a container delete itself on exit?**

**A.** `docker run --rm`.

**Q5. How do you free disk on a full VPS safely?**

**A.** Check `docker system df`, prune stopped containers and old images with `--filter until=`, rotate logs, prune build cache; avoid pruning volumes unless backed up.

## [062. docker logs](../../devops-notes/03-docker-fundamentals/062-docker-logs.md)

**Q. Tricky interview question**

`docker logs -f api | grep ERROR` shows nothing, though the app is clearly logging errors on screen when you run `docker logs api`. Why?

**A.** Many apps write errors to **stderr**, and `docker logs` replays stderr on the CLI's stderr, not stdout. A pipe only captures stdout, so grep sees nothing. Use `docker logs -f api 2>&1 | grep ERROR`. (In Compose, `docker compose logs` merges both streams.)

**Q1. Where does Docker store container logs by default?**

**A.** `/var/lib/docker/containers/<container-id>/<container-id>-json.log` using the `json-file` driver.

**Q2. What does `docker logs -f` do when the container restarts?**

**A.** The follow typically ends when the container stops; re-run it after restart (or use `docker compose logs -f`). The history stays until the container is recreated.

**Q3. How do you prevent logs from filling the disk?**

**A.** Configure rotation (`max-size`, `max-file`) in `daemon.json` or per service, or use the `local` driver; ship logs elsewhere for retention.

**Q4. Why log to stdout instead of files in containers?**

**A.** Containers are ephemeral; stdout is captured by the runtime, works with any log driver/orchestrator, and avoids managing log files and volumes (twelve-factor app).

**Q5. How do you view logs of a container that already exited?**

**A.** `docker ps -a` to find it, then `docker logs <name or id>`; it works until the container is removed.

## [063. docker exec](../../devops-notes/03-docker-fundamentals/063-docker-exec.md)

**Q. Tricky interview question**

You `docker exec -it api sh` and run `kill 1` to "restart the app", but nothing happens. Why, and what happens if you instead run `docker exec api kill -9 1`?

**A.** PID 1 inside a container is special: the kernel ignores signals for which PID 1 has no installed handler, so a plain `kill 1` (SIGTERM) does nothing if the app has no SIGTERM handler. SIGKILL from inside the PID namespace is also ignored for PID 1 (only signals from the parent namespace can kill it, which is why `docker kill` works). The correct way to restart is `docker restart api` (or `docker compose restart api`) from the host.

**Q1. Difference between `docker exec` and `docker run`?**

**A.** `run` creates a **new** container from an image; `exec` runs a command inside an **existing running** container.

**Q2. Difference between `docker exec` and `docker attach`?**

**A.** `attach` connects to the container's main process (PID 1) stdin/stdout, and Ctrl+C may stop the container; `exec` starts a separate process, so leaving it does not affect the container.

**Q3. What do `-i` and `-t` do?**

**A.** `-i` keeps stdin open; `-t` allocates a pseudo-TTY. Interactive shells need both (`-it`); scripts piping data need `-i` only.

**Q4. How do you debug a container that has no shell (distroless)?**

**A.** Use `docker debug` (Docker Desktop/subscription feature), or run a debug sidecar that shares namespaces (`--pid=container:x --network=container:x`), or `kubectl debug` with an ephemeral container in Kubernetes.

**Q5. Does `docker exec` see environment variables set at `docker run`?**

**A.** Yes. The exec process inherits the container's configured environment (not variables exported later in another shell).

## [064. docker inspect](../../devops-notes/03-docker-fundamentals/064-docker-inspect.md)

**Q. Tricky interview question**

`docker inspect -f '{{.NetworkSettings.IPAddress}}' api` prints an empty line, although the container clearly has an IP on your Compose network. Why?

**A.** `.NetworkSettings.IPAddress` is populated only for the default `bridge` network. Containers attached to user-defined networks (which Compose always uses) have their IPs under `.NetworkSettings.Networks.<network-name>.IPAddress`. Use the per-network path, or loop with `{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}`.

**Q1. What does `docker inspect` return and in what format?**

**A.** A JSON array of low-level details for each requested object. Use `-f` with Go templates to extract specific fields.

**Q2. How do you check why a container died?**

**A.** `docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}} {{.State.Error}}' name`, and `docker logs name`.

**Q3. How do you list all env vars a container has?**

**A.** `docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' name`.

**Q4. How do you find which containers are on a network?**

**A.** `docker network inspect <net>` and read `.Containers`.

**Q5. Difference between `docker inspect` and `docker stats`?**

**A.** `inspect` is static configuration and state metadata; `stats` is live resource usage (CPU, memory, network, I/O).

## [065. docker stats](../../devops-notes/03-docker-fundamentals/065-docker-stats.md)

**Q. Tricky interview question**

`docker stats` shows your container at 480 MiB / 512 MiB, but the app's own memory profiler says it uses only 300 MiB. Is the container about to be OOM-killed?

**A.** Not necessarily. The cgroup counter can include **page cache** and kernel memory (older Docker versions include cache in usage; newer CLIs subtract inactive file cache), which the kernel reclaims under pressure before invoking the OOM killer. Check `docker inspect -f '{{.State.OOMKilled}}'` over time and `/sys/fs/cgroup/memory.stat` (`anon` vs `file`). The real risk is when anonymous (process) memory approaches the limit. Also processes besides the app (shell, workers, tmpfs data counted as memory) add to usage.

**Q1. What metrics does `docker stats` show?**

**A.** CPU %, memory usage/limit and %, network I/O, block I/O, and PIDs, per running container.

**Q2. How is it different from `top`/`htop` on the host?**

**A.** `stats` aggregates by container through cgroups; `top` shows individual processes (container processes appear as host processes with host PIDs).

**Q3. What happens if a container exceeds its memory limit?**

**A.** The kernel OOM killer terminates a process in it (usually the main one), the container exits with code 137, `OOMKilled=true`, and the restart policy may restart it.

**Q4. How do you limit CPU and memory?**

**A.** `docker run --memory 512m --cpus 1.0` or Compose `mem_limit` / `cpus` (or `deploy.resources.limits`, supported by Compose v2).

**Q5. What do you use for long-term container metrics?**

**A.** cAdvisor + Prometheus + Grafana, Docker's metrics endpoint, Datadog, or CloudWatch Container Insights on AWS.

## [66. docker pull + docker push](../../devops-notes/03-docker-fundamentals/066-docker-pull-push.md)

**Q. Tricky interview question**

You pushed a new image as `api:latest` but the VPS still runs old code after `docker compose up -d`. Why?

**A.** `docker compose up -d` does not pull automatically if an image with that tag already exists locally. The tag `latest` is just a mutable pointer. You must run `docker compose pull` (or `docker pull`) first, or use unique tags and change the tag in the compose file. Also, running containers keep using the old image ID until recreated.

**Q1. What does `docker pull` actually download?**

**A.** First the manifest (list of layer digests and config), then only the layers missing locally, each verified by sha256.

**Q2. Why is the second push of the same image fast?**

**A.** The registry already has the unchanged layers (content-addressable by digest), so only new layers and the manifest are uploaded ("Layer already exists").

**Q3. Difference between tag and digest?**

**A.** A tag is a movable label; a digest (`@sha256:...`) is the immutable hash of the manifest. Digests guarantee the exact same image.

**Q4. How do you push to a private registry on AWS?**

**A.** Create an ECR repository, authenticate with `aws ecr get-login-password | docker login`, tag the image with the ECR URI, then `docker push`.

**Q5. What is a Docker Hub pull rate limit and how do you avoid it?**

**A.** Anonymous/free users have limited pulls per period. Authenticate, use a registry mirror or pull-through cache, or host base images in your own ECR/GHCR.

## [67. docker tag](../../devops-notes/03-docker-fundamentals/067-docker-tag.md)

**Q. Tricky interview question**

You tagged `api:1.0` yesterday, rebuilt today with changes and pushed `api:1.0` again. A server that pulled yesterday restarts its container. Which code runs?

**A.** Yesterday's, because the running container is bound to the old image ID it started from, and a restart does not re-pull. Tags are mutable pointers. Even a new `docker pull` would change the pointer, which is why overwriting version tags is dangerous. Use a new tag for every build or deploy by digest.

**Q1. Does `docker tag` duplicate image data?**

**A.** No. It only adds another name/reference to the same image ID.

**Q2. What are the parts of a full image name?**

**A.** `registry-host[:port]/namespace/repository:tag`. If the host is omitted Docker assumes Docker Hub, if the tag is omitted it assumes `latest`.

**Q3. How do you promote staging to production safely?**

**A.** Pull the tested image by digest or SHA, re-tag it as `prod`/release version and push. No rebuild, so the artifact is identical.

**Q4. How can two tags point to one image?**

**A.** Each tag is an entry in the repository's tag-to-digest map; multiple entries can reference the same digest.

**Q5. What is a dangling image?**

**A.** An image with no tag (`<none>:<none>`), usually left when a tag moved to a newer build. Clean with `docker image prune`.

## [68. docker cp](../../devops-notes/03-docker-fundamentals/068-docker-cp.md)

**Q. Tricky interview question**

You `docker cp` a new `settings.json` into a running container and the app picks it up. After `docker compose up -d --force-recreate` the old settings are back. Why, and how do you fix it permanently?

**A.** The copy writes into the container's writable layer, which is discarded when the container is recreated; the image still has the old file. Fix by baking the file into the image (`COPY` in Dockerfile) or mounting it as a bind mount/config in Compose, so it is version-controlled.

**Q1. Does `docker cp` work on a stopped container?**

**A.** Yes. Unlike `docker exec`, it only needs the container's filesystem to exist, so it works on stopped (not yet removed) containers.

**Q2. Does it need `tar` inside the image?**

**A.** No. The daemon creates the tar stream itself; this is why it works on distroless/scratch images.

**Q3. How do you copy from one container to another?**

**A.** Not directly. Copy to host first (`docker cp a:/f .` then `docker cp ./f b:/f`), or share a volume.

**Q4. What happens to file ownership when copying in?**

**A.** Files are owned by root inside the container unless `-a` (archive mode) preserves uid/gid from source.

**Q5. How is it different from a bind mount?**

**A.** `cp` is a one-time snapshot copy; a bind mount is a live shared path that reflects changes both ways.

## [69. docker diff](../../devops-notes/03-docker-fundamentals/069-docker-diff.md)

**Q. Tricky interview question**

`docker diff` on a container shows only 3 changed files, yet the host disk usage for that container is 5 GB. Where is the data?

**A.** Large data is likely in a mounted volume or bind mount (not included in diff), or in container logs (`/var/lib/docker/containers/<id>/*-json.log`, which belongs to the host, not the container layer). Check `docker system df -v`, `docker volume ls` and log rotation settings (`max-size`, `max-file`).

**Q1. What do A, C and D mean?**

**A.** Added, Changed, Deleted relative to the image the container was created from.

**Q2. Can diff show changes to a stopped container?**

**A.** Yes, as long as the container still exists (not removed).

**Q3. Why do deleted image files show as D and not disappear?**

**A.** Image layers are immutable; deletion is recorded as a whiteout marker in the top layer and shown as D.

**Q4. How do you reduce the writable layer growth?**

**A.** Use volumes for data, tmpfs for temp, `read_only: true`, log rotation, and avoid installing packages at runtime.

**Q5. Relationship to `docker commit`?**

**A.** `commit` would turn exactly this diff layer into a new image layer; diff lets you review it first.

## [70. docker commit (why avoid it)](../../devops-notes/03-docker-fundamentals/070-docker-commit-why-avoid-it.md)

**Q. Tricky interview question**

You `docker commit` a container where you ran `rm -rf /var/cache/*` after installing 400 MB of packages. The new image is still 400 MB bigger. Why?

**A.** Layers are additive. The installation data already exists in the base-plus-previous layers or the earlier writable changes; deletions are stored as whiteouts in a later layer and do not shrink earlier layers. Only a rebuild with install and cleanup inside the same `RUN` instruction (or multi-stage build) removes the data from the final image.

**Q1. What does `docker commit` save and not save?**

**A.** Saves the container's filesystem changes (writable layer), plus optional config changes via `--change`. It does not save volumes, memory or running processes.

**Q2. Why is it considered bad practice for production?**

**A.** It is not reproducible, not reviewable, hides changes, cannot be easily updated for CVEs, and grows layers.

**Q3. Valid uses?**

**A.** Forensics of compromised containers, quick demos/training, debugging snapshots, capturing a manual proof-of-concept before writing the Dockerfile.

**Q4. What does `--change` do?**

**A.** Applies Dockerfile instructions like `CMD`, `ENV`, `EXPOSE`, `ENTRYPOINT` to the committed image, e.g. `--change 'CMD ["nginx","-g","daemon off;"]'`.

**Q5. Alternative to commit for reproducibility?**

**A.** Dockerfile + CI build, or `docker buildx` with cache; for infrastructure-level provisioning use Ansible/Terraform scripts.
