# Q018. OTA update flow — step by step output

## Question

How would you roll out a firmware update safely?

## Answer

Authenticate the artifact, check compatibility, stage the download, verify it, and boot into a recoverable candidate slot. Confirm health before committing and roll back if validation fails.
