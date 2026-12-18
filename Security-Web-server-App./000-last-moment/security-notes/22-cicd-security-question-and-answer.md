# Cicd Security Q&A

## Important scenario Q&A

**Q. An untrusted PR job can access publishing credentials. What do you change?**

**A.** Separate untrusted test jobs from protected deployment jobs. Restrict workflow permissions and verify a fixture PR cannot read protected values.

## [441. CI/CD Security — Overview](../../security-notes/22-cicd-security/441-ci-cd-security-overview.md)

**Q. What should you remember about CI/CD Security — Overview?**

**A.** Secure pipelines protect source, build boundaries, credentials and artifact promotion.

**Q. How would you verify the defense?**

**A.**

- Trace one trusted change from commit through verified deployment.

## [442. GitHub Actions Security](../../security-notes/22-cicd-security/442-github-actions-security.md)

**Q. What should you remember about GitHub Actions Security?**

**A.** Treat workflow inputs as untrusted, pin dependencies deliberately and scope job permissions.

**Q. How would you verify the defense?**

**A.**

- Verify an untrusted pull request cannot reach deployment secrets.

## [443. Secrets in GitHub Actions](../../security-notes/22-cicd-security/443-secrets-in-github-actions.md)

**Q. What should you remember about Secrets in GitHub Actions?**

**A.** Inject secrets only into the jobs and environments that need them.

**Q. How would you verify the defense?**

**A.**

- Use a dummy value to verify logs and artifacts do not disclose it.

## [444. GITHUB_TOKEN Security](../../security-notes/22-cicd-security/444-github-token-security.md)

**Q. What should you remember about GITHUB_TOKEN Security?**

**A.** Scope GITHUB_TOKEN through explicit workflow or job permissions.

**Q. How would you verify the defense?**

**A.**

- Confirm a test job performing read-only work cannot write to the repository.

## [445. Dependency Scanning](../../security-notes/22-cicd-security/445-dependency-scanning.md)

**Q. What should you remember about Dependency Scanning?**

**A.** Scan direct and transitive dependencies and review findings in the deployed context.

**Q. How would you verify the defense?**

**A.**

- Record a finding, its owner, fixed version and verification.

## [446. SAST — Static Analysis](../../security-notes/22-cicd-security/446-sast-static-analysis.md)

**Q. What should you remember about SAST — Static Analysis?**

**A.** SAST inspects code without executing the application.

**Q. How would you verify the defense?**

**A.**

- Review a seeded insecure fixture statically and verify the safe variant no longer triggers the relevant finding.

## [447. DAST — Dynamic Analysis](../../security-notes/22-cicd-security/447-dast-dynamic-analysis.md)

**Q. What should you remember about DAST — Dynamic Analysis?**

**A.** DAST observes a running application. Use authorized fixtures and defensive checks.

**Q. How would you verify the defense?**

**A.**

- Verify status, authentication and response metadata against a known local build.

## [448. Container Image Scanning](../../security-notes/22-cicd-security/448-container-image-scanning.md)

**Q. What should you remember about Container Image Scanning?**

**A.** Container scanners identify packages and configuration in a built artifact.

**Q. How would you verify the defense?**

**A.**

- Scan the exact deployed digest and verify rebuilt findings are resolved.

## [449. Infrastructure as Code Scanning](../../security-notes/22-cicd-security/449-infrastructure-as-code-scanning.md)

**Q. What should you remember about Infrastructure as Code Scanning?**

**A.** IaC scanning flags risky intended configuration before deployment.

**Q. How would you verify the defense?**

**A.**

- Verify a public-by-default fixture is rejected by the policy check.

## [450. Signed Commits](../../security-notes/22-cicd-security/450-signed-commits.md)

**Q. What should you remember about Signed Commits?**

**A.** Signed commits help verify the signer under repository policy.

**Q. How would you verify the defense?**

**A.**

- Check verification status and explain who is authorized to merge.

## [451. Branch Protection Rules](../../security-notes/22-cicd-security/451-branch-protection-rules.md)

**Q. What should you remember about Branch Protection Rules?**

**A.** Branch rules enforce reviews and required checks. Evaluate bypass permissions separately.

**Q. How would you verify the defense?**

**A.**

- Try an authorized fixture change with an incomplete check and confirm it cannot merge.

## [452. Code Review Security](../../security-notes/22-cicd-security/452-code-review-security.md)

**Q. What should you remember about Code Review Security?**

**A.** Security review focuses on data flow, authorities, dependency changes and failure behavior.

**Q. How would you verify the defense?**

**A.**

- Trace one new endpoint from input to side effects and capture negative test cases.

## [453. Dependency Updates (Dependabot)](../../security-notes/22-cicd-security/453-dependency-updates-dependabot.md)

**Q. What should you remember about Dependency Updates (Dependabot)?**

**A.** Dependency update automation creates changes that still need review and tests.

**Q. How would you verify the defense?**

**A.**

- Check an update resolves the targeted finding and preserves deployment behavior.

## [454. npm audit](../../security-notes/22-cicd-security/454-npm-audit.md)

**Q. What should you remember about npm audit?**

**A.** npm audit reports known advisories for the dependency tree. Some fixes can change compatibility.

**Q. How would you verify the defense?**

**A.**

- Review a fixture advisory and test the lockfile after remediation.

## [455. Snyk Integration](../../security-notes/22-cicd-security/455-snyk-integration.md)

**Q. What should you remember about Snyk Integration?**

**A.** Integrate dependency scanning under a scoped identity and define finding policy.

**Q. How would you verify the defense?**

**A.**

- Use a safe fixture result to test failure thresholds and exception expiry.

## [456. Supply Chain Security (SLSA)](../../security-notes/22-cicd-security/456-supply-chain-security-slsa.md)

**Q. What should you remember about Supply Chain Security (SLSA)?**

**A.** SLSA addresses supply-chain integrity and verifiable provenance requirements.

**Q. How would you verify the defense?**

**A.**

- Verify an artifact can be tied to its intended source and build system.

## [457. Artifact Signing](../../security-notes/22-cicd-security/457-artifact-signing.md)

**Q. What should you remember about Artifact Signing?**

**A.** Artifact signatures bind artifact identity to a signer under a verification policy.

**Q. How would you verify the defense?**

**A.**

- Sign a fixture artifact and test a modified copy is rejected.

## [458. Secure Build Environment](../../security-notes/22-cicd-security/458-secure-build-environment.md)

**Q. What should you remember about Secure Build Environment?**

**A.** An isolated build limits credential access, mutable inputs and cross-job interference.

**Q. How would you verify the defense?**

**A.**

- Verify an untrusted test job cannot read a previous deployment workspace.

## [459. CD Pipeline Security](../../security-notes/22-cicd-security/459-cd-pipeline-security.md)

**Q. What should you remember about CD Pipeline Security?**

**A.** A secure release promotes a verified artifact with restricted credentials and an audit trail.

**Q. How would you verify the defense?**

**A.**

- Compare the approved digest with the one actually deployed.

## [460. Rollback Security](../../security-notes/22-cicd-security/460-rollback-security.md)

**Q. What should you remember about Rollback Security?**

**A.** Rollback should target an approved revision with compatible data and configuration.

**Q. How would you verify the defense?**

**A.**

- Rehearse a staging rollback and verify the older version is allowed.
