# Azure Devtools Q&A

## Important scenario Q&A

**Q. An Azure pipeline deploys to the wrong subscription. What guard would prevent it?**

**A.** Bind stage identity and allowed targets explicitly. Confirm subscription, environment and artifact identifiers in a pre-deploy check.

## [269. AZURE DEVOPS OVERVIEW](../../cloud-notes/16-azure-devtools/269-azure-devops-overview.md)

**Q1. [Easy] Name the five Azure DevOps services.**

**A.** Boards, Repos, Pipelines, Test Plans, Artifacts.

**Q2. [Medium] Azure DevOps Services vs Server?**

**A.** Services is cloud SaaS (Microsoft-run); Server is self-hosted on-prem.

**Q3. [Hard] How is a pipeline authorised to deploy to Azure securely?**

**A.** A service connection backed by an Entra app with federated credentials (no secret), RBAC scoped to the target resource group, environments with approvals and checks.

## [270. AZURE REPOS (GIT)](../../cloud-notes/16-azure-devtools/270-azure-repos-git.md)

**Q1. [Easy] What is a branch policy?**

**A.** Rules on a branch like required reviewers and build validation before merge.

**Q2. [Medium] Merge strategies?**

**A.** Merge commit, squash, rebase and fast-forward, rebase with merge; choose to keep history clean.

**Q3. [Hard] Migrate from Azure Repos to GitHub?**

**A.** `git clone --mirror` then push `--mirror` to GitHub, re-create policies as branch protection, move pipelines to Actions, remap work-item links.

## [271. AZURE PIPELINES (CI/CD)](../../cloud-notes/16-azure-devtools/271-azure-pipelines-cicd.md)

**Q1. [Easy] Pipeline structure?**

**A.** Pipeline > stages > jobs > steps.

**Q2. [Medium] Microsoft-hosted vs self-hosted agent?**

**A.** Hosted are fresh managed VMs; self-hosted run in your network (VNet access, custom tools, cached state).

**Q3. [Hard] Reuse across 30 repos?**

**A.** YAML templates in a shared repo referenced via `resources: repositories` and `extends` templates to enforce required steps.

## [272. AZURE BOARDS](../../cloud-notes/16-azure-devtools/272-azure-boards.md)

**Q1. [Easy] Hierarchy of work items?**

**A.** Epic > Feature > User Story/PBI > Task, bugs alongside.

**Q2. [Medium] Agile vs Scrum template?**

**A.** Agile uses User Story; Scrum uses Product Backlog Item and Committed states.

**Q3. [Hard] How do you measure delivery from Boards?**

**A.** Use cycle time and lead time widgets, cumulative flow, and link deployments to work items for DORA-style metrics.

## [273. AZURE ARTIFACTS](../../cloud-notes/16-azure-devtools/273-azure-artifacts.md)

**Q1. [Easy] What are feeds?**

**A.** Containers for packages with permissions and upstream settings.

**Q2. [Medium] Why upstream sources?**

**A.** Cache public packages so builds survive outages and you control what versions enter.

**Q3. [Hard] How to prevent dependency confusion?**

**A.** Use scoped npm packages, one feed as the sole registry, and upstream behavior that blocks public versions of internal names.

## [274. AZURE DEVOPS VS GITHUB ACTIONS](../../cloud-notes/16-azure-devtools/274-azure-devops-vs-github-actions.md)

**Q1. [Easy] Key difference?**

**A.** DevOps is a full suite; Actions is CI/CD inside GitHub.

**Q2. [Medium] When pick Azure DevOps?**

**A.** Need Boards/Test Plans, strict enterprise permissions, on-prem Server, or existing org investments.

**Q3. [Hard] Migrate Pipelines to Actions?**

**A.** Map stages to jobs with `needs`, service connections to OIDC, variable groups to environment secrets, templates to reusable workflows; GitHub Actions Importer can help.

## [275. ARM TEMPLATES](../../cloud-notes/16-azure-devtools/275-arm-templates.md)

**Q1. [Easy] ARM template sections?**

**A.** parameters, variables, resources, outputs (plus functions).

**Q2. [Medium] Incremental vs Complete mode?**

**A.** Incremental adds/updates only listed resources; Complete deletes resources in the group not in the template.

**Q3. [Hard] How to avoid secrets in templates?**

**A.** Use `securestring` params, Key Vault references in parameter files, and managed identities.

## [276. BICEP (IaC FOR AZURE)](../../cloud-notes/16-azure-devtools/276-bicep-iac-for-azure.md)

**Q1. [Easy] What does Bicep compile to?**

**A.** ARM JSON.

**Q2. [Medium] Bicep vs Terraform?**

**A.** Bicep is Azure-only, day-0 API support, no state; Terraform is multi-cloud with state and a large provider ecosystem.

**Q3. [Hard] How to deploy in CI safely?**

**A.** Lint + build, what-if on PR, deploy on merge via federated identity, deployment stacks or locks to prevent drift.

## [277. TERRAFORM + AZURE](../../cloud-notes/16-azure-devtools/277-terraform-azure.md)

**Q1. [Easy] What is state?**

**A.** Mapping of config to real resources used to compute diffs.

**Q2. [Medium] azurerm vs azapi?**

**A.** azurerm is curated resources; azapi calls any ARM API version, useful for new features.

**Q3. [Hard] Drift or resource created manually?**

**A.** `terraform plan` shows drift; `terraform import` (or import block) to adopt, or apply to revert; restrict portal write access.

## [278. AZURE SDK (NODE.JS + PYTHON)](../../cloud-notes/16-azure-devtools/278-azure-sdk-nodejs-python.md)

**Q1. [Easy] What is DefaultAzureCredential?**

**A.** A credential chain that works locally and in Azure without code changes.

**Q2. [Medium] Management vs data-plane SDK?**

**A.** azure-mgmt-* creates resources via ARM; data SDKs use them (blobs, secrets).

**Q3. [Hard] Slow auth in production?**

**A.** DefaultAzureCredential tries many sources; use ManagedIdentityCredential directly in prod, and cache the credential object.

## [279. DEPLOY NODE.JS TO APP SERVICE](../../cloud-notes/16-azure-devtools/279-deploy-nodejs-to-app-service.md)

**Q1. [Easy] App Service Plan?**

**A.** The compute (VM size/instances) shared by apps in it; billed per plan.

**Q2. [Medium] Deployment slots?**

**A.** Staging environments you warm up then swap to production for zero downtime and rollback.

**Q3. [Hard] App is slow after scale-out and returns 502 on start?**

**A.** Check app listens on PORT, startup time vs warmup limits, Always On, health check path, and logs in Log stream/Kudu.

## [280. DEPLOY FASTAPI TO APP SERVICE](../../cloud-notes/16-azure-devtools/280-deploy-fastapi-to-app-service.md)

**Q1. [Easy] Why Gunicorn with Uvicorn workers?**

**A.** Gunicorn manages processes; Uvicorn workers run the ASGI app.

**Q2. [Medium] How set workers?**

**A.** Roughly based on cores (e.g. 2*cores+1 for sync; fewer for async) tuned by load testing.

**Q3. [Hard] Container vs code deploy?**

**A.** Container gives exact dependency parity with Docker locally and CI; code deploy is simpler. For Docker use ACR + managed identity pull.

## [281. Deploy to AKS](../../cloud-notes/16-azure-devtools/281-deploy-to-aks.md)

**Q1. [Easy] What does AKS manage for you?**

**A.** The Kubernetes control plane (API server, etcd, upgrades); you manage node pools and workloads.

**Q2. [Medium] How does AKS pull private images from ACR?**

**A.** Attach ACR to the cluster so the kubelet managed identity gets the AcrPull role.

**Q3. [Hard] How do you do zero-downtime deploys on AKS?**

**A.** RollingUpdate strategy with readiness probes, PodDisruptionBudget, multiple replicas across zones, and HPA/cluster autoscaler for capacity.

## [282. Deploy React to Static Web Apps](../../cloud-notes/16-azure-devtools/282-deploy-react-to-static-web-apps.md)

**Q1. [Easy] Where does the deployment token come from?**

**A.** The SWA resource; stored as a GitHub secret.

**Q2. [Medium] How do you point React to a backend API?**

**A.** Linked backend (App Service/Functions/Container Apps) under `/api`, or set an absolute API URL via build-time env vars.

**Q3. [Hard] How do you handle environment-specific config for a build?**

**A.** Vite/CRA env vars are baked in at build time, so inject them as `env:` in the workflow per branch; never put secrets in them.

## [283. Azure Static Web Apps](../../cloud-notes/16-azure-devtools/283-azure-static-web-apps.md)

**Q1. [Easy] What is SWA good for?**

**A.** SPAs and static sites with CDN, HTTPS and CI/CD.

**Q2. [Medium] How does auth work?**

**A.** Built-in `/.auth` endpoints with providers like GitHub and Entra ID; roles feed route rules.

**Q3. [Hard] Managed Functions vs linked backend?**

**A.** Managed Functions are simple but limited; linking an App Service/Container App gives full runtime control, VNet integration and your own scaling.

## [284. Azure API Management](../../cloud-notes/16-azure-devtools/284-azure-api-management.md)

**Q1. [Easy] Why use APIM?**

**A.** Central auth, throttling, caching, versioning for APIs.

**Q2. [Medium] Subscription key vs JWT?**

**A.** Key identifies a consumer/product for quota; JWT proves user/app identity. Use both.

**Q3. [Hard] How to expose a private backend through APIM?**

**A.** Deploy APIM in VNet (internal/external mode, Developer or Premium tier) or use private endpoints so the backend has no public access.

## [285. Azure Application Insights for Node.js](../../cloud-notes/16-azure-devtools/285-azure-application-insights-for-nodejs.md)

**Q1. [Easy] What do you need to start?**

**A.** An Application Insights resource and its connection string.

**Q2. [Medium] How do you control cost?**

**A.** Sampling, daily cap, and reducing verbose logs.

**Q3. [Hard] How do you trace across NestJS and FastAPI services?**

**A.** OpenTelemetry W3C `traceparent` header propagation; both export to the same App Insights so Application Map links them.
