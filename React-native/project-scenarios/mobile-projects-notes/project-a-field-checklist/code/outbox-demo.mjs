import assert from 'node:assert/strict';
import { createOutbox } from './outbox.ts';

const data = new Map();
const storage = {
  async getItem(key) { return data.get(key); },
  async setItem(key, value) { data.set(key, value); },
};

const committed = new Set();
const alice = createOutbox(storage, 'alice');
await alice.enqueue({
  operation_id: 'op-1', inspection_id: 'inspection-1', title: 'Check instrument', base_version: 0,
});
const lostAck = await alice.flush(async item => {
  committed.add(item.operation_id);
  throw new Error('Connection lost after commit');
});
assert.deepEqual(lostAck, { state: 'retry', pending: 1 });

const restarted = createOutbox(storage, 'alice');
const result = await restarted.flush(async item => {
  committed.add(item.operation_id);
  return 'sent';
});
assert.deepEqual(result, { state: 'synced', pending: 0 });
assert.equal(committed.size, 1);

const bob = createOutbox(storage, 'bob');
assert.deepEqual(await bob.read(), []);
await Promise.all([
  restarted.enqueue({ operation_id: 'op-2', inspection_id: 'item-2', title: 'Second', base_version: 0 }),
  restarted.enqueue({ operation_id: 'op-3', inspection_id: 'item-3', title: 'Third', base_version: 0 }),
]);
assert.equal((await restarted.read()).length, 2);
assert.deepEqual(await restarted.flush(async () => 'conflict'), { state: 'conflict', pending: 2 });
console.log('Replay, account scope, concurrent enqueue and conflict retention passed.');
