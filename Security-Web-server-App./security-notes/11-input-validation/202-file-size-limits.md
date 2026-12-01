# 202. File Size Limits

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Bound upload size at the proxy and app. Account for decompressed and total sizes.

**हिंदी में · इस सेक्शन का लक्ष्य** · सर्वर पर इनपुट का आकार, प्रकार और अनुमत फ़ील्ड जाँचें।

## 🛡️ Defensive check

- [ ] Test exactly-at-limit and one-byte-over-limit fixtures.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 203](203-malicious-file-upload-prevention.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
