# Day 19: Async Patterns and Performance

![Day 19 cheat sheet](sketches/19-async-patterns-performance.svg)

## 1. The 4 promise combinators

```js
const ok = (v, ms) => new Promise((r) => setTimeout(() => r(v), ms));
const fail = (e, ms) => new Promise((_, j) => setTimeout(() => j(new Error(e)), ms));
```

| | Resolves when | Rejects when | Use for |
|---|---|---|---|
| `Promise.all` | **all** succeed -> array of values | **first** failure (fail fast) | need every result (user + orders + settings) |
| `Promise.allSettled` | **always**, when all finish -> `{status, value/reason}[]` | never | batch jobs where some may fail (send 100 emails, report which failed) |
| `Promise.race` | first to **settle** (success or fail) | first to settle is a failure | timeouts |
| `Promise.any` | first **success** | **all** fail -> `AggregateError` | fastest mirror / fallback servers |

```js
await Promise.all([ok(1, 100), ok(2, 50)]);              // [1, 2]  (order of input, not finish)
await Promise.all([ok(1, 100), fail("x", 50)]);          // throws Error('x') after 50ms

await Promise.allSettled([ok(1, 100), fail("x", 50)]);
// [ { status: 'fulfilled', value: 1 }, { status: 'rejected', reason: Error('x') } ]

await Promise.race([ok("slow", 200), fail("timeout", 100)]); // throws 'timeout'
await Promise.any([fail("a", 10), ok("b", 50), ok("c", 20)]); // 'c'
```

Note: `Promise.all` failing fast **doesn't cancel** the other promises; they keep running.

**Sequential vs parallel:**

```js
// sequential: 3 x 100ms = 300ms (only when each step needs the previous result)
const a = await getA();
const b = await getB();

// parallel: ~100ms
const [a2, b2] = await Promise.all([getA(), getB()]);
```

`await` inside `forEach` doesn't wait. Use `for...of` (sequential) or `Promise.all(arr.map(...))` (parallel).

## 2. Limiting concurrency

`Promise.all(10_000 items.map(fetch))` starts **10,000 requests at once**: you'll hit rate limits, run out of sockets or DB connections. Run **N at a time** instead.

```js
async function mapLimit(items, limit, worker) {
    const results = new Array(items.length);
    let next = 0;

    async function runner() {
        while (next < items.length) {
            const i = next++;               // safe: JS is single threaded
            results[i] = await worker(items[i], i);
        }
    }

    const runners = Array.from({ length: Math.min(limit, items.length) }, runner);
    await Promise.all(runners);
    return results;
}

// 20 jobs, at most 3 at a time
const jobs = Array.from({ length: 20 }, (_, i) => i + 1);
let running = 0;
const out = await mapLimit(jobs, 3, async (n) => {
    running++;
    console.log(`start ${n} (running: ${running})`); // never more than 3
    await new Promise((r) => setTimeout(r, 100));
    running--;
    return n * 2;
});
console.log(out); // [2, 4, ..., 40] in input order
```

Libraries: `p-limit`, `p-map`, `p-queue`.

## 3. Retries with exponential backoff

For **temporary** failures (network blip, 503, 429). Wait longer after each failure: 200ms, 400ms, 800ms... plus random **jitter** so many clients don't retry at the same instant.

```js
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function retry(fn, { retries = 3, baseMs = 200, maxMs = 5000, shouldRetry = () => true } = {}) {
    for (let attempt = 0; ; attempt++) {
        try {
            return await fn(attempt);
        } catch (err) {
            if (attempt >= retries || !shouldRetry(err)) throw err;
            const delay = Math.min(maxMs, baseMs * 2 ** attempt);
            const jitter = Math.random() * delay * 0.5;
            console.log(`attempt ${attempt + 1} failed (${err.message}), retrying in ${Math.round(delay + jitter)}ms`);
            await sleep(delay + jitter);
        }
    }
}

// usage
const data = await retry(() => fetchJson("https://api.example.com/rates"), {
    retries: 4,
    shouldRetry: (err) => err.status === undefined || err.status >= 500 || err.status === 429,
});
```

Rules: only retry **idempotent** operations (or use an idempotency key for POST), **don't retry 4xx** (except 429), cap the attempts.

## 4. Timeouts with AbortController

```js
// fetch with a timeout (Node 18+)
const res = await fetch("https://api.example.com/slow", {
    signal: AbortSignal.timeout(3000),   // aborts after 3s -> throws TimeoutError
});
```

Manual control (cancel when something else happens):

```js
const controller = new AbortController();
const timer = setTimeout(() => controller.abort(), 3000);

try {
    const res = await fetch(url, { signal: controller.signal });
    return await res.json();
} catch (err) {
    if (err.name === "AbortError") throw new Error("Request timed out");
    throw err;
} finally {
    clearTimeout(timer);
}
```

Many Node APIs accept `signal`: `fetch`, `fs.readFile`, `setTimeout` from `node:timers/promises`, `events.once`, streams. **Every outgoing call should have a timeout**; otherwise one slow dependency hangs all your requests.

Timeout with `Promise.race` (works for anything, but doesn't cancel the work):

```js
const withTimeout = (p, ms) =>
    Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error("Timeout")), ms))]);
```

## 5. Caching with Redis

**Redis** = in-memory key-value store. Sub-millisecond reads, shared by all server instances.

```
docker run -d -p 6379:6379 redis
npm i redis
```

**Cache-aside pattern:**

```js
const { createClient } = require("redis");
const redis = createClient({ url: process.env.REDIS_URL });
await redis.connect();

async function getProjectTasks(projectId) {
    const key = `tasks:project:${projectId}`;

    const cached = await redis.get(key);                // 1. try cache
    if (cached) return JSON.parse(cached);

    const tasks = await taskRepo.findByProject(projectId); // 2. miss -> DB
    await redis.set(key, JSON.stringify(tasks), { EX: 60 }); // 3. store with TTL (60s)
    return tasks;
}

async function createTask(projectId, data) {
    const task = await taskRepo.create({ ...data, projectId });
    await redis.del(`tasks:project:${projectId}`);      // 4. invalidate on write
    return task;
}
```

- **TTL** (expiry) means stale data fixes itself eventually.
- **Invalidate** on writes for freshness.
- Cache things that are **read often, change rarely, expensive** to compute.
- Other Redis uses: sessions, rate-limit counters, job queues (BullMQ, Day 24), pub/sub, leaderboards.
- "There are two hard things in computer science: cache invalidation and naming things."

## 6. File uploads with multer

```
npm i multer
```

```js
const multer = require("multer");
const path = require("node:path");
const crypto = require("node:crypto");

const upload = multer({
    storage: multer.diskStorage({
        destination: "uploads/",
        filename: (req, file, cb) =>
            cb(null, crypto.randomUUID() + path.extname(file.originalname).toLowerCase()), // never trust original name
    }),
    limits: { fileSize: 2 * 1024 * 1024 }, // 2 MB
    fileFilter: (req, file, cb) => {
        const ok = ["image/png", "image/jpeg", "image/webp"].includes(file.mimetype);
        cb(ok ? null : new AppError(400, "Only PNG, JPEG or WEBP"), ok);
    },
});

router.post("/me/avatar", auth, upload.single("avatar"), (req, res) => {
    res.status(201).json({ file: req.file.filename, size: req.file.size });
});
// client sends multipart/form-data with field "avatar"
```

In production, upload to **object storage** (S3, Cloudinary, R2) instead of the server disk; disks on Render/containers are wiped on redeploy. Often the client uploads directly to S3 with a **presigned URL**.

## 7. Structured logging with pino

`console.log` is slow-ish (sync to terminals) and unstructured. **pino** writes fast **JSON** logs that log tools can search.

```
npm i pino pino-http
npm i -D pino-pretty
```

```js
const pino = require("pino");
const logger = pino({
    level: process.env.LOG_LEVEL || "info",
    redact: ["req.headers.authorization", "password", "*.token"], // never log secrets
});

logger.info({ userId: 42, taskId: 7 }, "task created");
// {"level":30,"time":1765534400000,"userId":42,"taskId":7,"msg":"task created"}

logger.error({ err }, "payment failed"); // includes stack

app.use(require("pino-http")({ logger })); // request logs with req.id, status, responseTime
```

```
node server.js | npx pino-pretty   # readable in dev
```

Levels: `fatal`, `error`, `warn`, `info`, `debug`, `trace`. Log a **request id** on every line to follow one request through the system.

## 8. cluster and PM2

One Node process = **one CPU core** for your JS. An 8-core server running one process wastes 7 cores.

**cluster** forks one worker process per core; they **share the same port** (the primary distributes connections).

```js
const cluster = require("node:cluster");
const os = require("node:os");

if (cluster.isPrimary) {
    const n = os.availableParallelism();
    console.log(`primary ${process.pid} forking ${n} workers`);
    for (let i = 0; i < n; i++) cluster.fork();
    cluster.on("exit", (worker) => {
        console.log(`worker ${worker.process.pid} died, starting a new one`);
        cluster.fork();
    });
} else {
    require("./server"); // each worker runs the app
}
```

Each worker has **separate memory**: in-memory caches, sessions and rate limits are **not shared**. Use Redis.

**PM2** = process manager that does this for you plus restarts, logs, zero-downtime reloads:

```
npm i -g pm2
pm2 start server.js -i max      # cluster mode, one per core
pm2 logs
pm2 reload all                   # zero-downtime restart
pm2 startup && pm2 save          # start on boot
```

In Docker/Kubernetes you usually run **one process per container** and scale by **running more containers** instead.

| | cluster / PM2 | worker_threads (Day 3) |
|---|---|---|
| Unit | processes | threads |
| Goal | use all cores for **more requests** | offload **CPU-heavy** work |
| Memory | separate | can share buffers |

## Interview lines

- "`Promise.all` fails fast on the first rejection; **`allSettled`** waits for everything and tells me which failed; `race` gives the first to settle; `any` the first success."
- "I **limit concurrency** for large batches (a pool of N runners or `p-limit`) so I don't overwhelm APIs or DB connections."
- "I retry only **transient** errors with **exponential backoff and jitter**, and only idempotent operations."
- "Every outgoing request gets a **timeout** via `AbortSignal.timeout` or `AbortController`."
- "I use **Redis cache-aside** with a TTL and invalidate on writes."
- "Uploads go through **multer** with size and type limits and random file names, ideally straight to S3."
- "**pino** gives fast structured JSON logs with redaction and request ids."
- "**cluster**/PM2 runs one process per core for throughput; **worker_threads** is for CPU-heavy tasks. Workers don't share memory, so shared state goes in Redis."
