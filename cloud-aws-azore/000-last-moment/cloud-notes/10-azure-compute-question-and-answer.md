# Azure Compute Q&A

## Important scenario Q&A

**Q. An Azure release slot is healthy but production fails after swap. What differs?**

**A.** Compare slot-specific configuration, identity, dependencies and traffic paths. Test both environments and verify recovery after a controlled swap.

## [191. Azure Virtual Machines](../../cloud-notes/10-azure-compute/191-azure-virtual-machines.md)

**Q1. [Easy] Stopped vs deallocated?**

**A.** Stopped keeps the allocation and billing; deallocated releases compute and stops compute charges.

**Q2. [Medium] Availability Zone vs Set?**

**A.** Zones span datacenters in a region; sets spread across fault/update domains within one datacenter.

**Q3. [Hard] Deploy a Node.js app on VMs with high availability?**

**A.** Two+ VMs across zones behind a Standard Load Balancer or Application Gateway, health probes, a VMSS, managed DB, and GitHub Actions deploying via SSH or images.

## [192. VM Sizes + Pricing](../../cloud-notes/10-azure-compute/192-vm-sizes-pricing.md)

**Q1. [Easy] Which family for dev/test?**

**A.** B-series, cheapest for low average CPU.

**Q2. [Medium] Reservation vs Savings Plan?**

**A.** Reservation locks a specific size/region for more discount; Savings Plan commits to hourly spend with more flexibility.

**Q3. [Hard] Cut costs for a steady API plus nightly jobs?**

**A.** Reservation for the baseline, Spot for nightly jobs, right-size via Advisor metrics, auto-shutdown non-prod.

## [193. VM Scale Sets](../../cloud-notes/10-azure-compute/193-vm-scale-sets.md)

**Q1. [Easy] Why VMSS?**

**A.** Automatic scaling and self-healing of identical VMs.

**Q2. [Medium] Flexible vs Uniform?**

**A.** Flexible allows mixing VM types and standalone-like VMs and is the recommended mode; Uniform requires identical instances.

**Q3. [Hard] Zero-downtime rollout?**

**A.** Rolling upgrades with health probes/app health extension and max-surge; or bake new images and swap.

## [194. Azure App Service](../../cloud-notes/10-azure-compute/194-azure-app-service.md)

**Q1. [Easy] What is a Web App?**

**A.** A hosted app running in a plan's compute.

**Q2. [Medium] What are slots?**

**A.** Live staging instances of an app; swap for zero-downtime releases and rollback.

**Q3. [Hard] App Service vs AKS vs Functions for a NestJS API?**

**A.** App Service for simple always-on APIs with low ops; AKS for many microservices and custom orchestration; Functions for event-driven, bursty work.

## [195. App Service Plans](../../cloud-notes/10-azure-compute/195-app-service-plans.md)

**Q1. [Easy] Scale up vs out?**

**A.** Up = larger instance; out = more instances.

**Q2. [Medium] Why does cost not grow per app?**

**A.** You pay per plan instance; apps share it.

**Q3. [Hard] Choose a tier for production with slots and VNet?**

**A.** Premium v3 (or higher) with at least 2 instances, zone redundancy where supported, autoscale rules.

## [196. App Service Deployment](../../cloud-notes/10-azure-compute/196-app-service-deployment.md)

**Q1. [Easy] How to roll back?**

**A.** Swap the slots again.

**Q2. [Medium] Why OIDC login?**

**A.** No long-lived secret stored in GitHub.

**Q3. [Hard] Database migrations with swaps?**

**A.** Use backward-compatible (expand/contract) migrations so both versions work during swap.

## [197. Azure Functions (Serverless = Lambda)](../../cloud-notes/10-azure-compute/197-azure-functions-serverless.md)

**Q1. [Easy] What triggers a function?**

**A.** HTTP, timer, queue, blob, Event Grid, etc.

**Q2. [Medium] What are bindings?**

**A.** Declarative input/output connections to services, reducing boilerplate.

**Q3. [Hard] Consumption vs Premium?**

**A.** Consumption scales to zero but has cold starts and limits; Premium keeps pre-warmed instances and VNet integration at higher cost.

## [198. Azure Container Instances (ACI)](../../cloud-notes/10-azure-compute/198-azure-container-instances-aci.md)

**Q1. [Easy] What is ACI?**

**A.** Serverless single-container hosting without VMs.

**Q2. [Medium] Container group?**

**A.** Containers sharing lifecycle, network and volumes, like a Kubernetes pod.

**Q3. [Hard] ACI vs Container Apps vs AKS?**

**A.** ACI is simplest for jobs; Container Apps adds autoscale/ingress/revisions; AKS gives full Kubernetes control with highest ops cost.

## [199. Azure Kubernetes Service (AKS)](../../cloud-notes/10-azure-compute/199-azure-kubernetes-service-aks.md)

**Q1. [Easy] Who manages the control plane?**

**A.** Azure.

**Q2. [Medium] System vs user node pool?**

**A.** System pool runs critical add-ons (CoreDNS); user pools run your apps.

**Q3. [Hard] When avoid AKS?**

**A.** For a few services on a small team; App Service or Container Apps costs less operational effort.

## [200. AKS vs EKS](../../cloud-notes/10-azure-compute/200-aks-vs-eks.md)

**Q1. [Easy] Is the Kubernetes API different?**

**A.** No, both are conformant Kubernetes.

**Q2. [Medium] Pod IAM on each?**

**A.** EKS uses IRSA/Pod Identity; AKS uses Workload Identity federated with Entra.

**Q3. [Hard] Migrate EKS to AKS?**

**A.** Containerize config, move images to ACR, re-map identity/storage classes/ingress, use Helm/Terraform, move data with replication, shift traffic with DNS weights.

## [201. Azure Container Registry (ACR)](../../cloud-notes/10-azure-compute/201-azure-container-registry-acr.md)

**Q1. [Easy] What is ACR?**

**A.** Azure's managed private Docker/OCI registry, the equivalent of ECR.

**Q2. [Medium] How does AKS pull from ACR securely?**

**A.** AKS kubelet managed identity gets the `AcrPull` role (`--attach-acr`), so no image-pull secrets are needed.

**Q3. [Hard] How do you serve images fast to multi-region clusters?**

**A.** Premium SKU geo-replication gives one registry name with regional replicas; add private endpoints to keep pulls off the public internet.

## [202. Azure Batch](../../cloud-notes/10-azure-compute/202-azure-batch.md)

**Q1. [Easy] What is Azure Batch?**

**A.** A managed service to run parallel/HPC jobs on a pool of VMs.

**Q2. [Medium] Pool vs job vs task?**

**A.** Pool is the set of VMs, job groups tasks bound to a pool, a task is one command execution.

**Q3. [Hard] How do you cut cost for fault-tolerant jobs?**

**A.** Use Spot nodes with task retries, autoscale to zero, and keep data in Blob so nodes are disposable.

## [203. Azure Logic Apps](../../cloud-notes/10-azure-compute/203-azure-logic-apps.md)

**Q1. [Easy] What is Logic Apps?**

**A.** Low-code workflow automation with triggers, actions and connectors.

**Q2. [Medium] Logic Apps vs Functions?**

**A.** Logic Apps is declarative orchestration; Functions is code for custom logic. They are often combined.

**Q3. [Hard] Consumption vs Standard?**

**A.** Consumption is serverless multi-tenant, billed per action; Standard is single-tenant with VNet support, stateful/stateless workflows and predictable pricing.

## [204. Azure Spring Apps](../../cloud-notes/10-azure-compute/204-azure-spring-apps.md)

**Q1. [Easy] What is Azure Spring Apps?**

**A.** Managed hosting for Spring Boot microservices.

**Q2. [Medium] How is it different from App Service?**

**A.** It bundles Spring Cloud features (registry, config server, tracing) and app-level scaling.

**Q3. [Hard] How would you migrate off it?**

**A.** Containerize with a Dockerfile, push to ACR, deploy to Container Apps/AKS, replace registry/config with Kubernetes DNS and Azure App Configuration.
