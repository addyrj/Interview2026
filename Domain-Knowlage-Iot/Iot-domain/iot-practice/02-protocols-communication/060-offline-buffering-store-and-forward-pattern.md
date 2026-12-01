# 060. Offline buffering — store and forward pattern

## Concept

Store and forward keeps events durably during outages and drains them under a controlled rate after recovery.

## Interview practice

Choose queue capacity, eviction rules, sequence IDs and a test for restart halfway through replay.

## Offline exercise

This in-memory queue demonstrates retry ordering. In firmware, persist the event before attempting delivery. Remove it only after the acknowledgment required by your application, and use the event ID to deduplicate a replay after an interrupted acknowledgment.

```javascript
import assert from "node:assert/strict";

async function sendPending(queue, publish) {
  while (queue.length > 0) {
    await publish(queue[0]);
    queue.shift();
  }
}

const queue = [{ id: "device-7:10" }, { id: "device-7:11" }];
const sent = [];
await assert.rejects(
  sendPending(queue, async (event) => {
    if (event.id.endsWith(":11")) throw new Error("link unavailable");
    sent.push(event.id);
  }),
  /link unavailable/,
);
assert.deepEqual(queue.map(({ id }) => id), ["device-7:11"]);
await sendPending(queue, async ({ id }) => { sent.push(id); });
assert.deepEqual(sent, ["device-7:10", "device-7:11"]);
assert.deepEqual(queue, []);
```
