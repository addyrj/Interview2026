# Advanced Q&A

## Important scenario Q&A

**Q. A GitOps controller reverses a manual fix. What is the repair path?**

**A.** Identify the source of truth, commit the intended state or use the documented exception process, and verify reconciliation.

## [456. GitOps with ArgoCD](../../devops-notes/20-advanced/456-gitops-with-argocd.md)

**Q. What is the main interview takeaway from GitOps with ArgoCD?**

**A.** GitOps uses declared desired state and a reconciler to converge the cluster. Git history provides reviewable change records.

**Q. How can you practise or verify this topic?**

**A.** Change a staging image digest in Git and observe health, sync and drift.

## [457. ArgoCD Setup Basics](../../devops-notes/20-advanced/457-argocd-setup-basics.md)

**Q. What is the main interview takeaway from ArgoCD Setup Basics?**

**A.** Argo CD applications bind a source revision and path to an authorized destination with a sync policy.

**Q. How can you practise or verify this topic?**

**A.** Create a staging app and confirm access restrictions, health and behavior when live state drifts.

## [458. Flux CD Basics](../../devops-notes/20-advanced/458-flux-cd-basics.md)

**Q. What is the main interview takeaway from Flux CD Basics?**

**A.** Flux reconciles declared sources and resources through Kubernetes controllers.

**Q. How can you practise or verify this topic?**

**A.** Update a fixture Git source or image value and inspect reconciliation status and events.

## [459. Infrastructure as Code (Terraform)](../../devops-notes/20-advanced/459-infrastructure-as-code-terraform.md)

**Q. What is the main interview takeaway from Infrastructure as Code (Terraform)?**

**A.** Infrastructure as code makes infrastructure changes reviewable and repeatable. State and credentials need protection.

**Q. How can you practise or verify this topic?**

**A.** Plan a small staging change and identify who reviews it, who applies it and how to recover.

## [460. Terraform Basics](../../devops-notes/20-advanced/460-terraform-basics.md)

**Q. What is the main interview takeaway from Terraform Basics?**

**A.** Terraform compares configuration, provider-reported resources and stored state to produce a plan.

**Q. How can you practise or verify this topic?**

**A.** Plan a version-controlled fixture and explain the effect of a change that forces replacement.

## [461. Terraform + GitHub Actions](../../devops-notes/20-advanced/461-terraform-github-actions.md)

**Q. What is the main interview takeaway from Terraform + GitHub Actions?**

**A.** Keep planning and application separate. Apply the reviewed plan using the intended workspace and protected credentials.

**Q. How can you practise or verify this topic?**

**A.** Have a pull request generate a plan, then test that apply requires the authorized environment path.

## [462. Ansible Basics](../../devops-notes/20-advanced/462-ansible-basics.md)

**Q. What is the main interview takeaway from Ansible Basics?**

**A.** Ansible applies tasks to inventory hosts. Idempotent modules make repeated runs converge predictably.

**Q. How can you practise or verify this topic?**

**A.** Apply a local fixture playbook twice and verify the second run needs no changes.

## [463. Ansible + GitHub Actions](../../devops-notes/20-advanced/463-ansible-github-actions.md)

**Q. What is the main interview takeaway from Ansible + GitHub Actions?**

**A.** Validate playbooks and scope remote credentials to the deployment environment.

**Q. How can you practise or verify this topic?**

**A.** Make a CI job lint and check a staging inventory before allowing a deployment run.

## [464. Secret Rotation in CI/CD](../../devops-notes/20-advanced/464-secret-rotation-in-ci-cd.md)

**Q. What is the main interview takeaway from Secret Rotation in CI/CD?**

**A.** Rotation needs an overlap period, validation of replacement credentials and revocation of the old credential.

**Q. How can you practise or verify this topic?**

**A.** Test a dummy credential rotation without dropping active deployments.

## [465. Dynamic Secrets (Vault)](../../devops-notes/20-advanced/465-dynamic-secrets-vault.md)

**Q. What is the main interview takeaway from Dynamic Secrets (Vault)?**

**A.** Vault dynamic secrets issue renewable or expiring credentials under a policy. Clients must handle expiry and renewal.

**Q. How can you practise or verify this topic?**

**A.** Use a nonproduction role to verify lease expiration and application reconnection.

## [466. Supply Chain Security](../../devops-notes/20-advanced/466-supply-chain-security.md)

**Q. What is the main interview takeaway from Supply Chain Security?**

**A.** Protect supply chains with trusted inputs, reviewed pinning, isolated builds, attestations and deployment verification.

**Q. How can you practise or verify this topic?**

**A.** Trace an image digest from a locked dependency set to its deployed provenance record.

## [467. SLSA Framework](../../devops-notes/20-advanced/467-slsa-framework.md)

**Q. What is the main interview takeaway from SLSA Framework?**

**A.** SLSA describes requirements for supply-chain integrity and provenance. Assess a concrete build system against the applicable track.

**Q. How can you practise or verify this topic?**

**A.** Identify who produces provenance and whether a consumer can verify its source and artifact identity.

## [468. Software Signing (cosign)](../../devops-notes/20-advanced/468-software-signing-cosign.md)

**Q. What is the main interview takeaway from Software Signing (cosign)?**

**A.** Signing binds artifact identity to a signer or workload identity. Verification policy must specify the trusted signer and artifact digest.

**Q. How can you practise or verify this topic?**

**A.** Sign a fixture artifact and verify that an altered artifact fails validation.

## [469. SBOM Generation](../../devops-notes/20-advanced/469-sbom-generation.md)

**Q. What is the main interview takeaway from SBOM Generation?**

**A.** An SBOM inventories components and versions for an artifact. Generate it for the actual built output and keep it with provenance.

**Q. How can you practise or verify this topic?**

**A.** Produce an SBOM for a staging image and trace a dependency finding back to a layer or package.

## [470. Dependency Review Action](../../devops-notes/20-advanced/470-dependency-review-action.md)

**Q. What is the main interview takeaway from Dependency Review Action?**

**A.** Dependency review compares pull request changes against policy. Define how findings are classified and exceptions expire.

**Q. How can you practise or verify this topic?**

**A.** Use a safe fixture change with a policy violation and verify the check blocks the merge.

## [471. Container Image Policy](../../devops-notes/20-advanced/471-container-image-policy.md)

**Q. What is the main interview takeaway from Container Image Policy?**

**A.** Admission rules can require approved registries, immutable references and verified signatures.

**Q. How can you practise or verify this topic?**

**A.** Test accepted and denied fixture manifests in a disposable admission-policy environment.

## [472. Policy as Code (OPA)](../../devops-notes/20-advanced/472-policy-as-code-opa.md)

**Q. What is the main interview takeaway from Policy as Code (OPA)?**

**A.** Policy as code makes decisions versionable and testable. Give policies clear data inputs and explicit denial reasons.

**Q. How can you practise or verify this topic?**

**A.** Write cases for allowed and denied deployment configurations and include both in policy CI.

## [473. Cost Optimization in CI/CD](../../devops-notes/20-advanced/473-cost-optimization-in-ci-cd.md)

**Q. What is the main interview takeaway from Cost Optimization in CI/CD?**

**A.** Measure runner time, storage, cache efficiency and duplicated builds before changing CI resources.

**Q. How can you practise or verify this topic?**

**A.** Compare cost and turnaround after limiting unnecessary builds and artifact retention.

## [474. Pipeline Performance](../../devops-notes/20-advanced/474-pipeline-performance.md)

**Q. What is the main interview takeaway from Pipeline Performance?**

**A.** Find the critical path and distinguish waiting from actual execution. Optimize measured bottlenecks first.

**Q. How can you practise or verify this topic?**

**A.** Record stage timings, remove duplicated setup, and compare cold and warm runs.

## [475. Large File Storage (Git LFS)](../../devops-notes/20-advanced/475-large-file-storage-git-lfs.md)

**Q. What is the main interview takeaway from Large File Storage (Git LFS)?**

**A.** Git LFS tracks large content as pointers. Runners must fetch required objects under the right authorization.

**Q. How can you practise or verify this topic?**

**A.** Confirm a build consumes the actual asset and fails clearly if checkout only contains its pointer.

## [476. Artifact Management](../../devops-notes/20-advanced/476-artifact-management.md)

**Q. What is the main interview takeaway from Artifact Management?**

**A.** Artifacts are outputs for later inspection or deployment. Pin identity, enforce access and choose retention based on purpose.

**Q. How can you practise or verify this topic?**

**A.** Promote the same verified digest across environments and prove it was built from the approved source.

## [477. Package Registry Strategy](../../devops-notes/20-advanced/477-package-registry-strategy.md)

**Q. What is the main interview takeaway from Package Registry Strategy?**

**A.** Registry strategy covers naming, ownership, retention, access and cross-environment promotion.

**Q. How can you practise or verify this topic?**

**A.** Define how a staging candidate becomes a production artifact without rebuilding it.

## [478. Internal Developer Platform](../../devops-notes/20-advanced/478-internal-developer-platform.md)

**Q. What is the main interview takeaway from Internal Developer Platform?**

**A.** An internal developer platform exposes supported workflows through self-service interfaces with defaults and ownership.

**Q. How can you practise or verify this topic?**

**A.** Design a path for onboarding one API service and measure time to first successful deploy.

## [479. Developer Experience (DevEx)](../../devops-notes/20-advanced/479-developer-experience-devex.md)

**Q. What is the main interview takeaway from Developer Experience (DevEx)?**

**A.** Developer experience spans setup, feedback loops, documentation and reliability. Measure outcomes alongside developer feedback.

**Q. How can you practise or verify this topic?**

**A.** Gather onboarding friction and use time to first passing build as one signal.

## [480. Platform Engineering Basics](../../devops-notes/20-advanced/480-platform-engineering-basics.md)

**Q. What is the main interview takeaway from Platform Engineering Basics?**

**A.** Platform engineering treats internal capabilities as a product. Use developer feedback, adoption and reliability to guide scope.

**Q. How can you practise or verify this topic?**

**A.** Define a paved path for one type of app and how exceptions are supported.
