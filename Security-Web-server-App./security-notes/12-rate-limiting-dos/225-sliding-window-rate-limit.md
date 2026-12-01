# 225. Sliding Window Rate Limit

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Sliding windows track recent activity rather than only calendar buckets.

**हिंदी में · इस सेक्शन का लक्ष्य** · रिक्वेस्ट की गति, कनेक्शन और काम की लागत पर सीमाएँ रखें।

## 🛡️ Defensive check

- [ ] Check requests around a window boundary under a fake clock.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 226](226-token-bucket-rate-limit.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)
