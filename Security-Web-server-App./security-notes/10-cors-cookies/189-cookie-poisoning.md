# 189. Cookie Poisoning

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Signed or server-stored state protects sensitive cookie values from silent modification.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Modify a harmless preference fixture and verify protected state is refused if invalid.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 190](190-cookie-tossing-attack.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
