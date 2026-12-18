# Aws Core Q&A

## Important scenario Q&A

**Q. A private AWS workload cannot reach an approved dependency. How do you trace it?**

**A.** Check DNS, routes, intended egress or private endpoints and security policies. Test only the documented source-to-destination path.

## [16. AWS Account Setup + IAM Root](../../cloud-notes/02-aws-core/016-aws-account-setup-iam-root.md)

**Q1. [Easy] What is the root user?**

**A.** The account owner identity with full, unrestrictable access.

**Q2. [Medium] What do you do right after creating an account?**

**A.** Enable root MFA, set billing alerts, create an admin identity, turn on CloudTrail, avoid access keys.

**Q3. [Hard] Design a multi-account setup.**

**A.** Organizations with separate prod/non-prod/log-archive/security accounts, SCP guardrails, Identity Center for SSO, centralized CloudTrail and Config.

## [17. IAM, Complete Guide](../../cloud-notes/02-aws-core/017-iam-complete-guide.md)

**Q1. [Easy] Is IAM regional?**

**A.** No, it is global.

**Q2. [Medium] Policy evaluation order?**

**A.** Explicit deny wins, otherwise an explicit allow is needed (and not limited by SCP/boundary), else implicit deny.

**Q3. [Hard] Debug "AccessDenied" for an ECS task reading S3.**

**A.** Check task role (not execution role), identity policy actions/ARNs, bucket policy, KMS key policy, SCPs/boundaries, and use CloudTrail plus the policy simulator.

## [18. IAM Users + Groups + Roles](../../cloud-notes/02-aws-core/018-iam-users-groups-roles.md)

**Q1. [Easy] Why use groups?**

**A.** To assign permissions once to many users.

**Q2. [Medium] Trust policy vs permission policy?**

**A.** Trust policy says who can assume the role; permission policy says what the role can do.

**Q3. [Hard] Give GitHub Actions deploy access without stored keys.**

**A.** Create an OIDC identity provider for token.actions.githubusercontent.com and a role whose trust policy conditions on sub (repo/branch); workflow uses aws-actions/configure-aws-credentials with role-to-assume.

## [19. IAM Policies](../../cloud-notes/02-aws-core/019-iam-policies.md)

**Q1. [Easy] Elements of a policy statement?**

**A.** Effect, Action, Resource, and optional Principal and Condition.

**Q2. [Medium] Identity-based vs resource-based policy?**

**A.** Identity policy attaches to who; resource policy attaches to the resource and names a Principal, enabling cross-account access.

**Q3. [Hard] Does a permission boundary grant permissions?**

**A.** No; effective permissions are the intersection of the identity policy and the boundary (and SCPs).

## [20. IAM Best Practices](../../cloud-notes/02-aws-core/020-iam-best-practices.md)

**Q1. [Easy] What is least privilege?**

**A.** Grant only the permissions needed for the task.

**Q2. [Medium] How handle an exposed access key?**

**A.** Deactivate, review CloudTrail for misuse, rotate, remove from history, replace with role-based access.

**Q3. [Hard] Secure CI/CD access across accounts.**

**A.** OIDC federation per repo/branch to a role in each account, narrow policies, SCP guardrails, approval for prod, short session duration, CloudTrail alerts on role assumption.

## [21. AWS CLI Setup](../../cloud-notes/02-aws-core/021-aws-cli-setup.md)

**Q1. [Easy] How do you check which AWS account the CLI uses?**

**A.** `aws sts get-caller-identity` shows account ID, user/role ARN.

**Q2. [Medium] How does the CLI find credentials?**

**A.** Chain: CLI flags, env vars (`AWS_ACCESS_KEY_ID`), shared credentials/config file profile, SSO, then container/EC2 role metadata.

**Q3. [Hard] How do you avoid long-lived keys in CI?**

**A.** GitHub OIDC provider in IAM, role with trust policy on the repo/branch, workflow gets short-lived STS credentials via AssumeRoleWithWebIdentity.

## [22. AWS Regions + AZs](../../cloud-notes/02-aws-core/022-aws-regions-azs.md)

**Q1. [Easy] Region vs AZ?**

**A.** Region is a geographic area; AZ is an isolated data center group inside it.

**Q2. [Medium] Is cross-AZ traffic free?**

**A.** No. Inter-AZ data transfer is billed (approximate, check current docs), so design chatty services carefully.

**Q3. [Hard] How do you design for AZ failure vs Region failure?**

**A.** AZ failure: multi-AZ ALB + ASG + Multi-AZ DB. Region failure: cross-region replication (S3 CRR, DB replicas), Route 53 failover, IaC to rebuild; costs more and adds RPO/RTO trade-offs.

## [23. VPC — Virtual Private Cloud](../../cloud-notes/02-aws-core/023-vpc-virtual-private-cloud.md)

**Q1. [Easy] What is the allowed VPC CIDR size?**

**A.** From /16 (largest) to /28 (smallest) for IPv4.

**Q2. [Medium] Is a VPC zonal or regional? Subnet?**

**A.** VPC is regional; each subnet lives in exactly one AZ.

**Q3. [Hard] How do you connect many VPCs and on-prem at scale?**

**A.** Peering is non-transitive and gets messy (n*(n-1)/2); use Transit Gateway hub-and-spoke, plus VPN/Direct Connect. Azure equivalent is Virtual WAN / hub VNet.

## [24. Subnets (Public + Private)](../../cloud-notes/02-aws-core/024-subnets-public-private.md)

**Q1. [Easy] What makes a subnet public?**

**A.** Its route table has 0.0.0.0/0 -> Internet Gateway (and instances have public IPs).

**Q2. [Medium] Why does AWS reserve 5 IPs?**

**A.** Network address, VPC router, DNS, future use, and broadcast (unsupported but reserved).

**Q3. [Hard] How do private instances reach the internet for updates?**

**A.** Route 0.0.0.0/0 to a NAT Gateway in a public subnet (one per AZ for HA), or use VPC endpoints for AWS services to avoid NAT cost.

## [25. Internet Gateway](../../cloud-notes/02-aws-core/025-internet-gateway.md)

**Q1. [Easy] How many IGWs per VPC?**

**A.** One.

**Q2. [Medium] Does IGW cost money or limit bandwidth?**

**A.** No cost and no bandwidth bottleneck; it is managed and redundant. Data transfer out is billed.

**Q3. [Hard] Instance in public subnet has public IP but cannot reach internet. Debug?**

**A.** Verify route table associated with that subnet has 0.0.0.0/0 -> IGW, IGW is attached, SG outbound and NACL (ephemeral ports both ways) allow, OS firewall is open.

## [26. NAT Gateway](../../cloud-notes/02-aws-core/026-nat-gateway.md)

**Q1. [Easy] Why NAT Gateway?**

**A.** Outbound-only internet for private subnets.

**Q2. [Medium] NAT Gateway vs NAT instance?**

**A.** Gateway is managed, scales automatically, no patching; instance is cheaper for tiny loads but you manage HA, size, source/dest check.

**Q3. [Hard] NAT bill is huge. What do you do?**

**A.** Find top talkers (VPC Flow Logs), add S3/DynamoDB gateway endpoints (free) and interface endpoints for ECR/Secrets, keep traffic same-AZ, cache dependencies.

## [27. Security Groups](../../cloud-notes/02-aws-core/027-security-groups.md)

**Q1. [Easy] Stateful meaning?**

**A.** Return traffic for allowed connections is automatically allowed, no explicit rule.

**Q2. [Medium] Can you attach multiple SGs to one instance?**

**A.** Yes; rules are a union (default quota is limited, approximate, check current docs).

**Q3. [Hard] Design SGs for 3-tier app.**

**A.** ALB SG allows 443 from internet; app SG allows app port only from ALB SG; DB SG allows DB port only from app SG; no inbound SSH, use SSM.

## [28. Network ACLs](../../cloud-notes/02-aws-core/028-network-acls.md)

**Q1. [Easy] SG vs NACL?**

**A.** SG: instance level, stateful, allow-only. NACL: subnet level, stateless, allow + deny.

**Q2. [Medium] How are NACL rules evaluated?**

**A.** By ascending rule number; first match wins; implicit deny at end.

**Q3. [Hard] Site works from some clients but connections hang. NACL issue?**

**A.** Likely missing ephemeral port range in the return direction (client OS ports vary, e.g. Linux 32768-60999, Windows 49152-65535); allow 1024-65535.

## [29. VPC Peering](../../cloud-notes/02-aws-core/029-vpc-peering.md)

**Q1. [Easy] Is peering transitive?**

**A.** No.

**Q2. [Medium] Peering vs Transit Gateway?**

**A.** Peering: simple, cheap, 1:1, no hub. TGW: hub-and-spoke, transitive routing, supports VPN/DX, hourly + per-GB attachment cost.

**Q3. [Hard] 10 VPCs need full connectivity. Approach?**

**A.** Full mesh needs 45 peerings and route upkeep; use Transit Gateway with route tables per environment for segmentation.

## [30. Route Tables](../../cloud-notes/02-aws-core/030-route-tables.md)

**Q1. [Easy] What is the `local` route?**

**A.** Auto route for VPC CIDR so subnets inside the VPC talk; cannot be removed.

**Q2. [Medium] Which route wins when several match?**

**A.** Longest prefix (most specific) match.

**Q3. [Hard] Send all egress through an inspection firewall?**

**A.** Put firewall in a dedicated subnet, point private RTs to firewall endpoint/ENI (or Gateway Load Balancer), and return route from firewall subnet to the IGW/NAT; use edge routes for ingress.

## [31. Elastic IP](../../cloud-notes/02-aws-core/031-elastic-ip.md)

**Q1. [Easy] Why Elastic IP over auto-assigned public IP?**

**A.** It persists across stop/start and can be remapped.

**Q2. [Medium] Default EIP limit?**

**A.** Soft limit of 5 per Region (approximate, can be raised via Service Quotas; check docs).

**Q3. [Hard] How to give a partner a fixed IP for outbound calls from an autoscaled private fleet?**

**A.** Route egress through a NAT Gateway with an EIP; partner whitelists that EIP (one per AZ).

## [32. EC2 — Complete Guide](../../cloud-notes/02-aws-core/032-ec2-complete-guide.md)

**Q1. [Easy] Stop vs terminate?**

**A.** Stop keeps EBS and can restart; terminate deletes instance (root volume deleted by default).

**Q2. [Medium] On-Demand vs Reserved vs Spot?**

**A.** On-Demand flexible; Reserved/Savings Plans discount for 1-3 year commitment; Spot is deep discount but 2-minute interruption notice.

**Q3. [Hard] Host a Node.js API on EC2 with HA?**

**A.** ALB across 2 AZs -> ASG from Launch Template (Docker image from ECR) in private subnets, SG chain, IAM role (no keys), SSM access, CloudWatch agent, rolling instance refresh from GitHub Actions.

## [33. EC2 Instance Types](../../cloud-notes/02-aws-core/033-ec2-instance-types.md)

**Q1. [Easy] What does t3.micro mean?**

**A.** Family t (burstable), generation 3, size micro.

**Q2. [Medium] How does burstable CPU work?**

**A.** Baseline CPU with earned credits; bursts spend credits; when empty it throttles (standard) or charges extra (unlimited).

**Q3. [Hard] How to right-size?**

**A.** Use CloudWatch metrics (CPU, memory via agent), Compute Optimizer recommendations, load test, consider Graviton and Savings Plans.

## [34. EC2 AMI](../../cloud-notes/02-aws-core/034-ec2-ami.md)

**Q1. [Easy] Is an AMI regional?**

**A.** Yes; copy it to use in another Region.

**Q2. [Medium] Golden AMI vs user data bootstrap?**

**A.** Golden AMI: fast boot, consistent, but needs rebuild pipeline. User data: flexible but slower and may fail on external downloads. Often combine both.

**Q3. [Hard] Build an AMI pipeline?**

**A.** GitHub Actions runs Packer (or EC2 Image Builder), tests, tags AMI with git SHA, updates Launch Template version, triggers ASG instance refresh; old AMIs pruned by lifecycle policy.

## [35. EC2 Key Pairs](../../cloud-notes/02-aws-core/035-ec2-key-pairs.md)

**Q1. [Easy] What if you lose the private key?**

**A.** AWS cannot recover it. Attach a new key via user data, or mount the root volume on another instance, or use SSM.

**Q2. [Medium] Can you change a key pair after launch?**

**A.** Not directly; edit `authorized_keys` through SSM or user data, or relaunch.

**Q3. [Hard] How do you remove SSH keys at scale?**

**A.** Install SSM agent with an instance profile, close port 22, audit via CloudTrail/session logs, optionally enforce via SG policy and Config rules.

## [36. EC2 User Data](../../cloud-notes/02-aws-core/036-ec2-user-data.md)

**Q1. [Easy] When does user data run?**

**A.** At first boot, as root, via cloud-init.

**Q2. [Medium] Does it run on every reboot?**

**A.** Not by default; use the `#cloud-config` per-boot setting or systemd service.

**Q3. [Hard] Why prefer baked AMI over heavy user data in ASGs?**

**A.** Faster scale-out, no dependency on external repos at boot, reproducible; user data only for small environment-specific bits.

## [37. EC2 Auto Scaling](../../cloud-notes/02-aws-core/037-ec2-auto-scaling.md)

**Q1. [Easy] Scale out vs scale up?**

**A.** Out adds instances (Auto Scaling); up makes one instance bigger.

**Q2. [Medium] Target tracking vs step scaling?**

**A.** Target tracking keeps a metric near a target automatically (like a thermostat); step uses explicit alarm thresholds and step sizes.

**Q3. [Hard] App is stateful (sessions, local uploads). How to scale?**

**A.** Externalize state: sessions in Redis/ElastiCache, files in S3, DB in RDS; instances become disposable, use connection draining.

## [38. Launch Template](../../cloud-notes/02-aws-core/038-launch-template.md)

**Q1. [Easy] What goes in a Launch Template?**

**A.** AMI, instance type, key, SGs, IAM profile, user data, block devices, tags.

**Q2. [Medium] How to roll out a new AMI?**

**A.** New template version, set default, `start-instance-refresh` on the ASG with min healthy percentage.

**Q3. [Hard] Mixed On-Demand and Spot?**

**A.** ASG MixedInstancesPolicy with template overrides for several types, on-demand base capacity, capacity-optimized Spot allocation.

## [39. Auto Scaling Group](../../cloud-notes/02-aws-core/039-auto-scaling-group.md)

**Q1. [Easy] Min, desired, max?**

**A.** Min = floor, max = ceiling, desired = target count now.

**Q2. [Medium] How does an ASG choose which instance to terminate?**

**A.** Default policy balances AZs first, then picks by oldest launch template/config and closest to next billing hour; configurable termination policies.

**Q3. [Hard] Zero-downtime deploy?**

**A.** Instance refresh with MinHealthyPercentage, ALB health checks, connection draining (deregistration delay), or blue/green with two ASGs/target groups.

## [40. Elastic Load Balancer (ALB/NLB)](../../cloud-notes/02-aws-core/040-elastic-load-balancer-alb-nlb.md)

**Q1. [Easy] ALB vs NLB?**

**A.** ALB: HTTP/HTTPS, path/host routing, WebSocket, WAF. NLB: TCP/UDP/TLS, ultra-low latency, static/Elastic IPs.

**Q2. [Medium] What is a target group and deregistration delay?**

**A.** Target group is the set of targets plus health checks; deregistration delay lets in-flight requests finish before removing a target.

**Q3. [Hard] Route `/api` to Node.js and `/predict` to FastAPI with HTTPS and blue/green?**

**A.** One ALB, listener rules by path to two target groups; for blue/green use weighted forwarding between two target groups of the new and old ASG, shifting weights gradually.

## [41. ALB vs NLB vs CLB](../../cloud-notes/02-aws-core/041-alb-vs-nlb-vs-clb.md)

**Q1. [Easy] Which LB supports path-based routing?**

**A.** ALB (also host, header, query-string rules). NLB and CLB do not.

**Q2. [Medium] You need a fixed IP for a partner's firewall allow-list. What do you use?**

**A.** NLB gives one static (Elastic) IP per AZ. ALB IPs change; either put an NLB in front of ALB or use Global Accelerator.

**Q3. [Hard] Client IP is lost behind ALB; how to get it?**

**A.** ALB terminates the connection, so read the `X-Forwarded-For` header. NLB can preserve the source IP for instance targets (and via proxy protocol v2 if enabled).

## [42. Target Groups](../../cloud-notes/02-aws-core/042-target-groups.md)

**Q1. [Easy] What does a health check do?**

**A.** Probes each target; unhealthy targets are removed from rotation until they pass again.

**Q2. [Medium] Why is deregistration delay important?**

**A.** It lets in-flight requests complete (default 300s) when a target is removed during deploys; lower it for fast APIs.

**Q3. [Hard] How do you do a canary release with ALB?**

**A.** Forward action to two target groups with weights (e.g. 90/10), optionally with stickiness, then shift weights as metrics stay healthy.

## [43. S3 — Complete Guide](../../cloud-notes/02-aws-core/043-s3-complete-guide.md)

**Q1. [Easy] Are S3 bucket names global?**

**A.** Yes, unique across all AWS accounts in a partition; the data lives in one Region.

**Q2. [Medium] Does S3 have folders?**

**A.** No, flat key space; the console shows prefixes ending with `/` as folders.

**Q3. [Hard] What is S3's consistency model?**

**A.** Strong read-after-write consistency for PUT/DELETE and LIST (since Dec 2020).

## [44. S3 Buckets + Objects](../../cloud-notes/02-aws-core/044-s3-buckets-objects.md)

**Q1. [Easy] Max object size?**

**A.** 5 TB; a single PUT is limited to 5 GB, so use multipart above that.

**Q2. [Medium] How do you delete a bucket with data?**

**A.** Empty it first (and all versions/delete markers if versioned), then delete; or `aws s3 rb --force`.

**Q3. [Hard] How do you speed uploads from distant users?**

**A.** S3 Transfer Acceleration, multipart with parallel parts, or upload to a nearer Region and replicate.

## [45. S3 Storage Classes](../../cloud-notes/02-aws-core/045-s3-storage-classes.md)

**Q1. [Easy] Which class for unknown access patterns?**

**A.** Intelligent-Tiering; it moves objects between tiers automatically (small monitoring fee per object).

**Q2. [Medium] Difference between Glacier Instant and Flexible Retrieval?**

**A.** Instant gives millisecond access; Flexible needs a restore job (minutes to hours).

**Q3. [Hard] How to cut cost for 5 TB of logs read mostly in first 7 days?**

**A.** Standard for 30 days, lifecycle to Standard-IA/Glacier, then expire per compliance; avoid tiny-object overhead by batching logs.

## [46. S3 Versioning](../../cloud-notes/02-aws-core/046-s3-versioning.md)

**Q1. [Easy] What happens on delete in a versioned bucket?**

**A.** A delete marker becomes the current version; data remains recoverable.

**Q2. [Medium] Can you disable versioning?**

**A.** Only suspend it; you cannot return to the unversioned state.

**Q3. [Hard] How do you protect against admin-level deletion?**

**A.** S3 Object Lock (needs versioning) in compliance/governance mode, plus MFA Delete and restrictive IAM/SCP.

## [47. S3 Lifecycle Policies](../../cloud-notes/02-aws-core/047-s3-lifecycle-policies.md)

**Q1. [Easy] What can lifecycle do?**

**A.** Transition to other classes and expire current/noncurrent objects.

**Q2. [Medium] How do you clean old versions?**

**A.** NoncurrentVersionExpiration (and ExpiredObjectDeleteMarker cleanup).

**Q3. [Hard] Lifecycle vs Intelligent-Tiering?**

**A.** Lifecycle is time-based, predictable and free; Intelligent-Tiering reacts to actual access and charges a monitoring fee per object, best for unknown patterns.

## [48. S3 Replication](../../cloud-notes/02-aws-core/048-s3-replication.md)

**Q1. [Easy] CRR vs SRR?**

**A.** CRR copies across Regions (DR, latency); SRR within the same Region (log aggregation, separate account).

**Q2. [Medium] Is replication a backup?**

**A.** Not fully; corruption and delete markers can propagate. Combine with versioning and Object Lock.

**Q3. [Hard] How do you guarantee a replication SLA?**

**A.** Enable S3 Replication Time Control (15-minute target with metrics/events) and monitor ReplicationLatency.

## [49. S3 Bucket Policies](../../cloud-notes/02-aws-core/049-s3-bucket-policies.md)

**Q1. [Easy] Bucket policy vs IAM policy?**

**A.** Bucket policy is attached to the resource and can name other accounts; IAM policy is attached to an identity.

**Q2. [Medium] How to force HTTPS?**

**A.** Deny when `aws:SecureTransport` is false.

**Q3. [Hard] Cross-account access needs what?**

**A.** The bucket policy must allow the other account's principal AND that account's IAM policy must allow the action.

## [50. S3 ACL + Public Access Block](../../cloud-notes/02-aws-core/050-s3-acl-public-access-block.md)

**Q1. [Easy] What is Block Public Access?**

**A.** Settings that prevent public ACLs and policies at bucket or account level.

**Q2. [Medium] Why disable ACLs?**

**A.** Simpler, single permission model (policies), bucket owner owns all objects; AWS recommends it.

**Q3. [Hard] Which wins: BPA or a public bucket policy?**

**A.** BPA; with BlockPublicPolicy/RestrictPublicBuckets the public policy is rejected or its public access ignored.

## [51. S3 Pre-signed URLs](../../cloud-notes/02-aws-core/051-s3-presigned-urls.md)

**Q1. [Easy] Why use pre-signed URLs?**

**A.** Temporary private access without exposing credentials or making bucket public.

**Q2. [Medium] How do you restrict upload size/type?**

**A.** Sign Content-Type for PUT; for size limits use pre-signed POST with a `content-length-range` condition.

**Q3. [Hard] How to revoke an issued URL?**

**A.** Not individually; delete the object, change the key, or deny via bucket policy/revoke the signing role's sessions.

## [52. S3 Encryption](../../cloud-notes/02-aws-core/052-s3-encryption.md)

**Q1. [Easy] Is S3 encrypted by default?**

**A.** Yes, SSE-S3 for all new objects since Jan 2023.

**Q2. [Medium] SSE-S3 vs SSE-KMS?**

**A.** KMS adds key-level access control, rotation options and CloudTrail audit, at extra cost and quota limits.

**Q3. [Hard] Replicating SSE-KMS objects cross-region?**

**A.** Replication rule must opt in to KMS objects and specify the destination KMS key; role needs decrypt on source and encrypt on destination.

## [53. CloudFront — CDN](../../cloud-notes/02-aws-core/053-cloudfront-cdn.md)

**Q1. [Easy] What is an edge location?**

**A.** A CloudFront PoP that caches and serves content close to viewers.

**Q2. [Medium] How do TTLs work?**

**A.** Cache policy min/default/max TTL combined with origin Cache-Control headers.

**Q3. [Hard] Why can cache hit ratio be low?**

**A.** Cache key includes too many headers/cookies/query strings; reduce the cache key in the cache policy.

## [54. CloudFront + S3](../../cloud-notes/02-aws-core/054-cloudfront-s3.md)

**Q1. [Easy] Why put CloudFront in front of S3?**

**A.** Edge caching, HTTPS on custom domain, lower latency and a private bucket.

**Q2. [Medium] How do you ship a new frontend release safely?**

**A.** Hashed asset filenames with long cache; `index.html` no-cache plus invalidation.

**Q3. [Hard] Why 403 instead of 404 for missing keys?**

**A.** Without s3:ListBucket permission S3 returns 403 for missing objects; handle both in error responses.

## [55. CloudFront + ALB](../../cloud-notes/02-aws-core/055-cloudfront-alb.md)

**Q1. [Easy] Why CloudFront before an API?**

**A.** WAF/Shield, TLS termination at edge, persistent connections to origin, lower latency.

**Q2. [Medium] What origin protocol policy should you use?**

**A.** https-only, with a valid ACM cert on the ALB matching the origin domain.

**Q3. [Hard] How do you stop users bypassing CloudFront?**

**A.** CloudFront managed prefix list in the ALB SG plus a secret custom header verified by an ALB rule, rotated periodically.

## [56. CloudFront OAC](../../cloud-notes/02-aws-core/056-cloudfront-oac.md)

**Q1. [Easy] What does OAC do?**

**A.** Lets CloudFront access a private S3 origin using signed requests.

**Q2. [Medium] OAC vs OAI?**

**A.** OAC supports SSE-KMS, all Regions, dynamic methods and uses service principal + SourceArn; OAI is legacy.

**Q3. [Hard] OAC with SSE-KMS objects?**

**A.** The KMS key policy must allow the `cloudfront.amazonaws.com` service principal to decrypt/generate data keys with the distribution SourceArn condition.

## [57. Route 53 — DNS](../../cloud-notes/02-aws-core/057-route53-dns.md)

**Q1. [Easy] A vs CNAME vs Alias?**

**A.** A -> IP; CNAME -> another name; Alias -> AWS resource, free queries, works at apex.

**Q2. [Medium] Public vs private hosted zone?**

**A.** Public answers the internet; private answers only associated VPCs.

**Q3. [Hard] Domain registered elsewhere, DNS in Route 53?**

**A.** Create hosted zone, then set the registrar's nameservers to the 4 NS records Route 53 gives.

## [58. Route 53 Routing Policies](../../cloud-notes/02-aws-core/058-route53-routing-policies.md)

**Q1. [Easy] Which policy for canary release?**

**A.** Weighted.

**Q2. [Medium] Latency vs geolocation?**

**A.** Latency uses measured network latency; geolocation uses user's location regardless of speed (good for compliance/content).

**Q3. [Hard] Why is DNS failover not instant?**

**A.** Health check detection time plus TTL and resolver caching; use low TTL and consider Global Accelerator for faster failover.

## [59. Route 53 Health Checks](../../cloud-notes/02-aws-core/059-route53-health-checks.md)

**Q1. [Easy] What can a health check monitor?**

**A.** An endpoint, other health checks (calculated), or a CloudWatch alarm.

**Q2. [Medium] How to monitor a private VPC resource?**

**A.** Route 53 checkers are public; create a CloudWatch alarm on the resource metric and base the health check on it.

**Q3. [Hard] Design multi-Region failover for an API.**

**A.** Failover records (primary/secondary alias or IPs) each with health checks, low TTL, alarm via SNS; test failover regularly.
