# Aws Security Q&A

## Important scenario Q&A

**Q. A deploy role unexpectedly reads production data. How do you scope AWS access?**

**A.** Separate deployment and runtime responsibilities and constrain actions and resources. Verify expected and denied operations using test resources.

## [127. AWS Security Overview](../../cloud-notes/06-aws-security/127-aws-security-overview.md)

**Q1. [Easy] What is the shared responsibility model?**

**A.** AWS secures the infrastructure; the customer secures configuration, identities and data.

**Q2. [Medium] How to give an EC2/ECS app AWS access safely?**

**A.** Attach an IAM role (instance/task role); credentials are temporary and rotated automatically.

**Q3. [Hard] How do you detect and respond to a leaked key?**

**A.** CloudTrail + GuardDuty alerts, deactivate key, review activity, rotate, move to roles, add SCP/permission boundaries.

## [128. AWS Shield (DDoS)](../../cloud-notes/06-aws-security/128-aws-shield-ddos.md)

**Q1. [Easy] Is Shield Standard free?**

**A.** Yes, enabled automatically for all customers.

**Q2. [Medium] Shield vs WAF?**

**A.** Shield = DDoS (mostly L3/L4, plus L7 with Advanced + WAF); WAF = HTTP rule filtering.

**Q3. [Hard] Design DDoS-resilient architecture.**

**A.** CloudFront + WAF rate limits + Shield Advanced, autoscaling, Route 53, hidden origin, caching.

## [129. AWS WAF](../../cloud-notes/06-aws-security/129-aws-waf.md)

**Q1. [Easy] What does WAF protect against?**

**A.** Common web exploits (SQLi, XSS) and abusive traffic at layer 7.

**Q2. [Medium] WAF vs security group?**

**A.** SG filters by IP/port (L3/L4); WAF inspects HTTP content.

**Q3. [Hard] How to handle false positives?**

**A.** Count mode, logging to S3/CloudWatch, exclude specific rules in the managed group, scope-down statements.

## [130. AWS Secrets Manager](../../cloud-notes/06-aws-security/130-aws-secrets-manager.md)

**Q1. [Easy] Why not a .env file?**

**A.** Not encrypted, not audited, hard to rotate.

**Q2. [Medium] Secrets Manager vs Parameter Store?**

**A.** SM has rotation and cross-account sharing but costs per secret; Parameter Store is cheaper/simple config with SecureString.

**Q3. [Hard] How does zero-downtime rotation work?**

**A.** Rotation Lambda creates a new version (AWSPENDING), tests it, then promotes to AWSCURRENT; apps refetch on auth failure or by TTL.

## [131. AWS Systems Manager Parameter Store](../../cloud-notes/06-aws-security/131-aws-systems-manager-parameter-store.md)

**Q1. [Easy] What are the parameter types?**

**A.** String, StringList, SecureString.

**Q2. [Medium] Parameter Store vs Secrets Manager?**

**A.** Parameter Store is cheap config storage; Secrets Manager adds rotation and replication.

**Q3. [Hard] How do you inject parameters into ECS?**

**A.** In the task definition `secrets` with `valueFrom` the parameter ARN; execution role needs ssm:GetParameters and kms:Decrypt.

## [132. KMS - Key Management](../../cloud-notes/06-aws-security/132-kms-key-management.md)

**Q1. [Easy] What is KMS for?**

**A.** Managing encryption keys used to protect data.

**Q2. [Medium] What is envelope encryption?**

**A.** Encrypt data with a data key, encrypt the data key with a KMS key.

**Q3. [Hard] AWS managed vs customer managed keys?**

**A.** AWS managed are automatic and not configurable; customer managed give custom policy, rotation, cross-account use and disable/delete control.

## [133. Certificate Manager (ACM)](../../cloud-notes/06-aws-security/133-certificate-manager-acm.md)

**Q1. [Easy] Is ACM free?**

**A.** Public certificates are free when used with integrated services.

**Q2. [Medium] Why can't I install an ACM cert on my VPS/EC2 nginx?**

**A.** Public ACM certs cannot be exported; use Let's Encrypt/certbot there or terminate TLS at ALB/CloudFront.

**Q3. [Hard] DNS vs email validation?**

**A.** DNS validation is automatable and enables auto-renewal; email is manual and fragile.

## [134. CloudTrail - Audit Logs](../../cloud-notes/06-aws-security/134-cloudtrail-audit-logs.md)

**Q1. [Easy] What does CloudTrail log?**

**A.** AWS API activity: management events and optionally data events.

**Q2. [Medium] CloudTrail vs CloudWatch vs Config?**

**A.** CloudTrail = who did what; CloudWatch = metrics/logs/alarms; Config = resource state history/compliance.

**Q3. [Hard] How to alert on root login?**

**A.** Trail to CloudWatch Logs, metric filter on userIdentity.type=Root, alarm to SNS (or EventBridge rule on the sign-in event).

## [135. CloudWatch - Monitoring](../../cloud-notes/06-aws-security/135-cloudwatch-monitoring.md)

**Q1. [Easy] What are the main parts?**

**A.** Metrics, Logs, Alarms, Dashboards, Events.

**Q2. [Medium] Basic vs detailed monitoring?**

**A.** EC2 basic is 5-minute, detailed is 1-minute (paid).

**Q3. [Hard] How to monitor a containerised Node app?**

**A.** awslogs/FireLens to CloudWatch Logs, Container Insights, custom metrics (EMF), alarms on 5xx/latency/p99, X-Ray for traces.

## [136. CloudWatch Logs](../../cloud-notes/06-aws-security/136-cloudwatch-logs.md)

**Q1. [Easy] Log group vs log stream?**

**A.** Group = collection with shared settings; stream = sequence from one source.

**Q2. [Medium] How to turn logs into alarms?**

**A.** Metric filter on the group creates a metric, then an alarm on it.

**Q3. [Hard] Ship logs to a central account/OpenSearch?**

**A.** Subscription filters to Firehose/Kinesis, cross-account destination, Firehose delivers to S3/OpenSearch.

## [137. CloudWatch Metrics](../../cloud-notes/06-aws-security/137-cloudwatch-metrics.md)

**Q1. [Easy] What is a dimension?**

**A.** A name/value pair that identifies a metric variant.

**Q2. [Medium] Standard vs high-resolution custom metric?**

**A.** Standard has 1-minute granularity; high-resolution allows down to 1 second.

**Q3. [Hard] Emit metrics cheaply from Lambda/containers?**

**A.** Embedded Metric Format: log a JSON line and CloudWatch extracts metrics, avoiding PutMetricData calls.

## [138. CloudWatch Alarms](../../cloud-notes/06-aws-security/138-cloudwatch-alarms.md)

**Q1. [Easy] What are the alarm states?**

**A.** OK, ALARM, INSUFFICIENT_DATA.

**Q2. [Medium] How does an alarm trigger scaling?**

**A.** A target tracking or step scaling policy uses the alarm to change desired capacity.

**Q3. [Hard] Reduce alert fatigue?**

**A.** Composite alarms, M-of-N evaluation, anomaly detection, alert on symptoms (5xx, latency) not causes.

## [139. CloudWatch Dashboards](../../cloud-notes/06-aws-security/139-cloudwatch-dashboards.md)

**Q1. [Easy] What is a dashboard widget?**

**A.** A single panel such as a graph, number or log query.

**Q2. [Medium] Can a dashboard span regions?**

**A.** Yes, a widget specifies its own region; dashboards are global-view.

**Q3. [Hard] CloudWatch dashboards or Grafana?**

**A.** CloudWatch is zero-setup for AWS metrics; Grafana suits multi-source (Prometheus, Loki, SQL) and richer visuals.

## [140. AWS Config](../../cloud-notes/06-aws-security/140-aws-config.md)

**Q1. [Easy] What does Config do?**

**A.** Tracks resource configuration changes and checks compliance.

**Q2. [Medium] Config vs CloudTrail?**

**A.** CloudTrail = who made which API call; Config = what the resource looked like before and after.

**Q3. [Hard] Detect and auto-fix public buckets?**

**A.** Config rule detects, EventBridge/remediation action runs SSM Automation to block public access, SNS notifies, aggregator for the whole organization.

## [141. GuardDuty](../../cloud-notes/06-aws-security/141-guardduty.md)

**Q1. [Easy] Does GuardDuty need an agent?**

**A.** No, it reads AWS-internal logs directly.

**Q2. [Medium] How do you auto-respond to a finding?**

**A.** EventBridge rule on "GuardDuty Finding" -> Lambda that isolates the EC2 (swap security group) or disables the IAM key.

**Q3. [Hard] How to run it across 50 accounts?**

**A.** Organizations delegated administrator, auto-enable for new members, aggregate findings in one security account, forward to Security Hub.

## [142. Security Hub](../../cloud-notes/06-aws-security/142-security-hub.md)

**Q1. [Easy] What is ASFF?**

**A.** AWS Security Finding Format, the common JSON schema for findings.

**Q2. [Medium] Difference from GuardDuty?**

**A.** GuardDuty detects threats; Security Hub aggregates and checks configuration compliance.

**Q3. [Hard] How to centralise multi-account/multi-region?**

**A.** Delegated admin in Organizations plus a finding aggregator region.

## [143. Inspector](../../cloud-notes/06-aws-security/143-inspector.md)

**Q1. [Easy] What does Inspector scan?**

**A.** EC2, ECR images, Lambda functions.

**Q2. [Medium] Inspector vs GuardDuty?**

**A.** Inspector finds vulnerabilities before attack; GuardDuty detects active threats.

**Q3. [Hard] How to block a vulnerable image deployment?**

**A.** Use Inspector findings via EventBridge to fail the pipeline or tag the image, plus a CI gate on critical CVEs.

## [144. Macie](../../cloud-notes/06-aws-security/144-macie.md)

**Q1. [Easy] What does Macie protect?**

**A.** Sensitive data in S3.

**Q2. [Medium] How are findings used?**

**A.** Sent to Security Hub/EventBridge; trigger Lambda to quarantine or restrict the object.

**Q3. [Hard] How to cut cost on petabytes?**

**A.** Sampling depth, include/exclude by prefix or tag, scan only new objects with scheduled jobs.

## [145. VPC Flow Logs](../../cloud-notes/06-aws-security/145-vpc-flow-logs.md)

**Q1. [Easy] What do flow logs contain?**

**A.** Traffic metadata, not payloads.

**Q2. [Medium] SG allows but app unreachable - how to debug?**

**A.** Check flow logs for ACCEPT/REJECT; REJECT points to NACL or SG; ACCEPT with no reply points to app or return path.

**Q3. [Hard] Does traffic to the DNS resolver or metadata IP appear?**

**A.** No, some traffic (Amazon DNS, instance metadata, DHCP) is not logged.

## [146. AWS Organizations](../../cloud-notes/06-aws-security/146-aws-organizations.md)

**Q1. [Easy] Why multiple accounts?**

**A.** Isolation, security boundaries, separate billing.

**Q2. [Medium] What is an OU?**

**A.** A folder of accounts to which policies attach and inherit.

**Q3. [Hard] How is a new account bootstrapped consistently?**

**A.** Control Tower / Account Factory or CloudFormation StackSets to deploy baseline roles, logging, GuardDuty.

## [147. Service Control Policies (SCP)](../../cloud-notes/06-aws-security/147-service-control-policies-scp.md)

**Q1. [Easy] Do SCPs affect the management account?**

**A.** No.

**Q2. [Medium] SCP allows S3, IAM has no S3 allow - result?**

**A.** Denied; both are required.

**Q3. [Hard] Deny-list vs allow-list strategy?**

**A.** Default FullAWSAccess + targeted denies is easier; allow-list is stricter but requires listing every needed service.

## [148. AWS Cost Explorer](../../cloud-notes/06-aws-security/148-aws-cost-explorer.md)

**Q1. [Easy] What can you group by?**

**A.** Service, account, region, tag, usage type.

**Q2. [Medium] Why is a tag missing in reports?**

**A.** It must be activated as a cost allocation tag; it applies going forward.

**Q3. [Hard] How would you find a sudden spike?**

**A.** Daily granularity by service then by usage type; compare to Cost Anomaly Detection alert.

## [149. AWS Budgets](../../cloud-notes/06-aws-security/149-aws-budgets.md)

**Q1. [Easy] Actual vs forecasted alert?**

**A.** Actual = already spent; forecasted = predicted to exceed.

**Q2. [Medium] Can a budget stop spend?**

**A.** Via Budget Actions applying a restrictive policy or stopping instances.

**Q3. [Hard] Per-team budgets in one org?**

**A.** Filter by cost-allocation tag or linked account, one budget per team.

## [150. Trusted Advisor](../../cloud-notes/06-aws-security/150-trusted-advisor.md)

**Q1. [Easy] What does it recommend?**

**A.** Cost, security, performance, fault tolerance, limits.

**Q2. [Medium] Trusted Advisor vs Security Hub?**

**A.** TA gives broad best-practice advice; Security Hub is a dedicated compliance/finding aggregator.

**Q3. [Hard] How to automate responses?**

**A.** EventBridge events from TA check status changes trigger Lambda or notifications (needs supported plan).
