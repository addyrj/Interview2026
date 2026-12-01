# 434. Rollback on Failed Health Check

A rollback needs a known-good revision, clear triggers and compatibility with data migrations.

## Practice check

Fail a staging smoke test, restore the prior image digest, then verify the service and data contract.
