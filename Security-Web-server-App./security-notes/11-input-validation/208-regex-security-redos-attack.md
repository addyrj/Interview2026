# 208. Regex Security (ReDoS Attack)

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Backtracking regexes can consume excessive time on hostile or accidental input.

**हिंदी में · इस सेक्शन का लक्ष्य** · सर्वर पर इनपुट का आकार, प्रकार और अनुमत फ़ील्ड जाँचें।

## 🛡️ Defensive check

- [ ] Review ambiguous repetitions and cap input size before matching.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 209](209-redos-prevention.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
