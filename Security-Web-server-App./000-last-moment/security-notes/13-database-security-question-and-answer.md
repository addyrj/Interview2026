# Database Security Q&A

## Important scenario Q&A

**Q. A reporting job can alter production rows. How do you verify least privilege?**

**A.** Use a separate scoped read role and test allowed reporting reads and denied writes with the real application identity in staging.

## [241. Database Security — Complete Guide](../../security-notes/13-database-security/241-database-security-complete-guide.md)

**Q. What should you remember about Database Security — Complete Guide?**

**A.** Database security covers identity, network exposure, queries, backups and monitoring.

**Q. How would you verify the defense?**

**A.**

- Inventory the application role and test restoration of a protected backup.

## [242. Principle of Least Privilege (DB)](../../security-notes/13-database-security/242-principle-of-least-privilege-db.md)

**Q. What should you remember about Principle of Least Privilege (DB)?**

**A.** Database roles need only the permissions required by their workload.

**Q. How would you verify the defense?**

**A.**

- Verify a read-only worker cannot modify a fixture table.

## [243. Database User Permissions](../../security-notes/13-database-security/243-database-user-permissions.md)

**Q. What should you remember about Database User Permissions?**

**A.** Separate runtime, migration and administrative roles.

**Q. How would you verify the defense?**

**A.**

- Review inherited grants and run operations under the intended role.

## [244. Connection String Security](../../security-notes/13-database-security/244-connection-string-security.md)

**Q. What should you remember about Connection String Security?**

**A.** Connection strings often carry credentials and transport settings.

**Q. How would you verify the defense?**

**A.**

- Keep them in managed configuration and verify logs redact them.

## [245. Database Connection Pooling Security](../../security-notes/13-database-security/245-database-connection-pooling-security.md)

**Q. What should you remember about Database Connection Pooling Security?**

**A.** Connection pooling can retain session state across requests.

**Q. How would you verify the defense?**

**A.**

- Verify tenant and transaction state are reset or locally scoped when connections return.

## [246. Parameterized Queries](../../security-notes/13-database-security/246-parameterized-queries.md)

**Q. What should you remember about Parameterized Queries?**

**A.** Bind values separately from SQL structure.

**Q. How would you verify the defense?**

**A.**

- Assert query text stays constant when fixture values change.

## [247. Stored Procedures Security](../../security-notes/13-database-security/247-stored-procedures-security.md)

**Q. What should you remember about Stored Procedures Security?**

**A.** Stored procedures require the same parameterization and privilege review as application code.

**Q. How would you verify the defense?**

**A.**

- Inspect dynamic SQL and verify the calling role has only required execution grants.

## [248. Database Encryption at Rest](../../security-notes/13-database-security/248-database-encryption-at-rest.md)

**Q. What should you remember about Database Encryption at Rest?**

**A.** Encryption at rest protects storage media under its key and access model.

**Q. How would you verify the defense?**

**A.**

- Identify which threats remain when the database process can decrypt data.

## [249. Column Level Encryption](../../security-notes/13-database-security/249-column-level-encryption.md)

**Q. What should you remember about Column Level Encryption?**

**A.** Column encryption can reduce access to selected fields under a narrower key policy.

**Q. How would you verify the defense?**

**A.**

- Confirm only authorized callers can recover a sensitive fixture value.

## [250. Transparent Data Encryption](../../security-notes/13-database-security/250-transparent-data-encryption.md)

**Q. What should you remember about Transparent Data Encryption?**

**A.** Transparent data encryption protects storage files while normal queries still return plaintext.

**Q. How would you verify the defense?**

**A.**

- Check encrypted backup and key recovery procedures together.

## [251. Database Audit Logging](../../security-notes/13-database-security/251-database-audit-logging.md)

**Q. What should you remember about Database Audit Logging?**

**A.** Audit privileged database actions with an actor, object and outcome.

**Q. How would you verify the defense?**

**A.**

- Verify database records can be correlated with an authorized change.

## [252. SQL Firewall](../../security-notes/13-database-security/252-sql-firewall.md)

**Q. What should you remember about SQL Firewall?**

**A.** A database activity policy can identify or restrict unexpected queries.

**Q. How would you verify the defense?**

**A.**

- Test an allowed fixture statement and a denied nonbusiness operation.

## [253. Database Backup Security](../../security-notes/13-database-security/253-database-backup-security.md)

**Q. What should you remember about Database Backup Security?**

**A.** Backups require access controls, protected storage and restoration exercises.

**Q. How would you verify the defense?**

**A.**

- Restore to an isolated environment and measure recovery time.

## [254. Backup Encryption](../../security-notes/13-database-security/254-backup-encryption.md)

**Q. What should you remember about Backup Encryption?**

**A.** Encrypt backups and protect the keys independently.

**Q. How would you verify the defense?**

**A.**

- Test an authorized restore using the designated recovery identity.

## [255. MongoDB Security Guide](../../security-notes/13-database-security/255-mongodb-security-guide.md)

**Q. What should you remember about MongoDB Security Guide?**

**A.** MongoDB needs scoped users, network isolation and verified TLS.

**Q. How would you verify the defense?**

**A.**

- Confirm administrative and application roles have distinct permissions.

## [256. MongoDB Authentication Setup](../../security-notes/13-database-security/256-mongodb-authentication-setup.md)

**Q. What should you remember about MongoDB Authentication Setup?**

**A.** Enable authenticated MongoDB access and provision only required scoped roles.

**Q. How would you verify the defense?**

**A.**

- Verify unauthenticated connections cannot read fixture collections.

## [257. Redis Security Guide](../../security-notes/13-database-security/257-redis-security-guide.md)

**Q. What should you remember about Redis Security Guide?**

**A.** Redis should have limited connectivity, scoped ACL users and suitable transport protection.

**Q. How would you verify the defense?**

**A.**

- Verify the application role cannot run administrative commands.

## [258. Redis Authentication](../../security-notes/13-database-security/258-redis-authentication.md)

**Q. What should you remember about Redis Authentication?**

**A.** Prefer scoped Redis ACL users over sharing broad access across services.

**Q. How would you verify the defense?**

**A.**

- Check permitted commands and key prefixes in an integration test.

## [259. Redis Network Security](../../security-notes/13-database-security/259-redis-network-security.md)

**Q. What should you remember about Redis Network Security?**

**A.** Restrict Redis to intended networks and workload identities.

**Q. How would you verify the defense?**

**A.**

- Confirm it has no unnecessary public entry point.

## [260. Database Secrets Management](../../security-notes/13-database-security/260-database-secrets-management.md)

**Q. What should you remember about Database Secrets Management?**

**A.** Use managed, rotated database credentials and plan how pools reconnect.

**Q. How would you verify the defense?**

**A.**

- Rehearse a staging rotation while monitoring errors.
