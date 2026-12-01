# Docker and container security quick revision

Use these checks to explain the control, its boundary, and how you would verify it in an interview.

- Select and rebuild a maintained minimal base. Scan and verify the artifact digest actually deployed. [Topic 309](../16-docker-security/309-docker-image-security.md)
- Run as a non-root user and grant write access only to required directories. [Topic 307](../16-docker-security/307-run-as-non-root-user.md)
- Use a read-only root filesystem when application behavior allows it. Mount required writable paths deliberately. [Topic 308](../16-docker-security/308-read-only-filesystem.md)
- Use scoped credentials at runtime and keep them out of build layers and logs. [Topic 312](../16-docker-security/312-docker-secrets.md)
- Review whether any container truly needs broad host privileges. Document narrowly scoped permissions. [Topic 320](../16-docker-security/320-privileged-mode-why-dangerous.md)
- Check required and denied service flows using the installed networking implementation. [Topic 326](../16-docker-security/326-k8s-network-policies.md)
