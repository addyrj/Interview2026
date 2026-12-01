# 307. Run as Non-Root User

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Run as a non-root user and deliberately set file ownership.

**हिंदी में · इस सेक्शन का लक्ष्य** · कंटेनर की पहचान, फ़ाइल और नेटवर्क पहुँच सीमित रखें।

## 🛡️ Defensive check

- [ ] Verify the intended user can write only to approved runtime paths.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 308](308-read-only-filesystem.md) · [Reference](https://docs.docker.com/engine/security/)
