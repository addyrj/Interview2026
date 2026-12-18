# Docker Security Q&A

## Important scenario Q&A

**Q. A container needs writable temp files under a read-only filesystem. How can it run safely?**

**A.** Mount only a bounded writable scratch path and run as the required non-root identity. Smoke-test startup and verify other locations remain unwritable.

## [306. Docker Security — Complete Guide](../../security-notes/16-docker-security/306-docker-security-complete-guide.md)

**Q. What should you remember about Docker Security — Complete Guide?**

**A.** Container security spans image, process identity, runtime permissions and networking.

**Q. How would you verify the defense?**

**A.**

- Review the built digest and the permissions in its deployed workload.

## [307. Run as Non-Root User](../../security-notes/16-docker-security/307-run-as-non-root-user.md)

**Q. What should you remember about Run as Non-Root User?**

**A.** Run as a non-root user and deliberately set file ownership.

**Q. How would you verify the defense?**

**A.**

- Verify the intended user can write only to approved runtime paths.

## [308. Read-Only Filesystem](../../security-notes/16-docker-security/308-read-only-filesystem.md)

**Q. What should you remember about Read-Only Filesystem?**

**A.** A read-only root filesystem limits changes to the container image layer.

**Q. How would you verify the defense?**

**A.**

- Mount only required writable paths and run a startup smoke check.

## [309. Docker Image Security](../../security-notes/16-docker-security/309-docker-image-security.md)

**Q. What should you remember about Docker Image Security?**

**A.** Image security relies on trusted inputs, pinned artifacts, minimal contents and rebuilds.

**Q. How would you verify the defense?**

**A.**

- Inspect the exact digest and its scan results before deployment.

## [310. Base Image Selection](../../security-notes/16-docker-security/310-base-image-selection.md)

**Q. What should you remember about Base Image Selection?**

**A.** Select a maintained base with required runtime features and a clear update policy.

**Q. How would you verify the defense?**

**A.**

- Compare security update cadence and runtime compatibility.

## [311. Multi-Stage Build Security](../../security-notes/16-docker-security/311-multi-stage-build-security.md)

**Q. What should you remember about Multi-Stage Build Security?**

**A.** Multi-stage builds can omit tooling and build-time contents from runtime.

**Q. How would you verify the defense?**

**A.**

- Inspect the final image and ensure test assets and build credentials are absent.

## [312. Docker Secrets](../../security-notes/16-docker-security/312-docker-secrets.md)

**Q. What should you remember about Docker Secrets?**

**A.** Container secrets should reach the right workload through scoped runtime delivery.

**Q. How would you verify the defense?**

**A.**

- Check the secret is absent from layers and logs.

## [313. Environment Variables in Docker](../../security-notes/16-docker-security/313-environment-variables-in-docker.md)

**Q. What should you remember about Environment Variables in Docker?**

**A.** Environment variables are convenient but can be disclosed through diagnostic and process interfaces.

**Q. How would you verify the defense?**

**A.**

- Use an approved secret mechanism and test telemetry redaction.

## [314. Docker Network Security](../../security-notes/16-docker-security/314-docker-network-security.md)

**Q. What should you remember about Docker Network Security?**

**A.** Container network security controls exposed ports, peer access and egress.

**Q. How would you verify the defense?**

**A.**

- Verify the database is accessible to the app but not unnecessarily published.

## [315. Container Isolation](../../security-notes/16-docker-security/315-container-isolation.md)

**Q. What should you remember about Container Isolation?**

**A.** Containers share host resources and rely on multiple isolation controls.

**Q. How would you verify the defense?**

**A.**

- Review namespaces, user identity, mounts, privileges and network access to understand the boundary.

## [316. Docker Bench Security](../../security-notes/16-docker-security/316-docker-bench-security.md)

**Q. What should you remember about Docker Bench Security?**

**A.** A container baseline assessment reports configuration checks that need context.

**Q. How would you verify the defense?**

**A.**

- Review the assessment on a disposable host and record legitimate exceptions.

## [317. Image Scanning (Trivy)](../../security-notes/16-docker-security/317-image-scanning-trivy.md)

**Q. What should you remember about Image Scanning (Trivy)?**

**A.** Image scanners compare package inventories with advisories and need an update process.

**Q. How would you verify the defense?**

**A.**

- Scan the deployed digest and prioritize findings by applicability.

## [318. Docker Content Trust](../../security-notes/16-docker-security/318-docker-content-trust.md)

**Q. What should you remember about Docker Content Trust?**

**A.** A content-trust strategy verifies approved signatures for immutable image identities.

**Q. How would you verify the defense?**

**A.**

- Review the legacy trust mechanism alongside the deployment's maintained signing policy.

## [319. Resource Limits (CPU/Memory)](../../security-notes/16-docker-security/319-resource-limits-cpu-memory.md)

**Q. What should you remember about Resource Limits (CPU/Memory)?**

**A.** Set resource requests or limits appropriate to the runtime and monitor throttling and eviction.

**Q. How would you verify the defense?**

**A.**

- Load a fixture and confirm it cannot monopolize a host.

## [320. Privileged Mode — Why Dangerous](../../security-notes/16-docker-security/320-privileged-mode-why-dangerous.md)

**Q. What should you remember about Privileged Mode — Why Dangerous?**

**A.** Privileged containers receive broad host-facing authority.

**Q. How would you verify the defense?**

**A.**

- Verify the app runs with privileged mode disabled and minimal runtime access.

## [321. Capabilities in Docker](../../security-notes/16-docker-security/321-capabilities-in-docker.md)

**Q. What should you remember about Capabilities in Docker?**

**A.** Capabilities divide operating-system privileges. Drop unnecessary capabilities by default.

**Q. How would you verify the defense?**

**A.**

- Document and test any narrow capability added back.

## [322. Seccomp Profiles](../../security-notes/16-docker-security/322-seccomp-profiles.md)

**Q. What should you remember about Seccomp Profiles?**

**A.** Seccomp limits allowed system calls. Use maintained baselines and test workload compatibility.

**Q. How would you verify the defense?**

**A.**

- Review an expected denied operation on an isolated development workload.

## [323. AppArmor + SELinux](../../security-notes/16-docker-security/323-apparmor-selinux.md)

**Q. What should you remember about AppArmor + SELinux?**

**A.** AppArmor and SELinux apply additional mandatory access policies.

**Q. How would you verify the defense?**

**A.**

- Inspect the active policy and verify access to required files only.

## [324. Kubernetes Security Basics](../../security-notes/16-docker-security/324-kubernetes-security-basics.md)

**Q. What should you remember about Kubernetes Security Basics?**

**A.** Kubernetes needs admission, authorization, workload isolation and secret policy.

**Q. How would you verify the defense?**

**A.**

- Validate a restricted namespace using an authorized test workload.

## [325. K8s RBAC](../../security-notes/16-docker-security/325-k8s-rbac.md)

**Q. What should you remember about K8s RBAC?**

**A.** Kubernetes RBAC grants verbs on resource types at explicit scopes.

**Q. How would you verify the defense?**

**A.**

- Verify the workload identity can perform required actions only.

## [326. K8s Network Policies](../../security-notes/16-docker-security/326-k8s-network-policies.md)

**Q. What should you remember about K8s Network Policies?**

**A.** NetworkPolicies require supporting networking and explicit allowed traffic.

**Q. How would you verify the defense?**

**A.**

- Test an approved service connection and denied peer access in a sandbox namespace.

## [327. K8s Secrets Management](../../security-notes/16-docker-security/327-k8s-secrets-management.md)

**Q. What should you remember about K8s Secrets Management?**

**A.** Kubernetes Secrets still require encryption, access controls and careful delivery.

**Q. How would you verify the defense?**

**A.**

- Check that workload identities cannot list unrelated secrets.

## [328. K8s Pod Security](../../security-notes/16-docker-security/328-k8s-pod-security.md)

**Q. What should you remember about K8s Pod Security?**

**A.** Pod Security standards constrain workload settings such as host features and privilege.

**Q. How would you verify the defense?**

**A.**

- Test one compliant and one rejected fixture manifest.
