# Compliance Q&A

## Important scenario Q&A

**Q. A user deletion removed the primary record but it persists in exports. How do you audit it?**

**A.** Trace derived stores and retention exceptions with the responsible team. Exercise synthetic deletion through search, exports and caches, then record the outcome.

## [461. GDPR Basics for Developers](../../security-notes/23-compliance/461-gdpr-basics-for-developers.md)

**Q. What should you remember about GDPR Basics for Developers?**

**A.** Translate applicable privacy obligations into data inventory, access and lifecycle controls.

**Q. How would you verify the defense?**

**A.**

- Review one user data flow with the privacy owner and record its purpose and retention.

## [462. GDPR — What Data to Protect](../../security-notes/23-compliance/462-gdpr-what-data-to-protect.md)

**Q. What should you remember about GDPR — What Data to Protect?**

**A.** Identify direct identifiers and data that can become identifying in combination.

**Q. How would you verify the defense?**

**A.**

- Classify sample fields, derived records and logs against the organization's privacy policy.

## [463. Data Minimization Principle](../../security-notes/23-compliance/463-data-minimization-principle.md)

**Q. What should you remember about Data Minimization Principle?**

**A.** Collect and retain only fields needed for a defined purpose.

**Q. How would you verify the defense?**

**A.**

- Remove a nonessential field from a fixture flow and verify downstream behavior.

## [464. Right to Erasure (Delete User Data)](../../security-notes/23-compliance/464-right-to-erasure-delete-user-data.md)

**Q. What should you remember about Right to Erasure (Delete User Data)?**

**A.** An erasure process needs identity verification, exceptions review and propagation to derived systems.

**Q. How would you verify the defense?**

**A.**

- Exercise deletion using a synthetic account across storage, indexes and caches.

## [465. Data Portability](../../security-notes/23-compliance/465-data-portability.md)

**Q. What should you remember about Data Portability?**

**A.** A data export should use an approved structured format with access controls and a clear scope.

**Q. How would you verify the defense?**

**A.**

- Verify a fixture export includes only the requesting principal's eligible records.

## [466. Privacy Policy Requirements](../../security-notes/23-compliance/466-privacy-policy-requirements.md)

**Q. What should you remember about Privacy Policy Requirements?**

**A.** A privacy notice should reflect actual practices and be reviewed by the responsible team.

**Q. How would you verify the defense?**

**A.**

- Compare a data flow inventory with the notice and record discrepancies.

## [467. Cookie Consent Implementation](../../security-notes/23-compliance/467-cookie-consent-implementation.md)

**Q. What should you remember about Cookie Consent Implementation?**

**A.** Apply consent controls to categories that require them under applicable policy.

**Q. How would you verify the defense?**

**A.**

- Verify a fixture tracker remains inactive until the intended preference permits it.

## [468. PCI DSS Basics (Payment Security)](../../security-notes/23-compliance/468-pci-dss-basics-payment-security.md)

**Q. What should you remember about PCI DSS Basics (Payment Security)?**

**A.** Payment security starts with understanding cardholder-data scope and minimizing direct handling.

**Q. How would you verify the defense?**

**A.**

- Map a payment tokenization flow and confirm card data stays out of application logs.

## [469. SOC 2 Basics](../../security-notes/23-compliance/469-soc-2-basics.md)

**Q. What should you remember about SOC 2 Basics?**

**A.** SOC 2 work connects system boundaries, criteria, controls and operating evidence.

**Q. How would you verify the defense?**

**A.**

- Gather a sample of access review evidence and trace resulting remediation.

## [470. ISO 27001 Basics](../../security-notes/23-compliance/470-iso-27001-basics.md)

**Q. What should you remember about ISO 27001 Basics?**

**A.** ISO 27001 centers on an information security management system with risk treatment and evidence.

**Q. How would you verify the defense?**

**A.**

- Map one risk to an owner, selected control and verification outcome.

## [471. HIPAA Basics (Health Data)](../../security-notes/23-compliance/471-hipaa-basics-health-data.md)

**Q. What should you remember about HIPAA Basics (Health Data)?**

**A.** Health data protections depend on applicable obligations and the organization's role.

**Q. How would you verify the defense?**

**A.**

- Trace a synthetic clinical record and review access, disclosure and audit policy with the responsible team.

## [472. Data Classification](../../security-notes/23-compliance/472-data-classification.md)

**Q. What should you remember about Data Classification?**

**A.** Data classification determines handling requirements and access expectations.

**Q. How would you verify the defense?**

**A.**

- Classify a fixture field and map its label to storage, transport and logging rules.

## [473. Data Retention Policy](../../security-notes/23-compliance/473-data-retention-policy.md)

**Q. What should you remember about Data Retention Policy?**

**A.** Retention defines how long eligible data lives and what happens under exceptions or holds.

**Q. How would you verify the defense?**

**A.**

- Test expiry and deletion on a synthetic dataset with an explicit retention condition.

## [474. Anonymization vs Pseudonymization](../../security-notes/23-compliance/474-anonymization-vs-pseudonymization.md)

**Q. What should you remember about Anonymization vs Pseudonymization?**

**A.** Pseudonymized data can be linked back with additional information. Assess reidentification when claiming anonymization.

**Q. How would you verify the defense?**

**A.**

- Review linkage risk rather than assuming a removed name makes data anonymous.

## [475. Data Breach Response](../../security-notes/23-compliance/475-data-breach-response.md)

**Q. What should you remember about Data Breach Response?**

**A.** Breach response coordinates containment, evidence, impact assessment and communications.

**Q. How would you verify the defense?**

**A.**

- Run a tabletop with privacy and incident owners, using a synthetic event and a decision log.
