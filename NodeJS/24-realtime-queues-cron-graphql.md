# Day 24: Real-time and Background Work (WebSockets, Queues, Cron, GraphQL)

![Day 24 cheat sheet](sketches/24-realtime-queues-cron-graphql.svg)

## 1. Getting fresh data to the browser: 4 options

| | How | Direction | Good for |
|---|---|---|---|
| **Short polling** | client asks every N seconds | client -> server | simple dashboards, low traffic |
| **Long polling** | server holds the request until there's news | client -> server | old fallback |
| **SSE** (Server-Sent Events) | one long HTTP response that streams events | **server -> client only** | notifications, live feeds, AI token streaming |
| **WebSockets** | persistent 2-way connection | **both ways** | chat, multiplayer, collaborative editing, live cursors |

Rule of thumb: need the client to send lots too -> **WebSocket**. Only server pushes -> **SSE** (simpler, plain HTTP, auto-reconnect). Rare updates -> **polling** is fine.

### SSE in plain Express

```js
app.get("/events", (req, res) => {
    res.set({ "Content-Type": "text/event-stream", "Cache-Control": "no-cache", Connection: "keep-alive" });
    res.flushHeaders();

    const timer = setInterval(() => {
        res.write(`data: ${JSON.stringify({ time: Date.now() })}\n\n`);
    }, 1000);

    req.on("close", () => clearInterval(timer)); // client left
});
```

```js
// browser
const es = new EventSource("/events");
es.onmessage = (e) => console.log(JSON.parse(e.data));
```

## 2. WebSockets with Socket.io

Socket.io = WebSockets + auto-reconnect + rooms + fallbacks + acknowledgements.

```
npm i socket.io            # server
npm i socket.io-client     # browser / React
```

```js
// server.js
const http = require("node:http");
const { Server } = require("socket.io");
const app = require("./app");

const server = http.createServer(app);            // share one port with Express
const io = new Server(server, { cors: { origin: "http://localhost:5173" } });

// auth on connect
io.use((socket, next) => {
    try {
        const payload = jwt.verify(socket.handshake.auth.token, process.env.JWT_SECRET);
        socket.user = { id: payload.sub };
        next();
    } catch {
        next(new Error("Unauthorized"));
    }
});

io.on("connection", (socket) => {
    socket.join(`user:${socket.user.id}`);         // personal room

    socket.on("project:join", (projectId) => socket.join(`project:${projectId}`));

    socket.on("chat:message", (msg, ack) => {
        io.to(`project:${msg.projectId}`).emit("chat:message", { ...msg, from: socket.user.id });
        ack?.({ ok: true });                       // acknowledgement callback
    });

    socket.on("disconnect", () => console.log("left", socket.id));
});

server.listen(3000);
module.exports = io;
```

```js
// anywhere in your services: push a notification
io.to(`user:${userId}`).emit("notification", { text: "Task assigned to you" });
```

```js
// React client
import { io } from "socket.io-client";
const socket = io("http://localhost:3000", { auth: { token: accessToken } });
socket.on("notification", (n) => toast(n.text));
socket.emit("project:join", 7);
```

| Method | Sends to |
|---|---|
| `socket.emit` | just this client |
| `socket.broadcast.emit` | everyone except this client |
| `io.emit` | everyone |
| `io.to("room").emit` | everyone in a room |

**Scaling**: each server only knows its own sockets. With 3 instances, use the **Redis adapter** (`@socket.io/redis-adapter`) so `io.to(room).emit` reaches sockets on all instances, plus **sticky sessions** on the load balancer.

## 3. Job queues with BullMQ + Redis

Some work shouldn't happen **inside the request**: sending emails, resizing images, generating PDFs, calling slow APIs, sending 10,000 notifications.

```
request -> API adds a JOB to the queue (fast, returns 202) -> WORKER process picks it up -> does the work -> retries on failure
```

```
npm i bullmq
```

```js
// queues/email.queue.js
const { Queue } = require("bullmq");
const connection = { url: process.env.REDIS_URL };

const emailQueue = new Queue("email", { connection });

async function enqueueWelcome(user) {
    await emailQueue.add(
        "welcome",
        { userId: user.id, email: user.email },
        {
            attempts: 5,
            backoff: { type: "exponential", delay: 2000 }, // 2s, 4s, 8s...
            removeOnComplete: 1000,
            removeOnFail: 5000,
        },
    );
}
module.exports = { emailQueue, enqueueWelcome };
```

```js
// workers/email.worker.js  (separate process: node workers/email.worker.js)
const { Worker } = require("bullmq");

const worker = new Worker(
    "email",
    async (job) => {
        await sendEmail(job.data.email, "Welcome!", "...");  // throw = job fails -> retried
        return { sent: true };
    },
    { connection: { url: process.env.REDIS_URL }, concurrency: 10 },
);

worker.on("failed", (job, err) => console.error(`job ${job.id} failed: ${err.message}`));
```

Why a queue instead of `sendEmail()` without `await`?

- **Survives crashes/deploys**: jobs are stored in Redis, not in process memory.
- **Retries with backoff** for flaky providers.
- **Rate limit / concurrency** control (`limiter: { max: 100, duration: 1000 }`).
- **Scales separately**: add more worker processes without touching the API.
- Delayed jobs (`delay: 60_000`), priorities, repeatable jobs, dashboards (Bull Board).

### Design: "send 10,000 emails"

1. Admin calls `POST /campaigns/:id/send` -> API validates, marks campaign `sending`, adds **one "fan-out" job**, returns **202 Accepted**.
2. The fan-out worker pages through recipients (1,000 at a time) and enqueues **one job per email** (or per batch of 50) with `jobId: campaign-<id>-user-<id>` (**idempotent**: no duplicates if it runs twice).
3. Email workers run with a **concurrency limit** and a **rate limiter** matching the provider's limit (e.g. 14/sec on SES).
4. Each job: retries with exponential backoff; after max attempts it goes to the **failed** set (dead-letter) for review.
5. Progress tracked in DB/Redis (`sent`, `failed` counts); client polls `GET /campaigns/:id` or gets SSE updates.
6. Unsubscribed / bounced emails are skipped; provider webhooks update bounce status.

## 4. Cron jobs

Run something **on a schedule**: nightly reports, cleaning expired tokens, sending reminders.

```
┌──────── minute (0-59)
│ ┌────── hour (0-23)
│ │ ┌──── day of month (1-31)
│ │ │ ┌── month (1-12)
│ │ │ │ ┌ day of week (0-6, Sun = 0)
* * * * *
```

| Expression | Means |
|---|---|
| `*/5 * * * *` | every 5 minutes |
| `0 2 * * *` | every day at 02:00 |
| `0 9 * * 1` | Mondays at 09:00 |
| `0 0 1 * *` | 1st of every month at midnight |

```js
// node-cron (in-process)
const cron = require("node-cron");
cron.schedule("0 2 * * *", () => cleanupExpiredTokens(), { timezone: "Asia/Kolkata" });
```

Problem: with **3 instances**, in-process cron runs **3 times**. Fixes:

- BullMQ **repeatable jobs** (`queue.upsertJobScheduler("cleanup", { pattern: "0 2 * * *" }, ...)`): Redis makes sure one runs.
- Platform cron (Render Cron Jobs, GitHub Actions `schedule`, Kubernetes CronJob).
- A distributed lock (Redis `SET key NX EX`).

## 5. When to use what

| Need | Use |
|---|---|
| User must see the result now, fast work | do it in the request |
| Slow/unreliable work triggered by a user | **queue** (BullMQ) + worker |
| Work on a schedule | **cron** (platform cron or repeatable jobs) |
| Push updates to an open page | **SSE** (one-way) or **WebSocket** (two-way) |
| CPU-heavy work | worker_threads or a separate service |

## 6. GraphQL vs REST (concept)

GraphQL = **one endpoint** (`POST /graphql`); the client sends a **query** describing exactly the fields it wants.

```graphql
query {
  project(id: 7) {
    name
    tasks(status: TODO) {
      title
      assignee { name }
    }
  }
}
```

| | REST | GraphQL |
|---|---|---|
| Endpoints | many (`/projects/7`, `/projects/7/tasks`) | one |
| Data shape | server decides | **client decides** |
| Over/under-fetching | common (too many fields / several calls) | solved |
| Caching | easy, HTTP caching per URL | harder (everything is POST) |
| Errors | HTTP status codes | usually 200 with `errors` array |
| Complexity | simple | schema, resolvers, N+1 (needs **DataLoader**), query cost limits |
| Great for | most CRUD APIs, public APIs | many different clients (web, mobile) needing different shapes, complex nested data |

Tools: Apollo Server, GraphQL Yoga, Mercurius. Pieces: **schema** (types), **resolvers** (functions that fetch each field), **queries** (read), **mutations** (write), **subscriptions** (real-time).

## Interview lines

- "**Polling** is simplest, **SSE** is one-way server push over HTTP, **WebSockets** are full-duplex for chat-like features."
- "With Socket.io I authenticate in a connection middleware, use **rooms** for targeting, and the **Redis adapter** when running multiple instances."
- "Slow or unreliable work goes to a **queue** like BullMQ: the API returns quickly (202), a separate worker processes jobs with retries, backoff and concurrency limits, and jobs survive restarts."
- "For bulk sends I fan out into many small **idempotent** jobs with a rate limiter matching the provider's limits."
- "In-process cron runs once **per instance**; I use repeatable queue jobs or platform cron so it runs once."
- "GraphQL lets clients request exactly the fields they need from one endpoint; it trades away simple HTTP caching and needs DataLoader to avoid N+1."
