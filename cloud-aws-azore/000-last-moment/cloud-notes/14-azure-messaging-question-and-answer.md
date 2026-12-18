# Azure Messaging Q&A

## Important scenario Q&A

**Q. A queue message is delayed repeatedly and eventually dead-lettered. How should operations handle it?**

**A.** Classify the failure and inspect application and message metadata. Correct the underlying issue before controlled replay and test duplicate processing.

## [243. Azure Service Bus](../../cloud-notes/14-azure-messaging/243-azure-service-bus.md)

**Q1. [Easy] Queue vs Topic?**

**A.** Queue delivers each message to one consumer; topic fans out to every subscription.

**Q2. [Medium] What is peek-lock?**

**A.** Message is locked, not deleted; deleted only on complete. If lock expires it becomes available again.

**Q3. [Hard] How do you get strict ordering and exactly-once-like behaviour?**

**A.** Enable sessions for ordered groups and duplicate detection (by MessageId within a time window); make consumers idempotent.

## [244. Service Bus Queues + Topics](../../cloud-notes/14-azure-messaging/244-service-bus-queues-and-topics.md)

**Q1. [Easy] When use a topic over a queue?**

**A.** When multiple independent consumers need the same message.

**Q2. [Medium] How is filtering done?**

**A.** Subscription rules: SQL filters on properties, correlation filters, or boolean true/false filters; applied by the broker.

**Q3. [Hard] Cost implications of many subscriptions?**

**A.** Each subscription holds its own copy and operations, so ingress once but egress/ops multiply; use filters so subscribers get only what they need.

## [245. Service Bus vs SQS](../../cloud-notes/14-azure-messaging/245-service-bus-vs-sqs.md)

**Q1. [Easy] Which is simpler and cheaper for a plain queue?**

**A.** SQS (or Azure Storage Queues on Azure) for basic needs.

**Q2. [Medium] Which needs SNS added to match Service Bus topics?**

**A.** SQS; SNS + SQS gives fan-out that Service Bus topics provide natively.

**Q3. [Hard] Migrating SQS FIFO to Service Bus - what maps?**

**A.** MessageGroupId -> SessionId, deduplication ID -> MessageId with duplicate detection, visibility timeout -> lock duration, redrive -> MaxDeliveryCount DLQ.

## [246. Azure Event Hubs (= Kafka compatible)](../../cloud-notes/14-azure-messaging/246-azure-event-hubs-kafka-compatible.md)

**Q1. [Easy] What is a consumer group?**

**A.** An independent view/offset set over the stream so multiple apps read the same data.

**Q2. [Medium] Does Event Hubs run Kafka?**

**A.** No, it exposes a Kafka-protocol-compatible endpoint; it is not Apache Kafka itself and some features differ.

**Q3. [Hard] How do you guarantee ordering?**

**A.** Order is per partition only; use a partition key so related events land in the same partition.

## [247. Event Hubs vs Kinesis](../../cloud-notes/14-azure-messaging/247-event-hubs-vs-kinesis.md)

**Q1. [Easy] Shard equals what in Event Hubs?**

**A.** Partition.

**Q2. [Medium] Which fits an existing Kafka app?**

**A.** Event Hubs (Kafka endpoint) or MSK; Kinesis needs code changes.

**Q3. [Hard] How do you scale consumers?**

**A.** Max parallel consumers per group is the partition/shard count; add partitions/shards before adding consumers.

## [248. Azure Event Grid](../../cloud-notes/14-azure-messaging/248-azure-event-grid.md)

**Q1. [Easy] Push or pull?**

**A.** Push to handlers (Event Grid also supports pull delivery for namespaces; basic topics push).

**Q2. [Medium] Event Grid vs Service Bus?**

**A.** Event Grid = lightweight notifications of facts; Service Bus = commands/work with strong delivery features.

**Q3. [Hard] Handling failures?**

**A.** Retry policy (max attempts, TTL), then dead-letter to Blob; handlers must be idempotent.

## [249. Event Grid vs EventBridge](../../cloud-notes/14-azure-messaging/249-event-grid-vs-eventbridge.md)

**Q1. [Easy] Which service is EventBridge's Azure peer?**

**A.** Event Grid.

**Q2. [Medium] Replay of past events?**

**A.** EventBridge archive/replay exists; Event Grid has no equivalent general replay.

**Q3. [Hard] Design cross-cloud eventing?**

**A.** Use CloudEvents format, an HTTPS webhook bridge or queue between clouds, and idempotent handlers with retries.

## [250. Azure Notification Hubs](../../cloud-notes/14-azure-messaging/250-azure-notification-hubs.md)

**Q1. [Easy] What does it abstract?**

**A.** Platform notification services (APNs, FCM) behind one API.

**Q2. [Medium] Tags vs templates?**

**A.** Tags target device groups; templates let each device define its payload shape so backend sends one generic message.

**Q3. [Hard] Scale and reliability?**

**A.** Fan-out is managed, but delivery is best-effort (PNS dependent); keep business-critical state in-app, not only push.

## [251. Azure SignalR Service](../../cloud-notes/14-azure-messaging/251-azure-signalr-service.md)

**Q1. [Easy] What is SignalR?**

**A.** A library/service for real-time server-to-client push using WebSocket with fallbacks.

**Q2. [Medium] SignalR Service vs Web PubSub?**

**A.** SignalR Service targets the SignalR protocol/SDKs; Web PubSub is protocol-agnostic raw WebSocket pub/sub, good for Node and Python.

**Q3. [Hard] How does it scale?**

**A.** Service holds client connections; units add connection capacity; app servers only keep a few server connections and stay stateless.

## [252. Messaging Pattern Comparison (Azure vs AWS)](../../cloud-notes/14-azure-messaging/252-messaging-pattern-comparison-azure-vs-aws.md)

**Q1. [Easy] Command vs event?**

**A.** A command asks someone to do work (queue); an event states a fact happened (event grid/bridge).

**Q2. [Medium] Why SNS + SQS together?**

**A.** SNS fans out; each SQS queue buffers and gives retries per consumer. Service Bus topic subscriptions do both in one.

**Q3. [Hard] Design order processing on Azure.**

**A.** API -> Service Bus topic "orders"; subscriptions for billing/inventory with DLQ; Event Grid for blob/infra events; Event Hubs for clickstream analytics; SignalR to push status to UI.
