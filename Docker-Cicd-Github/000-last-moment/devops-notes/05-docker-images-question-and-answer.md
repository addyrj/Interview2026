# Docker Images Q&A

## Important scenario Q&A

**Q. Hosts run different code using the same image tag. Why?**

**A.** Tags can move. Compare resolved digests and platform manifests, then pin the approved immutable digest.

## [101. Docker Image Layers](../../devops-notes/05-docker-images/101-docker-image-layers.md)

**Q. Tricky interview question**

You change only a comment in `app.js`. Which layers are rebuilt, and why does `RUN npm ci` run again if `COPY . .` came before it?

**A.** Cache validity is checked top-down. `COPY . .` includes `app.js`, so its checksum changed, so this layer and every layer after it (including `npm ci`) are invalid. Layers before it remain cached. This is why `COPY package*.json` and install must come before `COPY . .`.

**Q1. Which instructions create layers?**

**A.** `RUN`, `COPY`, `ADD` create filesystem layers; `ENV`, `CMD`, `EXPOSE`, `WORKDIR`, `LABEL` only add metadata (empty layers in history).

**Q2. Are layers writable?**

**A.** Image layers are read-only; a container gets one thin writable layer on top, deleted with the container.

**Q3. How do layers get shared?**

**A.** By content-addressable IDs; images with the same base layer store it once and pull only missing ones.

**Q4. What invalidates the build cache?**

**A.** A changed instruction text, changed copied file contents (checksum) or a changed parent layer; later layers are then rebuilt.

**Q5. How many layers can an image have?**

**A.** Historically a 127 limit with some storage drivers; keep it low (tens), but it is rarely the real constraint now.

## [102. Union File System](../../devops-notes/05-docker-images/102-union-file-system.md)

**Q. Tricky interview question**

A 2 GB file exists in the image. In a running container you change 1 byte of it. How much extra disk is used and why does the first write feel slow?

**A.** With overlay2, copy-up works at file level, so the entire 2 GB file is copied to the upper layer before the write, so about 2 GB extra and a delay on the first write. Later writes go to the copy. That is why big mutable files (databases) must live in volumes.

**Q1. What is overlay2?**

**A.** The default Docker storage driver on modern Linux, built on the kernel's OverlayFS, merging lowerdir layers and an upperdir.

**Q2. What is copy-on-write?**

**A.** Data is shared until modified; at modification time it is copied to the writable layer first.

**Q3. What is a whiteout?**

**A.** A special marker in the upper layer that hides a file from lower layers, how deletions are represented.

**Q4. Why do volumes perform better than the container layer?**

**A.** They bypass the union filesystem and use the host filesystem directly.

**Q5. Is the data in the container layer persistent?**

**A.** No, it is deleted with the container (`docker rm`), though it survives stop/start.

## [103. Image Manifest](../../devops-notes/05-docker-images/103-image-manifest.md)

**Q. Tricky interview question**

`docker pull app:1.0` gives different image IDs on an M1 Mac and an x86 server, yet the tag is identical. Is something wrong?

**A.** No. The tag points to a manifest list; each client resolves its own platform's manifest, which has different layers and config, therefore different image IDs. The list's digest is the same for both, but the platform manifests differ.

**Q1. What is inside a manifest?**

**A.** Schema version, media type, config descriptor (digest, size) and an ordered layers array with digests and sizes.

**Q2. Manifest vs manifest list (index)?**

**A.** A manifest describes one platform's image; a list/index points to several manifests keyed by platform.

**Q3. Config blob vs manifest?**

**A.** Config holds runtime data (env, cmd, history, diff IDs, arch); the manifest points to the config and compressed layers.

**Q4. Docker v2 schema 2 vs OCI?**

**A.** Nearly identical formats; OCI is the open standard, Docker supports both media types.

**Q5. How does a registry verify content?**

**A.** Every blob/manifest is addressed by its sha256; clients recompute and compare.

## [104. Image Digest vs Tag](../../devops-notes/05-docker-images/104-image-digest-vs-tag.md)

**Q. Tricky interview question**

You pull `app@sha256:abc...` on an M1 Mac and an x86 server and it works on both. But you pinned the digest of the amd64 image only and the Mac fails. Why does pinning the "wrong" digest matter?

**A.** If the digest refers to the manifest list (index), each platform resolves the right child manifest; if it refers to a single-platform manifest (amd64), the Mac gets a wrong-architecture image or an error. Pin the index digest for multi-arch use, and the platform manifest digest only for a single known platform.

**Q1. Is a tag immutable?**

**A.** No, it can be re-pushed to point at another image unless the registry enforces immutable tags (ECR option).

**Q2. What is a digest?**

**A.** sha256 of the image manifest; any change to layers or config changes it.

**Q3. Can you use tag and digest together?**

**A.** Yes (`repo:tag@sha256:...`); Docker uses the digest and ignores the tag for resolution, while the tag stays as a human hint.

**Q4. How do you find the digest of what is running?**

**A.** `docker image inspect --format '{{index .RepoDigests 0}}'`, or `docker inspect <container>` image ID then repo digests.

**Q5. Why can a rebuild with identical source produce a different digest?**

**A.** Timestamps, package index changes, non-pinned dependencies; reproducible builds require pinned inputs and `SOURCE_DATE_EPOCH`.

## [105. Latest Tag — Why Dangerous](../../devops-notes/05-docker-images/105-latest-tag-why-dangerous.md)

**Q. Tricky interview question**

"You pushed a fixed image as `myapp:latest`, ran `docker compose up -d` on the server, but the old code still runs. Why?"

**A.** Compose does not re-pull an image that already exists locally under that tag (unless `pull_policy: always` or `docker compose pull`). The tag name is unchanged, so the local copy looks "current". The real fix is not a flag; it is to use a unique tag per build (SHA/semver) so a new tag forces a pull.

**Q1. Does `latest` mean the newest version?**

**A.** No. It is only the default tag when none is given. Maintainers may even leave it pointing at an old image.

**Q2. Why is `latest` bad for production?**

**A.** It is mutable, non-reproducible, hard to roll back, and servers can drift to different versions.

**Q3. What should you use instead?**

**A.** Semver tags (`1.4.2`), git SHA tags, or digests (`@sha256:...`) for deploys.

**Q4. Is pinning a tag enough for full immutability?**

**A.** Tags can still be re-pushed. Only the digest is truly immutable. Many teams use SHA tags plus a registry policy for tag immutability (for example ECR tag immutability).

**Q5. Is using `latest` ever fine?**

**A.** For local experiments, quick demos, or as a human-friendly alias pointing to a release that is also tagged properly.

## [106. Image Tagging Strategy](../../devops-notes/05-docker-images/106-image-tagging-strategy.md)

**Q. Tricky interview question**

"Production is `1.4.2`. A hotfix is pushed with the same tag `1.4.2` to fix a typo. Is that safe?"

**A.** No. Re-pushing a released tag breaks immutability: nodes that already pulled it keep the old bits, new nodes get the new bits, and audit logs mislead. Publish `1.4.3` (a new patch). Enable tag immutability where the registry supports it (AWS ECR does).

**Q1. Why tag with git SHA?**

**A.** It is unique per commit and links runtime to source code.

**Q2. Why also semver tags?**

**A.** Humans and release notes use them; `1.4` style floating tags let consumers follow patches.

**Q3. What is "build once, promote many"?**

**A.** Build a single image, test it, and move the same digest through environments, avoiding "works in staging, differs in prod".

**Q4. How to find which commit a running container uses?**

**A.** Check the tag, or OCI labels (`org.opencontainers.image.revision`) via `docker inspect`.

**Q5. Can one image have many tags?**

**A.** Yes. Tags are just pointers to one digest.

## [107. Semantic Versioning for Images](../../devops-notes/05-docker-images/107-semantic-versioning-for-images.md)

**Q. Tricky interview question**

"If you only change the base OS package versions (security patches) with no code change, what version bump is that?"

**A.** Usually PATCH (`2.5.2` to `2.5.3`), since the contract is unchanged. A runtime major change (Node 20 to 22) can break consumers, so treat as MINOR/MAJOR depending on risk. Many teams also rebuild the same version for CVEs; if so, document that the tag was re-pushed or add a build suffix like `2.5.2-r1` to preserve traceability.

**Q1. What do MAJOR, MINOR, PATCH mean?**

**A.** Breaking change, compatible feature, compatible fix.

**Q2. Why publish tags 2.5.2, 2.5 and 2?**

**A.** Consumers choose pinning level: exact, patches-only, or minor-updates.

**Q3. Are floating tags immutable?**

**A.** No. They move on each release, so avoid them for strict reproducibility.

**Q4. What is a pre-release tag?**

**A.** `2.6.0-rc.1`, used before the final release; never aliased to `2.6`.

**Q5. Does SemVer apply to apps without a public API?**

**A.** Still useful as a communication tool; the "API" is what operators depend on (env vars, ports, volumes).

## [108. Base Image Selection](../../devops-notes/05-docker-images/108-base-image-selection.md)

**Q. Tricky interview question**

"Your alpine-based Python image builds fine but `pip install` takes 10 minutes and compiles everything. Why, and what do you do?"

**A.** Many Python wheels are built for glibc (manylinux). Alpine uses musl, so pip falls back to compiling from source. Switch to `python:3.12-slim` (glibc) and wheels install in seconds. Alpine is smaller but not always faster or simpler.

**Q1. Difference between slim and alpine?**

**A.** Slim is trimmed Debian (glibc). Alpine is a different minimal distro (musl libc, apk).

**Q2. What is a distroless image?**

**A.** An image with only the app runtime and no shell or package manager; very small attack surface, harder to debug.

**Q3. What is `scratch`?**

**A.** An empty base; used for static binaries (Go, Rust).

**Q4. Why pin the OS codename (bookworm)?**

**A.** So an automatic Debian release change does not alter your base unexpectedly.

**Q5. How do you reduce CVEs in a base?**

**A.** Choose slim/distroless, rebuild often, scan with Trivy or Docker Scout, drop unneeded packages.

## [109. Official vs Community Images](../../devops-notes/05-docker-images/109-official-vs-community-images.md)

**Q. Tricky interview question**

"An official image is updated and your pinned tag `nginx:1.27-alpine` suddenly has a different digest. Is this a compromise?"

**A.** Not necessarily. Official image maintainers rebuild tags regularly to pick up OS and library security patches, so a minor-level tag is mutable. If you need bit-for-bit repeatability, pin the digest (`nginx@sha256:...`) and update it deliberately via Renovate/Dependabot.

**Q1. How do you recognise an official image?**

**A.** No username prefix (`nginx`), the "Docker Official Image" badge on Hub, and source in docker-library repos.

**Q2. What is a Verified Publisher?**

**A.** A commercial vendor verified by Docker (for example Bitnami was one, or Grafana Labs). Badge indicates identity, not a security guarantee.

**Q3. How to vet a community image?**

**A.** Check Dockerfile source, update frequency, scan it, run non-root without secrets, or rebuild it from source yourself.

**Q4. What is typosquatting?**

**A.** Malicious images with names close to popular ones, hoping for typing mistakes.

**Q5. Why mirror images to a private registry?**

**A.** Availability, rate limit avoidance, scanning control, and protection from upstream tag changes.

## [110. Building Images](../../devops-notes/05-docker-images/110-building-images.md)

**Q. Tricky interview question**

"You `COPY .env .` then `RUN rm .env` in the next line. Is the secret gone from the image?"

**A.** No. The file exists in the earlier layer, and anyone who pulls the image can extract it (`docker save` or `docker history` plus layer unpacking). Deleting in a later layer only hides it. Use `RUN --mount=type=secret` or pass secrets at runtime.

**Q1. What is an image layer?**

**A.** A read-only filesystem diff created by an instruction (RUN, COPY, ADD).

**Q2. Which instructions add layers?**

**A.** Mainly RUN, COPY, ADD. Others like ENV, CMD, EXPOSE only change metadata.

**Q3. Why order instructions from least to most frequently changing?**

**A.** Cache invalidation cascades downward, so stable steps go first.

**Q4. Image vs container?**

**A.** Image is the read-only template; container is a running instance with a writable layer on top.

**Q5. How do multi-stage builds help?**

**A.** They leave compilers and dev dependencies behind, shrinking the final image and attack surface.

## [111. docker build Command](../../devops-notes/05-docker-images/111-docker-build-command.md)

**Q. Tricky interview question**

"You edit the Dockerfile in `docker/Dockerfile.prod` and run `docker build -f docker/Dockerfile.prod -t app docker/`. `COPY package.json .` now fails. Why?"

**A.** The last argument is the build context, not the Dockerfile location. Context is now `docker/`, so `package.json` at repo root is outside it. Use context `.` with `-f docker/Dockerfile.prod`.

**Q1. What is the difference between `-f` and the PATH argument?**

**A.** `-f` picks the Dockerfile; PATH is the context of files available for COPY/ADD.

**Q2. What does `--target` do?**

**A.** Builds only up to the named stage in a multi-stage Dockerfile.

**Q3. `--no-cache` vs `--pull`?**

**A.** `--no-cache` ignores layer cache; `--pull` refreshes the base image, while still using cache for unchanged steps.

**Q4. How to build for another CPU architecture?**

**A.** `--platform linux/arm64` (needs QEMU/buildx for cross-building), or `docker buildx build --platform linux/amd64,linux/arm64`.

**Q5. What is `docker buildx build`?**

**A.** The BuildKit-based CLI plugin with extra features such as multi-platform, cache export and bake.

## [112. Build Context](../../devops-notes/05-docker-images/112-build-context.md)

**Q. Tricky interview question**

"Your `.dockerignore` lists `Dockerfile`. Will the build fail since the Dockerfile is excluded?"

**A.** No. The builder still reads the Dockerfile; `.dockerignore` only hides it from `COPY`/`ADD`. That is why ignoring `Dockerfile*` is safe and keeps it out of the image.

**Q1. What is the build context?**

**A.** The directory (or URL/tar) whose files are available to the build.

**Q2. Why is a big context bad?**

**A.** Slower uploads, cache churn, and higher risk of leaking secrets.

**Q3. Does `.dockerignore` use the same syntax as `.gitignore`?**

**A.** Similar (globs, `!` exceptions) but patterns are relative to the context root and follow Go filepath rules, with `**` support.

**Q4. Can you COPY a file outside the context?**

**A.** No. Use a bigger context or extra named contexts.

**Q5. How does BuildKit help?**

**A.** It transfers only the files actually referenced, rather than the whole tar like the legacy builder.

## [113. Build Arguments](../../devops-notes/05-docker-images/113-build-arguments.md)

**Q. Tricky interview question**

"You build the React app once and deploy the same image to staging and prod, but `VITE_API_URL` is baked in. How do you handle it?"

**A.** Build args are fixed at build time, so one image cannot serve both unless you build per environment (breaking "build once"). Options: (1) use a relative URL (`/api`) and let Nginx proxy per environment; (2) generate a `config.js` at container start from environment variables (an entrypoint script using `envsubst`) so the same image is configurable at runtime.

**Q1. ARG vs ENV?**

**A.** ARG exists at build time only; ENV persists into the container runtime and image config.

**Q2. Are build args secure?**

**A.** No, they are in `docker history` and image metadata.

**Q3. How to give a secret during build?**

**A.** BuildKit `--secret` plus `RUN --mount=type=secret`.

**Q4. Where can ARG be declared before FROM?**

**A.** Global scope, only for use in FROM lines; redeclare inside a stage to use it there.

**Q5. Does changing an ARG invalidate cache?**

**A.** Yes, from the first instruction that uses it.

## [114. Docker BuildKit](../../devops-notes/05-docker-images/114-docker-buildkit.md)

**Q. Tricky interview question**

"Two stages in your Dockerfile are not needed by the final target. Does the legacy builder or BuildKit run them?"

**A.** The legacy builder executes every stage from top to bottom, wasting time. BuildKit builds only the stages the requested target depends on, and runs independent ones concurrently.

**Q1. What is BuildKit?**

**A.** Docker's modern, concurrent, cache-efficient build backend (default since Docker 23.0).

**Q2. Name three BuildKit features.**

**A.** Parallel stages, cache mounts, secret mounts (also SSH mounts, multi-platform, cache export).

**Q3. `docker build` vs `docker buildx build`?**

**A.** With BuildKit default they are close; buildx exposes extra options (`--platform`, `--cache-to`, other drivers).

**Q4. How to enable BuildKit on old Docker?**

**A.** `DOCKER_BUILDKIT=1` or set `"features": {"buildkit": true}` in daemon.json.

**Q5. Where is a secret mount stored?**

**A.** In a tmpfs-like mount only for that RUN; never in a layer.

## [115. BuildKit Cache](../../devops-notes/05-docker-images/115-buildkit-cache.md)

**Q. Tricky interview question**

"You use a cache mount for `node_modules` itself (`target=/app/node_modules`) and your final image has an empty `node_modules`. Why?"

**A.** Cache mount contents are not committed into the layer; they exist only during that RUN. The cache mount is for download caches (`~/.npm`), while real install output must go to a normal path (the default `node_modules` created by `npm ci`).

**Q1. What invalidates a layer's cache?**

**A.** A changed instruction, changed copied file contents, changed ARG/ENV used, or a changed parent layer.

**Q2. Layer cache vs cache mount?**

**A.** Layer cache skips a whole step. Cache mount speeds up a step that still runs, by keeping tool caches.

**Q3. Is a cache mount part of the image?**

**A.** No.

**Q4. What does `sharing=locked` do?**

**A.** Only one build at a time can use the mount, preventing concurrent corruption.

**Q5. Why does cache not persist on GitHub-hosted runners?**

**A.** The VM is destroyed after each job; export/import cache using `cache-to`/`cache-from`.

## [116. Remote Build Cache](../../devops-notes/05-docker-images/116-remote-build-cache.md)

**Q. Tricky interview question**

"You enabled `cache-from type=gha` but every build still reruns `npm ci`. The Dockerfile is the same. What could be wrong?"

**A.** Likely causes: (1) no `cache-to` was configured, so nothing was ever saved; (2) `mode=min` excluded the intermediate stage; (3) an early layer changes each time (`ARG BUILD_DATE`, `COPY . .` before `npm ci`); (4) different `scope` values between jobs; (5) the cache was evicted because the repo exceeded its cache limit. Check logs with `--progress=plain` for `importing cache manifest`.

**Q1. Why is remote cache needed in CI?**

**A.** Runners are ephemeral, so local cache disappears.

**Q2. Name cache backends.**

**A.** inline, registry, local, gha, s3, azblob.

**Q3. `inline` vs `registry` cache?**

**A.** Inline embeds cache info into the image itself (min mode only); registry stores it as a separate artifact and supports `mode=max`.

**Q4. Is remote cache safe?**

**A.** Treat it as trusted input; restrict write access and exclude secrets.

**Q5. Does it speed up the first build?**

**A.** No; only later builds benefit.

## [117. docker image prune](../../devops-notes/05-docker-images/117-docker-image-prune.md)

**Q. Tricky interview question**

"You ran `docker image prune -a` while a container was stopped (not removed). Was its image deleted?"

**A.** No. `-a` removes images not referenced by any container; a stopped container still references its image, so the image is kept. If the container had been removed first, the image would be deleted. That is why `docker container prune` before `image prune -a` frees more space.

**Q1. What is a dangling image?**

**A.** An untagged image (`<none>:<none>`), typically left when a tag moves to a newer build.

**Q2. `image prune` vs `system prune`?**

**A.** `image prune` removes images only; `system prune` removes stopped containers, unused networks, dangling images and build cache (add `-a` for all unused images, `--volumes` for volumes).

**Q3. How to limit by age?**

**A.** `--filter "until=168h"`.

**Q4. Does prune remove images used by running containers?**

**A.** Never.

**Q5. How to prevent filling the disk?**

**A.** Scheduled prune, log rotation (`max-size`), monitoring disk alerts, and small images.

## [118. Dangling Images](../../devops-notes/05-docker-images/118-dangling-images.md)

**Q. Tricky interview question**

You run `docker image prune -f` and it frees nothing, yet `docker system df` says 12 GB reclaimable. Why?

**A.** The space is in images that still have tags (old `api:v1`, `api:v2`) but are not used by any container. `prune` without `-a` only deletes dangling (untagged) images. Use `docker image prune -a --filter "until=168h"`. Another source is build cache (`docker builder prune`). Also note an untagged image that is a parent layer of a tagged image is NOT shown as dangling and is not removable.

**Q1. What is a dangling image?**

**A.** An image with no repository name and tag (`<none>:<none>`), usually left when a new build re-used the tag. It is no longer referenced by name.

**Q2. Difference between dangling and unused images?**

**A.** Dangling = no tag. Unused = no container references it (it may be tagged). `prune` removes dangling; `prune -a` removes all unused.

**Q3. Can a running container use a dangling image?**

**A.** Yes. If you rebuilt the tag while the container ran, the container keeps using the old image, which is now `<none>`. Docker will refuse to remove it while the container exists.

**Q4. How do you list and remove dangling images safely?**

**A.** `docker images -f dangling=true` to look, then `docker image prune -f`. In scripts prefer filters like `until=168h`.

**Q5. How to avoid creating dangling images at all?**

**A.** Tag every build uniquely (git SHA or semver) instead of re-pushing `latest`, and use CI runners that are thrown away after each job so nothing accumulates.

## [119. Image Scanning (Trivy)](../../devops-notes/05-docker-images/119-image-scanning-trivy.md)

**Q. Tricky interview question**

Trivy shows 0 vulnerabilities today for your image but a pen tester finds a known CVE a week later, with no code change. How?

**A.** Scan results depend on the vulnerability DB at the scan time. A CVE published after your scan was not known then. Also an old DB cache (offline runner) or `--ignore-unfixed` can hide issues. Therefore rescan stored images on a schedule, update DB, and rebuild images regularly. Trivy also cannot detect zero-days or logic bugs in your own code.

**Q1. What does Trivy scan?**

**A.** Container images, filesystems, git repos, IaC/Dockerfile misconfigs, secrets, licenses and SBOMs.

**Q2. How do you make the pipeline fail on critical issues?**

**A.** `--exit-code 1 --severity CRITICAL,HIGH`. The default exit code is 0 even when issues exist.

**Q3. Why `--ignore-unfixed`?**

**A.** It hides CVEs with no available patch so the team only handles actionable items.

**Q4. Trivy vs Docker Scout vs ECR scanning?**

**A.** All compare packages with CVE data. Trivy is open source and works anywhere; Scout is integrated with Docker Hub/Desktop; ECR scans in the registry. Many teams use Trivy in CI plus registry scanning.

**Q5. What is the best way to reduce findings?**

**A.** Smaller base images (alpine, slim, distroless), multi-stage builds, and updating dependencies.

## [120. Docker Scout](../../devops-notes/05-docker-images/120-docker-scout.md)

**Q. Tricky interview question**

Scout says your image has a CRITICAL CVE in a package that your app never calls. Do you still fix it?

**A.** Usually yes, because exploitability changes (new code, other containers in the same image) and compliance tools count it. But prioritise by reachability: if no fix exists, record a VEX statement or documented exception with expiry; if a fix exists (often just a base image bump), apply it. Scout's recommendation view shows the cheapest fix first.

**Q1. What does Docker Scout do beyond listing CVEs?**

**A.** It recommends base image updates, compares images, tracks policies and supports SBOM/provenance data.

**Q2. How do you see the CVEs of an image that is not pushed yet?**

**A.** `docker scout cves local://myorg/api:dev` reads the local image store.

**Q3. How is Scout different from Trivy?**

**A.** Trivy is a standalone open source scanner usable anywhere. Scout is a Docker service integrated with Hub/Desktop that adds recommendations and policy tracking, with plan-based limits.

**Q4. What does `docker scout compare` help with?**

**A.** It shows the diff between two images (packages added, CVEs fixed or introduced), useful in pull request reviews.

**Q5. Why use `provenance` and `sbom` flags when building?**

**A.** They attach attestations describing how and from what the image was built, which Scout and other tools can read to give better results.

## [121. SBOM — Software Bill of Materials](../../devops-notes/05-docker-images/121-sbom-software-bill-of-materials.md)

**Q. Tricky interview question**

Your SBOM lists `lodash 4.17.20`, but a scanner says the running container has `4.17.21`. Which is right?

**A.** Check how both were produced. The SBOM may have been generated from an older commit, from source instead of the final image, or before an `npm install` changed the lock file. The truth is what the running image digest contains, so regenerate the SBOM from that digest (`syft myorg/api@sha256:...`). This is why SBOMs must be tied to the image digest, not just to a tag.

**Q1. What is an SBOM and why do we need it?**

**A.** A complete inventory of components in software. It speeds up vulnerability response, license checks and compliance.

**Q2. SPDX vs CycloneDX?**

**A.** Both are standard formats. SPDX (Linux Foundation) started with licensing; CycloneDX (OWASP) started with security use cases. Most tools support both.

**Q3. How do you create an SBOM for a Docker image?**

**A.** `syft image -o cyclonedx-json`, `trivy image --format cyclonedx`, or `docker buildx build --sbom=true`.

**Q4. What is the difference between SBOM and provenance?**

**A.** SBOM says WHAT is inside. Provenance says HOW, WHERE and FROM WHAT SOURCE it was built.

**Q5. Where would you store SBOMs?**

**A.** As registry attestations tied to the image digest, plus as CI artifacts or in object storage (S3) organised by release.

## [122. Image Signing](../../devops-notes/05-docker-images/122-image-signing.md)

**Q. Tricky interview question**

An attacker overwrites tag `api:1.0.0` in your registry with a malicious image. Your pipeline had signed `api:1.0.0`. Does verification catch it?

**A.** If you verify by TAG, cosign resolves the tag to the new digest, finds no signature for that digest, and fails: good. But if you deployed by tag without verifying, nothing stops it. Best practice is to record the digest at build time, sign that digest, and deploy by `@sha256:` so the thing you verified is exactly the thing you run.

**Q1. Why sign images?**

**A.** To prove origin and integrity, protecting against tag overwrites, compromised registries and supply chain attacks.

**Q2. What is keyless signing?**

**A.** Cosign gets a short-lived certificate for the CI identity (via OIDC) from Fulcio and records the event in the Rekor log, so no long-lived private key exists.

**Q3. Where is the signature stored?**

**A.** In the same OCI registry as an extra artifact linked to the image digest.

**Q4. Cosign vs Docker Content Trust?**

**A.** DCT (Notary v1) is the older Docker-specific system; Cosign (Sigstore) is the modern OCI-native standard with keyless support.

**Q5. How do you enforce signatures on Kubernetes?**

**A.** Use admission policies (Kyverno verifyImages, Sigstore policy-controller, Ratify) that reject unsigned pods.

## [123. Docker Content Trust](../../devops-notes/05-docker-images/123-docker-content-trust.md)

**Q. Tricky interview question**

You enabled `DOCKER_CONTENT_TRUST=1` on the server, but `docker run myorg/api:1.0.0` still started an unsigned image. Why?

**A.** The image was already on the host from before DCT, and local images are not re-checked. Also `docker run` by digest (`@sha256:`) is allowed because the digest itself pins content, and DCT is a client-side environment setting, so a different user or shell without the variable bypasses it. Make the setting part of the deploy script and remove stale local images.

**Q1. What does DCT do?**

**A.** Signs images on push and verifies signatures on pull, using Notary and TUF metadata.

**Q2. How do you enable it?**

**A.** `export DOCKER_CONTENT_TRUST=1` on the client. The environment variable is the standard way.

**Q3. Which keys exist in DCT?**

**A.** Root (offline, identity), repository/targets (signs tags), snapshot and timestamp (freshness, often managed by the server).

**Q4. DCT vs Cosign?**

**A.** DCT is Docker-specific (Notary v1) and needs a Notary server. Cosign is OCI-native, works with any registry and supports keyless signing; it is the modern choice.

**Q5. What happens if a tag has no trust data under DCT?**

**A.** `docker pull` and `docker run` fail with "No valid trust data".

## [124. OCI Image Spec](../../devops-notes/05-docker-images/124-oci-image-spec.md)

**Q. Tricky interview question**

Two image tags have different names but the same digest. Does the registry store the data twice?

**A.** No. Blobs and manifests are content-addressed: identical bytes have an identical digest and are stored once. Tags are just pointers. This also means two layers with the same content are shared between images, which is why pushing a rebuilt image often says "Layer already exists" and uploads only the changed layers.

**Q1. What are the OCI specs?**

**A.** Three: Image Spec (format), Runtime Spec (how to run a container, implemented by runc) and Distribution Spec (registry API).

**Q2. What does an image manifest contain?**

**A.** The mediaType, the config descriptor and an ordered list of layer descriptors, each with digest and size.

**Q3. What is an image index?**

**A.** A manifest list that maps platforms (os/arch) to platform-specific manifests, enabling one tag for multiple architectures.

**Q4. Is a Docker image the same as an OCI image?**

**A.** Docker's v2 schema 2 format is very close; modern Docker builds OCI-compatible images and registries accept both.

**Q5. Why use digests?**

**A.** Digests are immutable and verify content integrity; tags can be moved or overwritten.

## [125. Pushing to Docker Hub](../../devops-notes/05-docker-images/125-pushing-to-docker-hub.md)

**Q. Tricky interview question**

`docker push` says "denied: requested access to the resource is denied" although `docker login` succeeded. Why?

**A.** Common causes: (1) the image name has no or wrong namespace, so Docker tries `docker.io/library/api`; (2) the logged-in user is not a member of the org that owns the repo or the token has Read-only scope; (3) the repo does not exist and the plan blocks auto-creating private repos; (4) you logged in to a different registry than the image name points at. Fix by checking `docker images`, the full name and the token scope.

**Q1. What is the full name format of an image?**

**A.** `[registry-host/]namespace/repository:tag`. For Docker Hub the host `docker.io` is implied.

**Q2. Why use an access token?**

**A.** It can be scoped and revoked without changing the account password and is safe to store in CI.

**Q3. What happens if you push the same tag twice?**

**A.** The tag moves to the new image. The old image stays as an untagged manifest but is no longer reachable by that name.

**Q4. How do you avoid Hub rate limits?**

**A.** Log in before pulling, mirror/cache images (note 129), or store images in ECR/GHCR.

**Q5. How to push a multi-architecture image?**

**A.** `docker buildx build --platform linux/amd64,linux/arm64 --push -t myorg/api:1.0.0 .`

## [126. Pushing to GitHub Container Registry](../../devops-notes/05-docker-images/126-pushing-to-github-container-registry.md)

**Q. Tricky interview question**

The workflow pushes to GHCR fine on the first run, but the next run from a different repo in the same org gets "permission denied" for the same package. Why?

**A.** A package is tied to the repository that first created it (via the source label) or has explicit Actions access list. Another repo's `GITHUB_TOKEN` has no write rights on it. Fix: in the package settings, add the second repo under "Manage Actions access" with Write role, or push to a separate image name per repo.

**Q1. Why choose GHCR over Docker Hub?**

**A.** Integrated with GitHub permissions, uses `GITHUB_TOKEN`, no separate account, and generous limits for pulls in Actions.

**Q2. How does CI authenticate?**

**A.** `docker/login-action` with `username: ${{ github.actor }}`, `password: ${{ secrets.GITHUB_TOKEN }}` and `permissions: packages: write`.

**Q3. What is the default visibility of a new package?**

**A.** Private (unless inherited from a public repo via the source label); you can change it in package settings.

**Q4. How does a server pull a private package?**

**A.** `docker login ghcr.io` with a PAT that has `read:packages`.

**Q5. Why must names be lowercase?**

**A.** OCI/Docker repository names do not allow uppercase letters.

## [127. Pushing to AWS ECR](../../devops-notes/05-docker-images/127-pushing-to-aws-ecr.md)

**Q. Tricky interview question**

Your ECS service in a private subnet cannot pull its image from ECR, although the task role has full ECR permissions. What is missing?

**A.** Pulls use the TASK EXECUTION role (not the task role) and need network access. A private subnet without a NAT gateway needs VPC endpoints: `com.amazonaws.<region>.ecr.api`, `ecr.dkr`, and an S3 gateway endpoint (layers are stored in S3), plus CloudWatch Logs endpoint if used. Check the execution role and endpoints/security groups.

**Q1. How does Docker authenticate to ECR?**

**A.** `aws ecr get-login-password | docker login --username AWS --password-stdin <registry>`; the token expires in 12 hours.

**Q2. What is the registry URL format?**

**A.** `<account-id>.dkr.ecr.<region>.amazonaws.com/<repo>:<tag>`.

**Q3. How do you stop people overwriting a release tag?**

**A.** Set the repository tag mutability to IMMUTABLE.

**Q4. How do you control ECR cost?**

**A.** Lifecycle policies to expire untagged or old images, and avoid storing huge images.

**Q5. Why prefer OIDC for GitHub Actions to ECR?**

**A.** No long-lived AWS keys in GitHub; the role trust policy can limit by repo and branch; credentials are short-lived.

## [128. Private Registry Setup](../../devops-notes/05-docker-images/128-private-registry-setup.md)

**Q. Tricky interview question**

You deleted a tag with `curl -X DELETE` on your registry, but disk usage did not drop. Why, and what next?

**A.** The API delete removes only the manifest reference. The layer blobs stay on disk because other images might share them. Space returns only after you run `registry garbage-collect`. Also the registry must have `REGISTRY_STORAGE_DELETE_ENABLED=true`, otherwise the DELETE call returns 405. GC must run while no pushes happen, or a freshly pushed layer could be wrongly collected.

**Q1. What is the difference between a registry and a repository?**

**A.** A registry is the server (registry.example.com). A repository is a named collection of image versions inside it (node-api). A tag identifies one version inside the repository.

**Q2. Why does `docker push` to `192.168.1.10:5000` fail with "http: server gave HTTP response to HTTPS client"?**

**A.** Docker requires HTTPS for non-localhost registries. Fix by enabling TLS. As a last resort in a lab, add the host to `insecure-registries` in `/etc/docker/daemon.json` and restart Docker.

**Q3. How does authentication work?**

**A.** `docker login` sends credentials to the registry's `/v2/` endpoint. With htpasswd the registry checks basic auth; with token auth it redirects to a separate auth server that issues a JWT. Docker stores the result in `~/.docker/config.json` (use a credential helper to avoid plain base64).

**Q4. What alternatives exist to self-hosting?**

**A.** Docker Hub private repos, GHCR, AWS ECR, Google Artifact Registry, Harbor (self-hosted with UI, RBAC, scanning, replication).

**Q5. How do you move images between registries?**

**A.** `docker pull old/app:1`, `docker tag`, `docker push new/app:1`. For many images or multi-arch use `crane copy` or `skopeo copy`, which copy manifests without a Docker daemon.

## [129. Registry Mirror](../../devops-notes/05-docker-images/129-registry-mirror.md)

**Q. Tricky interview question**

Your mirror is configured, but a build still shows a 429 from Docker Hub. The mirror is healthy. How is that possible?

**A.** The mirror helps only for pulls that go through the Docker daemon with that config. Possible causes: (1) BuildKit/buildx builders running in a container (`docker-container` driver) ignore `daemon.json` and need their own `buildkitd.toml` mirror config; (2) the Dockerfile uses `FROM ghcr.io/...` or another registry; (3) the first pull of an uncached image still reaches Hub, and many parallel first pulls can burn the limit; (4) the manifest check (HEAD request) for mutable tags like `latest` still counts against some limits. Fix with pre-warming the cache and configuring the builder.

**Q1. Difference between a registry mirror and a private registry?**

**A.** A mirror is a read-through cache of an upstream (Docker Hub); clients still pull the original names like `node:20`. A private registry stores your own images under your own hostname and you must push to it.

**Q2. Does a mirror affect `docker push`?**

**A.** No. Pushes always go to the registry named in the image tag. A pull-through registry is read-only.

**Q3. What happens if the mirror is down?**

**A.** The daemon tries the next mirror, then falls back to Docker Hub. Pulls slow down but do not fail unless Hub is also unreachable.

**Q4. How do you keep the mirror cache from growing forever?**

**A.** Set `proxy.ttl`, enable delete, run `registry garbage-collect`, and monitor disk. Or use Harbor/Nexus with retention policies.

**Q5. Is a mirror a security risk?**

**A.** It can be: a compromised mirror could serve tampered layers. Digests protect you if you pin `image@sha256:...`, and content trust or signature verification adds more. Always use TLS and restrict who can write to the cache.

## [130. Image Pull Policy](../../devops-notes/05-docker-images/130-image-pull-policy.md)

**Q. Tricky interview question**

A pod uses `image: myapp:v2` with `imagePullPolicy: IfNotPresent`. You rebuild and push a fixed `myapp:v2` (same tag). After `kubectl rollout restart`, some pods run the fix and some do not. Why?

**A.** With `IfNotPresent`, each node reuses its cached `myapp:v2`. Nodes that had never pulled `v2` (or that evicted the old layers) downloaded the new image; nodes that already cached the old one kept it. Mutable tags plus `IfNotPresent` give non-deterministic rollouts. Fix: never reuse a tag; release `v3` or reference the image by digest. `Always` would also work but still allows two different digests to run during a rolling update.

**Q1. What is the Kubernetes default pull policy?**

**A.** If the tag is `:latest` or missing, `Always`. If another tag or a digest, `IfNotPresent`. (Admission controller `AlwaysPullImages` can force `Always` cluster-wide.)

**Q2. Does `Always` re-download the whole image every time?**

**A.** No. The runtime asks the registry for the manifest digest; if it equals the local one, no layers are downloaded. Only changed layers transfer.

**Q3. Why is `AlwaysPullImages` a security feature in multi-tenant clusters?**

**A.** With `IfNotPresent`, a pod without credentials can use a private image just because another tenant already pulled it to the node. `Always` forces each pod to prove access to the registry.

**Q4. What does Compose `pull_policy: build` do?**

**A.** Always builds the image from the `build:` section, never pulls it. Useful for locally built services.

**Q5. How do you guarantee the exact image bytes?**

**A.** Reference by digest (`repo@sha256:...`). A digest cannot change, so the pull policy then has no effect on content.
