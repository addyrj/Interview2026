/** Account-scoped offline queue with serialized writes and replay-safe IDs. */
export type Operation = {
  operation_id: string;
  inspection_id: string;
  title: string;
  base_version: number;
};
type Storage = {
  getItem(key: string): Promise<string | null | undefined>;
  setItem(key: string, value: string): Promise<void>;
};
type SendResult = 'sent' | 'conflict' | 'sign_in' | 'retry';

export function createOutbox(storage: Storage, ownerId: string) {
  const key = `inspection-outbox:${ownerId}`;
  let tail: Promise<unknown> = Promise.resolve();

  const read = async (): Promise<Operation[]> => JSON.parse((await storage.getItem(key)) || '[]');
  const write = (items: Operation[]) => storage.setItem(key, JSON.stringify(items));

  function serialize<T>(work: () => Promise<T>): Promise<T> {
    const result = tail.then(work);
    tail = result.catch(() => {});
    return result;
  }

  return {
    read: () => serialize(read),
    enqueue: (operation: Operation) => serialize(async () => {
      const items = await read();
      if (items.some(item => item.operation_id === operation.operation_id)) {
        throw new Error('Operation already queued');
      }
      await write([...items, operation]);
    }),
    flush: (send: (operation: Operation) => Promise<SendResult>) => serialize(async () => {
      const items = await read();
      while (items.length > 0) {
        let outcome: SendResult;
        try {
          outcome = await send(items[0]);
        } catch {
          return { state: 'retry', pending: items.length };
        }
        if (outcome !== 'sent') {
          return { state: outcome, pending: items.length };
        }
        // If persistence fails after the server commits, a restart replays the same ID.
        await write(items.slice(1));
        items.shift();
      }
      return { state: 'synced', pending: 0 };
    }),
  };
}
