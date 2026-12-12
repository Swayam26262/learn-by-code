# Day 26: System Design Basics

![Day 26 cheat sheet](sketches/26-system-design-basics.svg)

For a 1-year full-stack role, you're expected to explain **how a request flows**, **how to scale a simple service**, and design something small (URL shortener, rate limiter) with sensible trade-offs.

## 1. Client-server flow

```
Browser
  │ 1. DNS: snip.io -> 203.0.113.10
  │ 2. TCP + TLS handshake (HTTPS)
  ▼
CDN (static files, cached responses)
  ▼
Load balancer (spreads traffic, health checks, TLS termination)
  ▼
App servers (Node, stateless, N copies)
  ├──► Cache (Redis)
  ├──► Database (primary + read replicas)
  ├──► Queue (BullMQ/SQS) ──► Workers (emails, images)
  └──► Object storage (S3) for files
```

## 2. Vertical vs horizontal scaling

| | Vertical (scale up) | Horizontal (scale out) |
|---|---|---|
| How | bigger machine (CPU, RAM) | more machines behind a load balancer |
| Pros | simple, no code change | near-unlimited, fault tolerant |
| Cons | hard ceiling, single point of failure | app must be **stateless**, more moving parts |

**Stateless servers**: no user sessions, uploads or caches stored only in one server's memory/disk. Put them in Redis, the DB or S3, so any server can handle any request.

## 3. Load balancers

Spread requests across servers.

- Algorithms: **round robin**, **least connections**, **IP hash** (sticky).
- **Health checks**: stop sending to dead servers.
- **L4** (TCP level, fast) vs **L7** (HTTP level, can route by path/header, e.g. `/api` vs `/static`).
- Examples: Nginx, HAProxy, AWS ALB, Cloudflare.

## 4. Caching layers

```
browser cache -> CDN -> reverse proxy cache -> app cache (Redis) -> DB buffer cache
```

| Layer | Caches | Example |
|---|---|---|
| Browser | static assets, GET responses | `Cache-Control: max-age=31536000, immutable` |
| CDN | images, JS/CSS, public pages, close to users | Cloudflare, CloudFront |
| App (Redis) | DB query results, sessions, computed data | cache-aside with TTL |
| DB | hot pages in memory | automatic |

Strategies: **cache-aside** (app reads/writes cache), **write-through** (write to cache and DB together), **TTL** expiry. Problems: stale data, **cache stampede** (many misses at once on a hot key).

## 5. Database scaling

1. **Indexes + query fixes** (cheapest, biggest win).
2. **Caching** hot reads.
3. **Connection pooling** (PgBouncer).
4. **Read replicas**: primary handles writes, replicas copy it and serve reads. Replicas lag slightly (**eventual consistency**): after a user saves, read from primary for their own data.
5. **Vertical scaling** of the DB box.
6. **Partitioning / sharding**: split data across multiple DBs by a **shard key** (e.g. `userId % 4`). Pick a key that spreads load evenly and keeps related data together. Cross-shard queries and re-sharding are painful, so this comes **last**.

**Replication** = copies of the same data (availability, read scale). **Sharding** = different data on different machines (write scale, size).

## 6. CAP theorem (high level)

In a **distributed** system, when a **network partition** (P) happens, you must choose:

- **Consistency (C)**: every read gets the latest write (or an error).
- **Availability (A)**: every request gets a response (maybe stale).

Partitions will happen, so the real choice is **CP vs AP during failures**.

| CP | AP |
|---|---|
| banking, inventory, payments | social feeds, likes counters, analytics |
| refuse rather than be wrong | show slightly stale data rather than fail |

Bonus: most systems are tunable; e.g. Mongo/Cassandra read/write concerns.

## 7. Design: URL shortener

**Requirements**: shorten a URL, redirect fast, custom aliases, expiry, click analytics. Read-heavy: ~100 redirects per 1 create.

**Estimates** (say them out loud): 1M new links/day ≈ 12 writes/sec; 100M redirects/day ≈ 1,200 reads/sec (peak ~5x). 5 years ≈ 1.8B links × ~500 bytes ≈ 1 TB.

**API**: `POST /links { url } -> { code }`, `GET /:code -> 302`.

**Code generation**: 7 chars base62 = 3.5 trillion combos. Options: random + unique-constraint retry; or a **counter** (ID generator / pre-allocated ranges per server) encoded in base62 (no collisions).

**Architecture**:

```
client -> CDN/LB -> API servers -> Redis (code -> url, hot links) -> Postgres (links)
                        │
                        └─> click event -> queue/Kafka -> worker -> analytics store (batch inserts)
```

**Key points**: 302 for analytics (301 for pure speed/SEO); Redis cache with LRU eviction for hot codes; analytics written **asynchronously**; rate limit creation; block malicious URLs; shard links by code hash if needed; read replicas for stats.

## 8. Design: rate limiter

**Requirements**: limit each user/IP to N requests per window, return 429, work across many servers, low latency.

**Algorithms**:

| Algorithm | How | Pros / cons |
|---|---|---|
| **Fixed window** | counter per key per minute (`rate:ip:10:42`) | simple; burst at window edges (2x) |
| **Sliding window log** | store timestamps, count in last 60s | exact; memory heavy |
| **Sliding window counter** | weighted mix of current + previous window | good accuracy, cheap |
| **Token bucket** | bucket refills at R tokens/sec, each request takes 1 | allows controlled bursts; used by AWS, Stripe |
| **Leaky bucket** | queue drained at fixed rate | smooth output |

**Fixed window in Redis** (shared by all servers):

```js
async function isAllowed(key, limit = 100, windowSec = 60) {
    const bucket = `rate:${key}:${Math.floor(Date.now() / 1000 / windowSec)}`;
    const count = await redis.incr(bucket);              // atomic
    if (count === 1) await redis.expire(bucket, windowSec);
    return count <= limit;
}

app.use(async (req, res, next) => {
    if (await isAllowed(req.user?.id ?? req.ip)) return next();
    res.set("Retry-After", "60").status(429).json({ error: "Too many requests" });
});
```

**Points to mention**: Redis for shared counters (atomic `INCR`, or a Lua script for token bucket); where it lives (API gateway / middleware); keys by user id, API key or IP; return **429 + `Retry-After`** + `RateLimit-*` headers; **fail open** if Redis is down (or fail closed for login); different limits per plan/endpoint.

## 9. How to answer a design question (15 minutes)

1. **Clarify requirements** (2 min): functional (what it does) + non-functional (scale, latency, consistency).
2. **Estimates** (1 min): requests/sec, storage, read/write ratio.
3. **API + data model** (3 min).
4. **High-level diagram** (4 min): client, LB, servers, cache, DB, queue.
5. **Deep dive** (4 min): the interesting part (code generation, cache, hot keys).
6. **Trade-offs and bottlenecks** (1 min): what fails first, how you'd scale it.

Think out loud. Say "trade-off" a lot, and why.

## Interview lines

- "I keep app servers **stateless** so I can scale horizontally behind a load balancer; shared state lives in Redis, the DB or S3."
- "Caching happens at several layers: browser, CDN, Redis, DB. The hard part is **invalidation** and **stampedes**."
- "To scale a DB: indexes, caching, pooling, **read replicas**, and only then **sharding** by a good shard key."
- "**CAP**: during a partition you choose consistency or availability; payments choose C, feeds choose A."
- "A **URL shortener** is read-heavy: base62 codes, Redis in front of the DB, 302 redirects, async analytics."
- "A distributed **rate limiter** uses Redis atomic counters or a token bucket, returns 429 with Retry-After."
