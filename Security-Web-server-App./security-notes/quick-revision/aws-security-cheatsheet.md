# AWS security quick revision

Use these checks to explain the control, its boundary, and how you would verify it in an interview.

- Map shared responsibilities to the selected services and document who owns each control. [Topic 416](../21-cloud-security/416-aws-security-basics.md)
- Use scoped IAM permissions and temporary workload credentials. Verify the intended role can act only on its resources. [Topic 419](../21-cloud-security/419-iam-policies-least-privilege.md)
- Test S3 policy and default encryption separately. Review account-level public-access policy. [Topic 423](../21-cloud-security/423-s3-bucket-security.md)
- Allow only required VPC ingress and egress. Check actual workload paths. [Topic 428](../21-cloud-security/428-security-groups-configuration.md)
- Verify relevant API events appear in the intended CloudTrail dataset with restricted log access. [Topic 430](../21-cloud-security/430-cloudtrail-audit-logging.md)
- Rehearse secret rotation with a scoped application identity and confirm reconnect and recovery. [Topic 436](../21-cloud-security/436-aws-secrets-manager.md)
