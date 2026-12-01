# 130. Function Level Access Control

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Check permissions at the sensitive function, including internal callers that bypass a route.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर कार्रवाई और संसाधन पर सर्वर अनुमति जाँचे।

## 🛡️ Defensive check

- [ ] Trace both a background job and HTTP route into the same policy check.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 131](../08-https-tls/131-http-vs-https-security-difference.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
