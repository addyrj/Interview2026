# 444. GITHUB_TOKEN Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Scope GITHUB_TOKEN through explicit workflow or job permissions.

**हिंदी में · इस सेक्शन का लक्ष्य** · बिल्ड, रिलीज़, और डिप्लॉयमेंट पहचान को अलग सुरक्षित रखें।

## 🛡️ Defensive check

- [ ] Confirm a test job performing read-only work cannot write to the repository.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 445](445-dependency-scanning.md) · [Reference](https://docs.github.com/en/actions/reference/security/secure-use)
