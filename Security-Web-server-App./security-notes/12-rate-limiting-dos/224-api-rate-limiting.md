# 224. API Rate Limiting

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Budget API work by endpoint, identity and cost, with useful retry feedback.

**हिंदी में · इस सेक्शन का लक्ष्य** · रिक्वेस्ट की गति, कनेक्शन और काम की लागत पर सीमाएँ रखें।

## 🛡️ Defensive check

- [ ] Verify an allowed request succeeds after the advertised recovery interval.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 225](225-sliding-window-rate-limit.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)
