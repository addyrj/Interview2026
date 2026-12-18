# Docker Compose Q&A

## Important scenario Q&A

**Q. Compose starts the API before the database accepts queries. How do you fix it?**

**A.** Add a readiness dependency where supported and handle bounded reconnection in the app. Test a database restart after startup too.

## [181. Docker Compose — Complete Guide](../../devops-notes/09-docker-compose/181-docker-compose-complete-guide.md)

**Q. Tricky interview question**

**Q:** You changed an environment variable in `compose.yaml` and ran `docker compose restart api`. The app still shows the old value. Why?

**A.** `restart` only restarts the existing container with its original configuration. Environment, ports and image changes need the container to be recreated: `docker compose up -d` (Compose detects the config change and recreates the service) or `up -d --force-recreate api`. Note that changes in an `env_file` are also applied only at container creation.

**Q1. What is Docker Compose used for?**

**A.** Defining and running multi-container apps on a single host from one YAML file.

**Q2. Compose v1 vs v2?**

**A.** v1 was the Python `docker-compose` binary; v2 is the Go `docker compose` plugin. v1 reached end of life; use v2.

**Q3. What does `docker compose down` remove?**

**A.** Containers and networks (and volumes only with `-v`, images only with `--rmi`).

**Q4. Difference between `up`, `start` and `run`?**

**A.** `up` creates and starts services; `start` starts existing stopped containers; `run` starts a one-off container for a service.

**Q5. How are multiple compose files combined?**

**A.** `-f a.yaml -f b.yaml`; later files override or extend earlier ones. `compose.override.yaml` is auto-merged.

## [182. docker-compose.yml Structure](../../devops-notes/09-docker-compose/182-docker-compose-yml-structure.md)

**Q. Tricky interview question**

**Q:** What is the difference between `environment:` as a list (`- KEY=val`) and as a map (`KEY: val`), and what happens with `KEY:` (no value)?

**A.** Both are valid and equivalent for plain values. With no value (`- KEY` or `KEY:`), Compose passes through the variable's value from the shell/`.env` of the host at `up` time; if unset, it stays unset in the container. A gotcha: in map form YAML converts unquoted `yes`, `no`, `on`, `off`, or numbers into booleans or numbers, so quote values like `"true"` or `"0123"` when they must remain strings.

**Q1. Which top-level key is mandatory?**

**A.** `services`.

**Q2. What are `x-` keys?**

**A.** Extension fields Compose ignores; used with YAML anchors for DRY configuration.

**Q3. How do you see the final config after merging files and interpolation?**

**A.** `docker compose config`.

**Q4. Where do named volumes get declared?**

**A.** Under the top-level `volumes:` key, referenced from each service.

**Q5. What decides the service hostname?**

**A.** The service key name (and optional aliases), not `container_name`.

## [183. version Field](../../devops-notes/09-docker-compose/183-version-field.md)

**Q. Tricky interview question**

"You remove `version: "3.8"` from your compose file and CI starts failing on the old test server. Why?"

**A.** The old server still runs legacy `docker-compose` v1 (Python). v1 requires the `version` key to decide the schema, so without it, it treats the file as format v1 (no `services:` key) and errors out. The right fix is to upgrade the server to Docker Compose v2 plugin, not to put the line back everywhere. In a mixed environment, you can keep the field temporarily and accept the warning.

**Q1. Is the `version` field required in Compose today?**

**A.** No. The Compose Specification makes it optional and obsolete. Compose v2 ignores it and only warns.

**Q2. What replaced it for naming a stack?**

**A.** The optional top-level `name:` key sets the project name. Otherwise the project name is the folder name or `-p` flag or `COMPOSE_PROJECT_NAME`.

**Q3. What were the main version families?**

**A.** v1 (no services key), v2.x (single host, `mem_limit`, `depends_on` conditions), v3.x (Swarm focused, `deploy:`). The Specification merged v2 and v3 features.

**Q4. How do you check which Compose you have?**

**A.** `docker compose version` for v2 plugin; `docker-compose --version` for legacy v1.

**Q5. Does removing `version` change running containers?**

**A.** No. The schema is the same; only the warning disappears.

## [184. services Field](../../devops-notes/09-docker-compose/184-services-field.md)

**Q. Tricky interview question**

"`docker compose up --scale api=3` fails with a port already allocated error. Why, and how do you fix it?"

**A.** The service publishes a fixed host port (`"3000:3000"`). Three replicas cannot all bind host port 3000. Fix: do not publish the api port; put nginx (or Traefik) in front, and let it reach `api` by service DNS, which round-robins across replicas. Or publish a range (`"3000-3002:3000"`). Also remove any `container_name`.

**Q1. What does a service name do besides naming?**

**A.** It becomes a DNS alias on the Compose networks, so other containers connect via `http://servicename:port`.

**Q2. Service vs container?**

**A.** Service is the definition (template); containers are running instances of it. One service can have many containers via `--scale`.

**Q3. How do two services share an image but run different processes?**

**A.** Same `image:` with different `command:` (api and worker).

**Q4. What is the minimum a service needs?**

**A.** Either `image` or `build` (or both).

**Q5. How do you run only some services?**

**A.** `docker compose up -d api db`; dependencies start automatically. Or use `profiles`.

## [185. networks Field](../../devops-notes/09-docker-compose/185-networks-field.md)

**Q. Tricky interview question**

"Two Compose projects both have a service named `db`. A container in project A connects to `db` and sometimes hits project B's database. Why?"

**A.** Both projects joined a shared external network (for example `shared`) and each `db` has the alias `db` on it. Docker DNS returns both containers in round-robin. Fix: give unique aliases or keep each stack's `db` only on its own private project network; use the shared network only for services that must be shared (proxy).

**Q1. What network does Compose create when you define none?**

**A.** A bridge network named `<project>_default`; all services join it.

**Q2. How do containers resolve each other?**

**A.** Docker's embedded DNS server at 127.0.0.11 resolves service names and aliases within shared networks.

**Q3. What does `internal: true` do?**

**A.** Blocks external connectivity: no outbound internet and no route from host to containers via that network.

**Q4. `external: true`?**

**A.** Compose will not create or delete it; it must exist already (for cross-project sharing).

**Q5. Do `ports:` matter for service-to-service traffic?**

**A.** No. Containers on the same network reach any container port directly; `ports:` is only for host access.

## [186. volumes Field](../../devops-notes/09-docker-compose/186-volumes-field.md)

**Q. Tricky interview question**

"You renamed the project folder from `app` to `shop`, redeployed, and your database is empty. The data is not deleted. Where is it?"

**A.** Volume names are prefixed with the project name: it was `app_pgdata`, now Compose created a new `shop_pgdata`. The old volume still exists (`docker volume ls`). Fix: set `name: app_pgdata` on the volume (or top-level `name:`) so the real name is stable, or copy the data to the new volume.

**Q1. Named volume vs bind mount?**

**A.** Named volume is managed by Docker under /var/lib/docker/volumes; bind mount maps an exact host path. Volumes are better for databases; bind mounts for source code in dev.

**Q2. Does `docker compose down` delete volumes?**

**A.** No, only with `-v` / `--volumes`.

**Q3. What does `external: true` mean?**

**A.** Compose uses a pre-existing volume and never creates or removes it.

**Q4. How can two services share data?**

**A.** Mount the same named volume in both (be careful with concurrent writes).

**Q5. How do you back up a named volume?**

**A.** Run a temporary container mounting it read-only and tar it, or use database-native dumps like `pg_dump`.

## [187. image vs build](../../devops-notes/09-docker-compose/187-image-vs-build.md)

**Q. Tricky interview question**

"A service has both `build:` and `image: myrepo/api:1.0`. Compose is already showing a local image `myrepo/api:1.0` from last month. You run `docker compose up -d`. Does your new code run?"

**A.** Not necessarily. `up` reuses an existing image with that tag and only builds if the image is missing. The old image tagged `myrepo/api:1.0` exists, so Compose starts it. You need `--build`, or `docker compose build` first. In CI, also bump the tag per commit so stale tags cannot be reused.

**Q1. When both image and build exist, what happens?**

**A.** Compose builds from `build:` and tags the image with `image:`; `push` uses that name.

**Q2. How to build a specific stage?**

**A.** `build.target: runtime` selects a multi-stage target.

**Q3. Difference between `build.args` and `environment`?**

**A.** Args exist at build time only (ARG); environment exists at container runtime. Args may leak in image metadata.

**Q4. How to force a fresh pull?**

**A.** `docker compose pull` or `pull_policy: always`.

**Q5. How to build without cache?**

**A.** `docker compose build --no-cache`.

## [188. ports Mapping](../../devops-notes/09-docker-compose/188-ports-mapping.md)

**Q. Tricky interview question**

"UFW denies port 6379, yet an external scanner reaches your Redis container. Why?"

**A.** Docker writes its own rules into the `nat` and `FORWARD` iptables chains before UFW's rules are evaluated, so published ports are reachable even though UFW looks closed. Remove the publish, bind to 127.0.0.1, filter in the `DOCKER-USER` chain, and rely on cloud Security Groups.

**Q1. `ports` vs `expose`?**

**A.** `ports` publishes to the host; `expose` only documents/allows container-to-container access (which already works inside one network).

**Q2. How to publish only on localhost?**

**A.** `"127.0.0.1:8080:80"`.

**Q3. What happens when host port is taken?**

**A.** Compose fails with "port is already allocated". Change host port or stop the other process.

**Q4. Why quote ports?**

**A.** YAML may interpret `22:22` as a sexagesimal number (1342).

**Q5. Can you publish UDP?**

**A.** Yes: `"53:53/udp"` or long syntax `protocol: udp`.

## [189. environment Variables](../../devops-notes/09-docker-compose/189-environment-variables.md)

**Q. Tricky interview question**

"The shell has `DB_HOST=prod.example.com`, `.env` has `DB_HOST=db`, and `environment:` has `DB_HOST: ${DB_HOST}`. Which value does the container get?"

**A.** `prod.example.com`. For interpolation, shell environment variables take precedence over the `.env` file. That is a classic accident where a developer's exported variable overrides project config. Check with `docker compose config`. Run `unset DB_HOST` or use `--env-file`.

**Q1. Difference between `.env` and `env_file`?**

**A.** `.env` feeds `${VAR}` substitution inside the compose YAML; `env_file:` injects variables directly into the container. The `.env` values are not passed to containers automatically.

**Q2. Precedence of container variables?**

**A.** Compose `run -e` flag > `environment:` > `env_file:` > image `ENV`.

**Q3. `${VAR:-x}` vs `${VAR-x}`?**

**A.** `:-` uses default if unset OR empty; `-` only if unset.

**Q4. How to make a missing var an error?**

**A.** `${VAR:?message}`.

**Q5. Are env vars safe for secrets?**

**A.** Moderately: visible via `docker inspect`. Prefer Docker secrets or a secret manager (AWS Secrets Manager/SSM) for sensitive data.

## [190. env_file](../../devops-notes/09-docker-compose/190-env-file.md)

**Q. Tricky interview question**

"You edit `api.env` and run `docker compose restart api`. The app still uses old values. Why?"

**A.** `restart` only restarts the existing container, whose environment was fixed when it was created. env_file is read at container creation. Use `docker compose up -d` (it detects config changes and recreates) or `docker compose up -d --force-recreate api`. Note Compose may not detect changes in the file's content in all versions, so use `--force-recreate` to be safe.

**Q1. What file format does env_file accept?**

**A.** `KEY=value` lines (dotenv style), `#` comments, blank lines allowed.

**Q2. Order of precedence?**

**A.** Later env_file entries override earlier ones; `environment:` overrides all env_file values.

**Q3. Can env_file values be used in `${}` interpolation of compose.yaml?**

**A.** No; for that use `.env` or `--env-file` on the CLI.

**Q4. How to make a file optional?**

**A.** `path: ./x.env` with `required: false` (Compose 2.24+).

**Q5. How do I keep secrets out of Git but available on server?**

**A.** Keep `*.env` ignored, create it during deployment from a secrets store (GitHub Secrets/SSM), restrict permission.

## [191. depends_on](../../devops-notes/09-docker-compose/191-depends-on.md)

**Q. Tricky interview question**

**Q:** Your Compose file has `depends_on: [db]`, `docker compose up` works, but after a VPS reboot the API sometimes crashes in a restart loop for 30 seconds. Why, and is `depends_on` to blame?

**A.** After a reboot the Docker daemon restarts containers using their restart policies, not Compose's `depends_on` logic. The API container may start before the DB is accepting connections, crash, and be restarted by `restart: unless-stopped` until the DB is ready. `depends_on` is not evaluated at boot. The fix is making the app resilient (retry with backoff on DB connect) and also adding healthchecks so `up` is deterministic. The restart loop is actually acting as a crude retry.

**Q1. What are the three conditions?**

**A.** `service_started` (default), `service_healthy`, `service_completed_successfully`.

**Q2. Does `depends_on` guarantee the database accepts connections?**

**A.** Only with `condition: service_healthy` and a working healthcheck.

**Q3. What is the use of `service_completed_successfully`?**

**A.** To wait for a one-shot job (migrations, seed) to exit with code 0 before starting dependants.

**Q4. What does `restart: true` inside depends_on do?**

**A.** When the dependency is restarted by an explicit Compose operation, the dependent service restarts too (needs a recent Compose v2).

**Q5. Does `depends_on` apply to `docker compose run`?**

**A.** Yes, dependencies are started by default for `run` unless `--no-deps` is passed.

## [192. healthcheck in Compose](../../devops-notes/09-docker-compose/192-healthcheck-in-compose.md)

**Q. Tricky interview question**

**Q:** The healthcheck shows `unhealthy`, but traffic still flows to the container and Docker does not restart it. Why? What does an unhealthy status actually do?

**A.** In plain Docker/Compose, `unhealthy` is only a label. It does not restart or stop the container, nor does it remove it from a published port. It affects `depends_on: service_healthy` at startup and is visible to tools. In Docker Swarm, an unhealthy task is replaced automatically; in Kubernetes the liveness/readiness probes drive restarts and traffic. On a single VPS use `autoheal` or a monitoring script to act on it.

**Q1. What do exit codes mean in a healthcheck?**

**A.** 0 = healthy, 1 = unhealthy; 2 is reserved and should not be used.

**Q2. What is `start_period`?**

**A.** Grace time after start where failures do not count toward `retries`; a success in this window marks the container healthy immediately.

**Q3. Compose `healthcheck` vs Dockerfile `HEALTHCHECK`?**

**A.** Compose overrides the image's. Use `healthcheck: { disable: true }` to turn it off.

**Q4. What is the difference between liveness and readiness?**

**A.** Liveness: is the process alive and should it be restarted? Readiness: can it take traffic now? Docker has one healthcheck covering both; Kubernetes separates them.

**Q5. Should the health endpoint check dependencies?**

**A.** Check critical dependencies with a short timeout for readiness, but avoid cascading failures: a flaky optional dependency should not make everything unhealthy.

## [193. restart Policy](../../devops-notes/09-docker-compose/193-restart-policy.md)

**Q. Tricky interview question**

You set `restart: always` and run `docker stop api`. After the VPS reboots, is `api` running or not? What about with `unless-stopped`?

**A.** With `always`, the container is started again when the Docker daemon starts, even though you stopped it manually earlier (a manual stop is ignored after a daemon restart). With `unless-stopped`, Docker remembers you stopped it and keeps it stopped after the reboot. This is why `unless-stopped` is the usual production choice: it respects an operator's intent.

**Q1. What are the four restart policy values?**

**A.** `"no"` (default, never restart), `always`, `on-failure[:max-retries]` (only non-zero exit codes), and `unless-stopped`.

**Q2. Does `on-failure` restart a container that exited with code 0?**

**A.** No. Exit code 0 means success, so nothing is restarted. It restarts only on non-zero codes (and also when OOM-killed).

**Q3. How does Docker avoid hammering the CPU with instant restarts?**

**A.** It uses an exponential back-off delay, starting at 100 ms and doubling up to a maximum of 1 minute. The delay resets if the container runs successfully for at least 10 seconds.

**Q4. Does `restart` replace Kubernetes or a process manager like PM2?**

**A.** For one host it often replaces PM2 (Docker is the supervisor). For multi-node scaling, health-based rescheduling, and rolling updates you need an orchestrator.

**Q5. Why does a container in a restart loop show status `Restarting`?**

**A.** Because it keeps exiting and the daemon keeps trying. Check `docker inspect --format '{{.RestartCount}}' <c>` and `docker logs` to find the crash reason.

## [194. deploy (resource limits)](../../devops-notes/09-docker-compose/194-deploy-resource-limits.md)

**Q. Tricky interview question**

Your API container has `memory: 512M` and keeps restarting with exit code 137, but `docker logs` shows no error. What happened and how do you confirm?

**A.** Exit code 137 = 128 + 9 (SIGKILL). The kernel OOM killer killed it for crossing the cgroup memory limit, so the app had no chance to log. Confirm with `docker inspect api --format '{{.State.OOMKilled}}'` (true) and `dmesg | grep -i oom`. Fix by finding the leak, tuning the heap, or raising the limit.

**Q1. Difference between `limits` and `reservations`?**

**A.** A limit is a hard maximum enforced by cgroups. A reservation is a guaranteed minimum used by the scheduler (mainly Swarm); on a single host it is mostly informational.

**Q2. What happens when CPU limit is exceeded vs memory limit?**

**A.** CPU is throttled (the process slows down). Memory is not compressible, so the process is OOM-killed.

**Q3. Are there older ways to set limits in Compose?**

**A.** Yes: service-level `mem_limit`, `cpus`, `mem_reservation` (Compose spec still accepts them). `deploy.resources` is the modern, recommended form.

**Q4. How do you see live usage?**

**A.** `docker stats` (CPU %, memory usage / limit, network, PIDs).

**Q5. Why also set `pids_limit`?**

**A.** It caps the number of processes, so a fork bomb inside a container cannot exhaust the host.

## [195. volumes in Compose](../../devops-notes/09-docker-compose/195-volumes-in-compose.md)

**Q. Tricky interview question**

You changed the image version of Postgres from 15 to 16 in Compose and ran `up -d`. The container crash-loops though the volume has data. Why?

**A.** The data directory was created by Postgres 15; major versions use an incompatible on-disk format, so 16 refuses to start. Volumes persist data but do not migrate it. Use `pg_dump`/`pg_upgrade` or dump from 15 and restore into a new volume with 16.

**Q1. Named volume vs bind mount?**

**A.** Named volume is managed by Docker (portable, better performance on Mac/Windows, safe default for data). Bind mount maps an exact host path (good for dev code and config), tied to host layout.

**Q2. What does top-level `volumes:` do?**

**A.** Declares named volumes (and options like `external`, `driver`, `name`) so services can reference and share them.

**Q3. Short vs long syntax?**

**A.** Short: `source:target:mode`. Long uses `type`, `source`, `target`, `read_only`, and is clearer and supports tmpfs options.

**Q4. How can two containers share data?**

**A.** Mount the same named volume in both (for example api writes uploads and nginx serves them read-only).

**Q5. Where is a named volume physically stored?**

**A.** Under `/var/lib/docker/volumes/<name>/_data` on Linux hosts.

## [196. networks in Compose](../../devops-notes/09-docker-compose/196-networks-in-compose.md)

**Q. Tricky interview question**

Your `api` is on `frontend` and `backend`. Nginx (frontend only) resolves `db`. What happens?

**A.** `db` is not resolvable by nginx. Docker DNS answers only for names on a network the asking container is attached to. Nginx gets "host not found". That is by design; it is exactly the isolation you wanted. If nginx needs it, you are leaking the DB tier; route through the api instead.

**Q1. How do containers find each other in Compose?**

**A.** Embedded DNS at 127.0.0.11 resolves service names (and aliases) to container IPs, only within shared networks.

**Q2. Default network driver on one host?**

**A.** `bridge`. Across multiple hosts you need `overlay` (Swarm) or Kubernetes networking.

**Q3. Difference between `ports` and `expose`?**

**A.** `ports` publishes to the host. `expose` only documents/opens a port between containers; with user-defined networks all ports are already reachable, so `expose` is mostly informational.

**Q4. What does `internal: true` do?**

**A.** Network has no gateway to outside; containers on it cannot reach the internet and the host cannot publish to it.

**Q5. What is `external: true`?**

**A.** Compose will not create the network; it must already exist (`docker network create`). Useful to share one network between several compose projects.

## [197. profiles in Compose](../../devops-notes/09-docker-compose/197-profiles-in-compose.md)

**Q. Tricky interview question**

You run `docker compose run --rm seed`, where `seed` has `profiles: ["seed"]` and depends on `db` (no profile). Does it start without `--profile seed`?

**A.** Yes. When you name a profiled service explicitly on the command line, Compose activates it automatically, and it also starts its non-profiled dependency `db`. But `docker compose up seed` and `docker compose up` (no names) behave differently: the second one skips seed. Check your Compose version since this behaviour was refined across v2 releases.

**Q1. What happens to services with no `profiles` key?**

**A.** They are always enabled whatever profiles you pass.

**Q2. How do you enable multiple profiles?**

**A.** Repeat the flag `--profile a --profile b`, or `COMPOSE_PROFILES=a,b`.

**Q3. Can one service have several profiles?**

**A.** Yes, it starts when any one of them is active.

**Q4. Why use profiles instead of separate files?**

**A.** One source of truth, fewer duplicated lines, but the file may grow; for environment differences (ports, images) use override files instead.

**Q5. How do you run a one-off job like DB seeding?**

**A.** A profiled service plus `docker compose run --rm seed`.

## [198. Docker Compose Commands (up, down, ps, logs, exec, build)](../../devops-notes/09-docker-compose/198-docker-compose-commands.md)

**Q. Tricky interview question**

What is the difference between `docker compose run api cmd` and `docker compose exec api cmd`?

**A.** `exec` runs inside the already-running container (same filesystem, same process namespace, fails if stopped). `run` creates a brand-new container from the service definition (also starts dependencies, ports are NOT published by default, use `--service-ports`), runs the command, and it stays in `ps -a` unless you pass `--rm`. Use `exec` for debugging live state, `run --rm` for one-off jobs like migrations and tests.

**Q1. What does `up -d` do if the container exists and config is unchanged?**

**A.** Nothing, it leaves it running. If config or image changed, only that service is recreated.

**Q2. `stop` vs `down`?**

**A.** `stop` halts containers but keeps them (and networks). `down` removes containers and networks; named volumes stay unless `-v`.

**Q3. How to see the final config after merging files and env interpolation?**

**A.** `docker compose config`.

**Q4. How do you scale a service?**

**A.** `up -d --scale web=3`, or `deploy.replicas`; avoid fixed host port mappings or use a load balancer.

**Q5. How to follow logs of just two services?**

**A.** `docker compose logs -f api nginx`.

## [199. docker compose vs docker-compose](../../devops-notes/09-docker-compose/199-docker-compose-vs-docker-compose.md)

**Q. Tricky interview question**

After moving a server from V1 to V2 your old containers `app_db_1` keep running and `docker compose up` creates `app-db-1` too, with a new empty volume. Why and how to fix?

**A.** V1 and V2 name containers differently, and Compose finds its containers through labels. The volumes are keyed by project and volume name, so if the project name normalisation differs, a new volume appears. Fix: `docker-compose down` with V1 (without `-v`), set `name:` or `COMPOSE_PROJECT_NAME` to the exact old project name so volumes match (`docker volume ls` to confirm), then `docker compose up -d`. Back up the data first.

**Q1. Is V1 still supported?**

**A.** No. It reached end-of-life in July 2023; use V2.

**Q2. Where does the V2 binary live?**

**A.** As a Docker CLI plugin, e.g. `/usr/libexec/docker/cli-plugins/docker-compose` or `~/.docker/cli-plugins/docker-compose`.

**Q3. Does the compose file format change?**

**A.** Both read the same file; V2 follows the Compose Specification and treats `version:` as obsolete.

**Q4. Why is V2 faster?**

**A.** It is a compiled Go binary integrated into the Docker CLI, uses BuildKit by default and starts services in parallel.

**Q5. Can I keep typing `docker-compose`?**

**A.** Only if a compatibility alias/wrapper exists; best to switch scripts to `docker compose`.

## [200. Compose Watch (live reload)](../../devops-notes/09-docker-compose/200-compose-watch-live-reload.md)

**Q. Tricky interview question**

You use `action: sync` on `package.json`, add a dependency, and the app crashes with "module not found". Why?

**A.** `sync` only copies the file; it does not run `npm install` and cannot create `node_modules` in the image. Dependency changes require `action: rebuild` (new image with `RUN npm ci`). `sync` is for source code that the running dev server can reload.

**Q1. How is Compose Watch different from a bind mount?**

**A.** A bind mount shares the host folder live (and exposes host files/permissions); watch copies selected changes into the container and can rebuild or restart, keeping image `node_modules` intact.

**Q2. What are the three actions?**

**A.** `sync`, `rebuild`, `sync+restart` (the `sync+exec` action also exists in newer versions; verify for your release).

**Q3. How do you start watching?**

**A.** `docker compose up --watch` or `docker compose watch`.

**Q4. Is it for production?**

**A.** No. Dev only. Production uses immutable images built in CI.

**Q5. How to exclude files?**

**A.** `ignore:` list under a rule, plus `.dockerignore` for rebuilds. (A `.dockerignore` also matters because rebuild uses the build context.)

## [201. Multiple Compose Files](../../devops-notes/09-docker-compose/201-multiple-compose-files.md)

**Q. Tricky interview question**

Base has `command: ["npm","start"]` and prod has `command: ["node","dist/main.js"]`. What does the merged service run? And if both define `ports`?

**A.** `command` (like `entrypoint`) is replaced, so prod runs `node dist/main.js`. Sequences such as `ports`, `volumes`, `expose`, `dns` are merged by appending (ports are de-duplicated by target), and `environment`/`labels` merge as maps with later values winning. Hence duplicated published ports from both files can cause a bind conflict.

**Q1. How do you combine files?**

**A.** Repeat `-f`, or set `COMPOSE_FILE` with a path separator.

**Q2. Which wins on conflict?**

**A.** The last file.

**Q3. `include` vs `-f`?**

**A.** `-f` merges everything into one model (overrides). `include` loads other files as separate sub-projects with their own relative paths and conflicts raise errors.

**Q4. `extends` vs anchors?**

**A.** Anchors work inside a single YAML file; `extends` reuses a service from another file.

**Q5. How to verify?**

**A.** `docker compose config`.

## [202. Override Files (docker-compose.override.yml)](../../devops-notes/09-docker-compose/202-override-files.md)

**Q. Tricky interview question**

The base file publishes `"80:80"` for nginx; the override adds `"8080:80"`. What ports are open after `docker compose up`?

**A.** Both. Port mappings are lists that get merged, so the container is reachable on 80 and 8080. To replace instead of add, use the `!override` YAML tag (Compose v2.24+) or avoid declaring ports in the base.

**Q1. Which files are auto-loaded?**

**A.** `compose.yaml` / `docker-compose.yml` and then `compose.override.yaml` / `docker-compose.override.yml` from the working directory.

**Q2. Does `-f` disable the automatic override?**

**A.** Yes. When you pass `-f`, only the files you list are used, in order, later ones winning.

**Q3. How are scalars vs lists merged?**

**A.** Scalars (image, command) from the later file replace earlier ones; mappings merge by key; sequences like ports/volumes are appended (volumes with the same target are replaced).

**Q4. How to see the merged file?**

**A.** `docker compose config` (add `--format json` if needed).

**Q5. Should the override be in git?**

**A.** Often yes for shared dev defaults; machine-specific tweaks go into a git-ignored file and `COMPOSE_FILE` env var.

## [203. Environment Specific Configs](../../devops-notes/09-docker-compose/203-environment-specific-configs.md)

**Q. Tricky interview question**

A variable is set in your shell, in `.env`, and in the `environment:` block of the service with different values. Which wins inside the container?

**A.** For interpolation (`${VAR}` in the YAML) precedence is: shell environment, then `--env-file` / `.env`, then defaults in the expression. For what the container actually receives, the `environment:` key beats `env_file:` entries. So the value written directly in `environment:` wins inside the container, even though the shell value was used to fill any `${}` placeholders in the YAML.

**Q1. How do you pick an environment at deploy time?**

**A.** Pass `--env-file` and `-f` files, or export `COMPOSE_FILE` and `COMPOSE_PROJECT_NAME`.

**Q2. Why a fixed project `name:`?**

**A.** Project name prefixes networks and volumes. Different folder names would create different volumes and "lose" data; fixing it keeps names stable.

**Q3. Difference between `env_file:` and `--env-file`?**

**A.** `env_file:` (service key) injects variables into the container. `--env-file` (CLI) supplies values for `${}` interpolation in the Compose file.

**Q4. How do you keep secrets safer than env vars?**

**A.** Docker secrets or mounted files (`*_FILE` convention), since env vars show up in `docker inspect`.

**Q5. How do you stop prod drifting from the repo?**

**A.** Deploy only from CI with a pinned image tag and committed compose files, and run `config` in the pipeline.

## [204. Compose for Development](../../devops-notes/09-docker-compose/204-compose-for-development.md)

**Q. Tricky interview question**

Hot reload works on Linux but not on your teammate's Mac. Same compose file. Why?

**A.** Docker Desktop on Mac runs containers in a VM, and file change events (inotify) from the host often do not reach the container through the file-sharing layer. Fix with polling (`CHOKIDAR_USEPOLLING`, nodemon `--legacy-watch`), or use Compose Watch (`develop.watch` with `sync`), which copies files in rather than relying on events.

**Q1. Why a multi-stage Dockerfile for dev and prod?**

**A.** One file, two targets: `dev` with dev tools and debugger, `runtime` slim and non-root. Compose picks one using `build.target`.

**Q2. How do containers find each other?**

**A.** Compose creates a default network; service names are DNS names.

**Q3. How do you wait for the DB?**

**A.** Healthcheck + `depends_on.condition: service_healthy`, and retry logic in the app.

**Q4. How to debug a Node container from VS Code?**

**A.** Run with `--inspect=0.0.0.0:9229`, publish the port, and use an attach configuration.

**Q5. How to reset the database?**

**A.** `docker compose down -v` removes volumes; next `up` re-runs init scripts.

## [205. Compose for Testing](../../devops-notes/09-docker-compose/205-compose-for-testing.md)

**Q. Tricky interview question**

Your test job passes locally but CI hangs forever after tests finish. What is likely wrong?

**A.** Without `--abort-on-container-exit` (or `up --exit-code-from`), Compose keeps the DB and Redis running after the test container exits, so the command never returns. Add the flag, and also use a job timeout. Another cause is a test process that does not exit because open DB handles keep Node alive (use `--forceExit` or close connections).

**Q1. Why tmpfs for the test DB?**

**A.** Memory-backed storage is fast and disappears automatically, so each run is clean.

**Q2. How do you run two CI builds at once on one host?**

**A.** Give each a unique project name (`-p` or `name:`) and avoid fixed host ports.

**Q3. `docker compose run` vs `up` for tests?**

**A.** `run --rm tests` starts the dependencies and runs one command, returning its exit code; `up --exit-code-from` is the multi-service alternative. Both work.

**Q4. How to get coverage files out?**

**A.** Bind-mount a `reports` folder, or `docker compose cp`.

**Q5. What to mock and what to run for real?**

**A.** Run real infrastructure you own (DB, cache). Mock third parties (payment gateways, SMS) with WireMock or similar.

## [206. Compose for Production (basics)](../../devops-notes/09-docker-compose/206-compose-for-production-basics.md)

**Q. Tricky interview question**

You run `docker compose up -d` on the server after pushing a new image under the same tag. Containers do not change. Why?

**A.** Compose compares the service config, not the remote image content. The tag is the same, and without `pull` the local cached image is reused. Run `docker compose pull` first (or `up -d --pull always`). Better still, use a unique tag per build so config changes and the container is recreated.

**Q1. Is Compose production-ready?**

**A.** For single-host deployments, yes, if hardened. It lacks multi-node scheduling, auto-scaling and rolling updates with health gates.

**Q2. How do you do zero-downtime deploy with Compose?**

**A.** Not natively. Options: run two copies behind Nginx and switch (blue/green), use `docker rollout` plugin, or move to ECS/Kubernetes.

**Q3. Where do secrets go?**

**A.** Files via Compose `secrets` or a manager (AWS Secrets Manager); not committed `.env`.

**Q4. How do you roll back?**

**A.** Run the deploy with the previous tag; keep the last N images.

**Q5. How are logs handled?**

**A.** Rotate with the logging driver; ship to CloudWatch/Loki for search.

## [207. Node.js + PostgreSQL + Redis Compose Example](../../devops-notes/09-docker-compose/207-nodejs-postgresql-redis-compose-example.md)

**Q. Tricky interview question**

After a write, users still see old data for up to a minute. Is Redis broken?

**A.** No, this is the cache-aside TTL. If the write path does not delete or update the key, readers get the cached copy until the 60 s TTL expires. Fix by invalidating on write (done above), by write-through updates, or by shorter TTLs for volatile data. Also watch race conditions: a read between DB write and cache delete may re-cache old data, so delete after commit.

**Q1. Why Redis if Postgres is fast?**

**A.** Redis answers from memory in sub-millisecond time, reducing load and latency on hot reads.

**Q2. What does `maxmemory-policy allkeys-lru` do?**

**A.** When memory is full Redis evicts the least recently used keys, so the cache never crashes the box.

**Q3. Why `$$` in the healthcheck?**

**A.** Compose treats `$VAR` as interpolation; `$$` passes a literal `$` to the container shell.

**Q4. Why `pool.end()` on SIGTERM?**

**A.** Graceful shutdown closes DB connections so Postgres does not accumulate dead sessions.

**Q5. How would you scale the API?**

**A.** Run more replicas behind Nginx; the app is stateless because state is in Postgres/Redis.

## [208. FastAPI + PostgreSQL + Redis Compose Example](../../devops-notes/09-docker-compose/208-fastapi-postgresql-redis-compose-example.md)

**Q. Tricky interview question**

With `-w 4` workers and a pool `max_size=10`, how many DB connections can this container open, and why does it matter?

**A.** Each worker process runs its own lifespan, so up to 4 x 10 = 40 connections. Postgres defaults to `max_connections=100`; with several containers you can exhaust it. Size pools as `max_connections / (containers x workers)` minus headroom, or add PgBouncer.

**Q1. Why multi-stage for Python?**

**A.** Build tools and caches stay in the builder; runtime is smaller with a smaller attack surface.

**Q2. `lifespan` vs `@app.on_event`?**

**A.** `lifespan` is the modern recommended way; `on_event` is deprecated.

**Q3. Why not curl in the healthcheck?**

**A.** `python:slim` has no curl; use Python's stdlib instead of installing extra packages.

**Q4. How do you handle async DB migrations?**

**A.** Alembic runs synchronously as a separate command/service before the app starts.

**Q5. Why `PYTHONUNBUFFERED=1`?**

**A.** Logs are flushed immediately so `docker logs` shows them in real time.

## [209. React + Node.js + DB Compose Example](../../devops-notes/09-docker-compose/209-react-nodejs-db-compose-example.md)

**Q. Tricky interview question**

**Q:** Your React app inside the browser calls `http://api:3000/orders` and fails with "ERR_NAME_NOT_RESOLVED", but the Node API can reach `db:5432` fine. Why?

**A.** The React code runs in the **user's browser**, not inside Docker. Only containers on the Compose network can resolve `api` and `db`. The browser must call a public URL. Fix: call a relative path like `/api/orders` and let the Nginx in the `web` container proxy to `http://api:3000`. (If React does Server-Side Rendering in a container, then server-side calls may use `api`, but browser calls cannot.)

**Q1. How do services find each other in Compose?**

**A.** Compose creates a default (or custom) network with built-in DNS. Each service name resolves to the container IP(s). So `db` and `api` work as hostnames.

**Q2. Why use a multi-stage Dockerfile for React?**

**A.** The build stage needs Node and hundreds of MB of `node_modules`; the runtime only needs static files. Multi-stage copies just the build output into small Nginx, giving a ~50 MB image and a smaller attack surface.

**Q3. How do you persist DB data and how can you lose it?**

**A.** Use a named volume (`pgdata`). You lose it with `docker compose down -v`, `docker volume rm`, or `docker system prune --volumes`. Also back it up with `pg_dump`; a volume is not a backup.

**Q4. What does `internal: true` on a network do?**

**A.** It blocks external connectivity: containers on it can talk to each other, but cannot reach the internet or be reached from the host. Good for the DB network.

**Q5. How would you move this to production on AWS?**

**A.** Push images to ECR, run `api` and `web` on ECS/EC2 or a VPS with Compose, use RDS for Postgres, put an ALB with ACM certificate in front, and keep secrets in Secrets Manager/SSM.

## [210. Full Stack Compose Example](../../devops-notes/09-docker-compose/210-full-stack-compose-example.md)

**Q. Tricky interview question**

**Q:** `docker compose up` shows all containers "Up", but users get 502 from Nginx for the first minute after every deploy. Why, and how do you fix it?

**A.** "Up" only means the process started, not that the app is ready. FastAPI may still be connecting to DB/running migrations while Nginx already forwards traffic. Fix: add a `healthcheck` to `api`, make `proxy` depend on `service_healthy`, and use `start_period`. Also Nginx resolves `api` once at startup; if the API container gets recreated with a new IP, Nginx may keep the stale IP. Solutions: restart proxy on deploy, or use `resolver 127.0.0.11` with a variable in `proxy_pass`.

**Q1. What is a YAML anchor and why use it here?**

**A.** `&name` defines a reusable block and `<<: *name` merges it. It removes duplicated hardening settings between `api` and `worker`.

**Q2. What do Compose profiles do?**

**A.** Services with `profiles` start only when that profile is enabled (`--profile debug`). Good for admin tools, test seeders, or one-off jobs.

**Q3. Why a separate worker container instead of threads inside the API?**

**A.** Independent scaling, restart and resource limits; a heavy job cannot slow API responses, and you can run `docker compose up --scale worker=3`.

**Q4. How do you do zero-downtime deploys with plain Compose?**

**A.** Plain Compose is not truly zero-downtime. Options: run two api replicas behind Nginx and recreate one at a time, use blue/green with two projects, or move to ECS/Kubernetes rolling updates.

**Q5. How do you back up this stack?**

**A.** `docker compose exec -T db pg_dump -U app appdb | gzip > backup.sql.gz` on cron, upload to S3 with lifecycle rules, and test restores. Redis AOF/RDB if the queue matters.
