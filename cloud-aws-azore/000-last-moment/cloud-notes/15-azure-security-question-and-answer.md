# Azure Security Q&A

## Important scenario Q&A

**Q. An Azure secret rotation breaks half of the workers. What differs?**

**A.** Check identity, secret version, cache refresh and worker restart behavior. Verify all consumers can reload before retiring the previous secret.

## [253. Azure Security Center](../../cloud-notes/15-azure-security/253-azure-security-center.md)

**Q1. [Easy] What does it give you?**

**A.** Security posture assessment, recommendations and threat protection.

**Q2. [Medium] CSPM vs CWP?**

**A.** CSPM finds misconfigurations (posture); CWP detects threats on workloads (paid plans).

**Q3. [Hard] Enforce, not just detect?**

**A.** Pair with Azure Policy (deny / deployIfNotExists) and IaC checks in CI so bad configs never deploy.

## [254. Azure Key Vault (= AWS Secrets Manager)](../../cloud-notes/15-azure-security/254-azure-key-vault.md)

**Q1. [Easy] What can Key Vault store?**

**A.** Secrets, cryptographic keys and certificates.

**Q2. [Medium] How does an app authenticate without a password?**

**A.** Managed Identity (or workload identity federation in CI) gets an Entra token; RBAC grants access.

**Q3. [Hard] Protect against accidental deletion?**

**A.** Enable soft delete and purge protection; restrict network with private endpoints/firewall and log access to Log Analytics.

## [255. Azure Monitor](../../cloud-notes/15-azure-security/255-azure-monitor.md)

**Q1. [Easy] Metrics vs logs?**

**A.** Metrics are numeric time series (cheap, fast); logs are detailed text/events queried with KQL.

**Q2. [Medium] What is an action group?**

**A.** A reusable set of notification/automation targets triggered by alerts.

**Q3. [Hard] Reduce alert noise?**

**A.** Use dynamic thresholds, proper aggregation windows, alert processing rules (suppression) and alert on symptoms (SLOs) not every cause.

## [256. Azure Log Analytics](../../cloud-notes/15-azure-security/256-azure-log-analytics.md)

**Q1. [Easy] What is KQL?**

**A.** Kusto Query Language, a pipe-based language for log and telemetry analytics.

**Q2. [Medium] How do logs get in?**

**A.** Diagnostic settings, Azure Monitor Agent with data collection rules, SDKs/Logs Ingestion API.

**Q3. [Hard] Control cost?**

**A.** Data collection rules to filter/transform at ingest, table plans (Analytics vs Basic), daily cap, archive tier.

## [257. Application Insights](../../cloud-notes/15-azure-security/257-application-insights.md)

**Q1. [Easy] What does it monitor?**

**A.** Requests, dependencies, exceptions, performance and custom telemetry of an app.

**Q2. [Medium] Workspace-based vs classic?**

**A.** Workspace-based stores data in Log Analytics (unified queries, RBAC); classic is retired.

**Q3. [Hard] Trace one request across microservices?**

**A.** W3C trace context propagation (OpenTelemetry) links spans by operation ID; view in Transaction search or Application Map.

## [258. Azure Sentinel (SIEM)](../../cloud-notes/15-azure-security/258-azure-sentinel-siem.md)

**Q1. [Easy] SIEM vs SOAR?**

**A.** SIEM collects and correlates security events; SOAR automates responses. Sentinel does both.

**Q2. [Medium] Where does Sentinel store data?**

**A.** In a Log Analytics workspace; rules are KQL queries.

**Q3. [Hard] Control cost?**

**A.** Choose sources carefully, use commitment tiers, Basic/Auxiliary log tables for high-volume low-value data, and archive long-term.

## [259. Azure Defender](../../cloud-notes/15-azure-security/259-azure-defender.md)

**Q1. [Easy] Defender vs Security Center?**

**A.** Security Center posture features and Azure Defender protection plans are unified as Defender for Cloud.

**Q2. [Medium] Is it agent-based?**

**A.** Depends on plan: servers use Defender for Endpoint integration/agentless scanning; storage and Key Vault are agentless, platform-level.

**Q3. [Hard] Respond to a Blob malware alert?**

**A.** Quarantine/delete blob, check uploader identity and SAS tokens, rotate keys, review logs, and add scan-on-upload to the pipeline.

## [260. Microsoft Entra ID (AAD)](../../cloud-notes/15-azure-security/260-microsoft-entra-id-aad.md)

**Q1. [Easy] AAD renamed to?**

**A.** Microsoft Entra ID.

**Q2. [Medium] App registration vs service principal?**

**A.** Registration is the global app definition; the service principal is its instance in a tenant that receives permissions.

**Q3. [Hard] Secure a Node API with Entra, no secrets?**

**A.** SPA uses auth code + PKCE; API validates JWT via JWKS; the API reaches Azure resources through a Managed Identity; CI deploys using federated OIDC credentials.

## [261. MANAGED IDENTITIES](../../cloud-notes/15-azure-security/261-managed-identities.md)

**Q1. [Easy] What is a managed identity?**

**A.** An Azure-managed Entra ID identity for a resource, giving tokens without secrets.

**Q2. [Medium] System-assigned vs user-assigned?**

**A.** System-assigned is 1:1 with the resource and deleted with it. User-assigned is a standalone resource shareable by many resources, good for blue/green slots and pre-provisioned RBAC.

**Q3. [Hard] RBAC role was assigned but the app still gets 403. Why?**

**A.** Role assignments can take minutes to propagate and tokens are cached (up to ~24h by the identity platform); also check scope, data-plane vs control-plane role (Contributor does not grant blob data access), and firewall rules on the target.

## [262. AZURE POLICY COMPLIANCE](../../cloud-notes/15-azure-security/262-azure-policy-compliance.md)

**Q1. [Easy] Policy vs RBAC?**

**A.** RBAC controls who can do actions; Policy controls what resource properties are allowed.

**Q2. [Medium] What is an initiative?**

**A.** A group of policy definitions assigned together, e.g. a regulatory baseline.

**Q3. [Hard] How do you enforce tags and inherit from resource group?**

**A.** Use a `Modify` policy with a managed identity (needs Contributor-type role) to add/inherit tags, and a remediation task for existing resources.

## [263. AZURE ADVISOR](../../cloud-notes/15-azure-security/263-azure-advisor.md)

**Q1. [Easy] What is Azure Advisor?**

**A.** A free personalised recommendation engine across five pillars.

**Q2. [Medium] How does it relate to Well-Architected Framework?**

**A.** Its pillars map to WAF pillars; Advisor Score quantifies adoption of recommendations.

**Q3. [Hard] How would you automate acting on recommendations?**

**A.** Export via the Advisor API/CLI or Resource Graph, open work items in Azure Boards, and use Advisor alerts to notify owners; apply changes through IaC, not portal clicks.

## [264. AZURE SERVICE HEALTH](../../cloud-notes/15-azure-security/264-azure-service-health.md)

**Q1. [Easy] What does Service Health cover?**

**A.** Service issues, planned maintenance, health advisories, security advisories for your resources.

**Q2. [Medium] Service Health vs Resource Health vs Azure Monitor?**

**A.** Service Health = platform events; Resource Health = a single resource's availability; Monitor = your app/infra metrics and logs.

**Q3. [Hard] How do you design for a regional outage?**

**A.** Multi-region active/passive with Front Door or Traffic Manager, geo-replicated data, tested failover runbooks, and Service Health alerts to trigger the runbook.

## [265. AZURE ACTIVITY LOG](../../cloud-notes/15-azure-security/265-azure-activity-log.md)

**Q1. [Easy] How long does Activity Log retain events?**

**A.** 90 days by default.

**Q2. [Medium] Control plane vs data plane?**

**A.** Control plane = ARM operations (create VM); data plane = using the resource (read blob). Activity Log covers control plane.

**Q3. [Hard] How do you build a tamper-resistant audit trail?**

**A.** Export to a storage account with immutable (WORM) policy and a separate Log Analytics workspace in a locked-down subscription, with RBAC and resource locks.

## [266. DIAGNOSTIC SETTINGS](../../cloud-notes/15-azure-security/266-diagnostic-settings.md)

**Q1. [Easy] What destinations are supported?**

**A.** Log Analytics, Storage account, Event Hub, partner solutions.

**Q2. [Medium] Activity Log vs resource logs?**

**A.** Activity Log = control plane at subscription level; resource logs = data-plane logs emitted per resource, need a Diagnostic Setting.

**Q3. [Hard] How do you reduce Log Analytics cost?**

**A.** Select only needed categories, use Basic Logs tier or archive to Storage for noisy tables, set retention per table, use a daily cap and data collection rules to filter.

## [267. AZURE COST ALERTS](../../cloud-notes/15-azure-security/267-azure-cost-alerts.md)

**Q1. [Easy] Does a budget cap spending?**

**A.** No, it only alerts (and can trigger automation).

**Q2. [Medium] Actual vs forecasted alert?**

**A.** Actual fires on spend so far; forecasted predicts month-end spend and warns earlier.

**Q3. [Hard] How do you auto-stop dev costs?**

**A.** Budget alert -> Action Group -> Logic App/Function using managed identity to deallocate tagged dev VMs, plus auto-shutdown schedules and tag-based cost allocation.

## [268. AZURE PRICING CALCULATOR](../../cloud-notes/15-azure-security/268-azure-pricing-calculator.md)

**Q1. [Easy] What is the Pricing Calculator for?**

**A.** Estimating cost of Azure services before deployment.

**Q2. [Medium] Pricing Calculator vs TCO Calculator?**

**A.** Pricing = estimate for Azure design; TCO = compare on-prem cost with Azure migration.

**Q3. [Hard] How do you cut a steady workload's bill?**

**A.** Right-size using Advisor, reservations or savings plan, Azure Hybrid Benefit for licences, auto-shutdown for dev, spot for batch, and tier storage to cool/archive.
