# 185. Cookie Scope (Domain + Path)

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Host-only scope avoids unnecessary sibling access. Path controls sending behavior and is a weak isolation boundary.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Inspect Domain and Path and test the intended host.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 186](186-cookie-expiry-strategy.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
