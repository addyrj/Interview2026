# Fundamentals Q&A

## Important scenario Q&A

**Q. Staging and production build different binaries from the same commit. How do you prevent that?**

**A.** Build once from pinned inputs and promote one recorded artifact digest. Verify the deployed digest and track environment settings separately.

## [1. What is DevOps + Why It Matters](../../devops-notes/01-fundamentals/001-what-is-devops-why-it-matters.md)

**Q. Tricky interview question**

**"Our team deploys 10 times a day. Our manager says that proves we do DevOps. Do you agree?"**

**A.** Not by itself. Deployment frequency is only one metric. You also need low change failure rate, quick recovery time (MTTR) and short lead time (the four DORA metrics). A team can deploy 10 times a day and still break production 3 times a day, with 4-hour recoveries. DevOps is "fast AND stable", with shared ownership, tests, monitoring and blameless learning.

**Q1. What is DevOps in one sentence?**

**A.** A culture and set of practices that unite development and operations to deliver software faster, more reliably and with less manual work, using automation and fast feedback.

**Q2. Is DevOps a role, a tool or a culture?**

**A.** Mainly a culture. "DevOps engineer" is a common job title for people who build the pipelines and infrastructure, but DevOps itself is how the whole team works. Tools (GitHub Actions, Docker, Terraform) support it.

**Q3. What business benefits does DevOps give?**

**A.** Faster time to market, fewer production failures, quicker recovery, lower cost from automation, happier developers, and better security because checks run on every change.

**Q4. What are the DORA metrics?**

**A.** Deployment frequency, lead time for changes, change failure rate and time to restore service. They measure delivery speed and stability together.

**Q5. How would you start DevOps in a team that deploys manually via SSH?**

**A.** (1) Put everything in Git. (2) Add CI to run tests on every PR. (3) Containerize the app with Docker. (4) Script the deploy and run it from the pipeline. (5) Add health checks, logs and alerts. Do it one small step at a time and measure results.

## [2. DevOps vs Traditional Development](../../devops-notes/01-fundamentals/002-devops-vs-traditional-development.md)

**Q. Tricky interview question**

**"If DevOps releases so often, doesn't that increase risk compared to quarterly releases?"**

**A.** No, usually the opposite. Small changes are easier to test, review, and roll back, and the cause of a failure is obvious (one commit, not 300). Risk per release falls, and since releases are automated and rehearsed, they become routine instead of scary. The key is the safety net: automated tests, feature flags, canary/blue-green deploys and monitoring.

**Q1. Name three differences between traditional and DevOps delivery.**

**A.** Team structure (silos vs shared), release size/frequency (big/rare vs small/frequent), process (manual vs automated).

**Q2. How is DevOps different from Agile?**

**A.** Agile improves how teams plan and build software (sprints, user stories). DevOps extends the speed to deployment and operations with CI/CD, infrastructure automation and monitoring. They complement each other.

**Q3. Why does late bug detection cost more?**

**A.** The developer has forgotten the context, the bug may be buried under later changes, and it may already be in production hurting users. Early testing (shift left) keeps fixes cheap.

**Q4. What is environment drift and how does DevOps solve it?**

**A.** Drift is when dev, staging and production slowly differ in OS, packages or config. Containers (Docker) and Infrastructure as Code make every environment come from the same definition.

**Q5. When would you still choose a more traditional approach?**

**A.** For fixed-scope, safety-critical or heavily regulated systems (aviation firmware, medical devices) where changes need formal sign-off. Even then, you can automate tests and builds.

## [3. DevOps Culture + Principles](../../devops-notes/01-fundamentals/003-devops-culture-principles.md)

**Q. Tricky interview question**

**"A junior engineer deleted a production database table by mistake. What should the company do?"**

**A.** Do not punish; run a blameless post-mortem. The real question is why one person could delete production data without a guard. Fixes: least-privilege access (juniors have read-only prod), backups with tested restore, approval for destructive actions, staging for experiments. Punishing teaches people to hide mistakes. (Accountability still exists, but it is about improving the system and learning, not shaming.)

**Q1. What does CALMS stand for?**

**A.** Culture, Automation, Lean, Measurement, Sharing. It is a checklist for judging how DevOps-ready a team is.

**Q2. What is "you build it, you run it"?**

**A.** A principle (popularised by Amazon) where the development team owns the service in production, including on-call. It gives developers a direct incentive to build reliable software.

**Q3. What is a blameless post-mortem?**

**A.** A written review after an incident that records timeline, causes and actions, focusing on process and system gaps rather than individual fault, so people report problems honestly.

**Q4. What are the Three Ways of DevOps?**

**A.** From "The Phoenix Project": (1) Flow: speed work from Dev to Ops to customer, (2) Feedback: fast loops from production back, (3) Continual learning and experimentation.

**Q5. How do you measure whether DevOps culture is working?**

**A.** DORA metrics (deployment frequency, lead time, change failure rate, MTTR), plus team signals such as on-call load, post-mortem action completion and developer satisfaction.

## [4. DevOps Lifecycle](../../devops-notes/01-fundamentals/004-devops-lifecycle.md)

**Q. Tricky interview question**

**"Where does security fit in the DevOps lifecycle?"**

**A.** Everywhere, not as one phase at the end. Plan: threat modeling. Code: secret scanning, code review. Build: dependency and SAST checks. Test: DAST, container scan. Release: signed images. Deploy: least privilege, secrets manager. Operate: patching, WAF. Monitor: audit logs, alerts. This is DevSecOps (topic 10).

**Q1. List the DevOps lifecycle phases.**

**A.** Plan, Code, Build, Test, Release, Deploy, Operate, Monitor (sometimes Configure/Continuous Feedback), in a continuous loop.

**Q2. Why is the lifecycle shown as an infinity loop?**

**A.** Because monitoring and feedback from production feed the next Plan; delivery is never "done".

**Q3. What is the difference between Release and Deploy?**

**A.** Release prepares a versioned, approved artifact. Deploy puts it onto servers. You can deploy without releasing to users (feature flags) and release without new deploy (turning a flag on).

**Q4. Which phases are "CI" and which are "CD"?**

**A.** Code, Build, Test are CI. Release and Deploy are CD. Operate and Monitor keep the service healthy and feed back.

**Q5. Name one tool per phase for your stack.**

**A.** Plan: GitHub Issues; Code: Git; Build: Docker; Test: Jest/Pytest; Release: GHCR tags; Deploy: Docker Compose over SSH; Operate: Nginx + Terraform; Monitor: Prometheus/Grafana.

## [5. CI/CD — What + Why](../../devops-notes/01-fundamentals/005-cicd-what-and-why.md)

**Q. Tricky interview question**

**"Our CI is green but production broke after deploy. Doesn't that mean CI is useless?"**

**A.** No, it means CI tests missed that scenario. CI only proves what its tests check. Common gaps: differences between CI and production config, missing integration tests, database migrations, or env variables. Improve with staging that mirrors production, smoke tests after deploy, canary releases, and monitoring with automatic rollback. Add a regression test for that exact bug.

**Q1. What is CI?**

**A.** Developers merge to a shared branch frequently; each merge triggers an automated build and test run to catch integration problems early.

**Q2. What is CD?**

**A.** Continuous Delivery keeps every passing build ready to release (manual approval for production). Continuous Deployment goes one step further and releases automatically with no manual gate.

**Q3. What are the benefits of CI/CD?**

**A.** Faster feedback, fewer bugs reaching production, smaller safer releases, consistent deploys, less manual work and faster recovery.

**Q4. What is a pipeline artifact?**

**A.** The output of a build step (Docker image, zip, test report) that later stages use, built once and promoted.

**Q5. Name popular CI/CD tools.**

**A.** GitHub Actions, GitLab CI, Jenkins, CircleCI, Argo CD (CD for Kubernetes), AWS CodePipeline.

## [6. CI vs CD vs CD (Continuous Integration vs Delivery vs Deployment)](../../devops-notes/01-fundamentals/006-ci-vs-cd-vs-cd.md)

**Q. Tricky interview question**

**"Is it possible to practice Continuous Delivery without Continuous Deployment? And the reverse?"**

**A.** Delivery without Deployment: yes, that is the normal case (approval before prod). Deployment without Delivery: no, because Deployment includes everything in Delivery (always-releasable builds) and just removes the manual gate. Also, you can do "continuous delivery" while releasing to customers rarely, as the point is being able to release at any time.

**Q1. One-line difference between Delivery and Deployment?**

**A.** Delivery needs a manual approval before production; Deployment pushes to production automatically.

**Q2. Which needs more mature testing?**

**A.** Continuous Deployment, because no human catches mistakes before users do.

**Q3. How do feature flags help?**

**A.** You can deploy code that is switched off, then enable it for a few users, so deploy and release are separated and risk is lower.

**Q4. How do you get auto-rollback?**

**A.** Health checks plus a script or platform feature (ECS circuit breaker, Kubernetes rollout undo, Compose with previous tag) that reverts when checks fail.

**Q5. Where do approvals live in GitHub Actions?**

**A.** In Environments: add required reviewers and wait timers to an environment; jobs targeting it pause until approved.

## [7. DevOps Tools Overview](../../devops-notes/01-fundamentals/007-devops-tools-overview.md)

**Q. Tricky interview question**

**"Jenkins or GitHub Actions? Which would you pick and why?"**

**A.** It depends. For a team already on GitHub with simple pipelines, GitHub Actions: no server to maintain, huge marketplace, tight PR integration. Jenkins fits when you need full control, self-hosted runners at large scale, many legacy plugins or air-gapped networks, at the cost of maintaining the server, plugins and security patches. Good answer: state trade-offs, not a brand preference.

**Q1. Group DevOps tools by category.**

**A.** Version control, CI/CD, containers and orchestration, IaC and config management, cloud, proxy/web server, monitoring and logging, security.

**Q2. Terraform vs Ansible?**

**A.** Terraform provisions infrastructure (create EC2, VPC, RDS) declaratively with state. Ansible configures servers (install packages, copy files) agentlessly via SSH. They are often used together.

**Q3. Docker vs Kubernetes?**

**A.** Docker packages and runs containers on one host. Kubernetes orchestrates many containers across many nodes (scheduling, scaling, self-healing).

**Q4. What is the difference between Prometheus and Grafana?**

**A.** Prometheus collects and stores metrics and fires alerts; Grafana visualizes data from Prometheus and other sources as dashboards.

**Q5. Minimum toolchain for a small app on a VPS?**

**A.** Git/GitHub, GitHub Actions, Docker + Compose, Nginx + Let's Encrypt, a registry (GHCR), and a simple uptime and log monitor.

## [8. Infrastructure as Code (IaC)](../../devops-notes/01-fundamentals/008-infrastructure-as-code-iac.md)

**Q. Tricky interview question**

**"Someone changed a security group in the AWS console. What happens at your next `terraform apply`?"**

**A.** Terraform compares code and state to real infrastructure during plan; it detects the manual change (drift) and plans to revert it to what the code says. This may remove a rule someone added for urgent reasons, so teams alert on drift and forbid console edits. If the manual change is correct, update the code (or `terraform import` for new resources) instead.

**Q1. Declarative vs imperative IaC?**

**A.** Declarative (Terraform, CloudFormation) says what end state you want; the tool works out steps. Imperative (shell scripts) lists the steps. Declarative is easier to keep consistent.

**Q2. What is idempotency?**

**A.** Running the same operation many times gives the same result with no extra changes. Applying the same Terraform or Ansible code twice changes nothing the second time.

**Q3. What is Terraform state and why remote?**

**A.** State maps your code to real resources. Remote storage (S3 + locking) lets the team share it, prevents concurrent applies, and avoids losing it with a laptop.

**Q4. Terraform vs CloudFormation?**

**A.** Terraform is multi-cloud with HCL and a big provider ecosystem. CloudFormation is AWS-only, JSON/YAML, with no state file to manage (AWS holds it).

**Q5. What is configuration drift?**

**A.** Real infrastructure differing from its code because of manual edits. Detect it with plan and prevent it by banning manual changes.

## [9. Shift Left Testing](../../devops-notes/01-fundamentals/009-shift-left-testing.md)

**Q. Tricky interview question**

**"If we shift testing left, do we still need QA engineers?"**

**A.** Yes, but their role changes. Instead of manual testing at the end, QA helps design test strategy, builds automation frameworks, tests risky areas (exploratory testing, performance, accessibility) and coaches developers to write good tests. Developers own unit and integration tests; QA owns quality as a team goal. Shift left removes the late-stage bottleneck, not the quality expertise.

**Q1. What does "shift left" mean?**

**A.** Doing testing and security checks earlier in the lifecycle, so defects are found when they are cheapest to fix.

**Q2. Give examples of shift-left practices.**

**A.** Linting and type checks in the editor, pre-commit hooks, unit tests in CI, SAST and dependency scanning on PRs, TDD, infrastructure validation before apply.

**Q3. What is the test pyramid?**

**A.** Many fast unit tests at the base, fewer integration tests in the middle, few slow end-to-end tests at the top. It keeps feedback fast.

**Q4. What is "shift right"?**

**A.** Testing and learning in production: canary releases, feature flags, chaos testing, observability. It complements shift left.

**Q5. How do you stop secrets from reaching Git?**

**A.** Pre-commit secret scanning (gitleaks), CI scanning, GitHub push protection, and use secret managers so keys are never in code. If leaked, rotate the key immediately; deleting the commit is not enough.

## [10. DevSecOps Basics](../../devops-notes/01-fundamentals/010-devsecops-basics.md)

**Q. Tricky interview question**

**"Our pipeline scan found a critical CVE in a base image but no fixed version exists yet. Block the release?"**

**A.** Judge by exploitability, not just score. Check whether the vulnerable component is used or reachable (many CVEs are in unused packages), whether a mitigation exists (network policy, WAF rule, switching to a distroless/alpine image), and the business impact. Document a time-boxed exception with an owner and re-scan date. Blindly blocking all releases stops the business; blindly ignoring is unsafe. Use VEX statements or `.trivyignore` with expiry notes.

**Q1. What is DevSecOps?**

**A.** Integrating security practices and automated checks throughout the DevOps lifecycle, with shared responsibility.

**Q2. SAST vs DAST vs SCA?**

**A.** SAST scans source code without running it. DAST attacks a running app from outside. SCA (software composition analysis) checks third-party dependencies for known vulnerabilities.

**Q3. What is an SBOM?**

**A.** Software Bill of Materials: a list of all components and versions inside your software, used to quickly find affected services when a new CVE appears.

**Q4. How do you manage secrets in CI/CD?**

**A.** Use secret stores (GitHub Secrets, AWS Secrets Manager, Vault), restrict access per environment, prefer OIDC short-lived credentials, mask in logs, rotate regularly, and never commit them.

**Q5. What is the principle of least privilege?**

**A.** Give every user, service and pipeline only the permissions it needs. A deploy role should not be able to delete the database.

## [11. Site Reliability Engineering (SRE)](../../devops-notes/01-fundamentals/011-site-reliability-engineering-sre.md)

**Q. Tricky interview question**

**"Our service has been 100% available for 6 months. Is the SRE team doing a great job?"**

**A.** Not necessarily. A 100% record against a 99.9% SLO means the error budget was never used, so the team may be too cautious: releasing too slowly, over-investing in reliability users do not need, or the SLO is too loose to detect problems. SRE aims for hitting the target, not exceeding it by far. Use spare budget for faster releases, experiments or chaos testing. Also verify the SLIs really measure what users feel.

**Q1. SLI vs SLO vs SLA?**

**A.** SLI is the measurement (e.g., % successful requests). SLO is the internal target for that measurement (99.9%). SLA is a contract with customers with penalties if missed; it is usually looser than the SLO.

**Q2. What is an error budget?**

**A.** The allowed unreliability = 100% minus SLO. It turns reliability into a shared resource: spend it on releases, and slow down when it is gone.

**Q3. What is toil?**

**A.** Manual, repetitive, automatable work that scales linearly with service growth and has no lasting value (e.g., restarting a service by hand). SRE aims to keep it below about 50% of time.

**Q4. SRE vs DevOps?**

**A.** DevOps is a culture and set of practices. SRE is a concrete implementation with defined roles, SLOs, error budgets and on-call. They share goals: shared ownership, automation, measurement.

**Q5. What are the "four golden signals"?**

**A.** Latency, traffic, errors and saturation. Monitor these for any service.

## [12. Platform Engineering Basics](../../devops-notes/01-fundamentals/012-platform-engineering-basics.md)

**Q. Tricky interview question**

**"How is platform engineering different from a DevOps team? Isn't it just renamed ops?"**

**A.** A traditional "DevOps team" often becomes a service desk: developers file tickets, the team does the work. A platform team builds self-service products, so developers do the work themselves safely, with the platform team measuring adoption, onboarding time and developer satisfaction. Success is fewer tickets, not more. DevOps remains the culture; platform engineering is a way to scale it by reducing cognitive load.

**Q1. What is an Internal Developer Platform (IDP)?**

**A.** A set of tools, templates and APIs built by a platform team that lets developers self-serve infrastructure, deploys, environments and observability.

**Q2. What is a golden path?**

**A.** An opinionated, supported, pre-built way to do a common task (new service, deploy, database) which is secure and standard by default. Developers can deviate but lose support.

**Q3. Name tools used for platform engineering.**

**A.** Backstage (portal), Terraform/Crossplane (infrastructure), Argo CD (GitOps), reusable CI workflows, Helm templates, Port, Humanitec.

**Q4. How do you measure platform success?**

**A.** Onboarding time for new service/developer, deployment frequency, lead time, ticket volume to platform team, adoption rate and developer satisfaction surveys.

**Q5. What is cognitive load and why does it matter?**

**A.** The mental effort developers need for tasks outside their product (infra, security, pipelines). High load slows delivery and causes errors; platforms reduce it.

## [13. GitOps — What + Why](../../devops-notes/01-fundamentals/013-gitops-what-and-why.md)

**Q. Tricky interview question**

**"With GitOps, an engineer needs an emergency fix in 2 minutes but the PR needs two approvals. What do you do?"**

**A.** Have a documented break-glass process: a faster path (single approver or on-call override) in Git rather than bypassing Git. The change is still a commit, so the audit trail and drift detection survive. If someone must edit the cluster directly, pause self-heal for that app, apply the fix, then commit the same change to Git immediately; otherwise the agent reverts it. Always record it in the post-mortem.

**Q1. What are the core principles of GitOps?**

**A.** (1) System described declaratively, (2) desired state versioned in Git, (3) approved changes applied automatically, (4) software agents continuously reconcile and alert on drift.

**Q2. Push vs pull deployment?**

**A.** Push: CI runs commands against production (needs credentials). Pull: an agent inside the environment fetches desired state from Git. Pull is safer and corrects drift.

**Q3. Argo CD vs Flux?**

**A.** Both are CNCF GitOps tools for Kubernetes. Argo CD has a rich UI and Application model; Flux is a set of lightweight controllers that is very Git/Kubernetes-native, often CLI-first.

**Q4. How do you roll back in GitOps?**

**A.** `git revert` the commit (or reset the tag) and let the agent sync. History shows what happened.

**Q5. Is GitOps only for Kubernetes?**

**A.** It started there because Kubernetes is declarative, but the idea applies to Terraform (Atlantis/Spacelift), Docker Compose with a pull script, and configuration generally.

## [14. DevOps Metrics (DORA Metrics)](../../devops-notes/01-fundamentals/014-devops-metrics-dora-metrics.md)

**Q. Tricky interview question**

Your team deploys 20 times a day but customers complain about instability. Are you "elite"?

**A.** No. DORA needs both speed and stability. High frequency with a high Change Failure Rate and long Time to Restore is not elite. Look at CFR and MTTR, add automated tests, canary/blue-green deploys and fast rollback. Also check whether "deploys" include no-op or config-only changes inflating the count.

**Q1. What are the four DORA metrics?**

**A.** Deployment Frequency, Lead Time for Changes, Change Failure Rate, Time to Restore Service. First two = throughput, last two = stability.

**Q2. How do you measure Lead Time for Changes?**

**A.** From the commit (or PR merge) to the moment it runs in production. Take the timestamp from git and the deploy-finish timestamp from CI/CD.

**Q3. What is a "failure" for Change Failure Rate?**

**A.** Any production change that needed a rollback, hotfix, or caused an incident. Define it once and keep the definition stable.

**Q4. How can you improve Lead Time?**

**A.** Smaller PRs, faster CI (cache, parallel jobs), automated tests instead of manual QA, trunk-based development, auto-deploy on merge.

**Q5. Why median and not average?**

**A.** Distributions are skewed; a few extreme values distort the average. Median shows the typical experience.

## [15. MTTR + MTTD + Deploy Frequency](../../devops-notes/01-fundamentals/015-mttr-mttd-deploy-frequency.md)

**Q. Tricky interview question**

Your MTTR is 4 hours but the actual fix always takes 10 minutes. Where is the time going?

**A.** Likely in detection (no alerts), triage (no runbook, unclear ownership), or deploy (slow pipeline, approval delays). Break MTTR into stages: detect, respond, diagnose, fix, deploy, verify. Improve the biggest slice: add alerts, runbooks, on-call rotation, faster CI, and automated rollback.

**Q1. MTTD vs MTTR?**

**A.** MTTD = time to detect an issue; MTTR = time to restore service. Detection is part of restoring if MTTR starts at incident start.

**Q2. Does MTTR stand for repair, recover, or restore?**

**A.** All three are used. DORA uses "time to restore service". Always clarify the definition in an interview.

**Q3. How to reduce MTTR quickly?**

**A.** Alerts, runbooks, one-click rollback, feature flags, health checks with auto-restart, good logs/traces.

**Q4. Why does higher deploy frequency often lower risk?**

**A.** Smaller changes are easier to review, test, and revert; the blast radius is smaller.

**Q5. What is a good alert?**

**A.** Actionable, user-impact based, has a runbook link, and fires only when a human must act.
