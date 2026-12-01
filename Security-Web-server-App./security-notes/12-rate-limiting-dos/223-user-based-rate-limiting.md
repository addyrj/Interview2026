# 223. User-based Rate Limiting

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Use an authenticated user or tenant key for fairness after identity is known.

**हिंदी में · इस सेक्शन का लक्ष्य** · रिक्वेस्ट की गति, कनेक्शन और काम की लागत पर सीमाएँ रखें।

## 🛡️ Defensive check

- [ ] Confirm one tenant exceeding quota leaves another unaffected.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 224](224-api-rate-limiting.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)
