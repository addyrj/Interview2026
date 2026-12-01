# Azure and SQL Server interview walkthrough

## Deployment scenario

A React client calls a Node API. The API runs on App Service and connects to Azure SQL. A deployment pipeline builds, tests and promotes a versioned artifact. The application uses a managed identity where the deployment supports it, with narrowly scoped database permissions. Store other runtime secrets in Key Vault and restrict who can deploy or change runtime configuration.

Draw the browser, API and database paths. Label where TLS terminates, where identity is verified, where application permissions apply, and where you would look for a failed request. Walk through the staging smoke check and explain how you verify the intended release is serving traffic. [App Service deployment exercise](../../cloud-aws-azore/cloud-notes/18-interview-problems/316-deploy-to-azure-app-service/notes.md) · [Azure pipeline exercise](../../cloud-aws-azore/cloud-notes/18-interview-problems/318-write-azure-pipeline/notes.md)

## SQL Server scenario

A stored procedure updates two rows as one business operation. Explain input checks, parameter binding, transaction boundaries, rollback on failure, and concurrent execution. Describe what the application should do if a retry is safe and what identity or key it uses to avoid duplicate effects. [Stored procedure exercise](../../SQL-Server/sqlserver-practice/12-interview-classics/189-write-a-procedure-to-transfer-money-safely.md)

A frequently used list endpoint slows down after a release. Establish whether the delay comes from SQL, the API or a dependency. In SQL Server, compare historical plans and runtime metrics, then check actual versus estimated rows, scans and lookups. Explain which evidence would support an index or query change. Test representative data and compare reads, duration and write cost before deploying. [Execution plan exercise](../../SQL-Server/sqlserver-practice/07-indexes-execution-plans/107-reading-an-execution-plan-scan-vs-seek-key-lookup.md) · [Query Store exercise](../../SQL-Server/sqlserver-practice/07-indexes-execution-plans/113-query-store-basics.md)

## Rollback prompt

A release changes both the API and database schema. Explain how compatible schema changes allow old and new versions to coexist during rollout. If the smoke check fails, stop promotion, redeploy the previous compatible artifact, and verify the critical path. If the schema change is irreversible, explain what data would be lost in a restore and who decides between recovery options.

Use the walkthrough as a design exercise. For an experience question, describe the Azure or SQL Server work you personally performed and supplement it with a separate hypothetical answer when needed.
