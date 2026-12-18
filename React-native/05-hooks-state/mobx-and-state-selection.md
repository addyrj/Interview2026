# MobX and state management selection

MobX tracks observable values read by a computed value, reaction or observed component and re-runs the dependent work when those values change. In React Native, wrap components that read observables with `observer` from `mobx-react-lite`. Mutations go through actions and derived values belong in computed properties. [MobX React integration](https://mobx.js.org/react-integration.html)

**हिंदी में।** MobX observable state में बदलाव track करता है। जिस component ने value पढ़ी है, वही update होता है। Derived value को computed रखें और changes को actions में करें।

```tsx
import { makeAutoObservable, runInAction } from 'mobx';
import { observer } from 'mobx-react-lite';
import { Button, Text, View } from 'react-native';

type Task = { id: string; done: boolean };

class Tasks {
  items: Task[] = [];
  loading = false;
  error: string | null = null;

  constructor(private readonly loadItems: () => Promise<Task[]>) {
    makeAutoObservable(this);
  }

  get pending() {
    return this.items.filter(item => !item.done).length;
  }

  async refresh() {
    if (this.loading) return;
    this.loading = true;
    this.error = null;
    try {
      const items = await this.loadItems();
      runInAction(() => { this.items = items; });
    } catch {
      runInAction(() => { this.error = 'Could not load tasks'; });
    } finally {
      runInAction(() => { this.loading = false; });
    }
  }
}

export const Summary = observer(function Summary({ store }: { store: Tasks }) {
  return (
    <View>
      <Text>{store.loading ? 'Loading' : `${store.pending} pending`}</Text>
      {store.error && <Text accessibilityRole="alert">{store.error}</Text>}
      <Button title="Refresh" onPress={() => void store.refresh()} disabled={store.loading} />
    </View>
  );
});
```

Create a store scoped to the authenticated account, inject a validated API client as `loadItems`, and dispose or replace account-scoped stores during logout. This is a component example for an existing RN project with MobX installed.

| Approach | Typical use | Trade-off |
| --- | --- | --- |
| Local React state | Screen-local form and interaction | Sharing across distant screens needs explicit ownership |
| Redux Toolkit | Many developers, explicit domain actions and predictable updates | More structured store setup |
| Zustand | Lightweight shared state and selectors | The team must define store boundaries and persistence |
| MobX | Observable domain models with derived state | Implicit dependency tracking makes ownership and debugging important |
| TanStack Query | Remote reads, mutations and invalidation | Local drafts and UI state still need ownership |

## Interview questions

**Q. What is the difference between observable, computed and action?**

**A.** Observable is tracked state. Computed derives values from state and can cache while observed. Actions mutate state with batched observable updates.

**Q. Why use runInAction after await?**

**A.** The async continuation occurs outside the original synchronous action. Wrap post-await observable mutations so MobX observes them as actions.

**Q. How do you avoid a stale response after switching users?**

**A.** Scope the store and network work to the session, abort or ignore the old request and destroy its data on logout. Test a response arriving after a second user signs in.

**Q. Why does a component fail to react to a change?**

**A.** Confirm the value is observable, read during an observer render and updated through an action. Check for copied plain objects or a stale store instance.

**Q. Would you migrate a Redux project to MobX?**

**A.** Assess maintenance pain, team knowledge, testing and time to migrate. Preserve API caching and persisted-state behavior. Incrementally migrate a small feature if evidence justifies the change.
