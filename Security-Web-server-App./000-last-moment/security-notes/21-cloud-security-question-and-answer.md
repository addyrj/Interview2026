# Cloud Security Q&A

## Important scenario Q&A

**Q. A workload in another environment reads a protected object. How do you tighten access?**

**A.** Check the actual workload identity and resource policy. Scope access to the needed environment and verify approved and denied principals with test objects.

## [416. AWS Security Basics](../../security-notes/21-cloud-security/416-aws-security-basics.md)

**Q. What should you remember about AWS Security Basics?**

**A.** AWS security is a shared responsibility whose boundary varies by service.

**Q. How would you verify the defense?**

**A.**

- Identify which controls the team owns for a workload, its data and its identity.

## [417. IAM — Complete Security Guide](../../security-notes/21-cloud-security/417-iam-complete-security-guide.md)

**Q. What should you remember about IAM — Complete Security Guide?**

**A.** IAM grants actions on resources under policy and request context.

**Q. How would you verify the defense?**

**A.**

- Use a test role to verify both an allowed operation and a denied operation.

## [418. IAM Users vs Roles vs Groups](../../security-notes/21-cloud-security/418-iam-users-vs-roles-vs-groups.md)

**Q. What should you remember about IAM Users vs Roles vs Groups?**

**A.** Users can represent identities, groups organize user permissions, and roles are assumed for sessions.

**Q. How would you verify the defense?**

**A.**

- Choose a workload role for a service and explain why fixed keys add risk.

## [419. IAM Policies — Least Privilege](../../security-notes/21-cloud-security/419-iam-policies-least-privilege.md)

**Q. What should you remember about IAM Policies — Least Privilege?**

**A.** Least-privilege IAM scopes actions, resources and eligible conditions.

**Q. How would you verify the defense?**

**A.**

- Review a policy against logs and remove permissions the workload does not need.

## [420. IAM Best Practices](../../security-notes/21-cloud-security/420-iam-best-practices.md)

**Q. What should you remember about IAM Best Practices?**

**A.** Favor temporary credentials, explicit role boundaries and access review.

**Q. How would you verify the defense?**

**A.**

- Verify deprovisioning removes access in a nonproduction account.

## [421. MFA for AWS Root Account](../../security-notes/21-cloud-security/421-mfa-for-aws-root-account.md)

**Q. What should you remember about MFA for AWS Root Account?**

**A.** The root account has broad authority. Protect it with MFA and limit its routine use.

**Q. How would you verify the defense?**

**A.**

- Review access and recovery ownership without handling real credentials.

## [422. AWS Access Keys Security](../../security-notes/21-cloud-security/422-aws-access-keys-security.md)

**Q. What should you remember about AWS Access Keys Security?**

**A.** Static access keys require rotation, monitoring and careful handling. Prefer temporary credentials where supported.

**Q. How would you verify the defense?**

**A.**

- Trace which workloads still use fixed keys and plan migration.

## [423. S3 Bucket Security](../../security-notes/21-cloud-security/423-s3-bucket-security.md)

**Q. What should you remember about S3 Bucket Security?**

**A.** S3 security includes public exposure controls, access policy, encryption and logging choices.

**Q. How would you verify the defense?**

**A.**

- Verify a test object is readable only to approved principals.

## [424. S3 Public Access Block](../../security-notes/21-cloud-security/424-s3-public-access-block.md)

**Q. What should you remember about S3 Public Access Block?**

**A.** S3 Public Access Block constrains public access settings according to configuration.

**Q. How would you verify the defense?**

**A.**

- Review account and bucket levels and verify intended private objects stay private.

## [425. S3 Bucket Policies](../../security-notes/21-cloud-security/425-s3-bucket-policies.md)

**Q. What should you remember about S3 Bucket Policies?**

**A.** Bucket policies can grant or deny access based on principals, resources and conditions.

**Q. How would you verify the defense?**

**A.**

- Review environment and cross-account constraints on a fixture ARN.

## [426. S3 Encryption](../../security-notes/21-cloud-security/426-s3-encryption.md)

**Q. What should you remember about S3 Encryption?**

**A.** S3 encryption depends on selected mode and key permission. Access to an encrypted object still needs authorization.

**Q. How would you verify the defense?**

**A.**

- Verify only an approved role can access and decrypt a fixture object.

## [427. EC2 Security Best Practices](../../security-notes/21-cloud-security/427-ec2-security-best-practices.md)

**Q. What should you remember about EC2 Security Best Practices?**

**A.** EC2 hardening combines patching, identity, network exposure and protected metadata access.

**Q. How would you verify the defense?**

**A.**

- Review a staging instance for public listeners and the attached role.

## [428. Security Groups Configuration](../../security-notes/21-cloud-security/428-security-groups-configuration.md)

**Q. What should you remember about Security Groups Configuration?**

**A.** Security groups should allow only required source and destination paths.

**Q. How would you verify the defense?**

**A.**

- Verify intended access from the application group and no unintended broad ingress.

## [429. VPC Security Architecture](../../security-notes/21-cloud-security/429-vpc-security-architecture.md)

**Q. What should you remember about VPC Security Architecture?**

**A.** VPC architecture should organize trust boundaries, routes and approved egress.

**Q. How would you verify the defense?**

**A.**

- Draw one application's public ingress, private compute and datastore connectivity.

## [430. CloudTrail — Audit Logging](../../security-notes/21-cloud-security/430-cloudtrail-audit-logging.md)

**Q. What should you remember about CloudTrail — Audit Logging?**

**A.** CloudTrail records AWS API activity according to configuration.

**Q. How would you verify the defense?**

**A.**

- Verify a controlled administration event is retained in the intended protected trail.

## [431. CloudWatch Security Monitoring](../../security-notes/21-cloud-security/431-cloudwatch-security-monitoring.md)

**Q. What should you remember about CloudWatch Security Monitoring?**

**A.** Use CloudWatch signals and alerts to track defined security outcomes.

**Q. How would you verify the defense?**

**A.**

- Trigger a synthetic signal and verify the owning response path.

## [432. AWS Config — Compliance](../../security-notes/21-cloud-security/432-aws-config-compliance.md)

**Q. What should you remember about AWS Config — Compliance?**

**A.** AWS Config records supported resource configuration and can assess rules.

**Q. How would you verify the defense?**

**A.**

- Simulate a noncompliant fixture and verify recording and remediation ownership.

## [433. AWS GuardDuty](../../security-notes/21-cloud-security/433-aws-guardduty.md)

**Q. What should you remember about AWS GuardDuty?**

**A.** GuardDuty consumes supported signals to produce managed security findings.

**Q. How would you verify the defense?**

**A.**

- Use a sample finding and verify routing and triage procedures.

## [434. AWS WAF](../../security-notes/21-cloud-security/434-aws-waf.md)

**Q. What should you remember about AWS WAF?**

**A.** AWS WAF applies rules at supported service boundaries.

**Q. How would you verify the defense?**

**A.**

- Test a rule in observation mode and review legitimate traffic before enforcing.

## [435. AWS Shield](../../security-notes/21-cloud-security/435-aws-shield.md)

**Q. What should you remember about AWS Shield?**

**A.** AWS Shield provides DDoS protections for applicable resources and configurations.

**Q. How would you verify the defense?**

**A.**

- Identify covered resources and document escalation procedures.

## [436. AWS Secrets Manager](../../security-notes/21-cloud-security/436-aws-secrets-manager.md)

**Q. What should you remember about AWS Secrets Manager?**

**A.** Secrets Manager provides scoped secret retrieval and rotation options.

**Q. How would you verify the defense?**

**A.**

- Rehearse rotating a staging fixture and ensure its consumer reconnects.

## [437. RDS Security](../../security-notes/21-cloud-security/437-rds-security.md)

**Q. What should you remember about RDS Security?**

**A.** RDS security covers network access, database identities, transport, encryption and backup policy.

**Q. How would you verify the defense?**

**A.**

- Verify the app role can connect only through intended paths and exercise a restore.

## [438. Lambda Security](../../security-notes/21-cloud-security/438-lambda-security.md)

**Q. What should you remember about Lambda Security?**

**A.** Lambda runs under an execution role and uses configured network and event sources.

**Q. How would you verify the defense?**

**A.**

- Verify a function can read its fixture resource only.

## [439. API Gateway Security (AWS)](../../security-notes/21-cloud-security/439-api-gateway-security-aws.md)

**Q. What should you remember about API Gateway Security (AWS)?**

**A.** API Gateway can apply front-door authentication, limits and routing.

**Q. How would you verify the defense?**

**A.**

- Verify an unauthorized call fails and the downstream service enforces resource policy.

## [440. AWS Security Hub](../../security-notes/21-cloud-security/440-aws-security-hub.md)

**Q. What should you remember about AWS Security Hub?**

**A.** Security Hub aggregates applicable findings and helps organize review.

**Q. How would you verify the defense?**

**A.**

- Route a sample finding to the identified owner and confirm closure evidence.
