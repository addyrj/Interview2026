# Server Infra Q&A

## Important scenario Q&A

**Q. A service listens publicly after a configuration rollout. How do you validate the intended exposure?**

**A.** Compare deployed bind addresses and network rules with the approved inventory. Check authorized connectivity and restrict paths not needed by the workload.

## [281. Server Security — Complete Guide](../../security-notes/15-server-infra/281-server-security-complete-guide.md)

**Q. What should you remember about Server Security — Complete Guide?**

**A.** Server hardening combines minimal services, scoped identity, patching and recovery.

**Q. How would you verify the defense?**

**A.**

- Compare running listeners and accounts against an approved inventory.

## [282. SSH Security Best Practices](../../security-notes/15-server-infra/282-ssh-security-best-practices.md)

**Q. What should you remember about SSH Security Best Practices?**

**A.** Limit SSH access to named identities, approved sources and controlled methods.

**Q. How would you verify the defense?**

**A.**

- Confirm an existing recovery path before changing access policy.

## [283. SSH Key Authentication](../../security-notes/15-server-infra/283-ssh-key-authentication.md)

**Q. What should you remember about SSH Key Authentication?**

**A.** SSH key authentication proves possession of a private key. Protect enrollment and removal.

**Q. How would you verify the defense?**

**A.**

- Revoke a test key and verify a different approved key still works.

## [284. Disable Root Login](../../security-notes/15-server-infra/284-disable-root-login.md)

**Q. What should you remember about Disable Root Login?**

**A.** Disable direct root login where practical and authorize privilege escalation through named identities.

**Q. How would you verify the defense?**

**A.**

- Verify both a denied root login and an approved recovery workflow.

## [285. SSH Port Change](../../security-notes/15-server-infra/285-ssh-port-change.md)

**Q. What should you remember about SSH Port Change?**

**A.** Changing the SSH port may reduce background noise. Authentication and network policy still determine access.

**Q. How would you verify the defense?**

**A.**

- Explain which risks remain if only the port changes.

## [286. Fail2Ban Setup](../../security-notes/15-server-infra/286-fail2ban-setup.md)

**Q. What should you remember about Fail2Ban Setup?**

**A.** Fail2Ban can react to repeated failures based on log events.

**Q. How would you verify the defense?**

**A.**

- Feed synthetic logs and validate matching, expiry and recovery behavior.

## [287. UFW Firewall Setup](../../security-notes/15-server-infra/287-ufw-firewall-setup.md)

**Q. What should you remember about UFW Firewall Setup?**

**A.** UFW manages host firewall policy. Preserve authorized administration and required service paths.

**Q. How would you verify the defense?**

**A.**

- Review rules in a disposable VM before changing a live host.

## [288. iptables Basics](../../security-notes/15-server-infra/288-iptables-basics.md)

**Q. What should you remember about iptables Basics?**

**A.** Packet filtering depends on rule order, connection state and network boundaries.

**Q. How would you verify the defense?**

**A.**

- Document the intended flow and inspect matching rules in an isolated environment.

## [289. Port Security](../../security-notes/15-server-infra/289-port-security.md)

**Q. What should you remember about Port Security?**

**A.** Each listening port is an interface requiring an owner and access policy.

**Q. How would you verify the defense?**

**A.**

- Compare actual listeners to the intended public and private inventory.

## [290. Network Segmentation](../../security-notes/15-server-infra/290-network-segmentation.md)

**Q. What should you remember about Network Segmentation?**

**A.** Network segmentation limits communication paths and the impact of compromise.

**Q. How would you verify the defense?**

**A.**

- Check that an application segment can reach its datastore while unrelated segments cannot.

## [291. VPC Security (AWS)](../../security-notes/15-server-infra/291-vpc-security-aws.md)

**Q. What should you remember about VPC Security (AWS)?**

**A.** AWS VPC security combines routing, segmentation, endpoint policy and resource controls.

**Q. How would you verify the defense?**

**A.**

- Trace an API-to-database connection and identify each enforced boundary.

## [292. Security Groups (AWS)](../../security-notes/15-server-infra/292-security-groups-aws.md)

**Q. What should you remember about Security Groups (AWS)?**

**A.** Security groups apply stateful traffic policy to associated resources.

**Q. How would you verify the defense?**

**A.**

- Confirm only expected sources can reach a staging service port.

## [293. NACLs vs Security Groups](../../security-notes/15-server-infra/293-nacls-vs-security-groups.md)

**Q. What should you remember about NACLs vs Security Groups?**

**A.** Network ACLs are subnet-level and stateless. Security groups are resource-associated and stateful.

**Q. How would you verify the defense?**

**A.**

- Explain how return traffic is handled at each layer.

## [294. Bastion Host](../../security-notes/15-server-infra/294-bastion-host.md)

**Q. What should you remember about Bastion Host?**

**A.** A bastion or managed access gateway concentrates administrative entry points.

**Q. How would you verify the defense?**

**A.**

- Review identity verification, activity records and restrictions on onward access.

## [295. Private Subnet Architecture](../../security-notes/15-server-infra/295-private-subnet-architecture.md)

**Q. What should you remember about Private Subnet Architecture?**

**A.** Private subnet design needs explicit routing and outbound access based on workload requirements.

**Q. How would you verify the defense?**

**A.**

- Trace update and database traffic without assuming the workload is unreachable from every other segment.

## [296. Nginx Security Configuration](../../security-notes/15-server-infra/296-nginx-security-configuration.md)

**Q. What should you remember about Nginx Security Configuration?**

**A.** Nginx hardening includes deliberate routing, trusted proxy handling, limits and TLS.

**Q. How would you verify the defense?**

**A.**

- Review final behavior against the installed configuration in staging.

## [297. Nginx Rate Limiting](../../security-notes/15-server-infra/297-nginx-rate-limiting.md)

**Q. What should you remember about Nginx Rate Limiting?**

**A.** Nginx rate limits should use a trustworthy key and controlled burst policy.

**Q. How would you verify the defense?**

**A.**

- Check what happens at capacity and whether trusted proxy forwarding is applied.

## [298. Nginx SSL Configuration](../../security-notes/15-server-infra/298-nginx-ssl-configuration.md)

**Q. What should you remember about Nginx SSL Configuration?**

**A.** TLS termination needs correct certificate chains, renewal automation and upstream policy.

**Q. How would you verify the defense?**

**A.**

- Verify externally visible chains and decide which upstream hops require TLS.

## [299. Nginx Headers Configuration](../../security-notes/15-server-infra/299-nginx-headers-configuration.md)

**Q. What should you remember about Nginx Headers Configuration?**

**A.** Nginx header policies need validation across locations and response statuses.

**Q. How would you verify the defense?**

**A.**

- Compare headers on a document, redirect and error response.

## [300. Nginx Access Control](../../security-notes/15-server-infra/300-nginx-access-control.md)

**Q. What should you remember about Nginx Access Control?**

**A.** Restrict Nginx resources by the intended network or authentication policy.

**Q. How would you verify the defense?**

**A.**

- Verify protected paths are denied for unrelated identities in staging.

## [301. Apache Security Basics](../../security-notes/15-server-infra/301-apache-security-basics.md)

**Q. What should you remember about Apache Security Basics?**

**A.** Apache hardening includes reducing enabled modules, controlled document roots and safe overrides.

**Q. How would you verify the defense?**

**A.**

- Inspect deployed virtual hosts and confirm sensitive files are outside public paths.

## [302. Server Hardening Checklist](../../security-notes/15-server-infra/302-server-hardening-checklist.md)

**Q. What should you remember about Server Hardening Checklist?**

**A.** Review host access, patch status, listening services, logging and backups as a checklist.

**Q. How would you verify the defense?**

**A.**

- Perform an isolated recovery exercise after validating the inventory.

## [303. OS Patching Strategy](../../security-notes/15-server-infra/303-os-patching-strategy.md)

**Q. What should you remember about OS Patching Strategy?**

**A.** Patching requires inventory, prioritization, staged rollout and rollback plans.

**Q. How would you verify the defense?**

**A.**

- Verify replaced packages are active after necessary restarts.

## [304. Vulnerability Scanning](../../security-notes/15-server-infra/304-vulnerability-scanning.md)

**Q. What should you remember about Vulnerability Scanning?**

**A.** Scanning identifies potential issues against authorized assets. Findings still need applicability review.

**Q. How would you verify the defense?**

**A.**

- Track each finding to a package version, owner and verification test.

## [305. CIS Benchmarks](../../security-notes/15-server-infra/305-cis-benchmarks.md)

**Q. What should you remember about CIS Benchmarks?**

**A.** CIS benchmarks supply baseline hardening recommendations tailored to a platform profile.

**Q. How would you verify the defense?**

**A.**

- Document exceptions with an owner and compensating control.
