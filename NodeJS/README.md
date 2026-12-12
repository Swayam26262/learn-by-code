# Node.js: Revision Notes (28 days)

One file per day, read them in order. Every day has:

- a **hand-drawn cheat sheet** at the top (quick "get to go" revision, also in [sketches/](sketches/))
- **simple explanations** with small runnable examples
- **interview lines** at the bottom to say out loud

Review days (7, 14, 21) have a practice test with hidden answers.

## Week 1: Node core (no frameworks)

| Day | Notes | Cheat sheet | One-line idea |
|-----|-------|-------------|---------------|
| 01 | [What Node is + npm](01-what-is-node-and-npm.md) | [sheet](sketches/01-what-is-node-and-npm.svg) | Node = V8 + libuv; one thread, great at I/O; npm installs packages and runs scripts |
| 02 | [Modules (CommonJS + ESM)](02-modules.md) | [sheet](sketches/02-modules.svg) | A file is a private module; require/module.exports vs import/export |
| 03 | [Event loop, nextTick, threads](03-event-loop-and-threads.md) | [sheet](sketches/03-event-loop-and-threads.svg) | timers > pending > poll > check > close; nextTick before promises |
| 04 | [fs, path, os, EventEmitter](04-fs-path-os-events.md) | [sheet](sketches/04-fs-path-os-events.svg) | Sync fs blocks; error-first callbacks; emit is synchronous |
| 05 | [Buffers + streams](05-buffers-and-streams.md) | [sheet](sketches/05-buffers-and-streams.svg) | Chunks keep memory flat; backpressure; use pipeline |
| 06 | [http module](06-http-module.md) | [sheet](sketches/06-http-module.svg) | req is Readable, res is Writable; status codes; CORS |
| 07 | [Week 1 review + test](07-week-1-review.md) | [sheet](sketches/07-week-1-review.svg) | 15 questions, an output puzzle, a streams task |

## Week 2: Express, REST, databases

| Day | Notes | Cheat sheet | One-line idea |
|-----|-------|-------------|---------------|
| 08 | [Express 5 basics](08-express-basics.md) | [sheet](sketches/08-express-basics.svg) | params vs query vs body; routes > controllers > services |
| 09 | [Middleware](09-middleware.md) | [sheet](sketches/09-middleware.svg) | (req, res, next) chain; order matters; 4-arg error handler |
| 10 | [REST, Zod, errors](10-rest-validation-errors.md) | [sheet](sketches/10-rest-validation-errors.svg) | Nouns + methods; validate everything; one error format |
| 11 | [MongoDB + Mongoose](11-mongodb-mongoose.md) | [sheet](sketches/11-mongodb-mongoose.svg) | Embed vs reference; populate; lean; aggregation |
| 12 | [SQL + Postgres + Prisma](12-sql-postgres-prisma.md) | [sheet](sketches/12-sql-postgres-prisma.svg) | JOINs, transactions, migrations, N+1 |
| 13 | [Layers, DI, patterns](13-layering-and-di.md) | [sheet](sketches/13-layering-and-di.svg) | Pass dependencies in; ownership checks; Task Manager API |
| 14 | [Week 2 review + test](14-week-2-review.md) | [sheet](sketches/14-week-2-review.svg) | 15 questions, endpoint design, a query task |

## Week 3: Auth, security, testing, deployment

| Day | Notes | Cheat sheet | One-line idea |
|-----|-------|-------------|---------------|
| 15 | [Auth: bcrypt + JWT](15-auth-bcrypt-jwt.md) | [sheet](sketches/15-auth-bcrypt-jwt.svg) | Salted slow hashes; JWT is readable but signed |
| 16 | [Roles, refresh tokens, OAuth](16-rbac-refresh-oauth.md) | [sheet](sketches/16-rbac-refresh-oauth.svg) | RBAC + ownership; rotation; sessions vs JWT; OAuth code + PKCE |
| 17 | [API security basics](17-security-basics.md) | [sheet](sketches/17-security-basics.svg) | BOLA, injection, XSS, CSRF, rate limits, validated config |
| 18 | [Testing](18-testing.md) | [sheet](sketches/18-testing.svg) | Unit, Supertest integration, mocking, node:test |
| 19 | [Async patterns + performance](19-async-patterns-performance.md) | [sheet](sketches/19-async-patterns-performance.svg) | all/allSettled/race/any; limits; retries; Redis; cluster |
| 20 | [Deployment](20-deployment.md) | [sheet](sketches/20-deployment.svg) | Docker, CI, health checks, graceful SIGTERM |
| 21 | [Week 3 review + test](21-week-3-review.md) | [sheet](sketches/21-week-3-review.svg) | 15 questions, security review, testing task |

## Week 4: Capstone and interview prep

| Day | Notes | Cheat sheet | One-line idea |
|-----|-------|-------------|---------------|
| 22 | [Capstone design](22-capstone-design.md) | [sheet](sketches/22-capstone-design.svg) | README, data model and endpoints before code |
| 23 | [Capstone build](23-capstone-build.md) | [sheet](sketches/23-capstone-build.svg) | Thin vertical slice, tests, deploy, docs |
| 24 | [Real-time, queues, cron, GraphQL](24-realtime-queues-cron-graphql.md) | [sheet](sketches/24-realtime-queues-cron-graphql.svg) | SSE vs WebSockets; BullMQ jobs; cron once; GraphQL trade-offs |
| 25 | [Interview question bank](25-interview-question-bank.md) | [sheet](sketches/25-interview-question-bank.svg) | 40 questions with model answers |
| 26 | [System design basics](26-system-design-basics.md) | [sheet](sketches/26-system-design-basics.svg) | Stateless scaling, caching, replicas, CAP, shortener, rate limiter |
| 27 | [Mock round 1: technical](27-mock-round-1-technical.md) | [sheet](sketches/27-mock-round-1-technical.svg) | Theory, output puzzles, live-coded endpoint with tests |
| 28 | [Mock round 2: full loop](28-mock-round-2-full-loop.md) | [sheet](sketches/28-mock-round-2-full-loop.svg) | Project pitch, design, STAR stories, gap review |

## Running the examples

Day 2 has runnable files (from the repo root):

```
node NodeJS/examples/02-modules/cjs/app.js
node NodeJS/examples/02-modules/esm/app.mjs
node NodeJS/examples/02-modules/live-binding/main.cjs
node NodeJS/examples/02-modules/live-binding/main.mjs
node NodeJS/examples/02-modules/circular/a.js
node NodeJS/examples/02-modules/practice/app.js
node NodeJS/examples/02-modules/practice/app.mjs
```

Other days keep their examples inline; copy a block into a `.js` file and run it with `node`. Days 8+ need packages (`npm i express zod ...`), and the database days need Postgres, MongoDB or Redis running (Docker commands are in each day).

## Cheat sheets

The sheets are SVGs drawn by [sketches/make_sketches.py](sketches/make_sketches.py) from [sketches/specs.py](sketches/specs.py), with the Kalam handwriting font embedded so they look the same everywhere. To change one, edit its entry in `specs.py` and run:

```
python3 NodeJS/sketches/make_sketches.py
```
