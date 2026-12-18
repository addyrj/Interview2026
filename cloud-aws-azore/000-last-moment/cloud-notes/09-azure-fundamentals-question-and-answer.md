# Azure Fundamentals Q&A

## Important scenario Q&A

**Q. An Azure app works with a developer's credentials and fails under managed identity. What differs?**

**A.** Verify the actual principal, target resource and access grant. Test using the deployed identity and keep the original credential out of diagnostics.

## [176. Azure vs AWS — Overview](../../cloud-notes/09-azure-fundamentals/176-azure-vs-aws-overview.md)

**Q1. [Easy] AWS S3 equals which Azure service?**

**A.** Blob Storage.

**Q2. [Medium] Why does Azure have Resource Groups?**

**A.** Lifecycle and RBAC container: deploy, tag, secure and delete related resources together.

**Q3. [Hard] How would you choose between them?**

**A.** Existing licences/AD integration, region availability, service maturity for the workload, team skills, pricing and compliance; avoid lock-in with containers and Terraform.

## [177. Azure Account + Portal](../../cloud-notes/09-azure-fundamentals/177-azure-account-portal.md)

**Q1. [Easy] What is Cloud Shell?**

**A.** Browser-based shell with az CLI and PowerShell, preauthenticated.

**Q2. [Medium] Tenant vs subscription?**

**A.** Tenant = identity directory (Entra ID); subscription = billing/resource scope trusting one tenant.

**Q3. [Hard] How do CI pipelines authenticate securely?**

**A.** Federated credential (OIDC) on an app registration with a scoped RBAC role, avoiding client secrets.

## [178. Azure Regions + AZs](../../cloud-notes/09-azure-fundamentals/178-azure-regions-azs.md)

**Q1. [Easy] What is an AZ?**

**A.** An isolated datacenter location within a region.

**Q2. [Medium] Zonal vs zone-redundant?**

**A.** Zonal pins to one zone (you handle replication); zone-redundant is replicated automatically by the service.

**Q3. [Hard] Design for a regional outage.**

**A.** Multi-region active-passive or active-active with Front Door/Traffic Manager, geo-replicated data (GRS, Cosmos multi-region), tested failover and RPO/RTO targets.

## [179. Azure Resource Groups](../../cloud-notes/09-azure-fundamentals/179-azure-resource-groups.md)

**Q1. [Easy] Can a resource be in two groups?**

**A.** No, exactly one.

**Q2. [Medium] Can you move resources between groups?**

**A.** Yes for most types (`az resource move`), with some limitations by type.

**Q3. [Hard] How do you structure groups for a multi-env app?**

**A.** One group per environment per app tier or lifecycle, naming and tag standards, RBAC and policy assigned at group/subscription, Bicep/Terraform per group, locks on prod.

## [180. Azure Subscriptions](../../cloud-notes/09-azure-fundamentals/180-azure-subscriptions.md)

**Q1. [Easy] What does a subscription provide?**

**A.** Billing boundary, quota scope and access boundary.

**Q2. [Medium] Subscription vs resource group?**

**A.** Subscription contains many resource groups; billing is at subscription level, lifecycle at group level.

**Q3. [Hard] Design a landing zone.**

**A.** Management group hierarchy, separate platform/prod/non-prod subscriptions, Azure Policy and RBAC at MG, hub-spoke networking, centralized logging, budgets, IaC pipelines.

## [181. Azure Management Groups](../../cloud-notes/09-azure-fundamentals/181-azure-management-groups.md)

**Q1. [Easy] What is a management group?**

**A.** A scope above subscriptions for applying policy and access control to many subscriptions.

**Q2. [Medium] How does inheritance work?**

**A.** Policy assignments and role assignments at a parent scope flow to all child management groups, subscriptions, resource groups and resources.

**Q3. [Hard] How would you structure it for a Node.js/FastAPI SaaS on Azure?**

**A.** Root -> platform (shared networking/logging) and landing-zones (prod, nonprod). Apply "allowed regions" and "require tags" policy on landing-zones, stricter policy on prod; one subscription per environment limits blast radius and quota contention.

## [182. Azure Active Directory (AAD)](../../cloud-notes/09-azure-fundamentals/182-azure-active-directory-aad.md)

**Q1. [Easy] Is Azure AD the same as Entra ID?**

**A.** Yes, it was renamed to Microsoft Entra ID.

**Q2. [Medium] App registration vs service principal?**

**A.** Registration is the global app definition; the service principal is its local identity in a tenant that gets permissions.

**Q3. [Hard] How do you let a FastAPI container on Azure read Key Vault without secrets?**

**A.** Enable a managed identity on the app, grant it a Key Vault role (Key Vault Secrets User), and use DefaultAzureCredential in code.

## [183. Azure RBAC](../../cloud-notes/09-azure-fundamentals/183-azure-rbac.md)

**Q1. [Easy] Contributor vs Owner?**

**A.** Owner can also assign roles; Contributor manages resources but cannot grant access.

**Q2. [Medium] Control plane vs data plane?**

**A.** Control plane (Actions) manages resources; data plane (DataActions) accesses content like blobs or secrets.

**Q3. [Hard] A user has Reader at subscription and Contributor at one RG. Result?**

**A.** Permissions are additive: Contributor in that RG, Reader elsewhere. No deny unless a deny assignment exists.

## [184. Azure CLI + PowerShell](../../cloud-notes/09-azure-fundamentals/184-azure-cli-powershell.md)

**Q1. [Easy] How do you log in on a headless server?**

**A.** `az login --use-device-code` or a service principal / managed identity.

**Q2. [Medium] How to pick only names in table form?**

**A.** `--query "[].name" -o tsv` or a projection with `-o table`.

**Q3. [Hard] CLI vs Bicep/Terraform?**

**A.** CLI is imperative and not idempotent by default for everything; Bicep/Terraform are declarative with state/what-if, better for infra; CLI suits glue scripts.

## [185. Azure Cost Management](../../cloud-notes/09-azure-fundamentals/185-azure-cost-management.md)

**Q1. [Easy] Does a budget stop spending?**

**A.** No, it only alerts unless an action (automation) is attached.

**Q2. [Medium] How to attribute cost per team?**

**A.** Consistent tags (inherit via Policy) and group cost analysis by tag.

**Q3. [Hard] Cut a small API's bill by 40%?**

**A.** Right-size, auto-shutdown dev, Reservations for steady prod, B-series/burstable, Spot for batch, delete unattached resources.

## [186. Azure SLA + Credits](../../cloud-notes/09-azure-fundamentals/186-azure-sla-credits.md)

**Q1. [Easy] What does 99.9% allow per month?**

**A.** About 43 minutes of downtime.

**Q2. [Medium] Why does a single VM have a low SLA?**

**A.** No redundancy; SLA depends on disk type and zones/availability sets.

**Q3. [Hard] How do you reach 99.99% for an API?**

**A.** Zone-redundant App Service/AKS, zone-redundant DB, Front Door or Traffic Manager across regions, health probes, and stateless design.

## [187. Azure Naming Conventions](../../cloud-notes/09-azure-fundamentals/187-azure-naming-conventions.md)

**Q1. [Easy] Why use abbreviations?**

**A.** Short prefixes show resource type and keep names within length limits.

**Q2. [Medium] Can you rename a resource group?**

**A.** No; you recreate or move resources.

**Q3. [Hard] How do you enforce naming?**

**A.** Azure Policy with a `match`/`like` condition on `name` in deny mode, plus IaC modules that build names centrally.

## [188. Azure Tags](../../cloud-notes/09-azure-fundamentals/188-azure-tags.md)

**Q1. [Easy] Why tag?**

**A.** Cost allocation, ownership, automation.

**Q2. [Medium] Do tags inherit?**

**A.** No; use a Modify policy to copy them.

**Q3. [Hard] Enforce `env` tag on all new resources?**

**A.** Policy with deny (or modify to add a default) assigned at management group; remediation task for existing resources.

## [189. Azure Policy](../../cloud-notes/09-azure-fundamentals/189-azure-policy.md)

**Q1. [Easy] Policy vs RBAC?**

**A.** Policy controls resource properties; RBAC controls user actions.

**Q2. [Medium] What is an initiative?**

**A.** A group of policy definitions assigned together.

**Q3. [Hard] Auto-enable diagnostic settings on every new App Service?**

**A.** A DeployIfNotExists policy with a managed identity that has needed roles, plus a remediation task for existing ones.

## [190. Azure Blueprints](../../cloud-notes/09-azure-fundamentals/190-azure-blueprints.md)

**Q1. [Easy] What were Blueprints?**

**A.** A packaged, versioned set of templates, policies and RBAC for subscriptions.

**Q2. [Medium] Why deprecated?**

**A.** Overlap with IaC tools and Policy; Microsoft recommends Template Specs and Deployment Stacks.

**Q3. [Hard] How do you vend a compliant subscription now?**

**A.** Pipeline creates the subscription under a management group, which inherits policy; Bicep/Terraform deploys network, logging, RBAC.
