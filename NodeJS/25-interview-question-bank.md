# Day 25: Node.js Interview Question Bank (40 questions)

![Day 25 cheat sheet](sketches/25-interview-question-bank.svg)

How to use: read the question, say your answer **out loud** (30 to 60 seconds), then open the model answer. Write your own one-paragraph version for each one; that's today's task.

## A. Runtime and event loop

**1. What is Node.js?**
<details><summary>Answer</summary>A JavaScript runtime built on V8 and libuv. V8 executes JS; libuv provides the event loop, non-blocking I/O and a thread pool. It's single-threaded for your JS, which makes it efficient for I/O-heavy work like APIs.</details>

**2. If Node is single-threaded, how does it handle many requests at once?**
<details><summary>Answer</summary>Your JS runs on one thread, but I/O is handed off: network I/O uses the OS's async mechanisms (epoll/kqueue/IOCP), and fs/crypto/dns/zlib use libuv's thread pool. When I/O completes, callbacks are queued and the event loop runs them. So one thread coordinates thousands of waiting connections without blocking.</details>

**3. Explain the event loop phases.**
<details><summary>Answer</summary>timers (setTimeout/setInterval), pending callbacks (some system errors), idle/prepare (internal), poll (retrieve and run I/O callbacks, may wait here), check (setImmediate), close callbacks. Between each callback, Node drains process.nextTick then promise microtasks.</details>

**4. process.nextTick vs setImmediate vs setTimeout(0)?**
<details><summary>Answer</summary>nextTick runs right after the current operation, before promises and before the loop continues. setImmediate runs in the check phase after poll. setTimeout(0) runs in the timers phase (min ~1ms). Inside an I/O callback, setImmediate always runs before setTimeout(0); in the main module their order isn't guaranteed.</details>

**5. What is nextTick starvation?**
<details><summary>Answer</summary>Recursively scheduling process.nextTick (or microtasks) means the queue never empties, so the event loop never reaches timers or I/O. The app looks frozen. Use setImmediate for deferring work in loops.</details>

**6. What blocks the event loop and how do you detect/fix it?**
<details><summary>Answer</summary>CPU-heavy JS (big loops, huge JSON.parse, sorting), sync APIs (readFileSync, pbkdf2Sync), catastrophic regexes. Detect with event-loop lag metrics (perf_hooks.monitorEventLoopDelay), clinic.js, or slow p99 latency. Fix by making it async, chunking with setImmediate, worker_threads, or moving it to another service/queue.</details>

**7. What uses the libuv thread pool?**
<details><summary>Answer</summary>Most fs operations, crypto (pbkdf2, scrypt, randomBytes async), zlib, dns.lookup. Default size 4, configurable with UV_THREADPOOL_SIZE. Network sockets don't use it.</details>

**8. Cluster vs worker_threads?**
<details><summary>Answer</summary>cluster forks multiple processes (separate memory, own event loop) sharing a port to use all CPU cores for handling more requests. worker_threads are threads in one process with their own V8 isolates, communicating via messages and optionally sharing memory; used for CPU-heavy tasks. In containers we usually scale with more containers instead of cluster.</details>

## B. Modules and npm

**9. CommonJS vs ES modules?**
<details><summary>Answer</summary>CJS: require/module.exports, synchronous, dynamic, wrapped in a function giving __dirname etc. ESM: import/export, static (analysable, tree-shakable), async loading, top-level await, strict mode, live bindings, uses import.meta. Node picks by extension (.mjs/.cjs) or package.json "type".</details>

**10. exports vs module.exports?**
<details><summary>Answer</summary>exports is a shortcut variable pointing to module.exports. require returns module.exports. Adding properties to exports works; reassigning exports breaks the link and exports nothing.</details>

**11. How does the require cache work?**
<details><summary>Answer</summary>After a module loads once, its module.exports is cached by resolved filename. Later requires return the same object, so modules behave like singletons. Can be cleared via delete require.cache[path] (rarely a good idea).</details>

**12. What happens with circular dependencies?**
<details><summary>Answer</summary>Node returns the partially-filled exports of the module still loading, so some properties are undefined at that time. Fix by restructuring: move shared code to a third module, or require lazily inside functions.</details>

**13. dependencies vs devDependencies; ^ vs ~; package-lock?**
<details><summary>Answer</summary>dependencies are needed at runtime; devDependencies only for development/tests/builds. ^ allows minor+patch, ~ only patch. The lockfile pins the exact tree for reproducible installs; npm ci installs strictly from it.</details>

## C. Streams, buffers, files

**14. What are streams and why use them?**
<details><summary>Answer</summary>Abstractions for processing data in chunks: Readable, Writable, Duplex, Transform. They keep memory constant for huge data and let processing start before all data arrives. HTTP req/res, file streams, sockets and zlib are all streams.</details>

**15. What is backpressure?**
<details><summary>Answer</summary>When a writable can't keep up, write() returns false once its buffer passes highWaterMark; the producer should pause until 'drain'. pipe and pipeline handle it automatically. Ignoring it leads to unbounded memory growth.</details>

**16. pipe vs pipeline?**
<details><summary>Answer</summary>pipeline forwards errors from any stream to one callback/promise and destroys all streams on failure; pipe doesn't, which can leak file descriptors and miss errors.</details>

**17. What's a Buffer?**
<details><summary>Answer</summary>A fixed-length chunk of raw binary memory allocated outside the V8 heap, used for files, network data and encodings (utf8, base64, hex). Its length is in bytes.</details>

## D. Memory and errors

**18. Common memory leaks in Node?**
<details><summary>Answer</summary>Growing global caches/maps without eviction, event listeners added per request and never removed, closures holding big objects, timers/intervals never cleared, unbounded arrays of pending promises, storing sessions in memory. Detect with heap snapshots (Chrome DevTools, --inspect), process.memoryUsage trends, clinic heapprofiler. Fix with LRU caches/TTLs, removing listeners, WeakMap/WeakRef.</details>

**19. How do you handle errors in Node?**
<details><summary>Answer</summary>try/catch with async/await, .catch on promises, error-first callbacks, 'error' event listeners on emitters/streams. In Express, a central error middleware with custom error classes. Distinguish operational errors (expected, respond properly) from programmer errors (bugs: log and often restart).</details>

**20. unhandledRejection and uncaughtException?**
<details><summary>Answer</summary>Process-level events for errors nobody caught. Since Node 15 an unhandled rejection crashes the process by default. Use them only to log and shut down gracefully; the process state may be corrupted, so let a process manager restart it.</details>

**21. Graceful shutdown?**
<details><summary>Answer</summary>On SIGTERM/SIGINT: stop accepting connections (server.close), let in-flight requests finish, close DB/Redis/queue connections, flush logs, exit; force exit after a timeout. Readiness checks should fail during shutdown so the LB drains traffic.</details>

## E. Express and APIs

**22. What is middleware?**
<details><summary>Answer</summary>Functions (req, res, next) executed in order for each request. They can modify req/res, end the response, call next(), or next(err) to jump to error handlers (4-arg functions). Used for parsing, auth, logging, validation, rate limiting.</details>

**23. How do you handle async errors in Express?**
<details><summary>Answer</summary>Express 5 forwards rejected promises from handlers to the error middleware automatically. In Express 4, wrap handlers (asyncHandler) or try/catch + next(err).</details>

**24. How do you structure an Express app?**
<details><summary>Answer</summary>Routes -> controllers -> services -> repositories/models, plus middleware, config, utils. Controllers handle HTTP only, services hold business logic, repositories handle data. app.js separate from server.js for testing. Feature folders for larger apps.</details>

**25. REST best practices?**
<details><summary>Answer</summary>Plural noun resources, HTTP methods as verbs, correct status codes, pagination/filter/sort via query params, versioning, consistent error format, validation, idempotent PUT/DELETE, statelessness.</details>

**26. PUT vs PATCH; idempotency?**
<details><summary>Answer</summary>PUT replaces the whole resource and is idempotent; PATCH partially updates and isn't guaranteed idempotent. Idempotent means repeating the request leaves the same server state; matters for safe retries. POST can be made safe with idempotency keys.</details>

**27. How do you validate input?**
<details><summary>Answer</summary>Schema validation at the edge (Zod/Joi) for body, query and params; reject with 400 and field-level messages; strip unknown fields to prevent mass assignment; coerce query strings.</details>

## F. Auth and security

**28. JWT vs sessions?**
<details><summary>Answer</summary>Sessions store state server-side (Redis) and send an id cookie: easy revocation, needs a shared store. JWTs are signed, self-contained, verified without a lookup: scales easily, but hard to revoke, so use short-lived access tokens plus server-tracked refresh tokens.</details>

**29. How do you store passwords?**
<details><summary>Answer</summary>Never plain or fast hashes. Use bcrypt/argon2/scrypt: salted, slow, with a tunable cost factor. Compare with the library's compare function.</details>

**30. Where should tokens be stored on the client?**
<details><summary>Answer</summary>Refresh token in an httpOnly, Secure, SameSite cookie; access token in memory. localStorage is readable by any XSS. Cookies need CSRF protection (SameSite, tokens).</details>

**31. Common API vulnerabilities and fixes?**
<details><summary>Answer</summary>BOLA (check ownership), injection (parameterized queries, type validation), XSS (escape, CSP), CSRF (SameSite), broken auth (rate limits, strong hashing), mass assignment (whitelist fields), misconfigured CORS, leaking stack traces, missing rate limits, vulnerable dependencies (npm audit), secrets in code.</details>

**32. How does CORS work?**
<details><summary>Answer</summary>Browsers block reading cross-origin responses unless the server returns Access-Control-Allow-Origin (and related headers). Non-simple requests trigger an OPTIONS preflight. It's a browser protection, not server security. Use an allowlist; never * with credentials.</details>

## G. Databases and performance

**33. SQL vs NoSQL?**
<details><summary>Answer</summary>SQL: fixed schema, relations, JOINs, strong ACID transactions: great for relational/business data. NoSQL (Mongo): flexible documents, embedding, easy horizontal sharding: good for varied shapes and high write scale. Default to Postgres unless there's a specific reason.</details>

**34. What is the N+1 problem?**
<details><summary>Answer</summary>Fetching a list with one query and then one query per item. Fix with JOINs/include/populate, batching with IN (...), or DataLoader.</details>

**35. How do indexes work and what's the cost?**
<details><summary>Answer</summary>A sorted data structure (B-tree) that lets the DB find rows without scanning everything. Speeds reads on filtered/sorted columns; costs write speed and storage. Compound index column order matters.</details>

**36. How do you improve API performance?**
<details><summary>Answer</summary>Measure first (APM, logs, EXPLAIN). Then: indexes and better queries, avoid N+1, caching (Redis, HTTP caching), pagination, compression, parallelise independent I/O with Promise.all, connection pooling, move slow work to queues, horizontal scaling.</details>

**37. How do you cache, and how do you invalidate?**
<details><summary>Answer</summary>Cache-aside with Redis: read cache, on miss read DB and set with TTL; on write delete or update the key. TTL bounds staleness. Watch for stampedes (many misses at once): use locks or stale-while-revalidate.</details>

## H. Scaling and architecture

**38. How do you scale a Node application?**
<details><summary>Answer</summary>Vertically (bigger machine) and horizontally (more instances behind a load balancer, cluster/PM2 or containers). Keep servers stateless: sessions, cache, rate limits, socket rooms in Redis. Scale the DB with indexes, read replicas, caching, then sharding. Move background work to queues.</details>

**39. When would you NOT use Node?**
<details><summary>Answer</summary>CPU-bound work like video encoding, heavy ML or scientific computing, where Go, Rust, Java or Python with native libs fit better. Node can still orchestrate and offload to workers or other services.</details>

**40. Monolith vs microservices?**
<details><summary>Answer</summary>Start with a well-structured monolith (modular, layered): simpler deploys, debugging and transactions. Split into services when teams or scaling needs genuinely require it; microservices add network failures, distributed data, observability and deployment complexity.</details>

## Rapid-fire round (20 in 30 minutes)

Cover the answers, set a 30-minute timer, answer questions 1, 3, 4, 7, 9, 10, 14, 15, 18, 20, 21, 22, 26, 28, 29, 31, 33, 34, 37, 38. Score yourself: clear and correct = 1, partial = 0.5. Re-study anything under 0.5.
