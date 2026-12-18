# Docker Volumes Q&A

## Important scenario Q&A

**Q. Data disappears after a Compose redeploy. What do you inspect?**

**A.** Compare mount path and backing volume identity. Check whether the new project created a different volume and rehearse a fixture restore.

## [151. Volumes — Complete Guide](../../devops-notes/07-docker-volumes/151-volumes-complete-guide.md)

**Q. Tricky interview question**

You mounted a new empty named volume at `/usr/share/nginx/html` and the site shows 403. Another time, you bind-mounted an empty host folder at the same path and got the same result. Why do named volumes sometimes "just work"?

**A.** When an empty named volume is first mounted at a path that already has content in the image, Docker copies the image's files into the volume (seeding), so Nginx still finds its files. Bind mounts do not seed: the empty host directory hides the image's files, so there is nothing to serve (403/404). Seeding happens only on the first mount of an empty volume; after that, the volume's content wins even if the image changes, a classic cause of "my new image doesn't show new files".

**Q1. Where are volumes stored?**

**A.** `/var/lib/docker/volumes/<name>/_data` on Linux. On Docker Desktop it is inside the Linux VM.

**Q2. Volume vs bind mount in one line?**

**A.** Volume is managed by Docker (portable, safer, backup-friendly); bind mount maps a specific host path (good for dev, config files).

**Q3. What does `-v` vs `--mount` differ in?**

**A.** Same result, but `--mount` is explicit (`type=,source=,target=`) and fails if the host path does not exist; `-v` auto-creates a missing host directory as root.

**Q4. Do volumes work across hosts?**

**A.** Local volumes do not. Use a network/volume driver (NFS, EFS, cloud plugin) or shared storage; databases should replicate instead.

**Q5. How do you see which containers use a volume?**

**A.** `docker ps -a --filter volume=pgdata`.

## [152. Bind Mounts vs Volumes](../../devops-notes/07-docker-volumes/152-bind-mounts-vs-volumes.md)

**Q. Tricky interview question**

Your Node.js container works with the code baked into the image. In dev you add `-v $(pwd):/app` and the app crashes with "Cannot find module 'express'". Why?

**A.** The bind mount covers `/app` entirely, hiding the `node_modules` that `npm ci` installed in the image, and replaces them with the host folder, which has no node_modules (or ones built for macOS). Fix: install dependencies on the host, or add an anonymous/named volume at `/app/node_modules` so the container's copy overlays the bind mount, or bind-mount only `./src`. Mount order matters: more specific mounts win over broader ones.

**Q1. Which is faster?**

**A.** On Linux both are native speed. On Docker Desktop (Mac/Windows) bind mounts cross a VM file-sharing layer and are much slower than volumes.

**Q2. Which is more secure?**

**A.** Volumes: isolated from host paths and managed by Docker. Bind mounts can expose sensitive host files and let a compromised container modify them unless `:ro`.

**Q3. Can a bind mount be created from a missing path?**

**A.** `-v` creates the missing host directory (as root). `--mount type=bind` returns an error. Prefer `--mount` to catch typos.

**Q4. Which one is portable between servers?**

**A.** Neither automatically. Volumes avoid host path assumptions; moving data still needs backup/restore or a network volume driver.

**Q5. How do you pre-populate data?**

**A.** Volume: seeded from the image on first use. Bind mount: host content is used as is, nothing is copied from the image.

## [153. tmpfs Mounts](../../devops-notes/07-docker-volumes/153-tmpfs-mounts.md)

**Q. Tricky interview question**

A container has `--memory 256m` and a tmpfs `/tmp` of `size=512m`. A process writes 400 MB to `/tmp`. What happens?

**A.** The tmpfs size limit (512m) is only a ceiling; the pages are charged to the container's memory cgroup. Since the cgroup limit is 256m, the kernel tries to reclaim or swap; tmpfs pages can be swapped if swap is enabled, otherwise the cgroup hits its limit and the OOM killer terminates a process in the container (often the main app), even though the tmpfs "had room". Set tmpfs size well below the memory limit and account for app memory on top.

**Q1. tmpfs vs volume vs bind mount?**

**A.** tmpfs: RAM only, gone on stop. Volume: Docker-managed disk, persistent. Bind: host path, persistent.

**Q2. Is tmpfs data safe from being written to disk?**

**A.** Mostly. It lives in RAM, but if the host has swap enabled, pages can be swapped out. Disable or encrypt swap for strict secret handling.

**Q3. Why add `noexec` and `nosuid`?**

**A.** They harden `/tmp` against attackers who drop and run a payload there, or abuse setuid binaries.

**Q4. Can containers share a tmpfs?**

**A.** No. A tmpfs mount is private to the container. For shared memory use `--ipc` options or a shared `/dev/shm`.

**Q5. What is `--shm-size`?**

**A.** It sets the size of `/dev/shm` (default 64 MB), which is itself a tmpfs. Chrome/Puppeteer and some databases need larger values.

## [154. Named Volumes](../../devops-notes/07-docker-volumes/154-named-volumes.md)

**Q. Tricky interview question**

You change the image from `postgres:15` to `postgres:16` and run `docker compose up -d`. The container exits immediately with "database files are incompatible with server". The volume is named and intact. What is the correct upgrade path?

**A.** A named volume keeps the old data files, and the new major version refuses to start on them because the on-disk format changed. Take a logical backup (`pg_dumpall` from the old container), start Postgres 16 with a NEW volume, restore the dump, test, then retire the old volume after a safe period. Alternatively use `pg_upgrade` with both binaries. Persistence does not mean compatibility, and you should always back up before changing the image of a stateful service.

**Q1. Named vs anonymous volume?**

**A.** Named has a chosen name and is meant to be reused; anonymous has a random hex ID, is created when you mount a path without a name (`-v /data`) and is easy to lose track of.

**Q2. What does `docker compose down` do to named volumes?**

**A.** Nothing; they are kept. `down -v` removes the named volumes declared in the compose file (not `external` ones).

**Q3. How do you reference a volume that already exists?**

**A.** Declare it under `volumes:` with `external: true` (and `name:` if the Docker name differs).

**Q4. How can two containers share a named volume safely?**

**A.** Mount it in both. Make one writer and others read-only (`:ro`) where possible, and avoid concurrent writes to the same files.

**Q5. How to copy data out of a named volume?**

**A.** Run a throwaway container mounting the volume plus a host folder and `tar`/`cp`, or `docker cp` from a container that mounts it.

## [155. Anonymous Volumes](../../devops-notes/07-docker-volumes/155-anonymous-volumes.md)

**Q. Tricky interview question**

Your dev container uses `-v ./src:/app/src` and `-v /app/node_modules`. You add a new dependency in `package.json`, rebuild the image, and restart, but the container still cannot import it. Why?

**A.** The anonymous volume at `/app/node_modules` was created from the OLD image and persists across container recreation (compose reuses it). Docker seeds a volume only when it is empty, so the new image's node_modules is hidden by the stale volume content. Fix: `docker compose down -v` (or `docker compose up --renew-anon-volumes` / `-V`) to recreate the anonymous volume, or use a named volume you deliberately delete. This is the number one source of "works after a clean build" confusion.

**Q1. What is the difference between `-v /data` and `-v data:/data`?**

**A.** The first has only a container path and makes an anonymous volume. The second has a name and creates or reuses a named volume.

**Q2. What does the `VOLUME` instruction do?**

**A.** It marks a path as holding external mutable data. At run time Docker mounts an anonymous volume there unless you provide your own mount. It also affects build: changes to that path after the instruction are lost.

**Q3. Are anonymous volumes deleted when the container is removed?**

**A.** Only with `docker rm -v`, `docker run --rm`, or `compose down -v`. Otherwise they remain dangling.

**Q4. How do you recognize them?**

**A.** 64-character hex names in `docker volume ls`; `docker inspect` of the container shows the volume name and destination.

**Q5. Are they bad?**

**A.** Not inherently. They suit scratch space and the node_modules overlay trick. They are bad for data you care about because identity and cleanup are unclear.

## [156. Volume Drivers](../../devops-notes/07-docker-volumes/156-volume-drivers.md)

**Q. Tricky interview question**

You defined an NFS-backed volume in Compose with `type: nfs`. After correcting a typo in `device:` and running `docker compose up -d` again, the container still tries the old path. Why?

**A.** Volume driver options are stored when the volume is created; Docker does not update an existing volume if the Compose file changes (Compose even warns that the volume exists with different options in newer versions). The old definition persists. You must stop the containers, remove the volume (`docker volume rm`, safe here because the data lives on the NFS server, not in Docker) and let Compose recreate it. This differs from images and services, which Compose does recreate on config change.

**Q1. What is the default volume driver?**

**A.** `local`, which stores data on the Docker host in `/var/lib/docker/volumes`.

**Q2. How can the `local` driver use network storage?**

**A.** Through `--opt type=nfs` (or `cifs`), `o=` mount options and `device=` pointing to the remote path; the host kernel does the actual mount.

**Q3. Volume driver vs storage driver?**

**A.** Storage driver (overlay2) manages image and container layers. Volume driver manages the lifecycle and location of volumes. They are unrelated.

**Q4. How do you manage Docker plugins?**

**A.** `docker plugin install | ls | enable | disable | rm | inspect`.

**Q5. What are the main risks of remote volume drivers?**

**A.** Latency, network partitions causing hangs (`hard` mounts block), single point of failure, security (credentials, NFS exports open to the network), and file locking differences.

## [157. docker volume Commands](../../devops-notes/07-docker-volumes/157-docker-volume-commands.md)

**Q. Tricky interview question**

You run `docker rm -f db` and then `docker volume prune`. Is the Postgres data lost?

**A.** Yes, if the volume is no longer referenced by any container, it is considered unused and prune deletes it. In Docker Engine 23+ `docker volume prune` only removes anonymous (unnamed) volumes by default and needs `--all` (`-a`) to also remove named ones; older versions removed all unused volumes. So the answer depends on version, which is why you must check `docker volume ls` first and keep backups. (Version-dependent: verify with `docker volume prune --help` on your host.)

**Q1. Which commands does `docker volume` have?**

**A.** `create`, `inspect`, `ls`, `prune`, `rm` (and `update` for cluster volumes in newer versions).

**Q2. How do you find where a volume lives on the host?**

**A.** `docker volume inspect NAME` and read `Mountpoint`, usually `/var/lib/docker/volumes/NAME/_data` on Linux.

**Q3. Does removing a container remove its volume?**

**A.** No, named volumes stay. Anonymous volumes also stay unless you use `docker rm -v` or `--rm` when running.

**Q4. What does a "dangling" volume mean?**

**A.** A volume not referenced by any container. `docker volume ls -f dangling=true` lists them.

**Q5. How do you list volumes used by one container?**

**A.** `docker inspect -f '{{ json .Mounts }}' CONTAINER`.

## [158. Data Persistence](../../devops-notes/07-docker-volumes/158-data-persistence.md)

**Q. Tricky interview question**

Your container restarts after a crash (`restart: always`). Did you lose the files it wrote to its filesystem?

**A.** No. A restart of the same container keeps its writable layer, so data survives `docker restart` and automatic restarts. Data is lost only when the container is removed (`docker rm`, `compose down`, recreate on image change, or `compose up` detecting a changed config). That is why "it worked after restart but vanished after deploy" is the typical symptom of missing persistence.

**Q1. Why are containers ephemeral?**

**A.** They are meant to be replaced, not repaired. Immutable image + external state makes deploys, scaling and rollback simple.

**Q2. Three ways to persist data?**

**A.** Named volumes (Docker-managed), bind mounts (host path), and external services (RDS, S3, EFS). tmpfs is the opposite: memory only.

**Q3. Where does the writable layer live?**

**A.** Under the storage driver directory, usually `/var/lib/docker/overlay2/<id>/diff`. It is deleted with the container.

**Q4. Is it OK to run a production database in Docker?**

**A.** For small setups on a VPS yes, with a named volume, backups and monitoring. For critical production, managed RDS or an operator-managed cluster is safer.

**Q5. How do you make an app horizontally scalable w.r.t. state?**

**A.** Make it stateless: sessions in Redis, files in S3, data in a shared DB. Then volumes are needed only for the stateful services.

## [159. Database Volumes](../../devops-notes/07-docker-volumes/159-database-volumes.md)

**Q. Tricky interview question**

You deleted the Postgres container and started a new one with the same compose file, but the app shows an empty database. The volume `pgdata` still exists. What happened?

**A.** Likely the Compose project name changed (different folder name or `-p`), so Compose created a new volume `newproj_pgdata` instead of reusing `oldproj_pgdata`. Check `docker volume ls`, then either set `name:` in the compose file or `COMPOSE_PROJECT_NAME`, or mount the old volume as `external: true`. Another cause: the mount path was wrong so data was in the container layer.

**Q1. Why use a named volume instead of a bind mount for DB data?**

**A.** Docker manages it, correct permissions are set by the image entrypoint, it is portable, faster on Docker Desktop, and easier to back up with a helper container.

**Q2. Do init scripts run on every start?**

**A.** No, only when the data directory is empty.

**Q3. How do you take a consistent backup?**

**A.** Logical: `pg_dump`/`mongodump` while running. Physical: stop the container then copy/snapshot the volume, or use `pg_basebackup`.

**Q4. Why healthchecks for DBs?**

**A.** `depends_on` alone waits for container start, not readiness; `service_healthy` waits until the DB really accepts connections.

**Q5. Why expose 5432 on 127.0.0.1 only?**

**A.** Publishing on all interfaces exposes the DB to the internet; bots scan 5432/27017 within minutes.

## [160. Sharing Volumes Between Containers](../../devops-notes/07-docker-volumes/160-sharing-volumes-between-containers.md)

**Q. Tricky interview question**

Your React build is copied into a named volume `web` at first deploy and Nginx serves it. After you ship a new image, users still see the old site. Why?

**A.** Docker initializes a named volume from the image path only when the volume is empty. On later deploys the volume already contains old files, so the new image content is hidden by the volume. Fixes: bake the build into the Nginx image (no volume), delete the volume on deploy, or copy files explicitly on container start.

**Q1. How do you share data between containers?**

**A.** Mount the same named volume (or bind-mount path) in each, or use `--volumes-from` / Compose `volumes:`.

**Q2. What does `--volumes-from` do?**

**A.** Mounts all volumes of another container at the same paths into the new one. Handy for backup helpers.

**Q3. Is concurrent writing safe?**

**A.** Not automatically. The kernel allows it but your app must handle locking; use a database for concurrent writes.

**Q4. Volume vs network for sharing data?**

**A.** Volume shares files on one host; network (HTTP/gRPC/queue) shares data across hosts and is better for services.

**Q5. How do you share across hosts?**

**A.** NFS/EFS volume driver options, S3 via SDK, or a distributed file system.

## [161. Volume Backup + Restore](../../devops-notes/07-docker-volumes/161-volume-backup-restore.md)

**Q. Tricky interview question**

You backed up a Postgres volume with `tar` while the DB was running. Restore works but Postgres reports "database system was not properly shut down" and sometimes corruption. Why?

**A.** A file-level copy of a running database captures files at different moments, so the data files and WAL may be inconsistent. Postgres tries crash recovery using WAL and may succeed, but there is no guarantee. Correct approaches: `pg_dump` (logical, consistent snapshot via MVCC), `pg_basebackup` (physical, consistent), stop the DB before tar, or take an atomic volume/EBS snapshot with `pg_backup_start`/`pg_backup_stop` (version names differ: older `pg_start_backup`).

**Q1. Is there a `docker volume backup` command?**

**A.** No (Docker Desktop has a Volumes Backup extension, but the CLI does not). Use a helper container with `tar`, or DB tools.

**Q2. Why mount the source volume read-only during backup?**

**A.** To guarantee the backup process cannot modify or delete production data.

**Q3. Logical vs physical backup?**

**A.** Logical (`pg_dump`) exports SQL/objects: portable across versions, slower to restore. Physical (files, `pg_basebackup`) copies disk files: fast, same major version only.

**Q4. What are RPO and RTO?**

**A.** RPO = how much data you can lose (time between backups). RTO = how long recovery may take.

**Q5. How to automate?**

**A.** cron or systemd timer on the host, or a scheduled container; ship to S3; alert via heartbeat if it did not run.

## [162. Volume Permissions](../../devops-notes/07-docker-volumes/162-volume-permissions.md)

**Q. Tricky interview question**

`ls -l` on the host shows files owned by "ubuntu", but inside the container they appear owned by "node". Is something wrong?

**A.** No. Names are looked up per environment from /etc/passwd, but the kernel stores only numeric IDs. Uid 1000 is "ubuntu" on the host and "node" in the Node image. Permissions match because the numbers match. The problem appears when numbers differ (999 vs 1000). Use `ls -ln` to compare.

**Q1. Why "permission denied" on a volume although I am root on the host?**

**A.** The process inside the container runs as a different uid (non-root), and the volume is owned by another uid. Root on host is not relevant.

**Q2. How do named volumes get their initial ownership?**

**A.** If the mount path exists in the image, Docker copies its contents and ownership into the empty named volume at first mount.

**Q3. What is userns-remap?**

**A.** A daemon setting that maps container uids to a high host range, so container root is unprivileged on the host. Volume ownership must match the mapped range.

**Q4. What do `:z` and `:Z` do?**

**A.** SELinux relabel flags for bind mounts: shared (`z`) or private (`Z`).

**Q5. How to run an init job to fix permissions?**

**A.** Use a one-shot root container (or an entrypoint script run as root then `gosu`/`su-exec` to drop to the app user).

## [163. Read-Only Volumes](../../devops-notes/07-docker-volumes/163-read-only-volumes.md)

**Q. Tricky interview question**

You mounted `/var/run/docker.sock:/var/run/docker.sock:ro` into a monitoring container. A teammate says it is safe because it is read-only. Is it?

**A.** No. Read-only affects file operations on the socket inode, but connecting to the socket and sending HTTP API requests still works, so the container can start privileged containers and own the host. Use a socket proxy that filters API calls, or avoid it.

**Q1. How do you make a mount read-only?**

**A.** `-v name:/path:ro`, or `--mount ...,readonly`, or Compose `read_only: true` in long syntax.

**Q2. Difference between `:ro` and `--read-only`?**

**A.** `:ro` applies to one mount. `--read-only` makes the container's whole root filesystem read-only (mounted volumes stay rw unless marked ro).

**Q3. What error appears on writes?**

**A.** "Read-only file system" (EROFS).

**Q4. Why read-only root filesystems in production?**

**A.** They block malware persistence, accidental writes, and force explicit declaration of writable paths.

**Q5. How to handle apps needing temp files?**

**A.** `tmpfs` mounts for `/tmp`, `/run`, caches.

## [164. Volume Pruning](../../devops-notes/07-docker-volumes/164-volume-pruning.md)

**Q. Tricky interview question**

**Q:** You ran `docker compose down` on production by mistake, then a teammate ran `docker volume prune -a -f` an hour later. The database is empty after `up`. What happened and how do you prevent it?

**A.** `down` removed the containers, so `pgdata` (a named volume) became "unused". `prune -a` removes unused named volumes, so the data was deleted. Prevention: never use `-a` on production, label critical volumes with `keep=true` and filter on it, keep automated backups (see note 161), restrict who has Docker access (docker group = root), and use `docker compose down` without `-v`. Recovery is only possible from a backup or EBS snapshot.

**Q1. What does `docker volume prune` do?**

**A.** It deletes volumes not used by any container. In Engine 23+ only anonymous volumes by default; `--all` includes named ones.

**Q2. Does prune delete a volume attached to a stopped container?**

**A.** No. Any container reference (running or stopped) protects the volume. Only after the container is removed does the volume become prunable.

**Q3. How can you protect some volumes from prune?**

**A.** Give them a label and use `--filter "label!=keep"`; also never pass `--all`; also keep backups.

**Q4. How is `docker volume rm` different from prune?**

**A.** `rm` deletes named volumes you pick and refuses if in use; prune bulk-deletes all unused ones.

**Q5. Is there a dry-run for prune?**

**A.** No. Use `docker volume ls -f dangling=true` to preview what is unused.

## [165. Best Practices for Volumes](../../devops-notes/07-docker-volumes/165-best-practices-for-volumes.md)

**Q. Tricky interview question**

**Q:** Your API container writes user uploads to `/app/uploads`. You scale to 3 replicas behind Nginx using a local named volume. Users report images randomly missing. Why, and how do you fix it?

**A.** Local named volumes are per-host (and per-container if mounted in each replica separately). Each replica writes to its own volume, so a file uploaded via replica A is invisible to replica B. Fix: store uploads in shared object storage (S3), or use a network filesystem (EFS/NFS) via a volume driver. Best practice is to keep app containers stateless and push state to S3/RDS.

**Q1. Named volume vs bind mount, which for production data?**

**A.** Named volume (managed by Docker, portable, easy backup). Bind mounts depend on host paths and permissions.

**Q2. Why mount configs as read-only?**

**A.** Least privilege. A compromised process cannot modify config or code.

**Q3. What does `read_only: true` plus `tmpfs` achieve?**

**A.** Immutable container filesystem; only listed paths are writable, which limits malware persistence.

**Q4. Should databases run in Docker volumes on production?**

**A.** Possible for small setups with backups; for critical data prefer managed services (RDS, Atlas) for replication and PITR.

**Q5. How do you handle volume permission errors?**

**A.** Match UID/GID of the container user with the volume owner, use `chown` in the Dockerfile, or `user:` in Compose.
