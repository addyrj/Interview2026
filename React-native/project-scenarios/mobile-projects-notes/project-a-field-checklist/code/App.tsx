import { useMemo, useRef, useState } from 'react';
import { Button, FlatList, Text, TextInput, View } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { randomUUID } from 'expo-crypto';
import { createOutbox, type Operation } from './outbox';

type Inspection = { id: string; title: string; version: number };
type Session = { ownerId: string; token: string };
const API_URL = process.env.EXPO_PUBLIC_API_URL;

async function request(path: string, options: RequestInit) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10_000);
  try {
    return await fetch(`${API_URL}${path}`, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timeout);
  }
}

function Checklist({ session, onLogout }: { session: Session; onLogout: () => void }) {
  const queue = useMemo(() => createOutbox(AsyncStorage, session.ownerId), [session.ownerId]);
  const [title, setTitle] = useState('');
  const [items, setItems] = useState<Inspection[]>([]);
  const [status, setStatus] = useState('Ready');
  const [busy, setBusy] = useState(false);
  const inFlight = useRef(false);
  const headers = { Authorization: `Bearer ${session.token}`, 'Content-Type': 'application/json' };

  async function queueDraft() {
    const cleaned = title.trim();
    if (!cleaned || cleaned.length > 120 || inFlight.current) return;
    inFlight.current = true;
    setBusy(true);
    try {
      const operation: Operation = {
        operation_id: randomUUID(),
        inspection_id: randomUUID(),
        title: cleaned,
        base_version: 0,
      };
      await queue.enqueue(operation);
      setTitle('');
      setStatus(`${(await queue.read()).length} pending`);
    } catch {
      setStatus('Could not save draft');
    } finally {
      inFlight.current = false;
      setBusy(false);
    }
  }

  async function sync() {
    if (inFlight.current) return;
    inFlight.current = true;
    setBusy(true);
    try {
      const result = await queue.flush(async (operation: Operation) => {
        const response = await request('/inspections/sync', {
          method: 'POST', headers, body: JSON.stringify(operation),
        });
        if (response.ok) return 'sent';
        if (response.status === 409) return 'conflict';
        if (response.status === 401 || response.status === 403) return 'sign_in';
        return 'retry';
      });
      const response = await request('/inspections', { headers });
      if (response.ok) setItems(await response.json());
      setStatus(`${result.state} · ${result.pending} pending`);
    } catch {
      setStatus('Connection unavailable. Drafts stay in the queue.');
    } finally {
      inFlight.current = false;
      setBusy(false);
    }
  }

  return (
    <View style={{ flex: 1, padding: 24, paddingTop: 64 }}>
      <Text accessibilityRole="header">Field checklist</Text>
      <Text accessibilityLiveRegion="polite">{status}</Text>
      <TextInput accessibilityLabel="Inspection title" value={title} onChangeText={setTitle}
        maxLength={120} placeholder="Inspection title" />
      <Button title="Save draft" onPress={() => void queueDraft()} disabled={busy} />
      <Button title="Sync and refresh" onPress={() => void sync()} disabled={busy || !API_URL} />
      <Button title="Sign out" onPress={onLogout} disabled={busy} />
      <FlatList data={items} keyExtractor={item => item.id}
        renderItem={({ item }) => <Text>{item.title} · version {item.version}</Text>} />
    </View>
  );
}

export default function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [token, setToken] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function login() {
    setBusy(true);
    setError('');
    try {
      const response = await request('/me', {
        headers: { Authorization: `Bearer ${token.trim()}` },
      });
      if (!response.ok) throw new Error('Invalid session');
      const identity = await response.json();
      if (typeof identity.owner_id !== 'string' || !identity.owner_id) {
        throw new Error('Missing session identity');
      }
      setSession({ ownerId: identity.owner_id, token: token.trim() });
      setToken('');
    } catch {
      setError('Could not verify the session');
    } finally {
      setBusy(false);
    }
  }

  if (session) {
    return <Checklist key={session.ownerId} session={session}
      onLogout={() => { setSession(null); setToken(''); }} />;
  }
  return (
    <View style={{ padding: 24, paddingTop: 64 }}>
      <Text>Local development session</Text>
      {error && <Text accessibilityRole="alert">{error}</Text>}
      <TextInput accessibilityLabel="Lab bearer token" value={token} onChangeText={setToken}
        secureTextEntry autoCapitalize="none" />
      <Button title="Open checklist" disabled={busy || !API_URL || !token.trim()}
        onPress={() => void login()} />
    </View>
  );
}
