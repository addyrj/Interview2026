# 334. Git History — Secret Leaks

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Treat a leaked credential as exposed even if repository history is later cleaned.

**हिंदी में · इस सेक्शन का लक्ष्य** · गुप्त मानों की पहुँच, रोटेशन और हटाने की प्रक्रिया तय करें।

## 🛡️ Defensive check

- [ ] Revoke it, review use and coordinate any necessary history remediation.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 335](335-git-secrets-tool.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
