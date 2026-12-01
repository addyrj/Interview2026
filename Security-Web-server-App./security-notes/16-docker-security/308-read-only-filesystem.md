# 308. Read-Only Filesystem

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

A read-only root filesystem limits changes to the container image layer.

**हिंदी में · इस सेक्शन का लक्ष्य** · कंटेनर की पहचान, फ़ाइल और नेटवर्क पहुँच सीमित रखें।

## 🛡️ Defensive check

- [ ] Mount only required writable paths and run a startup smoke check.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 309](309-docker-image-security.md) · [Reference](https://docs.docker.com/engine/security/)
