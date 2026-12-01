# When to Use Which Protocol — Complete Decision Guide

---

## The Core Question

Every protocol solves a different problem. The wrong choice wastes bandwidth, drains batteries, overcomplicates your code, or simply doesn't work in your environment. Here's exactly when to use each one.

---

## HTTP (Standard Request-Response)

### Use HTTP when:

**The client asks, the server answers — and that's it.**

- User submits a login form
- Fetching a user's profile page
- Uploading a photo
- Placing an order on an e-commerce site
- Searching for something
- Reading a blog post
- Any CRUD operation (Create, Read, Update, Delete)
- REST APIs between services

**The pattern is always:** client needs something → asks → gets it → done.

```
Browser → GET /products → Server
Server → here's the product list → Browser
(connection closes, everyone moves on)
```

### Do NOT use HTTP when:
- You need the server to push data without the client asking
- You need real-time updates
- You're sending thousands of small messages per second
- You're on a constrained device with limited memory

### Real examples:
- Google Search — you search, you get results
- Instagram feed — you open the app, it loads posts
- Payment processing — you submit, server processes, responds
- Any form submission

---

## Long Polling

### Use Long Polling when:

**You need near-real-time updates but can't use anything modern.**

- You're stuck behind a corporate proxy or firewall that blocks WebSockets and SSE
- You need to support very old browsers (IE8, IE9 era)
- Your infrastructure only supports standard HTTP and cannot be changed
- The update frequency is low — maybe once every few seconds at most
- You want real-time feel without changing your backend significantly

```
Client → "anything new?" → Server
Server: (holds request open for up to 30 seconds)
Server: "yes, here's the update" → Client
Client → "anything new?" → Server   ← immediately asks again
```

### Do NOT use Long Polling when:
- Updates happen very frequently (every millisecond or second)
- You have thousands of concurrent users (too many held-open connections)
- You have a modern environment that supports WebSockets or SSE
- Bandwidth efficiency matters

### Real examples:
- Old versions of Gmail chat (before they switched)
- Legacy enterprise dashboards behind strict firewalls
- Simple notification systems on restricted networks
- Fallback when WebSocket connection fails

### The honest truth:
Long Polling is a workaround, not a solution. If your environment supports anything better, use it. Long Polling exists for situations where you have no other choice.

---

## SSE — Server-Sent Events

### Use SSE when:

**The server needs to push a continuous stream of updates to the client, and the client never needs to send anything back.**

- Live news feed or social media timeline
- Sports scores updating in real time
- Stock price ticker
- Progress bar for a long-running server task
- Live notifications (new email, new order arrived)
- Real-time dashboard metrics
- AI chatbot responses streaming word by word (this is exactly how ChatGPT streams text to your browser)
- Logging output streamed to a browser terminal
- Election results updating live

```
Client → "connect to /live-scores" → Server
(connection stays open permanently)
Server → "Arsenal 1-0" ↓ Client
Server → "Arsenal 2-0" ↓ Client
Server → "Arsenal 2-1" ↓ Client
(client just receives, never sends)
```

### Why SSE over WebSocket here:
- Simpler to implement — it's just HTTP
- Works through proxies and firewalls
- Browser auto-reconnects if connection drops
- No special server setup needed
- If the data only flows one way, don't add complexity you don't need

### Do NOT use SSE when:
- The client needs to send data frequently (use WebSocket instead)
- You're building a chat app where both sides talk
- You need binary data transfer
- You need very high message rates

### Real examples:
- ChatGPT response streaming
- GitHub Actions live build log output
- Uber/Lyft showing driver location updating on map (server pushes coordinates)
- Live election results pages
- Monitoring dashboards (CPU, memory, network graphs)

---

## WebSocket

### Use WebSocket when:

**Both the client and server need to send messages to each other freely, at any time, with minimal delay.**

- Chat applications — messages go both ways constantly
- Multiplayer games — your position, other players' positions, game events
- Collaborative editing — Google Docs style, everyone sees changes instantly
- Live auctions — bids coming in, countdown timer, your bid going out
- Trading platforms — price feeds coming in, orders going out
- Live video/audio signalling (WebRTC uses WebSockets for the initial handshake)
- Real-time collaboration tools — Figma, Miro, Notion
- Customer support live chat
- Live coding environments
- Sports betting — odds changing, bets being placed

```
Client ↔ Server (fully open two-way pipe)

Client → "my cursor is at position x=240, y=180"
Server → "user B moved their cursor to x=400, y=90"
Server → "user C started typing"
Client → "here's my keystrokes: 'hello'"
Server → "user B left the document"
```

### Why WebSocket over SSE here:
- Client sends data frequently — SSE can't do this
- Low latency is critical — no overhead of a new HTTP request each time
- True bidirectional, not one-way

### Do NOT use WebSocket when:
- You're behind a proxy that blocks it (use SSE or Long Polling as fallback)
- The client only needs to receive, never send (SSE is simpler)
- You just need occasional updates (simple HTTP polling is fine)
- You're on a constrained IoT device (use MQTT)

### Real examples:
- Slack, Discord — chat + presence + typing indicators
- Figma — collaborative design, everyone sees cursor movements
- Chess.com — live game moves
- Trading terminals — Bloomberg, real-time order books
- Online multiplayer games

---

## MQTT

### Use MQTT when:

**Devices are small, connections are unreliable, bandwidth is expensive, or battery life matters.**

- IoT sensors sending temperature, humidity, motion, GPS
- Smart home devices — lights, locks, thermostats
- Wearables — fitness trackers, medical monitors
- Industrial machines on factory floors
- Agricultural sensors across a large farm
- Vehicles and fleet tracking
- Remote monitoring in areas with poor connectivity
- Any scenario with thousands or millions of small devices
- Mobile apps where battery drain matters
- Satellite or cellular connections where every byte costs money

```
Temperature sensor (tiny, battery-powered):
  Wakes up every 5 minutes
  Connects to broker
  Publishes 10 bytes: topic="farm/field3/temp", payload="24.3"
  Disconnects
  Goes back to sleep
  (uses almost no power, almost no data)
```

### Why MQTT over WebSocket here:
- 2 byte overhead vs 6+ bytes for WebSocket
- Built-in QoS — if device goes offline, messages queue and deliver later
- Topics and pub/sub built in — no need to build your own routing
- Last Will handles device failure detection automatically
- Designed for unreliable networks — TCP drops, reconnects gracefully
- Broker handles fan-out — one message to thousands of subscribers

### Do NOT use MQTT when:
- You're building a standard web app in a browser (browsers don't natively support MQTT over raw TCP — you need MQTT over WebSocket, which adds complexity)
- Your team has no MQTT expertise and you don't have IoT constraints
- You need HTTP-compatible infrastructure (REST APIs, CDN caching)
- You're doing simple request-response (overkill)

### Real examples:
- Home Assistant (smart home platform)
- AWS IoT Core
- Facebook Messenger originally used MQTT for mobile (bad networks, battery)
- Industrial SCADA systems
- Smart meters reading electricity usage
- Connected cars sending telemetry

---

## The Decision Flowchart

```
Is your device tiny / battery-powered / on a slow network?
    YES → MQTT
    NO  ↓

Is this a standard request-response interaction?
(user asks, server answers, done)
    YES → HTTP
    NO  ↓

Does the server need to push updates to the client?
    NO → HTTP
    YES ↓

Does the CLIENT also need to send data frequently?
    NO  → SSE (simpler, works through proxies)
    YES ↓

Does your environment support WebSockets?
(no restrictive proxies, modern infrastructure)
    YES → WebSocket
    NO  → Long Polling (last resort fallback)
```

---

## Side-by-Side Comparison

| Scenario | Best Choice | Why |
|---|---|---|
| User logs in | HTTP | Simple request-response |
| Load a webpage | HTTP | Standard fetch |
| Upload a file | HTTP | One-time transfer |
| REST API | HTTP | Stateless, cacheable |
| AI response streaming | SSE | Server streams, client just reads |
| Live sports scores | SSE | Server pushes, client reads |
| Notification bell | SSE | Server pushes one-way |
| Build log in browser | SSE | Server streams output |
| Chat app | WebSocket | Both sides send freely |
| Multiplayer game | WebSocket | Constant bidirectional |
| Google Docs collab | WebSocket | Real-time two-way sync |
| Live auction | WebSocket | Bids go up, prices come down |
| Smart thermostat | MQTT | IoT device, low power |
| 10,000 factory sensors | MQTT | Scale, low bandwidth |
| GPS tracker in vehicle | MQTT | Unreliable mobile network |
| Legacy system, no WebSocket | Long Polling | No other option |
| Strict corporate proxy | Long Polling | Last resort |

---

## Common Mistakes

**Using WebSocket for everything** — if the client only reads, use SSE. Simpler code, works through more proxies, auto-reconnects.

**Using HTTP polling when you need real-time** — if you're calling an API every second to check for updates, switch to SSE or WebSocket. You're wasting bandwidth and adding latency.

**Using MQTT for a web app** — browsers don't support raw TCP MQTT. You end up running MQTT over WebSocket, which is fine but adds a layer. If you don't have IoT constraints, just use WebSocket directly.

**Using WebSocket when you have proxy restrictions** — many enterprise networks silently kill WebSocket connections. Always have an SSE or Long Polling fallback, or test your network first.

**Using HTTP for a chat app** — polling for new messages creates terrible user experience and hammers your server. This is the classic mistake beginners make.

---

## Summary in One Line Each

- **HTTP** — client asks, server answers, connection closes. Simple and universal.
- **Long Polling** — fake real-time over HTTP. Use only when nothing better is possible.
- **SSE** — server streams updates to client continuously. Perfect for feeds and live data.
- **WebSocket** — full two-way pipe. Use when both sides talk frequently in real time.
- **MQTT** — ultra-lightweight pub/sub over TCP. Built for IoT, unreliable networks, and constrained devices.

-------------------------------------------------------------------------------------------------------------

# MQTT & TCP/IP — Complete Guide

---

## First: Why Do We Need MQTT?

Imagine you're building a smart home. You have 500 sensors — temperature sensors, door sensors, motion detectors. Each one is a tiny cheap device running on a battery. It has very little memory and very weak internet.

Can it use WebSockets? Too heavy. HTTP? Too much overhead. SSE? Still too much.

You need something **extremely lightweight**. That's exactly why MQTT was invented — originally for monitoring oil pipelines via satellite (slow, unreliable, expensive connections).

---

## TCP/IP First — The Foundation

Before MQTT, you need to understand what sits underneath it.

### What is TCP/IP?

It's not one thing — it's a stack of layers, each doing one job.

```
Your App (MQTT, HTTP, WebSocket)
        ↓
   TCP — makes sure data arrives correctly
        ↓
   IP — figures out how to route packets
        ↓
   Physical — actual cables, WiFi, radio waves
```

### IP (Internet Protocol)

IP's only job is addressing and routing. Every device gets an IP address. IP breaks your data into small chunks called **packets** and routes each one through the network. Packets may take different routes and arrive out of order. IP doesn't care — it just delivers.

**Analogy:** IP is like a postal system. You write a destination address. The post office figures out the route. Packages may arrive out of order. The postal system doesn't guarantee anything.

### TCP (Transmission Control Protocol)

TCP sits on top of IP and adds reliability. It guarantees:

- **Delivery** — if a packet is lost, it resends it
- **Order** — packets are reassembled in the correct order
- **No duplicates** — same packet won't appear twice
- **Flow control** — won't flood a slow receiver

**How TCP connects — the 3-way handshake:**

```
Client → SYN ("I want to connect")     → Server
Client ← SYN-ACK ("OK, I'm ready")    ← Server
Client → ACK ("Great, let's talk")     → Server
--- connection established ---
```

This handshake happens before any data is sent. After this, both sides can send data freely and reliably.

**Analogy:** TCP is like a phone call with a delivery guarantee. You confirm the other person is there before talking. If they don't hear something, they say "can you repeat that?" until it's received correctly.

### Why MQTT runs on TCP

MQTT needs reliable, ordered delivery — if a sensor sends "temperature = 85°C", you don't want that to get lost or arrive twice. So MQTT uses TCP as its transport. It doesn't worry about reliability itself — TCP handles that.

---

## What is MQTT?

**MQTT = Message Queuing Telemetry Transport**

It's a messaging protocol designed for:
- Devices with very little memory or processing power
- Networks with low bandwidth (slow internet, satellite, mobile data)
- Unreliable connections that drop frequently
- Battery-powered devices that need to conserve energy

**How lightweight is it?**

| Protocol | Minimum message overhead |
|---|---|
| HTTP | ~700 bytes (headers alone) |
| WebSocket | ~6 bytes |
| MQTT | **2 bytes** |

A full MQTT message can be as small as 2 bytes. This matters enormously when you're sending thousands of sensor readings per second over a slow connection.

---

## Core MQTT Concepts

### The Broker

The broker is the central server — the heart of MQTT. It receives all messages and decides who gets what.

**Clients never talk directly to each other.** Everything goes through the broker.

```
Sensor → Broker → App
Smart bulb → Broker → Phone
Door lock → Broker → Security system
```

**Analogy:** The broker is like a post office. You don't deliver letters directly to your neighbour. You give them to the post office, which sorts and delivers them.

Popular brokers: **Mosquitto** (open source), **HiveMQ**, **EMQX**, **AWS IoT Core**

---

### Topics

A topic is an address for a message — a simple string that describes what the message is about. The broker uses topics to decide who receives what.

Topics use forward slashes to create a hierarchy:

```
home/livingroom/temperature
home/livingroom/humidity
home/bedroom/temperature
home/garage/door/status
factory/line1/machine3/speed
factory/line1/machine3/temperature
```

There is no need to register or create topics in advance. You just use them. If a topic doesn't exist yet, it's created the moment someone publishes to it.

**Analogy:** Topics are like YouTube channels. A channel called "home/kitchen/temperature" publishes videos (messages). Anyone who subscribes to that channel gets the videos.

---

### Wildcards in Topics

This is where topics become very powerful. Instead of subscribing to 500 individual sensors one by one, you can subscribe to many at once using wildcards.

**Single-level wildcard: `+`**

Replaces exactly one level in the topic hierarchy.

```
home/+/temperature
```

This matches:
- `home/livingroom/temperature` ✅
- `home/bedroom/temperature` ✅
- `home/kitchen/temperature` ✅
- `home/livingroom/humidity` ❌ (last level doesn't match)
- `home/floor1/room2/temperature` ❌ (too many levels)

**Multi-level wildcard: `#`**

Replaces everything from that point onwards. Must be at the end.

```
home/#
```

This matches:
- `home/livingroom/temperature` ✅
- `home/bedroom/humidity` ✅
- `home/garage/door/lock/status` ✅
- `factory/line1/temperature` ❌ (different root)

```
factory/line1/#
```

Matches everything under line1 — all machines, all sensors.

---

### Publisher

A publisher is any client that sends a message to a topic. It connects to the broker and says "here's a message, put it on this topic."

```
Temperature sensor wakes up
       ↓
Connects to broker
       ↓
Publishes: topic="home/kitchen/temp", message="23.5"
       ↓
Disconnects (to save battery)
```

The publisher has no idea who is listening. It doesn't care. It just puts the message on the topic and moves on.

**Analogy:** A publisher is like a news agency. Reuters writes an article and sends it out. They don't know which newspapers will print it or who will read it.

---

### Subscriber

A subscriber is any client that tells the broker "I want to receive messages from this topic." The broker remembers this and delivers matching messages as they arrive.

```
Phone app starts
       ↓
Connects to broker
       ↓
Subscribes to: "home/+/temperature"
       ↓
Waits...
       ↓
Broker delivers: "home/kitchen/temp = 23.5"
Broker delivers: "home/bedroom/temp = 21.0"
```

**Analogy:** A subscriber is like a newspaper subscriber. You tell the newspaper "deliver to me every day." After that, you just wait — papers arrive automatically.

---

### The Full Picture

```
[Temperature Sensor]  publishes → home/kitchen/temp = 23.5
[Motion Sensor]       publishes → home/hall/motion = detected
[Door Sensor]         publishes → home/garage/door = open

                            ↓ ↓ ↓
                         [ BROKER ]
                            ↓ ↓ ↓

[Phone App]       subscribed to → home/#              ← gets everything
[Dashboard]       subscribed to → home/+/temp         ← gets all temps only
[Alert System]    subscribed to → home/garage/door    ← gets door events only
```

One message published once. The broker fans it out to every matching subscriber automatically.

---

## Messages

An MQTT message has just a few parts:

- **Topic** — where to deliver it (`home/kitchen/temp`)
- **Payload** — the actual content (can be anything: `23.5`, JSON, binary data)
- **QoS** — quality of service level (explained below)
- **Retain flag** — whether to save the last message (explained below)

The payload has no required format. You can send plain text, a number, JSON, or raw binary bytes. MQTT doesn't care — it just carries it.

---

## QoS — Quality of Service

This is one of MQTT's most useful features. You can choose how reliably a message is delivered, trading reliability for speed.

### QoS 0 — At most once (fire and forget)

Message is sent once. If it's lost, it's lost. No retrying, no confirmation.

```
Publisher → Broker   (no confirmation)
Broker → Subscriber  (no confirmation)
```

**Use when:** Sensor readings where losing one occasionally is fine. Temperature updates every second — missing one doesn't matter.

**Speed:** Fastest. Lowest overhead.

---

### QoS 1 — At least once

Message is delivered at least once, but possibly more than once. The broker confirms receipt. If no confirmation arrives, it resends.

```
Publisher → Broker     "here's message #1"
Broker → Publisher     "got it (ACK)"
Broker → Subscriber    "here's message #1"
Broker → Subscriber    "here's message #1"  ← might send twice if first ACK was lost
```

**Use when:** You need delivery guaranteed but can handle occasional duplicates — like logging events.

---

### QoS 2 — Exactly once

A four-step handshake guarantees the message arrives exactly once — no loss, no duplicates.

```
Publisher → Broker    PUBLISH
Broker → Publisher    PUBREC (received)
Publisher → Broker    PUBREL (release)
Broker → Publisher    PUBCOMP (complete)
```

**Use when:** Financial transactions, commands to physical devices (you don't want "turn on oven" to execute twice).

**Speed:** Slowest. Most reliable.

---

## Retained Messages

Normally if you subscribe to a topic, you only get messages that arrive *after* you subscribe. But what about a new device joining? It might have to wait a long time for the next message.

A **retained message** is the last message on a topic that the broker saves permanently. Any new subscriber immediately receives it upon subscribing.

```
Broker has retained: home/kitchen/temp = 23.5

New subscriber joins → home/kitchen/temp
Broker immediately sends: 23.5   ← even though no one published recently
```

**Use when:** Device status, current settings, latest sensor value — anything a new subscriber needs to know immediately.

**Analogy:** A notice board. The last message is always pinned there. Anyone who walks in reads it immediately without waiting.

---

## Last Will and Testament (LWT)

When a client connects, it can register a "last will" message. If the client disconnects *unexpectedly* (crash, power loss, network drop), the broker automatically publishes that will message on the client's behalf.

```
Sensor connects and registers will:
  topic: home/kitchen/sensor/status
  message: "offline"

Sensor runs normally → publishes temperature every minute

Sensor's battery dies (unexpected disconnect)
       ↓
Broker automatically publishes:
  home/kitchen/sensor/status = "offline"
       ↓
Alert system receives it → sends notification
```

**Use when:** Detecting device failures, monitoring online/offline status, triggering alerts when a device goes dark.

**Analogy:** You write a will before a long journey. If you don't come back, the will is executed automatically.

---

## Keep Alive

MQTT connections are persistent TCP connections. But how does the broker know if a client is still alive or just silent?

The client sends a **PINGREQ** packet at regular intervals (e.g. every 60 seconds). The broker replies with **PINGRESP**. If the broker misses too many pings, it considers the client dead and executes its Last Will.

```
Client → PINGREQ  (every 60s)
Broker → PINGRESP
Client → PINGREQ
Broker → PINGRESP
Client → (silence — network dropped)
Broker → (waits 1.5× keep-alive time)
Broker → triggers Last Will message
```

---

## MQTT vs The Others

| Feature | Long Polling | SSE | WebSocket | MQTT |
|---|---|---|---|---|
| Direction | One-way pull | One-way push | Two-way | Two-way |
| Overhead per message | Very high | Medium | Low | **2 bytes minimum** |
| Designed for | Web browsers | Web browsers | Web browsers | IoT devices |
| Works on bad networks | ⚠️ Okay | ⚠️ Okay | ⚠️ Okay | ✅ Excellent |
| Offline message handling | ❌ No | ❌ No | ❌ No | ✅ Yes (QoS 1/2) |
| Message routing | ❌ Manual | ❌ Manual | ❌ Manual | ✅ Built-in topics |
| Battery friendly | ❌ No | ❌ No | ❌ No | ✅ Yes |
| Broker required | ❌ No | ❌ No | ❌ No | ✅ Yes |

---

## Real World Architecture — Smart Factory

```
[Machine sensors]  → publishes → factory/line1/machine1/temp
[Machine sensors]  → publishes → factory/line1/machine1/vibration
[Machine sensors]  → publishes → factory/line2/machine5/speed

                           ↓
                      [ MQTT BROKER ]
                      (e.g. Mosquitto)
                           ↓

[Dashboard]        subscribed → factory/#           ← sees everything
[Alert System]     subscribed → factory/+/+/temp    ← watches all temps
[Data Logger]      subscribed → factory/#           ← saves everything to DB
[Line 1 Manager]   subscribed → factory/line1/#     ← only their line
```

---

## Where MQTT Is Used Today

- **Smart homes** — Philips Hue, Home Assistant, smart thermostats
- **Industrial IoT** — factory sensors, predictive maintenance
- **Healthcare** — patient monitoring devices
- **Agriculture** — soil moisture, weather stations across large farms
- **Vehicles** — fleet tracking, connected cars
- **Facebook Messenger** — originally used MQTT for mobile chat (low battery, bad mobile networks)

---

## Summary

- **TCP** handles reliable, ordered delivery at the network level — MQTT rides on top of it
- **IP** handles routing packets across the internet
- **MQTT Broker** is the central hub — all messages go through it
- **Topics** are hierarchical addresses — `home/kitchen/temp`
- **Publisher** sends messages to a topic — doesn't know who's listening
- **Subscriber** receives messages from matching topics — including wildcards
- **QoS 0/1/2** lets you choose speed vs reliability per message
- **Retained messages** give new subscribers the last known value immediately
- **Last Will** detects device failures automatically
- **Keep Alive** pings maintain connection health

The core idea: instead of clients talking to each other, everyone talks to the broker. The broker handles all routing via topics. This makes the system simple, scalable, and very efficient — perfect for thousands of tiny devices on slow networks.