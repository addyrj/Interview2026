# Secrets Q&A

## Important scenario Q&A

**Q. A rotated secret still appears in logs. What should the incident response include?**

**A.** Revoke the exposed value, identify affected copies and restrict access. Fix redaction and verify the replacement does not enter logs, images or artifacts.

## [329. Secrets Management — Why Critical](../../security-notes/17-secrets/329-secrets-management-why-critical.md)

**Q. What should you remember about Secrets Management — Why Critical?**

**A.** Manage secrets across issuance, delivery, lifetime, rotation and revocation.

**Q. How would you verify the defense?**

**A.**

- Create an inventory with consumers and owners before rotating a staging credential.

## [330. Never Hardcode Secrets](../../security-notes/17-secrets/330-never-hardcode-secrets.md)

**Q. What should you remember about Never Hardcode Secrets?**

**A.** Keep credentials outside source and artifacts. Retrieve them under a scoped workload identity.

**Q. How would you verify the defense?**

**A.**

- Check a fixture pipeline can run with injected credentials without persisting them.

## [331. Environment Variables — Risks](../../security-notes/17-secrets/331-environment-variables-risks.md)

**Q. What should you remember about Environment Variables — Risks?**

**A.** Environment variables can surface in process and debugging tools.

**Q. How would you verify the defense?**

**A.**

- Verify crash reports and application logs redact protected values.

## [332. .env File Security](../../security-notes/17-secrets/332-env-file-security.md)

**Q. What should you remember about .env File Security?**

**A.** Local environment files need restricted access and separate dummy templates.

**Q. How would you verify the defense?**

**A.**

- Commit a names-only example and confirm real local values are ignored.

## [333. .gitignore for Secrets](../../security-notes/17-secrets/333-gitignore-for-secrets.md)

**Q. What should you remember about .gitignore for Secrets?**

**A.** Git ignore rules reduce accidental tracking of new files. Previously tracked data needs incident handling.

**Q. How would you verify the defense?**

**A.**

- Confirm a fixture file is ignored and inspect its tracking status.

## [334. Git History — Secret Leaks](../../security-notes/17-secrets/334-git-history-secret-leaks.md)

**Q. What should you remember about Git History — Secret Leaks?**

**A.** Treat a leaked credential as exposed even if repository history is later cleaned.

**Q. How would you verify the defense?**

**A.**

- Revoke it, review use and coordinate any necessary history remediation.

## [335. git-secrets Tool](../../security-notes/17-secrets/335-git-secrets-tool.md)

**Q. What should you remember about git-secrets Tool?**

**A.** Secret detection tools identify recognizable credential patterns in commits.

**Q. How would you verify the defense?**

**A.**

- Use a fake credential fixture and verify detection and exception handling.

## [336. AWS Secrets Manager](../../security-notes/17-secrets/336-aws-secrets-manager.md)

**Q. What should you remember about AWS Secrets Manager?**

**A.** Use AWS Secrets Manager with scoped retrieval and a planned rotation contract.

**Q. How would you verify the defense?**

**A.**

- Verify a test workload can read its own secret only.

## [337. AWS Parameter Store](../../security-notes/17-secrets/337-aws-parameter-store.md)

**Q. What should you remember about AWS Parameter Store?**

**A.** Parameter Store holds configuration including protected values when configured appropriately.

**Q. How would you verify the defense?**

**A.**

- Separate protected parameters from public settings and test access by path.

## [338. HashiCorp Vault Basics](../../security-notes/17-secrets/338-hashicorp-vault-basics.md)

**Q. What should you remember about HashiCorp Vault Basics?**

**A.** Vault can issue leased credentials under policy and audit their use.

**Q. How would you verify the defense?**

**A.**

- Verify renewal and expiry with a test role.

## [339. Doppler Secrets Manager](../../security-notes/17-secrets/339-doppler-secrets-manager.md)

**Q. What should you remember about Doppler Secrets Manager?**

**A.** A central secret manager controls how applications receive environment-specific values.

**Q. How would you verify the defense?**

**A.**

- Verify a preview environment cannot retrieve production values.

## [340. Secret Rotation Strategy](../../security-notes/17-secrets/340-secret-rotation-strategy.md)

**Q. What should you remember about Secret Rotation Strategy?**

**A.** Rotate with overlap, validation and revocation where supported.

**Q. How would you verify the defense?**

**A.**

- Exercise rotation in staging and monitor consumer health.

## [341. API Keys in Frontend — Risks](../../security-notes/17-secrets/341-api-keys-in-frontend-risks.md)

**Q. What should you remember about API Keys in Frontend — Risks?**

**A.** Browser bundles are public to their recipients. Keep privileged keys on a backend.

**Q. How would you verify the defense?**

**A.**

- Inspect a built fixture bundle for a dummy server-only value.

## [342. Exposing Secrets in Logs](../../security-notes/17-secrets/342-exposing-secrets-in-logs.md)

**Q. What should you remember about Exposing Secrets in Logs?**

**A.** Use field allowlists and redaction before events reach log sinks.

**Q. How would you verify the defense?**

**A.**

- Pass a dummy secret through a failure fixture and search captured records.

## [343. Docker Secrets](../../security-notes/17-secrets/343-docker-secrets.md)

**Q. What should you remember about Docker Secrets?**

**A.** Deliver Docker secrets with the intended runtime mechanism and least privilege.

**Q. How would you verify the defense?**

**A.**

- Check a secret is available only inside the authorized live workload.

## [344. GitHub Secrets](../../security-notes/17-secrets/344-github-secrets.md)

**Q. What should you remember about GitHub Secrets?**

**A.** Scope GitHub Actions secrets to the smallest applicable repository or environment.

**Q. How would you verify the defense?**

**A.**

- Ensure untrusted pull request jobs cannot access protected deployment values.

## [345. Secret Scanning in CI/CD](../../security-notes/17-secrets/345-secret-scanning-in-ci-cd.md)

**Q. What should you remember about Secret Scanning in CI/CD?**

**A.** Secret scanning should catch violations early and define a response when a finding is real.

**Q. How would you verify the defense?**

**A.**

- Verify a dummy secret blocks the intended check and report owners know who revokes credentials.
