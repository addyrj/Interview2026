# SQL injection prevention quick revision

Use these checks to explain the control, its boundary, and how you would verify it in an interview.

- Keep SQL text and bound values separate. Use bind parameters throughout the repository layer. [Topic 018](../02-owasp-top10/018-a03-injection-attacks.md)
- Map structural choices such as sort fields to fixed server-side alternatives. [Topic 028](../03-injection/028-sql-injection-how-to-prevent.md)
- Check MySQL placeholder order and types through the actual prepared-execution API. [Topic 030](../03-injection/030-sql-injection-in-mysql.md)
- For PostgreSQL, pass positional values with the corresponding statement. Keep tenant filters in the query. [Topic 031](../03-injection/031-sql-injection-in-postgresql.md)
- Review stored procedures for dynamic SQL and keep the execution role scoped. [Topic 247](../13-database-security/247-stored-procedures-security.md)
- Check ordinary special-character values are handled consistently and do not change the generated SQL text. [Topic 495](../25-interview-problems/495-implement-sql-injection-prevention/notes.md)
