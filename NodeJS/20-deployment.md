# Day 20: Deployment (Docker, CI, Health Checks, Graceful Shutdown)

![Day 20 cheat sheet](sketches/20-deployment.svg)

Goal: the Task Manager API running at a **public URL**, with tests running on every push.

## 1. The pipeline

```
git push -> GitHub Actions: install, lint, test -> (tests pass) -> Render/Railway builds Docker image -> deploys -> health check passes -> traffic switches
```

## 2. Dockerfile

```dockerfile
# Dockerfile
FROM node:22-alpine AS base
WORKDIR /app
ENV NODE_ENV=production

# 1. copy only package files first -> this layer is cached until dependencies change
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# 2. then copy the source (changes often, doesn't bust the npm layer)
COPY . .

# 3. don't run as root
USER node

EXPOSE 3000
CMD ["node", "src/server.js"]
```

Why each line matters:

- **Small base image** (`alpine` or `slim`): smaller, faster, fewer vulnerabilities. Pin the major version.
- **Copy package files before source**: Docker caches layers, so `npm ci` only re-runs when dependencies change. Builds go from minutes to seconds.
- **`npm ci --omit=dev`**: exact lockfile install, no devDependencies in production.
- **`USER node`**: if someone breaks in, they aren't root.
- **`CMD ["node", ...]`** not `npm start`: node becomes PID 1 and **receives SIGTERM directly** (npm doesn't always forward signals).

Multi-stage build (when you have a build step, e.g. TypeScript or Prisma generate):

```dockerfile
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build          # e.g. tsc -> dist/

FROM node:22-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY package*.json ./
RUN npm ci --omit=dev
COPY --from=build /app/dist ./dist
USER node
CMD ["node", "dist/server.js"]
```

The final image has no compilers, no devDependencies, no source TS.

```
# .dockerignore  (like .gitignore, for the build context)
node_modules
npm-debug.log
.env
.env.*
.git
coverage
tests
Dockerfile
*.md
```

Without `.dockerignore`, your local `node_modules` (wrong OS binaries) and **`.env` secrets** get copied into the image.

```
docker build -t task-manager .
docker run -p 3000:3000 --env-file .env task-manager
```

### docker-compose for local dev (API + DB + Redis)

```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports: ["3000:3000"]
    env_file: .env
    depends_on: [db, redis]
  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: tasks
    ports: ["5432:5432"]
    volumes: [pgdata:/var/lib/postgresql/data]
  redis:
    image: redis:7
volumes:
  pgdata:
```

```
docker compose up -d
```

## 3. Environment per stage

| | development | test | production |
|---|---|---|---|
| DB | local Docker | separate test DB | managed DB (Neon, Atlas, RDS) |
| Logs | pretty, debug | quiet | JSON, info |
| Errors | full details | full | generic message |
| Secrets | `.env` file | `.env.test` / CI secrets | platform env vars / secret manager |

Same code, different config (validated in `config/env.js`, Day 17). This is the **12-factor app** idea: config in the environment, not in code.

## 4. Health-check route

```js
app.get("/health", (req, res) => res.json({ status: "ok", uptime: process.uptime() })); // liveness

app.get("/ready", async (req, res) => {                                               // readiness
    try {
        await prisma.$queryRaw`SELECT 1`;
        await redis.ping();
        res.json({ status: "ready" });
    } catch {
        res.status(503).json({ status: "not ready" });
    }
});
```

- **Liveness**: is the process alive? If it fails, the platform **restarts** it.
- **Readiness**: can it serve traffic (DB connected)? If it fails, the platform **stops sending traffic** but doesn't kill it.
- Render/Railway/Kubernetes/load balancers call these. Keep them fast and unauthenticated (don't leak details).

## 5. Graceful shutdown on SIGTERM

When you deploy, scale down or restart, the platform sends **SIGTERM** ("please stop"), waits a grace period (often 10-30s), then **SIGKILL** (forced, can't be caught).

Without handling it: in-flight requests get cut, DB transactions are left half done, connections leak.

```js
// server.js
const app = require("./app");
const config = require("./config/env");
const prisma = require("./db");

const server = app.listen(config.PORT, () => console.log(`listening on ${config.PORT}`));

let shuttingDown = false;

async function shutdown(signal) {
    if (shuttingDown) return;
    shuttingDown = true;
    console.log(`${signal} received, shutting down gracefully`);

    // force exit if it takes too long
    setTimeout(() => {
        console.error("forced shutdown");
        process.exit(1);
    }, 10_000).unref();

    // 1. stop accepting new connections, wait for in-flight requests to finish
    server.close(async (err) => {
        // 2. close DB / Redis / queues
        await prisma.$disconnect();
        // await redis.quit();
        console.log("closed cleanly");
        process.exit(err ? 1 : 0);
    });
    server.closeIdleConnections(); // drop idle keep-alive sockets now (Node 18.2+)
}

process.on("SIGTERM", () => shutdown("SIGTERM")); // platform stop
process.on("SIGINT", () => shutdown("SIGINT"));   // Ctrl+C

// last-resort safety nets: log, then exit (state may be corrupted)
process.on("unhandledRejection", (reason) => {
    console.error("unhandledRejection", reason);
    shutdown("unhandledRejection");
});
process.on("uncaughtException", (err) => {
    console.error("uncaughtException", err);
    process.exit(1);
});
```

Order: **stop accepting** -> **finish in-flight** -> **close resources** -> **exit**. The `/ready` route can return 503 once `shuttingDown` is true so the load balancer drains you first.

## 6. GitHub Actions: tests on every push

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:17
        env:
          POSTGRES_PASSWORD: pass
          POSTGRES_DB: tasks_test
        ports: ["5432:5432"]
        options: >-
          --health-cmd pg_isready --health-interval 5s --health-timeout 5s --health-retries 5

    env:
      NODE_ENV: test
      DATABASE_URL: postgres://postgres:pass@localhost:5432/tasks_test
      JWT_SECRET: test-secret-that-is-at-least-32-characters

    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version-file: .nvmrc
          cache: npm
      - run: npm ci
      - run: npx prisma migrate deploy
      - run: npm run lint --if-present
      - run: npm test -- --coverage
```

- Runs on every push to `main` and every PR. Turn on **branch protection** so PRs can't merge when CI is red.
- Real secrets go in **Settings -> Secrets and variables -> Actions**, used as `${{ secrets.NAME }}`.

## 7. Deploy to Render or Railway

**Render** (similar on Railway):

1. Push the repo to GitHub.
2. New **Web Service** -> connect the repo -> it detects the Dockerfile (or set build `npm ci`, start `node src/server.js`).
3. Add a managed **Postgres** (or use Neon / MongoDB Atlas) and copy its URL.
4. Set environment variables: `DATABASE_URL`, `JWT_SECRET`, `NODE_ENV=production`, `CORS_ORIGINS`.
5. Set the **health check path** to `/health`.
6. Run migrations on deploy: a pre-deploy command `npx prisma migrate deploy`.
7. Enable **auto-deploy** on push to `main` (or only after CI passes).

The platform sets **`PORT`**; your app must listen on `process.env.PORT`, and on `0.0.0.0` (the default in Node) not only `localhost`.

## 8. Reading logs

- Platform dashboard -> **Logs** tab (live tail), or CLI: `railway logs`, `render logs`.
- JSON logs (pino) let you filter: `level >= 50` (errors), or by `reqId`.
- When something breaks: find the **request id** from the error response, search logs for it, read the stack.
- Common deploy failures: app listening on a hard-coded port, missing env var (your config validation shows which), migrations not run, `devDependency` needed at runtime, wrong Node version.

## Interview lines (2-minute pipeline explanation)

"When I push to main, **GitHub Actions** installs with `npm ci`, spins up a Postgres service, runs migrations, lint and tests with coverage. If it's green, **Render** builds my **Dockerfile**: a small Node Alpine image, dependencies installed in a cached layer, dev deps omitted, running as a non-root user. Before the new version gets traffic, it runs `prisma migrate deploy` and checks **`/health`**. Config comes from **environment variables** validated at startup. On deploy the old instance gets **SIGTERM**; my server stops accepting connections, finishes in-flight requests, closes the DB pool and exits, so no request is dropped. Logs are structured JSON from pino with request IDs, so I can trace any error."

- "**SIGTERM** is a polite stop signal; I handle it with `server.close()`, close DB connections, then exit, with a forced timeout. **SIGKILL** can't be caught."
- "**Liveness** = restart me if I'm dead; **readiness** = don't send me traffic yet."
- "I copy `package.json` before the source in the Dockerfile so dependency layers are cached, and use `.dockerignore` to keep `node_modules` and `.env` out."
