# 432. Health Check Endpoints

Define liveness separately from readiness. Check only required dependencies for readiness and apply short deadlines.

## Practice check

Disconnect the database and verify the service remains live but is removed from traffic if it requires the database.
