# 119. IDOR — Insecure Direct Object Reference

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

An object identifier is a locator. Authorization determines whether the caller may use it.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर कार्रवाई और संसाधन पर सर्वर अनुमति जाँचे।

## 🛡️ Defensive check

- [ ] Verify a known fixture ID owned by another tenant yields no data.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 016](../02-owasp-top10/016-a01-broken-access-control.md) · [Next topic 120](120-idor-prevention.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
