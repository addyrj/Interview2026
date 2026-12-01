# 204. Image Upload Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Use a limited image decoder and bound dimensions and decompressed memory.

**हिंदी में · इस सेक्शन का लक्ष्य** · सर्वर पर इनपुट का आकार, प्रकार और अनुमत फ़ील्ड जाँचें।

## 🛡️ Defensive check

- [ ] Check the server rejects dimensions over policy before heavy processing.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 205](205-pdf-upload-security.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
