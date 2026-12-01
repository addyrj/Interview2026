# 507. Secure Docker Setup

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Build a minimal container with a non-root user, scoped mounts and runtime limits.

**हिंदी में · इस सेक्शन का लक्ष्य** · रक्षा नियंत्रण बनाकर उसके पास और फ़ेल दोनों केस जाँचें।

## 🛡️ Defensive check

- [ ] Review the fixture image and report whether the app starts under the policy.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 306](../../16-docker-security/306-docker-security-complete-guide.md) · [Next topic 508](../508-setup-fail2ban/notes.md) · [Reference](https://cheatsheetseries.owasp.org/)
