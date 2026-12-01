# Q010. Pub/Sub vs Request/Response in IoT

## Question

Which communication style suits continuous telemetry and which suits a one-time status lookup?

## Answer

Pub/sub fits telemetry with multiple independent consumers. Request/response fits a caller that needs one correlated answer by a deadline.
