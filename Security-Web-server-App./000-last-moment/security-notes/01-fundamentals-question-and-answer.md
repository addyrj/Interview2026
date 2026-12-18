# Fundamentals Q&A

## Important scenario Q&A

**Q. A new export feature is added. Where do you start the threat review?**

**A.** Map the actors, sensitive data, trusted boundaries and effects. Choose a control and one verification test for each material risk.

## [001. What is Security + Why it Matters](../../security-notes/01-fundamentals/001-what-is-security-why-it-matters.md)

**Q. What should you secure first?**

**A.** Start with high-impact assets and the boundaries that can expose or modify them.

**Q. How would you verify the defense?**

**A.**

- List the data and actions that matter.
- Place a server-side policy check before each protected action.
- Exercise a permitted and a denied request.

## [002. CIA Triad](../../security-notes/01-fundamentals/002-cia-triad.md)

**Q. Can encryption by itself protect all three properties?**

**A.** Encryption helps confidentiality. Integrity also needs authenticated data and controlled writes, and availability needs capacity and recovery.

**Q. How would you verify the defense?**

**A.**

- Restrict export access.
- Validate changes and audit them.
- Restore a representative backup in a safe environment.

## [003. Authentication vs Authorization](../../security-notes/01-fundamentals/003-authentication-vs-authorization.md)

**Q. How would you test the difference?**

**A.** Test an unauthenticated request, an authenticated owner, and an authenticated user from a different tenant.

**Q. How would you verify the defense?**

**A.**

- Resolve identity from the verified session.
- Bind the tenant on the server.
- Deny access unless the policy permits the requested resource and action.

## [004. Threat vs Vulnerability vs Risk](../../security-notes/01-fundamentals/004-threat-vs-vulnerability-vs-risk.md)

**Q. Can the same weakness have different priority in two systems?**

**A.** Yes. Public exposure, privileges, reachable data and compensating controls can change the risk materially.

**Q. How would you verify the defense?**

**A.**

- Identify affected assets.
- Evaluate exposure and impact.
- Record an owner and deadline for mitigation.

## [005. Attack Surface — What it Means](../../security-notes/01-fundamentals/005-attack-surface-what-it-means.md)

**Q. Does an internal URL remove the need for authorization?**

**A.** Internal services still need controls commensurate with the data and actions they expose.

**Q. How would you verify the defense?**

**A.**

- Inventory externally reachable endpoints.
- Remove unnecessary interfaces.
- Validate access at the deployed boundary.

## [006. Defense in Depth](../../security-notes/01-fundamentals/006-defense-in-depth.md)

**Q. How do you test independent layers?**

**A.** In a trusted fixture, exercise the application policy directly and verify the data boundary also enforces scope.

**Q. How would you verify the defense?**

**A.**

- Authenticate at the entry.
- Authorize per resource in the application.
- Scope database access and log denials.

## [007. Principle of Least Privilege](../../security-notes/01-fundamentals/007-principle-of-least-privilege.md)

**Q. Where should migration permissions live?**

**A.** Use a distinct migration identity with controlled execution. The normal application identity should have only runtime grants.

**Q. How would you verify the defense?**

**A.**

- Identify required operations.
- Assign a narrow runtime identity.
- Test both included and excluded permissions.

## [008. Security by Design](../../security-notes/01-fundamentals/008-security-by-design.md)

**Q. Give a testable security requirement.**

**A.** Every invoice, cache entry and export must be scoped to the authenticated tenant.

**Q. How would you verify the defense?**

**A.**

- Map data flows.
- Define authorization invariants.
- Add negative acceptance tests before release.

## [009. Zero Trust Architecture](../../security-notes/01-fundamentals/009-zero-trust-architecture.md)

**Q. Does mutual TLS alone implement zero trust?**

**A.** Mutual TLS can establish identities. The receiving service still needs an authorization policy for the requested action.

**Q. How would you verify the defense?**

**A.**

- Authenticate workloads.
- Grant explicit resource access.
- Log decisions and review them as context changes.

## [010. OWASP — What it is + Why Important](../../security-notes/01-fundamentals/010-owasp-what-it-is-why-important.md)

**Q. How would you use OWASP during a design review?**

**A.** Map relevant risks to trust boundaries, preventive controls, owners and regression tests.

**Q. How would you verify the defense?**

**A.**

- Use the risk list to start a review.
- Consult implementation guidance.
- Define evidence and tests for chosen controls.

## [011. OWASP Top 10 — Overview](../../security-notes/01-fundamentals/011-owasp-top-10-overview.md)

**Q. What does a Top 10 review leave to your threat model?**

**A.** Asset-specific risks, combinations of weaknesses and deployment assumptions still need their own analysis.

**Q. How would you verify the defense?**

**A.**

- State the edition.
- Select risks using the application's threat model.
- Add independent tests for key controls.

## [012. CVE + CWE — What they Mean](../../security-notes/01-fundamentals/012-cve-cwe-what-they-mean.md)

**Q. Can one CWE correspond to many CVEs?**

**A.** Yes. Many vulnerability records can share one underlying weakness category.

**Q. How would you verify the defense?**

**A.**

- Confirm the installed artifact and advisory.
- Check affected versions and reachability.
- Document remediation and retest.

## [013. Penetration Testing Basics](../../security-notes/01-fundamentals/013-penetration-testing-basics.md)

**Q. What belongs in the rules of engagement?**

**A.** Systems, dates, permitted methods, data handling, stop conditions, and incident contacts.

**Q. How would you verify the defense?**

**A.**

- Agree on systems and allowed methods.
- Use controlled fixtures where practical.
- Report impact and verify the fix.

## [014. Security Audit Basics](../../security-notes/01-fundamentals/014-security-audit-basics.md)

**Q. What is evidence that access reviews operate?**

**A.** A sampled history of completed reviews, resulting removals, and approval records can demonstrate operation.

**Q. How would you verify the defense?**

**A.**

- Define the control.
- Collect current representative evidence.
- Record findings, ownership and retest status.

## [015. Bug Bounty Programs](../../security-notes/01-fundamentals/015-bug-bounty-programs.md)

**Q. How does a bounty differ from a contracted audit?**

**A.** A bounty usually accepts eligible reports under program rules. An audit assesses agreed controls and evidence on a defined schedule.

**Q. How would you verify the defense?**

**A.**

- Publish scope and a reporting channel.
- Protect evidence.
- Triage and coordinate fixes before disclosure.
