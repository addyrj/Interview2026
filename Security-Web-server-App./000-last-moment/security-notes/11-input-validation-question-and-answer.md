# Input Validation Q&A

## Important scenario Q&A

**Q. The UI rejects an unexpected field but the API still writes it. Where should the fix go?**

**A.** Validate server-side and map approved inputs explicitly to writable properties. Send a benign unexpected field directly and assert storage stays unchanged.

## [196. Input Validation — Complete Guide](../../security-notes/11-input-validation/196-input-validation-complete-guide.md)

**Q. What should you remember about Input Validation — Complete Guide?**

**A.** Validate type, range, length and business constraints at server boundaries.

**Q. How would you verify the defense?**

**A.**

- Assert invalid input is rejected before database calls.

## [197. Whitelist vs Blacklist Validation](../../security-notes/11-input-validation/197-whitelist-vs-blacklist-validation.md)

**Q. What should you remember about Whitelist vs Blacklist Validation?**

**A.** Allowlist valid states for closed contracts. Denylists are incomplete for open-ended input.

**Q. How would you verify the defense?**

**A.**

- Test an unexpected value and preserve legitimate Unicode where permitted.

## [198. Server Side vs Client Side Validation](../../security-notes/11-input-validation/198-server-side-vs-client-side-validation.md)

**Q. What should you remember about Server Side vs Client Side Validation?**

**A.** Client validation helps usability. Server validation controls acceptance.

**Q. How would you verify the defense?**

**A.**

- Send an invalid fixture directly to the API and confirm rejection.

## [199. Validation Libraries](../../security-notes/11-input-validation/199-validation-libraries.md)

**Q. What should you remember about Validation Libraries?**

**A.** Use a schema library with deliberate coercion and unknown-field policy.

**Q. How would you verify the defense?**

**A.**

- Check whether numeric strings are accepted and whether extras are stripped or rejected.

## [200. File Upload Validation](../../security-notes/11-input-validation/200-file-upload-validation.md)

**Q. What should you remember about File Upload Validation?**

**A.** Validate upload ownership, size, format and storage location independently.

**Q. How would you verify the defense?**

**A.**

- Exercise an approved file and a harmless type mismatch.

## [201. File Type Validation](../../security-notes/11-input-validation/201-file-type-validation.md)

**Q. What should you remember about File Type Validation?**

**A.** Use declared media type, recognized file signatures and parser validation as appropriate.

**Q. How would you verify the defense?**

**A.**

- Verify a misleading file extension is rejected.

## [202. File Size Limits](../../security-notes/11-input-validation/202-file-size-limits.md)

**Q. What should you remember about File Size Limits?**

**A.** Bound upload size at the proxy and app. Account for decompressed and total sizes.

**Q. How would you verify the defense?**

**A.**

- Test exactly-at-limit and one-byte-over-limit fixtures.

## [203. Malicious File Upload Prevention](../../security-notes/11-input-validation/203-malicious-file-upload-prevention.md)

**Q. What should you remember about Malicious File Upload Prevention?**

**A.** Isolate uploaded files, restrict processing and apply safe download headers.

**Q. How would you verify the defense?**

**A.**

- Verify uploads cannot be served as trusted app documents.

## [204. Image Upload Security](../../security-notes/11-input-validation/204-image-upload-security.md)

**Q. What should you remember about Image Upload Security?**

**A.** Use a limited image decoder and bound dimensions and decompressed memory.

**Q. How would you verify the defense?**

**A.**

- Check the server rejects dimensions over policy before heavy processing.

## [205. PDF Upload Security](../../security-notes/11-input-validation/205-pdf-upload-security.md)

**Q. What should you remember about PDF Upload Security?**

**A.** Process PDFs in an isolated, resource-limited worker and serve original files deliberately.

**Q. How would you verify the defense?**

**A.**

- Confirm malformed or oversized files fail with controlled errors.

## [206. JSON Validation](../../security-notes/11-input-validation/206-json-validation.md)

**Q. What should you remember about JSON Validation?**

**A.** Parse bounded JSON and validate a strict schema before using its fields.

**Q. How would you verify the defense?**

**A.**

- Reject wrong types, unexpected structures and excess nesting.

## [207. XML Validation](../../security-notes/11-input-validation/207-xml-validation.md)

**Q. What should you remember about XML Validation?**

**A.** Disable external resolution in untrusted XML and validate accepted document structures.

**Q. How would you verify the defense?**

**A.**

- Verify parser settings with benign fixtures.

## [208. Regex Security (ReDoS Attack)](../../security-notes/11-input-validation/208-regex-security-redos-attack.md)

**Q. What should you remember about Regex Security (ReDoS Attack)?**

**A.** Backtracking regexes can consume excessive time on hostile or accidental input.

**Q. How would you verify the defense?**

**A.**

- Review ambiguous repetitions and cap input size before matching.

## [209. ReDoS Prevention](../../security-notes/11-input-validation/209-redos-prevention.md)

**Q. What should you remember about ReDoS Prevention?**

**A.** Prefer simple bounded patterns or an engine with appropriate runtime guarantees.

**Q. How would you verify the defense?**

**A.**

- Benchmark normal and near-limit benign inputs.

## [210. Request Size Limits](../../security-notes/11-input-validation/210-request-size-limits.md)

**Q. What should you remember about Request Size Limits?**

**A.** Enforce request-size budgets at entry points and parsers.

**Q. How would you verify the defense?**

**A.**

- Check both declared and streamed body behavior with synthetic requests.

## [211. Parameter Pollution](../../security-notes/11-input-validation/211-parameter-pollution.md)

**Q. What should you remember about Parameter Pollution?**

**A.** Duplicate query values need a documented contract across proxies and applications.

**Q. How would you verify the defense?**

**A.**

- Test a repeated parameter and confirm it is rejected or interpreted consistently.

## [212. Mass Assignment Attack](../../security-notes/11-input-validation/212-mass-assignment-attack.md)

**Q. What should you remember about Mass Assignment Attack?**

**A.** Mass assignment occurs when input can set protected model fields.

**Q. How would you verify the defense?**

**A.**

- Try setting a harmless protected status in a fixture and verify it remains unchanged.

## [213. Mass Assignment Prevention](../../security-notes/11-input-validation/213-mass-assignment-prevention.md)

**Q. What should you remember about Mass Assignment Prevention?**

**A.** Map approved input fields explicitly to write operations.

**Q. How would you verify the defense?**

**A.**

- Assert an unexpected role or owner field cannot affect storage.

## [214. Input Encoding](../../security-notes/11-input-validation/214-input-encoding.md)

**Q. What should you remember about Input Encoding?**

**A.** Choose canonical text and decoding rules for the context and avoid inconsistent repeated decoding.

**Q. How would you verify the defense?**

**A.**

- Test normalized Unicode where equality or identity depends on it.

## [215. Output Encoding](../../security-notes/11-input-validation/215-output-encoding.md)

**Q. What should you remember about Output Encoding?**

**A.** Encode output for its final parser. Structured APIs and safe sinks are easier to review.

**Q. How would you verify the defense?**

**A.**

- Demonstrate harmless punctuation remains data in HTML and JSON.
