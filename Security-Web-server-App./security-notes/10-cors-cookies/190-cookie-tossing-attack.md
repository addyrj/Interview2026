# 190. Cookie Tossing Attack

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Duplicate cookie names across scopes can create ambiguous parsing.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Use host-only sensitive cookies and verify duplicate inputs follow a safe rejection policy.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 191](191-supercookie-attack.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
