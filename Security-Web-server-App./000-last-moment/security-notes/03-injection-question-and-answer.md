# Injection Q&A

## Important scenario Q&A

**Q. A developer fixed query values but the user still controls sort order. How should the query handle that?**

**A.** Map supported sort choices to predefined identifiers and use bound parameters for values. Check unsupported choices fail before execution.

## [026. SQL Injection — Complete Guide](../../security-notes/03-injection/026-sql-injection.md)

**Q. What should you remember about SQL Injection — Complete Guide?**

**A.** Bind SQL values through the driver and allowlist fixed structural choices such as sort columns. Scope the database role separately.

## [027. SQL Injection Types](../../security-notes/03-injection/027-sql-injection-types.md)

**Q. Do generic errors resolve SQL injection?**

**A.** They reduce information disclosure. Parameter binding fixes the instruction boundary.

**Q. How would you verify the defense?**

**A.**

- Bind every value.
- Standardize outward errors.
- Test that query text stays constant across inputs.

## [028. SQL Injection — How to Prevent](../../security-notes/03-injection/028-sql-injection-how-to-prevent.md)

**Q. Can you bind a column name as an ordinary value?**

**A.** Usually no. Resolve the user's choice through an allowlist of server-defined identifiers.

**Q. How would you verify the defense?**

**A.**

- Use bind variables for values.
- Map sort choices to trusted constants.
- Verify the database role cannot perform unrelated writes.

## [029. SQL Injection in Node.js](../../security-notes/03-injection/029-sql-injection-in-node-js.md)

**Q. Where should tenant ID come from?**

**A.** Use the verified principal or authorized context, then bind it along with the resource ID.

**Q. How would you verify the defense?**

**A.**

- Validate the route DTO.
- Bind values in the repository.
- Test the query object passed to the driver.

## [030. SQL Injection in MySQL](../../security-notes/03-injection/030-sql-injection-in-mysql.md)

**Q. How do you verify placeholder ordering?**

**A.** Add a fixture where swapping two differently typed values changes the result or fails.

**Q. How would you verify the defense?**

**A.**

- Use the driver's execute API.
- Map structural options separately.
- Exercise apostrophes and Unicode as ordinary values.

## [031. SQL Injection in PostgreSQL](../../security-notes/03-injection/031-sql-injection-in-postgresql.md)

**Q. How should optional filtering work?**

**A.** Build fixed permitted clauses and bind each selected value in the resulting parameter list.

**Q. How would you verify the defense?**

**A.**

- Pass text and values separately.
- Allowlist structural options.
- Scope the database role to required tables.

## [032. NoSQL Injection (MongoDB)](../../security-notes/03-injection/032-nosql-injection-mongodb.md)

**Q. Will a JSON parser alone enforce a string field?**

**A.** No. Parsing checks JSON syntax. A schema or explicit validation must enforce field types.

**Q. How would you verify the defense?**

**A.**

- Require primitive types.
- Construct the filter on the server.
- Reject unknown object shapes.

## [033. NoSQL Injection Prevention](../../security-notes/03-injection/033-nosql-injection-prevention.md)

**Q. What should a search endpoint return for an invalid filter shape?**

**A.** Return a controlled validation error before invoking the database.

**Q. How would you verify the defense?**

**A.**

- Validate nested types.
- Assemble filters explicitly.
- Add negative fixtures for arrays, objects, and unknown fields.

## [034. Command Injection](../../security-notes/03-injection/034-command-injection.md)

**Q. Does disabling the shell remove all subprocess risks?**

**A.** It removes shell parsing. The target executable can still interpret options or file paths, so argument policy is still required.

**Q. How would you verify the defense?**

**A.**

- Prefer a library API.
- Use a fixed executable when a subprocess is necessary.
- Validate every argument against the application contract.

## [035. Command Injection Prevention](../../security-notes/03-injection/035-command-injection-prevention.md)

**Q. What should a subprocess negative test assert?**

**A.** Verify an invalid argument is rejected before the process starts and a timeout is reported explicitly.

**Q. How would you verify the defense?**

**A.**

- Use a fixed argument model.
- Run under a restricted identity.
- Set deadline and output limits.

## [036. LDAP Injection](../../security-notes/03-injection/036-ldap-injection.md)

**Q. Why must LDAP escaping match the destination context?**

**A.** An escaped value for one grammar may still have structural meaning in another.

**Q. How would you verify the defense?**

**A.**

- Use typed lookup functions.
- Use context-appropriate escaping where required.
- Restrict the bind account.

## [037. XML Injection + XXE](../../security-notes/03-injection/037-xml-injection-xxe.md)

**Q. Where should a parser-specific default be verified?**

**A.** Check the selected library version and prove behavior with a regression test.

**Q. How would you verify the defense?**

**A.**

- Disable DTD and external resolution as supported.
- Bound input size.
- Test the installed parser with a harmless local fixture.

## [038. Template Injection (SSTI)](../../security-notes/03-injection/038-template-injection-ssti.md)

**Q. Does output encoding solve server-side template evaluation?**

**A.** Output encoding addresses the output context. The application must also prevent untrusted template compilation.

**Q. How would you verify the defense?**

**A.**

- Use trusted templates and pass input as data.
- Scope exposed helper functions.
- Test that template-looking content stays literal.

## [039. Header Injection](../../security-notes/03-injection/039-header-injection.md)

**Q. What should a validation test prove?**

**A.** An invalid value is rejected and the client receives no unexpected header.

**Q. How would you verify the defense?**

**A.**

- Use the framework header API.
- Reject invalid values.
- Avoid forwarding arbitrary upstream headers.

## [040. Path Traversal Attack](../../security-notes/03-injection/040-path-traversal-attack.md)

**Q. Does a normalized path establish user authorization?**

**A.** No. Normalization addresses path interpretation. The application must still check access to the selected object.

**Q. How would you verify the defense?**

**A.**

- Prefer opaque IDs.
- Map them to records the principal may access.
- Isolate storage and test denied paths.

## [041. Path Traversal Prevention](../../security-notes/03-injection/041-path-traversal-prevention.md)

**Q. What is safer than implementing path checks in every route?**

**A.** Centralize storage access behind a scoped API with opaque file IDs and authorization.

**Q. How would you verify the defense?**

**A.**

- Use server-owned file IDs where possible.
- Avoid trusting writable path components.
- Enforce permissions independently of string checks.

## [042. Code Injection](../../security-notes/03-injection/042-code-injection.md)

**Q. What would you use for configurable arithmetic?**

**A.** Use a narrow expression grammar without arbitrary executable code or ambient authority.

**Q. How would you verify the defense?**

**A.**

- Use a parser for the supported grammar.
- Enforce size and operation limits.
- Reject constructs outside the contract.

## [043. OS Command Injection](../../security-notes/03-injection/043-os-command-injection.md)

**Q. Why review the subprocess environment?**

**A.** Inherited credentials and search paths can expand the effects beyond intended input and output.

**Q. How would you verify the defense?**

**A.**

- Run a fixed program under a scoped identity.
- Pass only required environment values.
- Contain file and network access.

## [044. Log Injection](../../security-notes/03-injection/044-log-injection.md)

**Q. What should a log format test assert?**

**A.** One request produces one correctly parsed event with the expected fields.

**Q. How would you verify the defense?**

**A.**

- Use structured events and controlled field names.
- Encode message values.
- Redact sensitive details.

## [045. Email Injection](../../security-notes/03-injection/045-email-injection.md)

**Q. How do you test the feature offline?**

**A.** Use a capture transport and assert recipient and sender metadata for honest and invalid fixture inputs.

**Q. How would you verify the defense?**

**A.**

- Use a structured mail API.
- Fix destination and sender policy on the server.
- Validate any reply address and test recorded recipients.
