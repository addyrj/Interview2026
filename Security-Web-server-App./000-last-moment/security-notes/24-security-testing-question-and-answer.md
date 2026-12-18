# Security Testing Q&A

## Important scenario Q&A

**Q. How do you test an authorization fix without touching live customer data?**

**A.** Use isolated fixtures with explicit expected outcomes for multiple roles and resource owners. Assert denials produce no state changes and preserve the case as a regression test.

## [476. Security Testing — Types](../../security-notes/24-security-testing/476-security-testing-types.md)

**Q. What should you remember about Security Testing — Types?**

**A.** Combine design review, source analysis, runtime checks and regression tests according to risk.

**Q. How would you verify the defense?**

**A.**

- Map one sensitive endpoint to a distinct check at each relevant layer.

## [477. SAST Tools (SonarQube, ESLint Security)](../../security-notes/24-security-testing/477-sast-tools-sonarqube-eslint-security.md)

**Q. What should you remember about SAST Tools (SonarQube, ESLint Security)?**

**A.** Static analysis provides source findings that need triage and context.

**Q. How would you verify the defense?**

**A.**

- Use a fixed fixture to verify the analysis flags a weak pattern and recognizes the safe rewrite.

## [478. DAST Tools (OWASP ZAP, Burp Suite)](../../security-notes/24-security-testing/478-dast-tools-owasp-zap-burp-suite.md)

**Q. What should you remember about DAST Tools (OWASP ZAP, Burp Suite)?**

**A.** Dynamic analysis observes a running service and needs a clearly defined authorized scope.

**Q. How would you verify the defense?**

**A.**

- Review passive findings on a local fixture and retest the defensive fix.

## [479. Penetration Testing Basics](../../security-notes/24-security-testing/479-penetration-testing-basics.md)

**Q. What should you remember about Penetration Testing Basics?**

**A.** A penetration assessment starts with agreed scope, data handling, evidence and stop conditions.

**Q. How would you verify the defense?**

**A.**

- Draft rules of engagement for a local fixture and review how findings will be remediated.

## [480. Manual Code Review for Security](../../security-notes/24-security-testing/480-manual-code-review-for-security.md)

**Q. What should you remember about Manual Code Review for Security?**

**A.** Manual review traces untrusted data to sinks and identifies sensitive actions and missing invariants.

**Q. How would you verify the defense?**

**A.**

- Review a route and record whether validation, authorization and safe output apply.

## [481. Dependency Vulnerability Scanning](../../security-notes/24-security-testing/481-dependency-vulnerability-scanning.md)

**Q. What should you remember about Dependency Vulnerability Scanning?**

**A.** Dependency scans need a representative lockfile and the installed or shipped artifact where applicable.

**Q. How would you verify the defense?**

**A.**

- Verify a patched rebuild removed a fixture finding.

## [482. npm audit — Complete Guide](../../security-notes/24-security-testing/482-npm-audit-complete-guide.md)

**Q. What should you remember about npm audit — Complete Guide?**

**A.** Use npm audit results to identify affected paths and test fixes deliberately.

**Q. How would you verify the defense?**

**A.**

- Compare a fixture lockfile before and after a controlled dependency update.

## [483. Snyk — Complete Guide](../../security-notes/24-security-testing/483-snyk-complete-guide.md)

**Q. What should you remember about Snyk — Complete Guide?**

**A.** Use Snyk findings to trace affected dependency paths and decide remediation under a documented policy.

**Q. How would you verify the defense?**

**A.**

- Confirm a controlled dependency update resolves the finding in the rebuilt test artifact.

## [484. OWASP ZAP Basics](../../security-notes/24-security-testing/484-owasp-zap-basics.md)

**Q. What should you remember about OWASP ZAP Basics?**

**A.** OWASP ZAP can passively inspect HTTP traffic within an authorized scope.

**Q. How would you verify the defense?**

**A.**

- Record a passive header finding on a local fixture and verify the corrected response.

## [485. Burp Suite Basics](../../security-notes/24-security-testing/485-burp-suite-basics.md)

**Q. What should you remember about Burp Suite Basics?**

**A.** Burp Suite can inspect authorized browser traffic for review and debugging.

**Q. How would you verify the defense?**

**A.**

- Read a local fixture response and verify session-cookie flags independently.

## [486. Security Headers Testing](../../security-notes/24-security-testing/486-security-headers-testing.md)

**Q. What should you remember about Security Headers Testing?**

**A.** Test security headers on actual browser-facing responses and across status codes.

**Q. How would you verify the defense?**

**A.**

- Check a document and an error response for the intended policy and MIME metadata.

## [487. SSL Testing (SSL Labs)](../../security-notes/24-security-testing/487-ssl-testing-ssl-labs.md)

**Q. What should you remember about SSL Testing (SSL Labs)?**

**A.** TLS assessments show externally negotiated behavior and certificate details.

**Q. How would you verify the defense?**

**A.**

- Validate an authorized staging certificate and record the server-side change that addresses any finding.

## [488. API Security Testing](../../security-notes/24-security-testing/488-api-security-testing.md)

**Q. What should you remember about API Security Testing?**

**A.** API security tests should cover authentication, authorization, invalid shapes, quotas and error disclosure.

**Q. How would you verify the defense?**

**A.**

- Test one authorized read and one denied read for each sensitive object type.

## [489. Fuzzing Basics](../../security-notes/24-security-testing/489-fuzzing-basics.md)

**Q. What should you remember about Fuzzing Basics?**

**A.** Fuzz tests vary benign inputs to exercise parser robustness and invariants in a controlled harness.

**Q. How would you verify the defense?**

**A.**

- Generate boundary lengths and malformed fixture records and assert bounded, controlled failure.

## [490. Security Regression Testing](../../security-notes/24-security-testing/490-security-regression-testing.md)

**Q. What should you remember about Security Regression Testing?**

**A.** Convert each repaired finding into a deterministic control regression test.

**Q. How would you verify the defense?**

**A.**

- Run the test before and after a fix and record the expected policy decision.
