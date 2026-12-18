# Owasp Top10 Q&A

## Important scenario Q&A

**Q. A team passes its OWASP checklist but private records still leak. What did the review miss?**

**A.** Use application-specific permission tests and trace data end to end. Assign evidence and an owner to each important control.

## [016. A01 — Broken Access Control](../../security-notes/02-owasp-top10/016-a01-broken-access-control.md)

**Q. Why do opaque IDs fail as an authorization control?**

**A.** They reduce guessing but do not establish the requester's entitlement to a record.

**Q. How would you verify the defense?**

**A.**

- Use server-derived tenant identity.
- Authorize the action on that resource.
- Test a same-tenant success and cross-tenant denial.

## [017. A02 — Cryptographic Failures](../../security-notes/02-owasp-top10/017-a02-cryptographic-failures.md)

**Q. How does password storage differ from field encryption?**

**A.** Passwords use salted, adaptive password verification. Reversible encryption is for fields the application truly needs to recover.

**Q. How would you verify the defense?**

**A.**

- Classify data.
- Encrypt using vetted facilities.
- Separate, restrict and rotate keys as appropriate.

## [018. A03 — Injection Attacks](../../security-notes/02-owasp-top10/018-a03-injection-attacks.md)

**Q. Does input validation replace parameterization?**

**A.** Validation enforces the data contract. Parameterization preserves the boundary between SQL instructions and values.

**Q. How would you verify the defense?**

**A.**

- Bind values as parameters.
- Allowlist structural choices when they cannot be bound.
- Restrict the execution account.

## [019. A04 — Insecure Design](../../security-notes/02-owasp-top10/019-a04-insecure-design.md)

**Q. How does insecure design differ from a coding mistake?**

**A.** A coding mistake violates a requirement. Insecure design can leave the necessary requirement absent or insufficient.

**Q. How would you verify the defense?**

**A.**

- Define financial invariants.
- Design independent review for high-impact operations.
- Test ambiguous and rejected cases.

## [020. A05 — Security Misconfiguration](../../security-notes/02-owasp-top10/020-a05-security-misconfiguration.md)

**Q. Why might a source review miss this issue?**

**A.** Live deployment values, proxies and environment overrides can differ from the checked-in defaults.

**Q. How would you verify the defense?**

**A.**

- Declare environment configuration in reviewable form.
- Disable unused interfaces.
- Smoke-test the externally reachable deployment.

## [021. A06 — Vulnerable Components](../../security-notes/02-owasp-top10/021-a06-vulnerable-components.md)

**Q. Why inspect the deployed image as well as the manifest?**

**A.** The image may contain transitive dependencies, OS packages and an older build than the manifest suggests.

**Q. How would you verify the defense?**

**A.**

- Inventory the shipped artifact.
- Confirm affected versions.
- Rebuild and verify the deployed digest after remediation.

## [022. A07 — Auth Failures](../../security-notes/02-owasp-top10/022-a07-auth-failures.md)

**Q. Why cover recovery in the authentication threat model?**

**A.** Recovery can grant the same account access as sign-in and often depends on a different proof of identity.

**Q. How would you verify the defense?**

**A.**

- Use strong verification.
- Expire and consume reset tokens once.
- Test recovery and account state changes.

## [023. A08 — Software + Data Integrity](../../security-notes/02-owasp-top10/023-a08-software-data-integrity.md)

**Q. What does a digest prove by itself?**

**A.** It identifies bytes. Trusted signing and provenance help establish who built them and from what approved inputs.

**Q. How would you verify the defense?**

**A.**

- Pin immutable identities.
- Verify provenance and signer policy.
- Gate promotion on verification.

## [024. A09 — Logging + Monitoring Failures](../../security-notes/02-owasp-top10/024-a09-logging-monitoring-failures.md)

**Q. Should raw access tokens appear in audit logs?**

**A.** No. Use an opaque correlation ID and the minimum identity needed for investigation.

**Q. How would you verify the defense?**

**A.**

- Record actor, decision and correlation ID with redaction.
- Define actionable alerts.
- Rehearse triage.

## [025. A10 — Server-Side Request Forgery](../../security-notes/02-owasp-top10/025-a10-server-side-request-forgery.md)

**Q. Is checking the initial URL sufficient?**

**A.** Apply destination policy throughout the request lifecycle, including DNS resolution, redirect handling and network egress.

**Q. How would you verify the defense?**

**A.**

- Prefer predefined destinations.
- Enforce outbound network policy.
- Validate resolved addresses and redirects wherever dynamic fetch is required.
