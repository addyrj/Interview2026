# 321. Capabilities in Docker

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Capabilities divide operating-system privileges. Drop unnecessary capabilities by default.

**हिंदी में · इस सेक्शन का लक्ष्य** · कंटेनर की पहचान, फ़ाइल और नेटवर्क पहुँच सीमित रखें।

## 🛡️ Defensive check

- [ ] Document and test any narrow capability added back.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 322](322-seccomp-profiles.md) · [Reference](https://docs.docker.com/engine/security/)
