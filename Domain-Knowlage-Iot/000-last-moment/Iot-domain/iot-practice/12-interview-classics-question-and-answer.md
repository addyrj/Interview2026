# Interview Classics Q&A

## Important scenario Q&A

**Q. An offline device reconnects after new settings were issued. What does it apply?**

**A.** Compare desired and reported revisions and apply compatible state. Keep one-time commands separately acknowledged.

## [Q236. MQTT vs HTTP — When to Use Each](../../../Iot-domain/iot-practice/12-interview-classics/236-mqtt-vs-http.md)

**Q.**

You are designing an IoT system. When would you choose MQTT over HTTP, and when would HTTP be better? Give a concrete production example for each.

**A.**

```javascript
// ============================================
// MQTT EXAMPLE — Temperature sensor streaming
// Use: continuous telemetry, low-power device
// ============================================

const mqtt = require('mqtt');

// Device connects ONCE — keeps connection alive
const client = mqtt.connect('mqtts://broker.myapp.com:8883', {
  clientId: 'sensor-device-001',
  username: 'device',
  password: process.env.DEVICE_TOKEN,
  keepalive: 60,          // send PINGREQ every 60s to keep alive
  clean: false,           // persistent session — no msg loss on reconnect
  reconnectPeriod: 5000,  // auto-reconnect every 5s
  will: {                 // Last Will — broker sends if device disconnects
    topic: 'devices/sensor-001/status',
    payload: JSON.stringify({ online: false }),
    qos: 1,
    retain: true
  }
});

// Publish every 10 seconds — tiny overhead (no HTTP header per request)
setInterval(() => {
  client.publish(
    'devices/sensor-001/temperature',    // topic
    JSON.stringify({ value: 23.5, unit: 'C', ts: Date.now() }),
    { qos: 1, retain: false },
    (err) => { if (err) console.error('Publish failed:', err); }
  );
}, 10000);

// MQTT overhead per message: ~2 bytes header + topic length
// vs HTTP: ~700 bytes headers per request!
// For 1000 devices × 6 publishes/min = 6000 req/min
// MQTT bandwidth: ~48KB/min | HTTP bandwidth: ~4.2MB/min
// MQTT wins by 87x on bandwidth!

// ============================================
// HTTP EXAMPLE — Send command to device once
// Use: non-real-time, human triggers, webhooks
// ============================================

const express = require('express');
const app = express();

// Operator clicks "Set threshold" in dashboard
// HTTP POST is perfect — happens rarely, needs confirmation
app.post('/api/devices/:deviceId/config', async (req, res) => {
  const { deviceId } = req.params;
  const { threshold, interval } = req.body;

  // Validate + store config
  await db.devices.update(
    { id: deviceId },
    { $set: { threshold, interval, updatedAt: new Date() } }
  );

  // If device is online → push via MQTT
  mqttClient.publish(
    `devices/${deviceId}/commands`,
    JSON.stringify({ action: 'setConfig', threshold, interval }),
    { qos: 1 }
  );

  res.json({ success: true, message: 'Config sent' });
  // HTTP response confirms the operation → great UX for dashboard
});

// ============================================
// DECISION TABLE
// ============================================

/*
Scenario                          | MQTT | HTTP
──────────────────────────────────┼──────┼──────
Continuous sensor telemetry       |  ✅  |  ❌
Low-power microcontroller (ESP32) |  ✅  |  ❌
Real-time bidirectional updates   |  ✅  |  ❌
10,000 concurrent devices         |  ✅  |  ❌
Unreliable cellular/WiFi network  |  ✅  |  ❌
Message delivery guarantee (QoS1) |  ✅  |  ❌
Fan-out: 1 msg → 1000 subscribers |  ✅  |  ❌
Webhook to external service       |  ❌  |  ✅
REST API for mobile app           |  ❌  |  ✅
One-time device registration      |  ❌  |  ✅
File/firmware download (OTA)      |  ❌  |  ✅
Human-readable API docs           |  ❌  |  ✅
Stateless microservice calls      |  ❌  |  ✅
*/
```

MQTT uses a persistent TCP connection — after the initial handshake, each message adds only ~2 bytes overhead. HTTP creates a new TCP connection (or reuses keep-alive) per request with ~700 bytes of headers. For constrained devices sending data every few seconds, MQTT is dramatically more efficient in bandwidth, battery, and server connections.
हिंदी: MQTT एक persistent connection रखता है — हर message पर सिर्फ 2 bytes overhead। HTTP हर request पर 700+ bytes headers भेजता है।

## [Q237. MQTT QoS 0, 1, 2 — Explain with Real Scenario](../../../Iot-domain/iot-practice/12-interview-classics/237-qos-real-scenario.md)

**Q.**

Explain MQTT Quality of Service levels 0, 1, and 2. For each, give a real IoT scenario where you would use it and why. What are the tradeoffs?

**A.**

```javascript
// ============================================
// QoS 0 — AT MOST ONCE (Fire and Forget)
// ============================================
// No acknowledgment, no retry
// Message may be lost if network drops
// FASTEST — zero overhead
// Use when: data loss is acceptable (next reading arrives soon anyway)
// Real scenario: CPU temperature from server — if one reading drops,
//   the next one arrives in 1 second anyway

const mqtt = require('mqtt');
const client = mqtt.connect('mqtt://broker.myapp.com');

// Scenario: Publish CPU metrics every 1 second
// QoS 0 — if one message lost, next arrives in 1 second = fine
client.publish(
  'servers/srv-001/cpu',
  JSON.stringify({ usage: 73.2, ts: Date.now() }),
  { qos: 0 }    // ← no ACK, no retry
);

// Message flow QoS 0:
//  Publisher ──PUBLISH──► Broker ──PUBLISH──► Subscriber
//  (no ACK in either direction)

// ============================================
// QoS 1 — AT LEAST ONCE (Acknowledged)
// ============================================
// Broker sends PUBACK to publisher
// Publisher retries if no PUBACK received
// Message COULD be delivered more than once (duplicate!)
// Use when: cannot lose a message, but can handle duplicate
// Real scenario: door open/close event — you must not miss it,
//   but receiving "door opened" twice is acceptable (idempotent)

client.publish(
  'building/door-001/event',
  JSON.stringify({ event: 'opened', ts: Date.now() }),
  { qos: 1 },    // ← broker must send PUBACK
  (err) => {
    if (err) console.error('QoS 1 publish failed:', err);
  }
);

// Message flow QoS 1:
//  Publisher ──PUBLISH──► Broker   ← (broker stores msg)
//  Publisher ◄──PUBACK──  Broker   ← (broker sends ACK)
//  Publisher deletes from buffer
//  Broker ──PUBLISH──► Subscriber
//  Broker ◄──PUBACK──  Subscriber
//
// If PUBACK lost:
//  Publisher ──PUBLISH (DUP=1)──► Broker  ← retries with DUP flag
//  Subscriber may receive msg twice!

// Handle duplicates on subscriber side:
const seen = new Map();  // message deduplication
client.on('message', (topic, payload) => {
  const msg = JSON.parse(payload);
  const msgId = `${topic}:${msg.ts}`;  // unique ID using timestamp

  if (seen.has(msgId)) {
    console.log('Duplicate message ignored:', msgId);
    return;
  }
  seen.set(msgId, true);

  // process message...
  processEvent(msg);

  // Clean old entries (keep last 5 min)
  const cutoff = Date.now() - 5 * 60 * 1000;
  for (const [key] of seen) {
    if (parseInt(key.split(':')[1]) < cutoff) seen.delete(key);
  }
});

// ============================================
// QoS 2 — EXACTLY ONCE (4-way handshake)
// ============================================
// 4-way handshake: PUBLISH → PUBREC → PUBREL → PUBCOMP
// Guaranteed delivery — exactly once
// SLOWEST — 4 messages per publish
// Use when: duplicate is a real problem (billing, transactions)
// Real scenario: meter reading for billing — receiving "usage: 100 kWh"
//   twice would bill customer double!

client.publish(
  'meters/meter-001/reading',
  JSON.stringify({ kWh: 1234.56, ts: Date.now(), readingId: 'R-2024-001' }),
  { qos: 2 }    // ← exactly once delivery
);

// Message flow QoS 2:
//  Pub ──PUBLISH──► Broker   ← Broker stores msg with packetId
//  Pub ◄──PUBREC── Broker    ← "I received it, don't resend"
//  Pub ──PUBREL──► Broker    ← "OK, I'll stop tracking this"
//  Pub ◄──PUBCOMP── Broker   ← "Done, message delivered"
//
//  Then: Broker ──QoS2 flow──► Subscriber

// ============================================
// QUICK COMPARISON OUTPUT
// ============================================

/*
Scenario                     | Best QoS | Why
─────────────────────────────┼──────────┼─────────────────────────────
CPU/RAM metrics (1s interval) |   0      | Loss OK — next in 1 second
Video stream frame            |   0      | Loss OK — stale frame anyway
Door open/close event         |   1      | Must not miss, dup is OK
Alert: temperature > 80°C     |   1      | Must receive, dup = extra alert OK
Billing meter reading         |   2      | Dup = double bill = bad
Payment/financial command      |   2      | Exactly once is critical
Firmware update trigger        |   1      | Must receive, idempotent OTA OK
Device registration            |   2      | Register twice = conflict
*/

// ============================================
// LATENCY + OVERHEAD COMPARISON
// ============================================

/*
QoS | Messages | Round trips | Latency  | Use
────┼──────────┼─────────────┼──────────┼──────────
  0 | 1        | 0           | ~10ms    | Streaming
  1 | 2        | 1           | ~20ms    | Events
  2 | 4        | 2           | ~40ms    | Billing
*/
```

QoS is a contract between publisher, broker, and subscriber. The broker queues messages (for offline subscribers) only at QoS 1 and 2 — QoS 0 messages to offline subscribers are simply dropped. Most IoT systems use QoS 1 as the default because losses are unacceptable but exact-once overhead is too high.
हिंदी: QoS broker, publisher, subscriber के बीच delivery guarantee है। QoS 1 most common है — loss नहीं होता, और duplicate को application level पर handle करते हैं।

## [Q238. Device Shadow / Digital Twin — What Is It?](../../../Iot-domain/iot-practice/12-interview-classics/238-device-shadow-digital-twin.md)

**Q.**

What is a device shadow (digital twin)? Why is it needed in IoT? How does it work when a device is offline? Show the data structure and a real code example.

**A.**

```javascript
// ============================================
// DEVICE SHADOW STRUCTURE (AWS IoT)
// ============================================

/*
Shadow document has 3 sections:
{
  "state": {
    "reported": {          ← what the DEVICE says its current state is
      "temperature": 23.5,
      "fan": "off",
      "firmware": "v2.1.0"
    },
    "desired": {           ← what someone (app/user) WANTS the device to do
      "fan": "on",         ← dashboard said "turn fan on"
      "threshold": 25
    }
  },
  "delta": {               ← AUTO-COMPUTED by AWS: desired - reported
    "fan": "on",           ← device needs to act on this!
    "threshold": 25
  },
  "metadata": { ... },
  "version": 15,           ← increments on every update
  "timestamp": 1640000000
}
*/

// ============================================
// DEVICE SIDE — Report state + Act on desired
// ============================================

const awsIot = require('aws-iot-device-sdk');

const device = awsIot.thingShadow({
  keyPath:  '/certs/device.key',
  certPath: '/certs/device.crt',
  caPath:   '/certs/root-ca.crt',
  clientId: 'device-001',
  host:     process.env.AWS_IOT_ENDPOINT,
});

device.on('connect', () => {
  // Register to listen for shadow updates:
  device.register('device-001', {}, () => {
    // Report current state to cloud:
    const reported = {
      state: {
        reported: {
          temperature: readTemperature(),   // 23.5
          fan: getFanState(),               // 'off'
          firmware: '2.1.0',
          online: true
        }
      }
    };

    device.update('device-001', reported);
    console.log('Reported state to shadow');
  });
});

// When cloud has a "desired" state that differs from "reported":
// AWS auto-computes "delta" and publishes to device
device.on('delta', (thingName, stateObject) => {
  console.log('Shadow delta received:', stateObject.state);
  // stateObject.state = { fan: 'on', threshold: 25 }

  const delta = stateObject.state;

  // Act on each desired change:
  if (delta.fan !== undefined) {
    setFan(delta.fan);                    // physically turn fan on/off
    console.log(`Fan set to: ${delta.fan}`);
  }

  if (delta.threshold !== undefined) {
    setThreshold(delta.threshold);
    console.log(`Threshold set to: ${delta.threshold}°C`);
  }

  // Report NEW state back (close the delta):
  device.update('device-001', {
    state: {
      reported: {
        fan: delta.fan || getFanState(),
        threshold: delta.threshold || getThreshold()
      }
    }
  });
  // Shadow delta will now be empty — desired == reported ✅
});

// ============================================
// APP/BACKEND SIDE — Read + Update desired
// ============================================

const AWS = require('aws-sdk');
const iotData = new AWS.IotData({ endpoint: process.env.AWS_IOT_ENDPOINT });

// Dashboard: get current device state (works even if device offline!):
async function getDeviceState(deviceId) {
  const result = await iotData.getThingShadow({
    thingName: deviceId
  }).promise();

  const shadow = JSON.parse(result.payload);
  return shadow.state.reported;
  // Returns last known state — device may be offline
}

// User clicks "Turn fan ON" in dashboard:
async function setFanOn(deviceId) {
  const params = {
    thingName: deviceId,
    payload: JSON.stringify({
      state: {
        desired: {           // ← set desired, NOT reported
          fan: 'on'
        }
      }
    })
  };

  await iotData.updateThingShadow(params).promise();
  console.log('Desired state updated — device will receive when online');
  // If device is ONLINE: receives delta immediately, acts on it
  // If device is OFFLINE: shadow stores desired, device gets it on reconnect
}

// ============================================
// OFFLINE SCENARIO (Key Feature!)
// ============================================

/*
Timeline:
  9:00 AM  Device goes offline (network outage)
  9:30 AM  User: "Set fan to ON" → app updates desired.fan = 'on'
           Shadow: { desired: { fan: 'on' }, reported: { fan: 'off' } }
           delta: { fan: 'on' }  ← stored in cloud
  10:00 AM Device comes back online
           Device subscribes to delta topic
           AWS delivers: { fan: 'on' }
           Device turns fan on
           Device reports: { fan: 'on' }
           Delta is now empty (desired == reported) ✅

WITHOUT shadow: command would be lost during offline period!
```

The shadow decouples the application from the device's connectivity status — apps always talk to the shadow (cloud), never directly to the device. The shadow uses a "desired vs reported" model: desired = intent, reported = reality, delta = what needs to change. On reconnect, the device gets the accumulated delta and catches up to the desired state.
हिंदी: Shadow app को device connectivity से decouple करता है। App shadow को update करता है, device reconnect पर delta लेकर sync करता है।

## [Q243. How Does Certificate-Based Device Auth Work?](../../../Iot-domain/iot-practice/12-interview-classics/243-how-certificate-auth-works.md)

**Q.**

Explain how X.509 certificate-based authentication works for IoT devices. Walk through the full flow from device manufacturing to connecting to AWS IoT Core. How is it different from username/password auth?

**A.**

```
// ============================================
// STEP 1: Manufacturing — Certificate Generation
// ============================================

// Option A: Generate on device (most secure — private key never leaves device)
// Done during factory provisioning:

//  1. Device generates key pair on secure element:
//     Private key  → stored in hardware secure element (never extractable)
//     Public key   → sent to CA for signing

//  2. Certificate Signing Request (CSR):
openssl req -new -newkey rsa:2048 -nodes \
  -keyout device-001.key \
  -out device-001.csr \
  -subj "/CN=device-001/O=MyCompany/C=IN"

//  3. CA signs it → issues device certificate:
openssl x509 -req -in device-001.csr \
  -CA root-ca.crt -CAkey root-ca.key \
  -CAcreateserial -out device-001.crt \
  -days 3650 -sha256

// Certificate contains:
//  - Device ID (CN = device-001)
//  - Public key
//  - CA's signature
//  - Validity period (not before, not after)
//  - Serial number

// ============================================
// STEP 2: Provisioning — Install on Device
// ============================================

// Device receives (during factory or first boot):
//  ✓ device-001.crt  → device certificate (public)
//  ✓ root-ca.crt     → CA certificate (to verify broker)
//  ✗ device-001.key  → private key stays on device/secure element

// Store in device filesystem:
//  /certs/device.crt
//  /certs/root-ca.crt
//  /secure/device.key  ← protected, hardware-backed if possible

// ============================================
// STEP 3: TLS Mutual Authentication Handshake
// ============================================

/*
Device (Client)                    Broker (Server)
     │                                    │
     │──── ClientHello ──────────────────►│  "I support TLS 1.3, here's my random"
     │                                    │
     │◄─── ServerHello ───────────────────│  "OK, here's MY certificate"
     │◄─── ServerCertificate ─────────────│  broker's cert (device verifies with root-ca.crt)
     │◄─── CertificateRequest ────────────│  "Send ME your certificate too" (mutual TLS!)
     │                                    │
     │──── ClientCertificate ────────────►│  device.crt (broker verifies with root-ca.crt)
     │──── CertificateVerify ────────────►│  device signs data with private key
     │                                    │  (broker verifies with device's public key from cert)
     │◄─── Finished ──────────────────────│  "Auth complete, session keys established"
     │──── Finished ──────────────────────►│
     │                                    │
     │══════ Encrypted MQTT over TLS ════►│
     │   CONNECT { clientId: "device-001" }│
     │◄═══════════════════════════════════│
     │   CONNACK (rc: 0 = accepted)        │
*/

// ============================================
// STEP 4: Node.js — Connect with Certificate
// ============================================

const mqtt = require('mqtt');
const fs = require('fs');
const path = require('path');

const client = mqtt.connect('mqtts://a1234567890.iot.us-east-1.amazonaws.com:8883', {
  clientId: 'device-001',

  // ← These prove device identity
  key:  fs.readFileSync(path.join('/certs', 'device.key')),     // private key
  cert: fs.readFileSync(path.join('/certs', 'device.crt')),     // device certificate
  ca:   fs.readFileSync(path.join('/certs', 'root-ca.crt')),    // CA to verify broker

  // Protocol settings
  protocol: 'mqtts',
  rejectUnauthorized: true,  // ← ALWAYS true in production! Verifies broker cert

  // Connection settings
  keepalive: 60,
  reconnectPeriod: 5000,
  connectTimeout: 10000,
});

client.on('connect', () => {
  console.log('Connected with certificate auth — device authenticated ✅');
  // At this point:
  // ✓ Device verified broker's certificate (server auth)
  // ✓ Broker verified device's certificate (client auth = mTLS)
  // ✓ Session is encrypted end-to-end
});

client.on('error', (err) => {
  // Common errors:
  // ECONNREFUSED       → broker refused (cert invalid / not registered)
  // CERT_NOT_YET_VALID → clock wrong! Device needs NTP
  // CERT_EXPIRED       → rotate certificate
  // UNABLE_TO_VERIFY   → wrong CA certificate
  console.error('Connection error:', err.message);
});

// ============================================
// STEP 5: AWS IoT Core — Register + Authorize
// ============================================

// AWS IoT Certificate lifecycle:
// 1. Register cert in AWS IoT
aws iot register-certificate \
  --certificate-pem file://device-001.crt \
  --ca-certificate-pem file://root-ca.crt

// 2. Attach IoT Policy (defines what the device CAN do):
const devicePolicy = {
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iot:Connect",
      "Resource": "arn:aws:iot:us-east-1:123456:client/device-001"
      // Only THIS specific device can connect with this cert!
    },
    {
      "Effect": "Allow",
      "Action": "iot:Publish",
      "Resource": "arn:aws:iot:us-east-1:123456:topic/devices/device-001/*"
      // Can only publish to ITS OWN topics
    },
    {
      "Effect": "Allow",
      "Action": "iot:Subscribe",
      "Resource": "arn:aws:iot:us-east-1:123456:topicfilter/devices/device-001/commands"
    }
  ]
};

// 3. Attach policy to certificate:
aws iot attach-policy \
  --policy-name device-001-policy \
  --target arn:aws:iot:us-east-1:123456:cert/abc123...

// 4. Attach certificate to Thing:
aws iot attach-thing-principal \
  --thing-name device-001 \
  --principal arn:aws:iot:us-east-1:123456:cert/abc123...

// ============================================
// COMPARISON: Certificate vs Password auth
// ============================================

/*
Feature               | Certificate (X.509) | Username/Password
──────────────────────┼─────────────────────┼──────────────────
Secret travels wire?  | NO (private key)     | YES (password)
Brute-forceable?      | No (2048-bit RSA)    | Yes
Phishable?            | No                   | Yes
Rotation complexity   | Medium (new cert)    | Easy (new pass)
Per-device identity   | Yes (unique cert)    | Depends
Revocation            | CRL / OCSP           | Delete from DB
Hardware binding      | Secure element       | Not possible
Used in production    | AWS IoT, Azure IoT   | Mosquitto, HiveMQ
*/
```

The private key NEVER leaves the device — during TLS handshake, the device signs a challenge with its private key; the broker verifies the signature using the public key in the device certificate. Even if someone intercepts the network traffic, they only see the certificate (public info) and the signed challenge — they can't reconstruct the private key. This is why certificate-based auth is the gold standard for production IoT.
हिंदी: Private key कभी device से बाहर नहीं जाती। Device handshake में उससे data sign करता है, broker public key से verify करता है। Intercept करने से कुछ नहीं मिलता।
