# Fundamentals Q&A

## Important scenario Q&A

**Q. A cloud estimate doubles after a workload change. What categories do you check?**

**A.** Break down compute time, storage, data transfer, requests and idle capacity. Compare usage for representative traffic before choosing a different service.

## [1. What is Cloud Computing](../../cloud-notes/01-fundamentals/001-what-is-cloud-computing.md)

**Q1. [Easy] What is cloud computing?**

**A.** On-demand delivery of IT resources over the internet with pay-as-you-go pricing.

**Q2. [Medium] What are its key characteristics?**

**A.** Self-service, broad network access, pooled resources, rapid elasticity, metered usage.

**Q3. [Hard] When might cloud NOT be the right choice?**

**A.** Steady, predictable heavy load (reserved hardware can be cheaper), strict data-residency/latency needs, or heavy egress traffic where bandwidth costs dominate.

## [2. Cloud vs On-Premise vs VPS](../../cloud-notes/01-fundamentals/002-cloud-vs-on-premise-vs-vps.md)

**Q1. [Easy] Difference between VPS and cloud VM?**

**A.** VPS is usually a fixed plan with simple pricing; cloud VMs are part of an API platform with autoscaling, IAM, networking and managed add-ons.

**Q2. [Medium] When keep on-premise?**

**A.** Regulatory/data-sovereignty needs, ultra-low latency to local equipment, or already-paid hardware with steady load.

**Q3. [Hard] How do you migrate a VPS Docker app with minimal downtime?**

**A.** Containerize, build cloud infra with IaC, replicate DB, deploy in parallel, lower DNS TTL, cut over with weighted DNS, keep VPS as rollback.

## [3. IaaS vs PaaS vs SaaS](../../cloud-notes/01-fundamentals/003-iaas-vs-paas-vs-saas.md)

**Q1. [Easy] Give one example of each model.**

**A.** EC2/Azure VM (IaaS), Elastic Beanstalk/App Service (PaaS), Microsoft 365 (SaaS).

**Q2. [Medium] Is Lambda PaaS or something else?**

**A.** It is FaaS, a serverless flavor of PaaS where you supply only functions and pay per invocation.

**Q3. [Hard] How does the shared responsibility change across these?**

**A.** The provider's share grows from hardware (IaaS) to OS/runtime (PaaS) to the whole app (SaaS); customer always keeps data, identity and configuration.

## [4. Public vs Private vs Hybrid Cloud](../../cloud-notes/01-fundamentals/004-public-vs-private-vs-hybrid-cloud.md)

**Q1. [Easy] What is hybrid cloud?**

**A.** Integrated use of on-prem/private and public cloud.

**Q2. [Medium] VPN vs Direct Connect / ExpressRoute?**

**A.** VPN is quick and cheap over the internet; dedicated links give consistent latency and bandwidth but take time and cost more.

**Q3. [Hard] Design hybrid access for an on-prem DB used by a cloud app.**

**A.** Private link (Direct Connect/ExpressRoute) with VPN as backup, non-overlapping CIDRs, DNS forwarding both ways, least-privilege security rules, monitoring on tunnel health.

## [5. Cloud Benefits (Scalability, Availability, Cost, Global Reach)](../../cloud-notes/01-fundamentals/005-cloud-benefits-scalability-availability-cost-global-reach.md)

**Q1. [Easy] Scalability vs elasticity?**

**A.** Scalability is the ability to handle more load; elasticity is doing so automatically and shrinking again.

**Q2. [Medium] Vertical vs horizontal scaling?**

**A.** Vertical adds power to one node (limit and downtime); horizontal adds nodes (needs stateless design).

**Q3. [Hard] Why can cloud bills explode?**

**A.** Idle resources, oversized instances, cross-AZ/egress data transfer, unbounded autoscaling or log storage; fix with budgets, tags, alarms and reviews.

## [6. CapEx vs OpEx](../../cloud-notes/01-fundamentals/006-capex-vs-opex.md)

**Q1. [Easy] Define CapEx and OpEx.**

**A.** CapEx is upfront asset purchase; OpEx is recurring operating expense.

**Q2. [Medium] Why do finance teams like OpEx?**

**A.** No big upfront cash, cost scales with revenue, easy to experiment; though long-run steady load may cost more.

**Q3. [Hard] How do you lower OpEx for steady workloads?**

**A.** Right-size, commit via Savings Plans/Reservations for baseline, Spot for fault-tolerant jobs, schedule off non-prod, and use lifecycle tiers for storage.

## [7. Shared Responsibility Model](../../cloud-notes/01-fundamentals/007-shared-responsibility-model.md)

**Q1. [Easy] Who secures the physical data center?**

**A.** The provider.

**Q2. [Medium] How does it differ for EC2 vs Lambda?**

**A.** On EC2 you patch the OS and runtime; on Lambda the provider manages OS/runtime, you own code, IAM and data.

**Q3. [Hard] A public S3 bucket leaked data. Whose fault and how to prevent?**

**A.** Customer configuration. Prevent with account-level Block Public Access, least-privilege policies, Config/Security Hub rules and access reviews.

## [8. High Availability Concepts](../../cloud-notes/01-fundamentals/008-high-availability-concepts.md)

**Q1. [Easy] What is a single point of failure?**

**A.** A component whose failure takes down the system.

**Q2. [Medium] Active-active vs active-passive?**

**A.** Active-active serves from all nodes (better utilization, complex state); active-passive keeps standby for failover (simpler, idle cost).

**Q3. [Hard] How do you design a 99.99% web app?**

**A.** Multi-AZ at every tier, stateless apps, managed HA DB, health checks and autoscaling, safe deployments (rolling/blue-green), tested failover; remember composite SLA is the product of dependencies.

## [9. Fault Tolerance Concepts](../../cloud-notes/01-fundamentals/009-fault-tolerance-concepts.md)

**Q1. [Easy] HA vs fault tolerance?**

**A.** HA minimizes downtime; fault tolerance aims for zero interruption, usually costlier.

**Q2. [Medium] What is a dead-letter queue?**

**A.** A queue where messages that failed processing repeatedly are parked for inspection.

**Q3. [Hard] How avoid cascading failure between microservices?**

**A.** Timeouts, circuit breakers, bulkheads, queues for async work, rate limits and graceful degradation (serve cached/partial data).

## [10. Disaster Recovery Basics](../../cloud-notes/01-fundamentals/010-disaster-recovery-basics.md)

**Q1. [Easy] What is DR?**

**A.** Process to recover IT systems after a disaster.

**Q2. [Medium] Name the four AWS DR strategies.**

**A.** Backup and restore, pilot light, warm standby, multi-site active-active.

**Q3. [Hard] How choose a strategy?**

**A.** From business RTO/RPO and budget: minutes-level RTO/RPO pushes toward warm standby or active-active; hours-level tolerates backup and restore.

## [11. RPO + RTO](../../cloud-notes/01-fundamentals/011-rpo-rto.md)

**Q1. [Easy] What does RPO of 15 minutes mean?**

**A.** You can lose at most the last 15 minutes of data.

**Q2. [Medium] How does lower RPO/RTO affect cost?**

**A.** Cost rises sharply: more replication, standby capacity and automation.

**Q3. [Hard] Design for RPO 1 min, RTO 15 min.**

**A.** Cross-region async replica (or global DB), infra as code for rapid environment bring-up, health-checked DNS failover, runbook plus regular failover tests.

## [12. SLA in Cloud](../../cloud-notes/01-fundamentals/012-sla-in-cloud.md)

**Q1. [Easy] What is an SLA?**

**A.** A contractual uptime commitment with remedies when missed.

**Q2. [Medium] SLA vs SLO vs SLI?**

**A.** SLA is the external promise, SLO is the internal goal, SLI is the measured metric.

**Q3. [Hard] Your app uses 5 services at 99.95% each in series. Overall?**

**A.** About 0.9995^5 = 99.75%, about 22 hours of downtime/year; add redundancy or reduce dependencies.

## [13. Cloud Regions + Availability Zones](../../cloud-notes/01-fundamentals/013-cloud-regions-availability-zones.md)

**Q1. [Easy] Region vs AZ?**

**A.** A region is a geographic area; an AZ is an isolated data center group inside it.

**Q2. [Medium] Why deploy across multiple AZs?**

**A.** To survive a data center failure with low-latency replication.

**Q3. [Hard] When multi-region and what are the challenges?**

**A.** For region-level DR, global latency or sovereignty; challenges are data replication lag, consistency, failover routing, cost and operational complexity.

## [14. Edge Locations / CDN POPs](../../cloud-notes/01-fundamentals/014-edge-locations-cdn-pops.md)

**Q1. [Easy] What is an edge location?**

**A.** A CDN site near users that caches content.

**Q2. [Medium] Edge location vs region?**

**A.** Regions run full services; edges mainly cache/accelerate and run limited compute.

**Q3. [Hard] Cache hit ratio is low. Debug?**

**A.** Check cache key (query strings/cookies/headers forwarded), TTLs and Cache-Control from origin, Vary headers, and consider origin shield/tiered caching.

## [15. AWS vs Azure vs GCP Overview](../../cloud-notes/01-fundamentals/015-aws-vs-azure-vs-gcp-overview.md)

**Q1. [Easy] Azure equivalent of S3?**

**A.** Blob Storage.

**Q2. [Medium] AWS Account vs Azure Subscription?**

**A.** Both are billing/isolation boundaries; Azure adds Resource Groups for lifecycle grouping inside a subscription.

**Q3. [Hard] How avoid lock-in?**

**A.** Containers, open standards (Postgres, Kubernetes, OpenTelemetry), Terraform, abstraction at edges; accept some lock-in where managed services give big value.
