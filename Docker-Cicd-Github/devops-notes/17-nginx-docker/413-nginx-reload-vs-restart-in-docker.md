# 413. Nginx Reload vs Restart in Docker

Reload replaces worker configuration while the container remains running. Restart replaces the container process; use it for image or runtime changes.

## Practice check

Compare worker and container IDs across a config reload and a restart.
