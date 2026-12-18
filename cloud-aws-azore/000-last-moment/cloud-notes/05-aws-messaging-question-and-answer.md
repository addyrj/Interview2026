# Aws Messaging Q&A

## Important scenario Q&A

**Q. An SQS worker writes a record and crashes before acknowledgment. What should happen on redelivery?**

**A.** Use a stable key to detect completed work and acknowledge after persistence. Test duplicate delivery with a fixture and monitor repeated failures.

## [111. SQS - Complete Guide](../../cloud-notes/05-aws-messaging/111-sqs-complete-guide.md)

**Q1. [Easy] Why use SQS?**

**A.** Decouple and buffer between services.

**Q2. [Medium] Is delivery exactly once?**

**A.** Standard: at-least-once, possibly out of order; FIFO supports exactly-once processing semantics within dedup window.

**Q3. [Hard] Scale workers with queue?**

**A.** Autoscale on ApproximateNumberOfMessagesVisible per worker (backlog per instance) via CloudWatch.

## [112. SQS Standard vs FIFO](../../cloud-notes/05-aws-messaging/112-sqs-standard-vs-fifo.md)

**Q1. [Easy] FIFO queue name rule?**

**A.** Must end with `.fifo`.

**Q2. [Medium] What is MessageGroupId?**

**A.** Ordering key; messages in a group are delivered in order and one in-flight batch per group at a time.

**Q3. [Hard] SNS to FIFO queues?**

**A.** Use SNS FIFO topics with SQS FIFO queues for ordered fan-out; standard topic cannot deliver to FIFO queue.

## [113. SQS Visibility Timeout](../../cloud-notes/05-aws-messaging/113-sqs-visibility-timeout.md)

**Q1. [Easy] What happens after the timeout?**

**A.** The message becomes visible again.

**Q2. [Medium] How to handle variable job durations?**

**A.** ChangeMessageVisibility heartbeat.

**Q3. [Hard] Why still duplicates with correct timeout?**

**A.** Standard queues are at-least-once; design idempotent handlers (dedupe key in DB).

## [114. SQS Dead Letter Queue](../../cloud-notes/05-aws-messaging/114-sqs-dead-letter-queue.md)

**Q1. [Easy] What is a DLQ?**

**A.** Queue for messages that failed processing too many times.

**Q2. [Medium] How do you monitor?**

**A.** CloudWatch alarm on DLQ visible messages.

**Q3. [Hard] Lambda + SQS DLQ gotcha?**

**A.** Configure the DLQ on the SQS queue (not on the Lambda), and keep source visibility timeout >= function timeout.

## [115. SQS Long Polling](../../cloud-notes/05-aws-messaging/115-sqs-long-polling.md)

**Q1. [Easy] Max long poll wait?**

**A.** 20 seconds.

**Q2. [Medium] Benefit?**

**A.** Fewer empty responses, lower cost, lower latency.

**Q3. [Hard] Short polling with few messages returns empty sometimes - why?**

**A.** Short polling queries a subset of servers; long polling queries all.

## [116. SNS - Complete Guide](../../cloud-notes/05-aws-messaging/116-sns-complete-guide.md)

**Q1. [Easy] SNS vs SQS?**

**A.** SNS is push pub/sub (one to many); SQS is a pull queue (one consumer group).

**Q2. [Medium] Does SNS store messages?**

**A.** No durable queueing for slow consumers beyond delivery retries; use SQS for durability.

**Q3. [Hard] How avoid every subscriber getting every message?**

**A.** Subscription filter policies on message attributes (or payload).

## [117. SNS Topics + Subscriptions](../../cloud-notes/05-aws-messaging/117-sns-topics-subscriptions.md)

**Q1. [Easy] What is a subscription?**

**A.** Binding of an endpoint to a topic.

**Q2. [Medium] Filter policy scope?**

**A.** MessageAttributes by default; can be set to MessageBody scope.

**Q3. [Hard] Delivery failures?**

**A.** SNS retries per protocol policy; configure a subscription redrive policy (SQS DLQ) to capture failures.

## [118. SNS + SQS Fan-out Pattern](../../cloud-notes/05-aws-messaging/118-sns-sqs-fan-out-pattern.md)

**Q1. [Easy] Why SNS + SQS?**

**A.** Fan-out with durability and per-consumer retries.

**Q2. [Medium] Adding a new consumer later?**

**A.** Create a queue and subscribe it; publisher unchanged.

**Q3. [Hard] Ordered fan-out?**

**A.** SNS FIFO topic + SQS FIFO queues sharing MessageGroupId semantics.

## [119. EventBridge - Complete Guide](../../cloud-notes/05-aws-messaging/119-eventbridge-complete-guide.md)

**Q1. [Easy] What does EventBridge do?**

**A.** Routes events from sources to targets via rules.

**Q2. [Medium] EventBridge vs SNS?**

**A.** EventBridge: rich content filtering, many AWS sources, archive/replay, schema; SNS: higher throughput fan-out and mobile/SMS/email.

**Q3. [Hard] Failed target delivery?**

**A.** Retry policy (time/attempts) then optional SQS DLQ per target.

## [120. EventBridge Rules](../../cloud-notes/05-aws-messaging/120-eventbridge-rules.md)

**Q1. [Easy] Two rule types?**

**A.** Event pattern rules and schedule rules.

**Q2. [Medium] Cron format?**

**A.** Six fields, one of day-of-month/day-of-week must be `?`.

**Q3. [Hard] Debug a rule that never fires?**

**A.** Check bus name, pattern vs actual event JSON (test-event-pattern), rule enabled, target permissions, CloudWatch metrics (FailedInvocations).

## [121. EventBridge + Lambda](../../cloud-notes/05-aws-messaging/121-eventbridge-lambda.md)

**Q1. [Easy] What is EventBridge?**

**A.** A serverless event bus that routes events from producers to targets using rules.

**Q2. [Medium] EventBridge vs SNS?**

**A.** EventBridge has content-based filtering, schema registry, SaaS sources and scheduling; SNS is simpler, higher throughput fan-out push.

**Q3. [Hard] How do you handle failed Lambda invocations from a rule?**

**A.** Configure a retry policy (max age, attempts) and a DLQ (SQS) on the target; Lambda async errors can also use on-failure destinations. Make handlers idempotent.

## [122. Kinesis - Data Streaming](../../cloud-notes/05-aws-messaging/122-kinesis-data-streaming.md)

**Q1. [Easy] What is Kinesis used for?**

**A.** Real-time ingestion and processing of streaming data.

**Q2. [Medium] Kinesis Data Streams vs Firehose?**

**A.** Streams = you write consumers, retention and replay; Firehose = fully managed delivery to S3/Redshift/OpenSearch with buffering.

**Q3. [Hard] Kinesis vs Kafka (MSK)?**

**A.** Kinesis is fully managed with simpler ops and shard model; MSK gives Kafka ecosystem/API compatibility and more tuning but more operational responsibility.

## [123. Kinesis Data Streams](../../cloud-notes/05-aws-messaging/123-kinesis-data-streams.md)

**Q1. [Easy] What is a shard?**

**A.** The unit of capacity and ordering in a stream.

**Q2. [Medium] How does Lambda consume KDS?**

**A.** Event source mapping polls each shard, batches records, retries the batch on error (can block the shard) - use bisect-on-error, max retry and an on-failure destination.

**Q3. [Hard] Hot shard problem?**

**A.** Skewed partition keys overload one shard (ProvisionedThroughputExceeded). Fix with better keys, key salting, or shard splitting/on-demand mode.

## [124. Kinesis Firehose](../../cloud-notes/05-aws-messaging/124-kinesis-firehose.md)

**Q1. [Easy] What does Firehose do?**

**A.** Loads streaming data into stores like S3 with no consumer code.

**Q2. [Medium] Firehose vs KDS?**

**A.** Firehose: managed delivery, no replay, no shards. KDS: custom consumers, replay, ordering.

**Q3. [Hard] How to query logs delivered by Firehose cheaply?**

**A.** Convert to Parquet, partition by date, query with Athena; keep a failed-record prefix and alarm on delivery errors.

## [125. MSK - Managed Kafka](../../cloud-notes/05-aws-messaging/125-msk-managed-kafka.md)

**Q1. [Easy] What is MSK?**

**A.** Managed Apache Kafka on AWS.

**Q2. [Medium] MSK vs Kinesis?**

**A.** MSK = Kafka API/ecosystem, tuning control; Kinesis = simpler AWS-native, less ops.

**Q3. [Hard] How do you avoid data loss?**

**A.** Replication factor 3, min.insync.replicas=2, producer acks=all and idempotence, multi-AZ brokers, monitor under-replicated partitions.

## [126. Messaging Patterns (SQS vs SNS vs EventBridge vs Kinesis)](../../cloud-notes/05-aws-messaging/126-messaging-patterns-sqs-sns-eventbridge-kinesis.md)

**Q1. [Easy] SQS vs SNS?**

**A.** SQS is a pull queue (one consumer per message); SNS is push pub/sub.

**Q2. [Medium] When EventBridge over SNS?**

**A.** Content-based filtering, schemas, SaaS/AWS events, scheduling, archive/replay.

**Q3. [Hard] Design order flow for NestJS microservices.**

**A.** API publishes OrderCreated to SNS/EventBridge; per-service SQS queues with DLQs; idempotent consumers; Kinesis only if analytics needs replay/order.
