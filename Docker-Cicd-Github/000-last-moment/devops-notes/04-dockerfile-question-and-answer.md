# Dockerfile Q&A

## Important scenario Q&A

**Q. One source edit rebuilds dependencies every time. What should change?**

**A.** Copy dependency manifests before source and narrow build inputs. Compare warm builds and verify a lockfile change still invalidates the install. [Docker build cache](https://docs.docker.com/build/cache/)

**Q. A build needs a package registry credential. How do you keep it out of the image?**

**A.** Use an ephemeral build-time secret mount where supported and keep the credential out of copied files, build arguments and output. Inspect a fixture image and logs.

## [71. Dockerfile — Complete Guide](../../devops-notes/04-dockerfile/071-dockerfile-complete-guide.md)

**Q. Tricky interview question**

You deleted a secret file in a later `RUN rm secret.key`, yet `docker history` or layer extraction reveals it. Why?

**A.** Each instruction creates an immutable layer. The earlier `COPY secret.key` layer still contains the file; `rm` only adds a whiteout in a newer layer. Anyone pulling the image can extract the earlier layer. Use BuildKit secrets (`RUN --mount=type=secret`), multi-stage builds that never copy the secret into the final stage, and rotate the leaked key.

**Q1. What is the build context?**

**A.** The directory (and files) sent to the daemon with `docker build`. `COPY` can only read from inside it. Keep it small with `.dockerignore`.

**Q2. How does layer caching work?**

**A.** Docker compares instruction text and, for COPY/ADD, file checksums. If identical to a cached layer, it reuses it; the first miss invalidates all later layers.

**Q3. Why multi-stage builds?**

**A.** Build tools and sources stay in earlier stages; the final image carries only runtime artifacts, so it is smaller and has fewer vulnerabilities.

**Q4. Does `EXPOSE` open a port?**

**A.** No. It documents. You publish with `-p` or Compose `ports`.

**Q5. Which instructions create layers?**

**A.** `RUN`, `COPY`, `ADD` add filesystem layers; others add metadata only.

## [72. FROM Instruction](../../devops-notes/04-dockerfile/072-from-instruction.md)

**Q. Tricky interview question**

Why can you write `ARG VERSION=20` before `FROM` and use it there, but not use it later in the stage without re-declaring?

**A.** An `ARG` declared before the first `FROM` lives outside any build stage and is only available to `FROM` lines. After `FROM`, the stage scope starts empty; to use the value inside the stage you must redeclare `ARG VERSION` (without default, it inherits the global default).

**Q1. What is the difference between a tag and a digest in FROM?**

**A.** A tag can be moved by the publisher. A digest (`image@sha256:...`) is an immutable content hash, so the build is reproducible.

**Q2. What is `FROM scratch`?**

**A.** An empty base image, used for statically linked binaries (Go, Rust). No shell, no libc.

**Q3. Alpine vs slim vs distroless?**

**A.** Alpine: tiny, musl libc, has shell/apk. Slim: Debian-based, trimmed, glibc, widely compatible. Distroless: only runtime, no shell/package manager, smallest attack surface, harder to debug.

**Q4. Can a Dockerfile have multiple FROM?**

**A.** Yes; each starts a new stage. Only the last stage (or `--target`) becomes the final image.

**Q5. How to keep base images up to date?**

**A.** Pin, then use Dependabot/Renovate plus scheduled rebuilds and image scanning (Trivy) in GitHub Actions.

## [73. RUN Instruction](../../devops-notes/04-dockerfile/073-run-instruction.md)

**Q. Tricky interview question**

`RUN source venv/bin/activate` then next line `RUN pip install x` installs into the system Python, not the venv. Why?

**A.** Each `RUN` is a separate shell process; environment changes (activate, `cd`, `export`) vanish when it ends. Use `ENV PATH="/opt/venv/bin:$PATH"` (persists in image metadata), `WORKDIR` instead of `cd`, or call `/opt/venv/bin/pip` directly.

**Q1. Shell form vs exec form of RUN?**

**A.** Shell form runs through `/bin/sh -c` (supports `&&`, pipes, variable expansion). Exec form runs the binary directly with no shell processing; needed when the image has no shell.

**Q2. Does RUN run when the container starts?**

**A.** No. It runs only during `docker build`. Start-time commands are `CMD`/`ENTRYPOINT`.

**Q3. How do you reduce layers/size from RUN?**

**A.** Combine related commands, clean caches in the same layer, use `--no-install-recommends`, multi-stage builds, and cache mounts.

**Q4. Why does a cached `RUN apt-get update` become dangerous?**

**A.** Docker caches by instruction text, not by the result, so the old package index can persist; use `--no-cache` or chain update+install.

**Q5. How to pass secrets safely to RUN?**

**A.** BuildKit `RUN --mount=type=secret`, or SSH mounts for private Git; never `ARG`/`ENV`.

## [74. CMD vs ENTRYPOINT](../../devops-notes/04-dockerfile/074-cmd-vs-entrypoint.md)

**Q. Tricky interview question**

Dockerfile has `ENTRYPOINT ["echo","hello"]` and `CMD ["world"]`. What does `docker run img there` print, and what does `docker run img` print?

**A.** `hello there` and `hello world`. Run arguments replace only CMD. If you wrote ENTRYPOINT in shell form (`ENTRYPOINT echo hello`), CMD and run args would be ignored (they are not passed to the shell command).

**Q1. What happens if both are present?**

**A.** Docker concatenates ENTRYPOINT then CMD (exec forms): CMD acts as default arguments to ENTRYPOINT.

**Q2. How do you override each at runtime?**

**A.** CMD: append args after image name. ENTRYPOINT: `--entrypoint` flag (or Compose `entrypoint:`).

**Q3. Why is exec form preferred?**

**A.** The app is PID 1 and receives signals directly for graceful shutdown; no extra shell, no shell-injection via variable expansion.

**Q4. Is there a default if neither is set?**

**A.** The base image's values are inherited; with none, the container exits immediately (nothing to run).

**Q5. What is the PID 1 problem?**

**A.** PID 1 ignores default signal handlers and must reap zombie processes. Use exec form, `docker run --init`, or `tini`.

## [75. CMD vs ENTRYPOINT — Difference](../../devops-notes/04-dockerfile/075-cmd-vs-entrypoint-difference.md)

**Q. Tricky interview question**

Image has `ENTRYPOINT ["python","app.py"]` only. You run `docker run img --debug`. What executes, and how do you get a shell for debugging?

**A.** `python app.py --debug` (run args append to ENTRYPOINT). For a shell: `docker run -it --entrypoint sh img`. If instead the image had `CMD ["python","app.py"]` only, `docker run -it img sh` would work directly, which is why web services usually prefer CMD.

**Q1. One-line difference?**

**A.** ENTRYPOINT = what to run (hard to override); CMD = default arguments/command (easy to override).

**Q2. Which is overridden by `docker run img arg`?**

**A.** CMD. ENTRYPOINT stays and receives `arg`.

**Q3. Which Kubernetes fields map to them?**

**A.** Pod `command` overrides ENTRYPOINT; Pod `args` overrides CMD.

**Q4. Can you have multiple ENTRYPOINT lines?**

**A.** Only the last one is effective; same for CMD.

**Q5. When prefer ENTRYPOINT + CMD together?**

**A.** When the binary is fixed and only parameters vary (CLI tools, backup jobs), or a wrapper script must always run before the app.

## [76. COPY vs ADD](../../devops-notes/04-dockerfile/076-copy-vs-add.md)

**Q. Tricky interview question**

You `ADD app.tar.gz /app/` and later the image has no `app.tar.gz` file but a folder of contents. A teammate wants the tarball itself kept. What do you do?

**A.** `ADD` auto-extracts recognised local archives. Use `COPY app.tar.gz /app/` to keep the archive as a file. Note: archives fetched from a URL are not extracted by ADD, so the behaviour differs between local and remote sources, another reason to avoid ADD.

**Q1. Why does Docker recommend COPY over ADD?**

**A.** COPY is explicit and predictable; ADD adds implicit behaviour (extraction, URL fetch) that is surprising and less secure.

**Q2. How does COPY affect layer cache?**

**A.** Docker hashes the copied files' contents/metadata; any change invalidates that layer and all later ones.

**Q3. Can COPY read files outside the context?**

**A.** No. Only inside the context (and other stages/images via `--from`).

**Q4. What does `COPY --from` accept?**

**A.** A previous stage name/index or an external image (`COPY --from=nginx:1.27 /etc/nginx/nginx.conf /tmp/`).

**Q5. What do `--chown` and `--chmod` solve?**

**A.** They set file owner and mode in the same layer; a later `RUN chown -R` would duplicate all files into a new layer and bloat the image.

## [77. WORKDIR Instruction](../../devops-notes/04-dockerfile/077-workdir-instruction.md)

**Q. Tricky interview question**

You mount a bind volume `./src:/app` in Compose for development and suddenly `node_modules` disappears from the container. Why does this relate to WORKDIR, and how do you fix it?

**A.** The image installed `node_modules` into `/app` (WORKDIR). A bind mount on `/app` hides everything the image had at that path and shows the host folder instead (which has no node_modules). Fix: mount only `./src:/app/src`, or add an anonymous/named volume for `/app/node_modules`, or install dependencies in a separate path (`/deps`) and set `NODE_PATH`.

**Q1. Does WORKDIR create the directory?**

**A.** Yes, including parents, if missing.

**Q2. Can WORKDIR be used multiple times?**

**A.** Yes; relative paths chain from the previous WORKDIR; the last one is the container's start directory.

**Q3. Why not `RUN cd /app`?**

**A.** Each RUN is a separate shell; the directory change is lost after it ends.

**Q4. How can you override at runtime?**

**A.** `docker run -w /path` or Compose `working_dir:`; Kubernetes `workingDir`.

**Q5. Does WORKDIR add a layer?**

**A.** It adds a metadata change (and creates the folder when needed), but no meaningful size.

## [78. ENV Instruction](../../devops-notes/04-dockerfile/078-env-instruction.md)

**Q. Tricky interview question**

Your Dockerfile has `ENV API_URL=http://localhost:8000`. In Compose you set `environment: API_URL=http://api:8000` and it works. But for your React build the URL is still localhost in the browser. Why?

**A.** React (Vite/CRA) reads variables at build time and inlines them into static JS. A runtime container env var does not change already compiled files. Use build args at image build time, or serve a `config.js` generated at container start (entrypoint script with `envsubst`), or let the browser call a relative `/api` path routed by Nginx.

**Q1. ENV vs ARG?**

**A.** ARG exists only during build (not in containers, unless copied to ENV). ENV persists in image metadata and runtime environment.

**Q2. Precedence at runtime?**

**A.** `docker run -e` / Compose `environment` override Dockerfile `ENV`; `env_file` entries are overridden by `environment` entries.

**Q3. Are ENV values secret?**

**A.** No. Anyone with the image can read them via `docker inspect` or `docker history`. Use secret stores.

**Q4. Does each ENV create a layer?**

**A.** It creates a metadata-only entry; combine variables in one instruction for tidiness.

**Q5. How do you see a container's environment?**

**A.** `docker exec c env`, `docker inspect --format '{{.Config.Env}}' c`, or `docker compose config` to see resolved values.

## [079. ARG Instruction](../../devops-notes/04-dockerfile/079-arg-instruction.md)

**Q. Tricky interview question**

You build with `--build-arg DB_PASSWORD=secret`, and the Dockerfile only has `ARG DB_PASSWORD` (no `ENV`). Your colleague says "it is safe, the container cannot see it." Is that right?

**A.** Partly. A running container cannot read it via `env`, but the value is recorded in the image metadata and the build history. Anyone who can pull the image can run `docker history --no-trunc IMAGE` and see it. Also, if a `RUN` command used it, it may be in a layer. So it is not safe. Use BuildKit secret mounts (they are not written into layers) or inject the secret at runtime via the orchestrator.

**Q1. What is the difference between `ARG` and `ENV`?**

**A.** `ARG` exists only at build time and is set with `--build-arg`. `ENV` is persisted in the image and available at runtime too. Details are in the next note (080).

**Q2. Can you use an ARG in `FROM`?**

**A.** Yes. An ARG declared before the first `FROM` can parametrise the base image (`FROM node:${NODE_VERSION}`). It is then out of scope after `FROM` unless re-declared.

**Q3. What happens if you pass `--build-arg FOO=1` but the Dockerfile has no `ARG FOO`?**

**A.** Docker warns that the build arg was not consumed (classic builder prints a warning; BuildKit may warn), and the value is ignored.

**Q4. Does changing an ARG invalidate the cache?**

**A.** Yes, from the instruction that first uses it (and its descendants). Unused ARG changes do not affect earlier layers.

**Q5. Name predefined ARGs.**

**A.** `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`, `FTP_PROXY` and (with BuildKit) `TARGETPLATFORM`, `TARGETARCH`, `BUILDPLATFORM`, etc. They can be used without declaring (platform ones need an `ARG` line to be visible inside a stage).

## [080. ENV vs ARG — Difference](../../devops-notes/04-dockerfile/080-env-vs-arg-difference.md)

**Q. Tricky interview question**

A Dockerfile has `ARG TOKEN` and `ENV TOKEN=${TOKEN}`. You build with `--build-arg TOKEN=abc` and push. Later someone runs `docker run -e TOKEN=xyz IMAGE env`. What does the container print, and what is exposed?

**A.** It prints `TOKEN=xyz`, because runtime `-e` overrides the image ENV. But the image itself still contains `TOKEN=abc` in `Config.Env` (and in history), so anyone who pulls it sees `abc`. The bridging pattern made the build-time secret permanent. The fix is to not bake secrets, use `--secret` during build and runtime injection at start.

**Q1. Which one is available in a running container?**

**A.** `ENV`. `ARG` is build-only.

**Q2. How do you override each?**

**A.** ARG with `docker build --build-arg`; ENV with `docker run -e`, `--env-file`, or compose `environment:`.

**Q3. Can a variable be both?**

**A.** Yes, with the bridge pattern: `ARG X=default` then `ENV X=$X`. The build-arg sets the default baked into the image, and runtime can still override it.

**Q4. If both an ARG and an ENV have the same name, which wins during build?**

**A.** The `ENV` value overrides the `ARG` value for instructions after the ENV line.

**Q5. Why is `ENV` not safe for secrets?**

**A.** It is stored in image config and shown by `docker inspect` and `docker history`. Anyone with image or daemon access can read it.

## [081. EXPOSE Instruction](../../devops-notes/04-dockerfile/081-expose-instruction.md)

**Q. Tricky interview question**

You remove `EXPOSE 3000` from the Dockerfile and rebuild. Will `docker run -p 8080:3000 image` still work? And will Nginx in the same Compose network still reach `api:3000`?

**A.** Yes to both. `EXPOSE` is documentation, not a firewall rule. `-p` publishes the port regardless, and containers on the same network can reach each other's listening ports regardless. What breaks is `docker run -P` (it publishes only exposed ports) and the discoverability for humans/tools.

**Q1. Does EXPOSE publish a port?**

**A.** No. It is metadata. Use `-p`/`-P` or Compose `ports:`.

**Q2. Difference between `EXPOSE` and `-p`?**

**A.** EXPOSE is build-time documentation of the container port. `-p` is run-time publishing that maps a host port to a container port.

**Q3. What does `-P` do?**

**A.** Publishes all EXPOSEd ports to random ephemeral ports on the host.

**Q4. How do you expose UDP?**

**A.** `EXPOSE 53/udp`. For both: `EXPOSE 53/tcp` and `EXPOSE 53/udp`.

**Q5. Compose `expose:` vs `ports:`?**

**A.** `expose:` makes the port accessible to linked services only (no host binding). `ports:` binds on the host.

## [082. VOLUME Instruction](../../devops-notes/04-dockerfile/082-volume-instruction.md)

**Q. Tricky interview question**

Your Dockerfile has `VOLUME /data` and then `RUN echo hello > /data/seed.txt`. After building and running, `/data/seed.txt` is missing. Why? And how do you ship seed data?

**A.** With the classic builder, changes made to the volume path after the `VOLUME` instruction are discarded, so the file never reaches the final image. Fix by writing the seed file BEFORE `VOLUME`, or better, copy seed data to a different path (e.g. `/seed`) and copy it into `/data` in an entrypoint script on first run. Note also that on first use of an empty named volume Docker copies the image's existing content into it, but a bind mount hides the image content.

**Q1. Volume vs bind mount?**

**A.** A volume is managed by Docker (`/var/lib/docker/volumes`), portable and safe for production. A bind mount maps an exact host path; great for dev, but depends on host layout and permissions.

**Q2. Does `VOLUME` let you choose a host path?**

**A.** No. The Dockerfile cannot set a host path (portability). Use `-v host:container` or Compose at run time.

**Q3. What is an anonymous volume?**

**A.** A volume Docker creates without a name (random ID), e.g., from a `VOLUME` line when no mount is supplied. Hard to identify and often leaks disk.

**Q4. Is data in a volume deleted with `docker rm`?**

**A.** No, unless you use `docker rm -v` (removes anonymous volumes of that container) or `docker volume rm`.

**Q5. Why do official database images declare `VOLUME`?**

**A.** So data persists by default and is kept out of the copy-on-write layer, which is slower.

## [083. USER Instruction](../../devops-notes/04-dockerfile/083-user-instruction.md)

**Q. Tricky interview question**

Your app runs as non-root and works locally, but on the VPS it crashes with "EACCES: permission denied, open '/app/data/db.sqlite'" when you bind mount `./data:/app/data`. Why?

**A.** Bind mounts keep the host's ownership. The host folder `./data` is owned by your host user (e.g., UID 1001 or root), while the container process runs as UID 1000/10001. The kernel compares numeric IDs, not names, so the write is denied. Fix: `chown 10001:10001 ./data` on the host (or use a named volume, which copies the image's ownership on first use), or run with a matching `user:`.

**Q1. Why not run containers as root?**

**A.** If the app is compromised, the attacker gets root inside the container, with far more power and a better chance to escape or damage mounted data. Least privilege reduces the blast radius.

**Q2. Is root in a container the same as root on the host?**

**A.** By default UID 0 in the container is UID 0 on the host (kernel-wise), restricted by namespaces, capabilities and seccomp. With user namespace remapping or rootless Docker it maps to an unprivileged host UID.

**Q3. Can a non-root user bind to port 80?**

**A.** Not by default (ports below 1024 are privileged). Use a high port and map it, or add `NET_BIND_SERVICE`, or set the sysctl `net.ipv4.ip_unprivileged_port_start`.

**Q4. Where can you override USER?**

**A.** `docker run --user`, Compose `user:`, Kubernetes `securityContext.runAsUser`.

**Q5. Name/ID difference in USER?**

**A.** `USER` accepts name or UID. Numeric UIDs are preferred, since they work even if the name does not exist in `/etc/passwd` and let Kubernetes verify non-root.

## [084. LABEL Instruction](../../devops-notes/04-dockerfile/084-label-instruction.md)

**Q. Tricky interview question**

Your base image sets `LABEL version="1.0"`. Your Dockerfile `FROM` that base does not set `version`. What does `docker inspect` of your image show for `version`, and how do you change it at build time without editing the Dockerfile?

**A.** It shows `1.0` because labels are inherited from the parent image. To override without editing the file, use `docker build --label version=2.0 .` (CLI labels override Dockerfile labels, and a child's same-key LABEL overrides the parent). This is exactly what `docker/metadata-action` does in CI.

**Q1. Do labels affect container behaviour?**

**A.** No. They are metadata only, but tools (Traefik, orchestrators) may act on them.

**Q2. How do you view labels?**

**A.** `docker inspect IMAGE_OR_CONTAINER` (look for `Labels`) or with `--format '{{json .Config.Labels}}'`.

**Q3. Which label links a GHCR package to a GitHub repo?**

**A.** `org.opencontainers.image.source`.

**Q4. Replace for `MAINTAINER`?**

**A.** `LABEL org.opencontainers.image.authors=...`; MAINTAINER is deprecated.

**Q5. Image labels vs container labels?**

**A.** Image labels are set at build time (`LABEL`, `--label` on build). Container labels are set at run time (`docker run --label`, Compose `labels:`) and are used for ops tooling and routing.

## [085. HEALTHCHECK Instruction](../../devops-notes/04-dockerfile/085-healthcheck-instruction.md)

**Q. Tricky interview question**

Your container shows `unhealthy`, yet users can still use the site. Another time, it shows `healthy` while the site returns 500s. How can both happen?

**A.** HEALTHCHECK only reports what the command measures. `unhealthy` with working users means the check itself is wrong (missing curl, wrong port/path, timeout too short, hitting IPv6 localhost). `healthy` with 500s means the check is too shallow (for example it only tests that the port is open or `/health` returns 200 without checking the DB). Design checks to represent real readiness, and verify them with `docker inspect --format '{{json .State.Health}}'`, which stores the last command outputs.

**Q1. What exit codes does HEALTHCHECK use?**

**A.** `0` healthy, `1` unhealthy. `2` is reserved and should not be used.

**Q2. Does Docker restart an unhealthy container?**

**A.** Not in plain `docker run`/Compose. Swarm does (reschedules tasks). Otherwise you need monitoring or a tool to act on the status.

**Q3. Liveness vs readiness?**

**A.** Docker has one check. Kubernetes separates liveness (restart me) from readiness (do not send traffic yet). Kubernetes ignores Dockerfile HEALTHCHECK.

**Q4. How does `depends_on` use health?**

**A.** `condition: service_healthy` delays the dependant service until the target reports healthy.

**Q5. How to disable an inherited healthcheck?**

**A.** `HEALTHCHECK NONE` in the Dockerfile, or `healthcheck: disable: true` in Compose.

## [086. ONBUILD Instruction](../../devops-notes/04-dockerfile/086-onbuild-instruction.md)

**Q. Tricky interview question**

Image A has `ONBUILD RUN echo A`. Image B is `FROM A` and has `ONBUILD RUN echo B`. Image C is `FROM B`. What prints when you build B and when you build C?

**A.** Building B prints `A` (A's trigger fires right after `FROM A`). B stores only its own trigger `echo B`, because A's trigger was consumed and is not inherited. Building C prints `B`. `A` does not print again. Triggers are one-level deep.

**Q1. When does an ONBUILD instruction run?**

**A.** In the build of a child image, immediately after its `FROM`, not when the image that contains it is built.

**Q2. How can you see triggers?**

**A.** `docker inspect --format '{{.Config.OnBuild}}' IMAGE`.

**Q3. Why are ONBUILD images discouraged?**

**A.** Hidden behaviour, harder debugging, build context assumptions, and surprising execution of commands. Explicit multi-stage Dockerfiles or reusable CI workflows are clearer.

**Q4. Which instructions are not allowed with ONBUILD?**

**A.** `ONBUILD ONBUILD`, `ONBUILD FROM`, and `ONBUILD MAINTAINER`.

**Q5. Are ONBUILD triggers inherited by grandchildren?**

**A.** No, they run once for the immediate child.

## [087. SHELL Instruction](../../devops-notes/04-dockerfile/087-shell-instruction.md)

**Q. Tricky interview question**

`RUN wget -qO- https://bad.example/x.sh | sh` fails to resolve DNS, yet the build passes. Later `RUN somecommand` fails at deploy. Why did the build pass, and how do you fix it without changing the line?

**A.** In a pipeline, the exit status is that of the last command (`sh`), which got empty input and returned 0. The failure of `wget` is lost. Without changing the line, add `SHELL ["/bin/bash","-o","pipefail","-c"]` above it (so a failure on any side fails the pipe). Better still, split into download, verify and run steps so failures are visible.

**Q1. What is the default shell on Linux and Windows images?**

**A.** Linux: `["/bin/sh", "-c"]`. Windows: `["cmd", "/S", "/C"]`.

**Q2. Does SHELL affect exec form?**

**A.** No. Exec (JSON) form runs the binary directly without a shell.

**Q3. Why use pipefail?**

**A.** So that a pipeline fails if any command in it fails, not only the last one.

**Q4. Can SHELL be used more than once?**

**A.** Yes. Each instruction changes the shell for all later shell-form instructions until changed again.

**Q5. How do you use bash on Alpine?**

**A.** Install it (`apk add --no-cache bash`) and then `SHELL ["/bin/bash","-c"]`. Or stick to POSIX sh syntax.

## [088. .dockerignore File](../../devops-notes/04-dockerfile/088-dockerignore-file.md)

**Q. Tricky interview question**

Your `.dockerignore` contains `.env` and you still see `.env` values inside the running container. How is that possible?

**A.** `.dockerignore` only filters the build context. The values can still arrive through other paths: `docker run --env-file .env` or Compose `env_file:`/`environment:` (runtime injection, which is intended); a bind mount `./:/app` that exposes the host folder; `ARG`/`ENV` instructions that copy the values; or a nested file like `config/.env` that a root-only pattern `.env` does not match (needs `**/.env`). Check each of these with `docker inspect` and `docker history`.

**Q1. What does .dockerignore do?**

**A.** Removes matching files from the build context before it is sent to the builder, so COPY/ADD cannot use them.

**Q2. Does `.dockerignore` use .gitignore syntax?**

**A.** Similar but not identical: Go filepath matching with `**` and `!` exceptions; the last matching rule wins. Docker does not read `.gitignore`.

**Q3. Why exclude `node_modules` if the Dockerfile runs `npm ci`?**

**A.** Otherwise `COPY . .` overwrites the clean install with host modules (maybe built for a different OS) and slows the build.

**Q4. How does it help caching?**

**A.** Irrelevant file changes (logs, README) no longer change the `COPY . .` layer checksum, so later layers stay cached.

**Q5. Can you have more than one?**

**A.** With BuildKit, `<Dockerfile-name>.dockerignore` next to a specific Dockerfile takes precedence over the root `.dockerignore`, useful in monorepos.

## [089. Dockerfile Best Practices](../../devops-notes/04-dockerfile/089-dockerfile-best-practices.md)

**Q. Tricky interview question**

Two Dockerfiles install the same packages. In A, `RUN apt-get install -y curl` then a later `RUN rm -rf /var/lib/apt/lists/*`. In B, both are in one `RUN`. Which gives a smaller image and why?

**A.** B. Each `RUN` creates an immutable layer. Files deleted in a later layer still exist in the earlier layer, so the final image size still includes them (they are only hidden). Cleaning must happen in the same layer that created the files. The same logic applies to downloading a tarball and deleting it, which is why multi-stage builds are even better: build files never reach the final stage.

**Q1. Why multi-stage builds?**

**A.** Compilers, dev dependencies and source stay in earlier stages; the final image holds only runtime artifacts, so it is smaller and has a smaller attack surface.

**Q2. Alpine vs slim?**

**A.** Alpine is smallest (musl libc, busybox), but compatibility issues can appear with native modules and DNS edge cases. Slim (Debian) is a bit bigger and more compatible. Distroless is smaller still with no shell.

**Q3. Why exec form for CMD?**

**A.** No intermediate shell, so signals (SIGTERM) reach the app directly for graceful shutdown; also no shell parsing surprises.

**Q4. `COPY` vs `ADD`?**

**A.** Prefer `COPY` (explicit). `ADD` also fetches URLs and auto-extracts local tar files, which can surprise you; use it only for those features.

**Q5. How do you keep builds reproducible?**

**A.** Pin base tags (or digests), use lock files with `npm ci` / pinned `requirements.txt`, avoid `latest`, and avoid fetching unpinned scripts in `RUN`.

## [090. Layer Caching — How it Works](../../devops-notes/04-dockerfile/090-layer-caching-how-it-works.md)

**Q. Tricky interview question**

You change only a comment in `server.js`. Docker still reruns `npm ci`. Another day, you change `package-lock.json` and Docker reuses the old `npm ci` result. Explain both, assuming no `--no-cache`.

**A.** (1) The first happens when `COPY . .` precedes `npm ci`: the comment edit changes the content checksum of the copied context, invalidating `COPY` and every layer after it, including `npm ci`. Fix by copying manifests first. (2) The second happens if the lock file is **not** among the files copied before `npm ci` (for example only `package.json` is copied first, or `package-lock.json` is excluded by `.dockerignore`). Then the `COPY` and `RUN` inputs are unchanged and the cached install is reused, with stale dependencies. Fix: copy both `package.json` and `package-lock.json` before install, and use `npm ci`.

**Q1. What is the cache key for a `RUN` layer?**

**A.** The parent layer plus the exact instruction text (and relevant ARG/ENV values). Docker does not look at what the command downloads.

**Q2. What is the cache key for a `COPY` layer?**

**A.** The parent layer, the instruction, and a checksum of the file contents and metadata of the sources (modification time is ignored).

**Q3. Why do later layers rebuild after one miss?**

**A.** Layers are chained: each layer's identity depends on its parent. A new parent means every child must be recomputed.

**Q4. How do you bypass the cache?**

**A.** `docker build --no-cache`, change an ARG used in the layer, or `--pull` to also refresh the base image.

**Q5. Why does CI rebuild everything each time?**

**A.** Ephemeral runners have an empty cache. Configure an external cache (`type=gha`, `type=registry`) in Buildx.

## [091. Optimizing Layer Cache](../../devops-notes/04-dockerfile/091-optimizing-layer-cache.md)

**Q. Tricky interview question**

You added `RUN --mount=type=cache,target=/root/.npm npm ci`. A colleague says "now the layer is always cached, we don't need to order COPY commands carefully". Is he right?

**A.** No. A cache **mount** is a separate mechanism from the **layer** cache. If the layer's inputs change (manifests, or any earlier layer), the `RUN` still executes; the cache mount only makes that execution faster by keeping npm's download cache (no re-download). Layer ordering still decides whether the command runs at all. Also, the cache mount contents live on the builder, so on ephemeral CI runners they are lost unless exported (the `type=gha` cache stores layers, not mount caches; mount caches need extra tooling). Use both techniques together.

**Q1. Layer cache vs cache mount?**

**A.** Layer cache reuses whole step results. A cache mount keeps a directory (like `~/.npm`) between builds so a re-executed step is faster. Mount contents are not in the image.

**Q2. How do you reuse cache on ephemeral CI runners?**

**A.** Buildx `--cache-from/--cache-to` with `type=gha`, `type=registry`, `type=local`, or `type=s3` (backends vary by version).

**Q3. What does `mode=max` do?**

**A.** Exports cache for all layers, including intermediate stages of multi-stage builds. The default `min` exports only the final image's layers.

**Q4. Why split a Dockerfile into stages for caching?**

**A.** Each stage's layers are cached independently, and BuildKit can skip stages the final target does not need and build independent stages in parallel.

**Q5. How do you debug why the cache missed?**

**A.** `docker build --progress=plain`, compare `COPY` inputs (use `.dockerignore`), check ARG values and the instruction text, and confirm the builder instance/cache backend are the same as before.

## [92. Image Size Optimization](../../devops-notes/04-dockerfile/092-image-size-optimization.md)

**Q. Tricky interview question**

You deleted `node_modules/.cache` with `RUN rm -rf` in a later line, but the image size did not shrink. Why?

**A.** Each Dockerfile instruction creates a read-only layer. `rm` in a new layer only adds a "whiteout" marker; the data still exists in the earlier layer and counts toward total size. The fix is to never create the data in a persistent layer: clean in the same `RUN`, use a multi-stage build, or use a BuildKit `--mount=type=cache`.

**Q1. How do you find which layer makes an image big?**

**A.** `docker history <image>` shows size per instruction; the tool `dive` gives an interactive view per layer.

**Q2. Why multi-stage builds shrink images?**

**A.** Compilers, devDependencies and source stay in the builder stage; only the final stage's layers are shipped, using `COPY --from=builder`.

**Q3. Alpine vs slim for size?**

**A.** Alpine is ~5 MB base, slim ~75 MB for Debian-slim, but alpine uses musl and can break native modules or Python wheels. Choose by compatibility first.

**Q4. Does `.dockerignore` affect image size?**

**A.** Yes. It shrinks the build context sent to the daemon and prevents `COPY . .` from adding junk like `.git` and `node_modules`; it also avoids leaking `.env`.

**Q5. Does squashing layers help?**

**A.** It can merge layers but also breaks layer sharing/cache between images. Multi-stage is the preferred approach.

## [93. Multi-Stage Build — Complete Guide](../../devops-notes/04-dockerfile/093-multi-stage-build-complete-guide.md)

**Q. Tricky interview question**

You have 5 stages but `docker build --target prod` takes the same time as before and `test` runs too. Why might that happen with the classic builder?

**A.** The legacy builder executed stages sequentially up to the target, including stages not required. BuildKit (default since Docker 23) builds a dependency graph, skips stages that `prod` does not depend on and builds independent stages in parallel. If `prod` does `COPY --from=test`, test becomes a dependency and will run. Check `DOCKER_BUILDKIT=1` and stage dependencies.

**Q1. What is the benefit of multi-stage?**

**A.** Smaller, safer images; one Dockerfile for build, test and run; no extra scripts.

**Q2. Can you copy from an external image?**

**A.** Yes: `COPY --from=nginx:alpine /etc/nginx/nginx.conf /tmp/` uses an image as a stage.

**Q3. What does `--target` do?**

**A.** It stops the build at the named stage and tags that stage as the image.

**Q4. Do stages share cache?**

**A.** Each instruction is cached by its content and parent layer; unchanged stages are reused on later builds. In CI use `cache-from/cache-to`.

**Q5. Is the builder stage's data inside the final image?**

**A.** No. Only layers of the final stage ship; the builder stays in the build cache on the builder host.

## [94. Multi-Stage Build for Node.js](../../devops-notes/04-dockerfile/094-multi-stage-build-for-nodejs.md)

**Q. Tricky interview question**

Your app works with `docker build` locally but in production the container exits with "Cannot find module 'typescript'" even though `typescript` is in package.json. What happened?

**A.** `typescript` was in `devDependencies`, and the runtime stage used `npm ci --omit=dev`. Something at runtime (for example `ts-node`, or a config file loader) needs it. Fix: precompile everything to JS and do not use ts-node at runtime, or move the truly required package to `dependencies`.

**Q1. Why `npm ci` and not `npm install`?**

**A.** `npm ci` installs exactly the lock file, fails if it mismatches, and is faster and deterministic.

**Q2. Why run as `USER node`?**

**A.** Least privilege: a compromised app cannot modify system files or bind low ports; the official node image already includes this user (uid 1000).

**Q3. Why use tini or `--init`?**

**A.** Node as PID 1 does not handle signals/zombie processes the way init does. tini (or `docker run --init`) fixes it.

**Q4. How do you speed up CI builds?**

**A.** Order layers by change frequency, use BuildKit cache mounts and `cache-from/cache-to type=gha` or a registry cache.

**Q5. How to handle private npm packages at build time?**

**A.** `RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci` and pass `--secret id=npmrc,src=$HOME/.npmrc`; never use `ARG` for tokens.

## [95. Multi-Stage Build for Python](../../devops-notes/04-dockerfile/095-multi-stage-build-for-python.md)

**Q. Tricky interview question**

You copy `/opt/venv` from builder to runtime. Everything works, but a different team uses `python:3.12-slim` in builder and `python:3.11-slim` in runtime and gets weird import errors. Why?

**A.** A venv contains a symlink to the builder's Python interpreter and compiled C extensions built for that ABI (e.g. `cpython-312`). Python minor versions differ, so the copied extensions and symlinks do not match. Builder and runtime must use the same Python minor version and the same OS family (use one `ARG PYTHON_VERSION` for both).

**Q1. Why use a venv in Docker if the container is isolated?**

**A.** A venv gives one self-contained folder (`/opt/venv`) that is easy to copy between stages. Alternative: `pip install --prefix=/install` and copy `/install`.

**Q2. Slim vs alpine for Python?**

**A.** Slim (Debian glibc) supports prebuilt manylinux wheels; alpine (musl) often compiles from source. Slim is the safer default.

**Q3. What does `--no-install-recommends` do?**

**A.** Skips optional recommended packages, keeping the layer smaller.

**Q4. Why `PYTHONDONTWRITEBYTECODE`?**

**A.** Avoids `.pyc` files in the image and prevents writes, useful with read-only root filesystems.

**Q5. Uvicorn or gunicorn?**

**A.** Uvicorn alone is fine behind an orchestrator running many replicas; gunicorn with `UvicornWorker` adds process management on a single VPS.

## [96. Multi-Stage Build for React](../../devops-notes/04-dockerfile/096-multi-stage-build-for-react.md)

**Q. Tricky interview question**

Your React image is rebuilt and deployed but users still see the old UI. Server and image are correct. Why?

**A.** `index.html` was cached by the browser or CDN (for example with long `Cache-Control`). Hashed JS/CSS files can be cached forever, but `index.html` must be `no-cache` so it points to new hashed bundles. Set caching per location as above and invalidate the CDN.

**Q1. Why not run Node in production for React?**

**A.** The app is static; Nginx is faster, smaller and has fewer vulnerabilities.

**Q2. How do you handle different API URLs per environment?**

**A.** Build-time args per environment, an Nginx `/api` proxy, or a runtime `config.js` injected by an entrypoint script (envsubst).

**Q3. Why use nginx-unprivileged?**

**A.** It runs as non-root and listens on 8080, which fits read-only/hardened clusters.

**Q4. What is the final image size?**

**A.** Around 25-50 MB depending on assets.

**Q5. How to cache npm in CI?**

**A.** BuildKit cache mounts plus GitHub Actions cache (`type=gha`).

## [97. Distroless Images](../../devops-notes/04-dockerfile/097-distroless-images.md)

**Q. Tricky interview question**

A container is crash-looping. `docker exec -it c sh` returns "executable file not found". How do you debug a distroless container?

**A.** Read logs first (`docker logs`). Then run the `:debug` tag with `--entrypoint=sh`, or attach a sidecar/ephemeral debug container sharing namespaces (`kubectl debug --target`, or `docker run --pid=container:c --network=container:c busybox`). Never add a shell to production just for debugging.

**Q1. What is in a distroless image?**

**A.** App runtime, glibc, CA certs, tzdata, `/etc/passwd`; no shell or package manager.

**Q2. Distroless vs alpine?**

**A.** Alpine has busybox and apk (shell access) and uses musl. Distroless uses glibc, has no shell, so smaller attack surface but harder debugging.

**Q3. Why exec form is mandatory?**

**A.** Shell form wraps the command in `/bin/sh -c`, which does not exist.

**Q4. What is the `:nonroot` tag?**

**A.** Variant running as uid 65532 so no `USER` instruction is needed.

**Q5. How do you pin distroless safely?**

**A.** Use a digest (`image@sha256:...`), covered in topic 104, and update it via Dependabot/Renovate.

## [98. Alpine vs Debian vs Ubuntu](../../devops-notes/04-dockerfile/098-alpine-vs-debian-vs-ubuntu.md)

**Q. Tricky interview question**

`python:3.12-alpine` is 50 MB but your final image is bigger and builds take 8 minutes compared to `python:3.12-slim`. Why?

**A.** Many PyPI packages ship manylinux (glibc) wheels, which do not install on musl. On alpine pip compiles from source, requiring gcc, headers and leaving build leftovers. Slim installs prebuilt wheels in seconds. The base is smaller, but the whole image is not.

**Q1. Main technical difference between Alpine and Debian?**

**A.** libc (musl vs glibc), package manager (apk vs apt) and size. Busybox utilities in Alpine behave slightly differently from GNU ones.

**Q2. Does the container's base need to match the host OS?**

**A.** No. Containers share the host kernel; only userspace comes from the image.

**Q3. Which has better security?**

**A.** Alpine has a smaller surface; Debian/Ubuntu have bigger security teams and longer support. Both are safe if patched; scan either way.

**Q4. What is `-slim`?**

**A.** Debian with documentation and many optional packages removed.

**Q5. What is `scratch`?**

**A.** An empty image, used for fully static binaries (Go).

## [99. Non-Root User in Docker](../../devops-notes/04-dockerfile/099-non-root-user-in-docker.md)

**Q. Tricky interview question**

Your non-root container fails: "listen EACCES: permission denied 0.0.0.0:80". What do you do?

**A.** Ports below 1024 are privileged. Options: listen on 8080/3000 and map `-p 80:8080` (or let Nginx on the host do 80/443); or, less preferred, add `--cap-add=NET_BIND_SERVICE` / set `net.ipv4.ip_unprivileged_port_start=0`. Choosing a high port is the best answer.

**Q1. Is container root the same as host root?**

**A.** Same uid 0 on the same kernel, but constrained by namespaces, capabilities and seccomp. A breakout makes it real root, unless user namespace remapping is enabled.

**Q2. How can you run non-root without editing the Dockerfile?**

**A.** `docker run --user 10001:10001` or `user:` in compose.

**Q3. What does `no-new-privileges` do?**

**A.** Stops processes from gaining more privileges via setuid binaries or file capabilities.

**Q4. What is rootless Docker?**

**A.** The Docker daemon itself runs as a non-root user (user namespaces), so even a daemon breakout is not host root.

**Q5. How to check an image's user?**

**A.** `docker inspect --format '{{.Config.User}}' img`; empty means root.

## [100. Read-Only Filesystem](../../devops-notes/04-dockerfile/100-read-only-filesystem.md)

**Q. Tricky interview question**

With `--read-only`, can a process still write inside the container? Where?

**A.** Yes, to anything mounted writable: `--tmpfs` paths, named volumes, bind mounts (without `:ro`). Also Docker itself manages `/etc/hosts`, `/etc/resolv.conf` and `/etc/hostname` as bind mounts which remain writable-ish for the runtime. Read-only applies to the image layer/root fs only, not to these explicit mounts. Hence you design the writable surface deliberately.

**Q1. What does `--read-only` change?**

**A.** The container's root filesystem is mounted read-only; writes fail with EROFS.

**Q2. tmpfs vs volume?**

**A.** tmpfs lives in RAM and disappears on stop (temp data); a volume persists on disk.

**Q3. How to find which paths an app writes?**

**A.** `docker diff <container>` on a normal run, `strace`, or read the EROFS errors.

**Q4. Why `noexec` on tmpfs?**

**A.** It stops attackers from running binaries they download into `/tmp`.

**Q5. Does read-only protect against all attacks?**

**A.** No. Memory-only attacks, data theft and attacks via writable volumes remain; it is one layer of defense in depth.
