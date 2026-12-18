# Comparison Q&A

## Important scenario Q&A

**Q. How do you choose AWS or Azure for an existing team?**

**A.** Compare identity, network and operations fit, service requirements and measured cost. Verify the hardest workload constraint in a small exercise.

## [286. Compute Services Comparison](../../cloud-notes/17-comparison/286-compute-services-comparison.md)

**Q1. [Easy] EC2 equivalent in Azure?**

**A.** Virtual Machines.

**Q2. [Medium] Elastic Beanstalk equivalent?**

**A.** App Service.

**Q3. [Hard] How choose between Functions and containers?**

**A.** Functions for event-driven, spiky, short tasks; containers for steady load, custom runtimes, long tasks or portability.

## [287. Database Services Comparison](../../cloud-notes/17-comparison/287-database-services-comparison.md)

**Q1. [Easy] DynamoDB equivalent in Azure?**

**A.** Cosmos DB.

**Q2. [Medium] How is Cosmos billed vs DynamoDB?**

**A.** Cosmos uses Request Units per second (provisioned/serverless/autoscale); DynamoDB uses read/write capacity units or on-demand requests.

**Q3. [Hard] How design multi-region DB failover?**

**A.** Cross-region replicas (Aurora Global / Postgres read replicas, Cosmos multi-region), health-based DNS (Route 53 / Traffic Manager), tested RPO/RTO.

## [288. Storage Services Comparison](../../cloud-notes/17-comparison/288-storage-services-comparison.md)

**Q1. [Easy] S3 equivalent?**

**A.** Blob Storage.

**Q2. [Medium] Presigned URL equivalent?**

**A.** SAS token (ideally user delegation SAS).

**Q3. [Hard] Cut cost of old logs?**

**A.** Lifecycle rules: move to infrequent/cool, then Glacier/Archive, then delete; account for retrieval fees and minimum retention.

## [289. Networking Comparison](../../cloud-notes/17-comparison/289-networking-comparison.md)

**Q1. [Easy] VPC equivalent?**

**A.** Virtual Network (VNet).

**Q2. [Medium] SG vs NSG?**

**A.** Both stateful allow/deny rules; SGs are allow-only attached to resources; NSGs have priorities with allow and deny, attached to subnets or NICs.

**Q3. [Hard] Connect on-prem to cloud?**

**A.** Site-to-site VPN or dedicated link (Direct Connect / ExpressRoute) with redundancy and routing (BGP).

## [290. Messaging Comparison](../../cloud-notes/17-comparison/290-messaging-comparison.md)

**Q1. [Easy] SQS equivalent?**

**A.** Service Bus queues (or Storage Queues for simple needs).

**Q2. [Medium] SNS equivalent?**

**A.** Service Bus topics/subscriptions, or Event Grid for event fan-out.

**Q3. [Hard] Kinesis vs Event Hubs?**

**A.** Both partitioned streams; Event Hubs also offers a Kafka protocol endpoint and Capture to storage; ordering is per partition on both.

## [291. Security Comparison](../../cloud-notes/17-comparison/291-security-comparison.md)

**Q1. [Easy] Secrets Manager equivalent?**

**A.** Key Vault secrets.

**Q2. [Medium] IAM role vs managed identity?**

**A.** Both give a workload short-lived credentials without stored secrets; identity is attached to the resource.

**Q3. [Hard] Secure CI/CD to cloud without stored keys?**

**A.** GitHub OIDC federation: AWS IAM OIDC provider role / Azure federated credential on an app registration.

## [292. Monitoring Comparison](../../cloud-notes/17-comparison/292-monitoring-comparison.md)

**Q1. [Easy] CloudWatch equivalent?**

**A.** Azure Monitor.

**Q2. [Medium] Where do Azure logs live?**

**A.** Log Analytics workspace, queried with KQL.

**Q3. [Hard] Design alerting for an API?**

**A.** SLOs on p95 latency and 5xx rate, multi-window alerts, routing to on-call via Action Group/SNS, plus runbooks.

## [293. CI/CD Comparison](../../cloud-notes/17-comparison/293-cicd-comparison.md)

**Q1. [Easy] CodeBuild equivalent?**

**A.** Azure Pipelines build jobs.

**Q2. [Medium] Why GitHub Actions on both?**

**A.** One workflow style, huge marketplace, OIDC to both clouds.

**Q3. [Hard] Safe production deploy?**

**A.** Staged environments with approvals, blue-green/canary, health checks, automated rollback.

## [294. Serverless Comparison](../../cloud-notes/17-comparison/294-serverless-comparison.md)

**Q1. [Easy] Lambda equivalent?**

**A.** Azure Functions.

**Q2. [Medium] Step Functions equivalent?**

**A.** Durable Functions (code-first) or Logic Apps (low-code).

**Q3. [Hard] When avoid serverless?**

**A.** Steady high load, long-running jobs, strict latency, or heavy local state, where containers are cheaper and simpler.

## [295. Container Services Comparison](../../cloud-notes/17-comparison/295-container-services-comparison.md)

**Q1. [Easy] ECR equivalent?**

**A.** ACR.

**Q2. [Medium] What is Fargate-like in Azure?**

**A.** Container Apps and ACI are serverless container hosts; AKS also supports virtual nodes.

**Q3. [Hard] ECS vs EKS decision?**

**A.** ECS is simpler and AWS-native; EKS gives portable Kubernetes APIs, ecosystem tools (Helm, operators) but more ops complexity.

## [296. IAM vs AAD Comparison](../../cloud-notes/17-comparison/296-iam-vs-aad-comparison.md)

**Q1. [Easy] What was Azure AD renamed to?**

**A.** Microsoft Entra ID.

**Q2. [Medium] IAM role equivalent?**

**A.** Managed identity plus an RBAC role assignment.

**Q3. [Hard] Policy evaluation difference?**

**A.** AWS: explicit deny wins, otherwise needs an allow (plus SCP/boundary limits). Azure RBAC is additive allow at inherited scopes, with deny assignments and Azure Policy as guardrails.

## [297. Cost Model Comparison](../../cloud-notes/17-comparison/297-cost-model-comparison.md)

**Q1. [Easy] How to see spend?**

**A.** Cost Explorer (AWS) / Cost Management (Azure).

**Q2. [Medium] Ways to cut compute cost?**

**A.** Rightsizing, commitments, Spot for fault-tolerant jobs, scale-to-zero, shutdown schedules.

**Q3. [Hard] Hidden costs?**

**A.** Data egress, cross-AZ/region traffic, NAT gateways, log ingestion, idle load balancers and disks.

## [298. When to Choose AWS vs Azure](../../cloud-notes/17-comparison/298-when-to-choose-aws-vs-azure.md)

**Q1. [Easy] When is Azure natural?**

**A.** Microsoft-centric enterprises: Entra ID, M365, SQL Server, .NET.

**Q2. [Medium] Why might a startup pick AWS?**

**A.** Mature ecosystem, many tutorials/hires, broad services, credits.

**Q3. [Hard] How defend your choice to a CTO?**

**A.** Weighted criteria, PoC results, TCO including people and egress, exit strategy, and risk (lock-in, compliance).

## [299. Multi-cloud Strategy](../../cloud-notes/17-comparison/299-multi-cloud-strategy.md)

**Q1. [Easy] Why multi-cloud?**

**A.** Resilience, compliance, best-of-breed, avoiding lock-in.

**Q2. [Medium] Main drawbacks?**

**A.** More complexity, skills, security surface, and egress cost.

**Q3. [Hard] Design DR across clouds?**

**A.** Containers + Terraform in both, async data replication, DNS failover, regular drills, defined RPO/RTO.

## [300. Cloud-agnostic Architecture](../../cloud-notes/17-comparison/300-cloud-agnostic-architecture.md)

**Q1. [Easy] What is cloud-agnostic?**

**A.** Design that avoids cloud-specific dependencies where practical.

**Q2. [Medium] Which pieces are easiest to port?**

**A.** Containers, Postgres/MySQL, Redis, Kafka-compatible streams.

**Q3. [Hard] Trade-off of agnostic design?**

**A.** Portability costs extra code and skips managed-service advantages (DynamoDB, Cosmos, Lambda triggers); decide per component with a lock-in vs speed analysis.
