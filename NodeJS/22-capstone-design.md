# Day 22: Capstone Design

![Day 22 cheat sheet](sketches/22-capstone-design.svg)

The capstone is the project you put on your resume and **defend line by line** in interviews. Today is design + setup; Day 23 is the build.

## 1. Pick one

| Project | Shows off | Interesting parts |
|---|---|---|
| **URL shortener with analytics** | performance, caching, system design | short-code generation, redirects, Redis cache, click stats (aggregation), rate limiting |
| **Mini e-commerce backend** | data modelling, transactions | products, cart, orders, stock decrement in a **transaction**, payments (Stripe test mode / webhook), roles |
| **Job board** | auth, roles, search, files | employer vs candidate roles, applications, resume upload (S3), full-text search, email notifications (queue) |

Pick the one you can **explain the trade-offs** for. A small project done properly beats a big unfinished one.

## 2. Write the README first

Before code, write what you're building. Interviewers love "I designed it before building".

```markdown
# Snip: URL shortener with analytics

## Features
- Sign up / log in (JWT access + refresh cookie)
- Create short links (custom alias optional, expiry optional)
- Redirect /:code -> original URL (302), cached in Redis
- Click analytics: total clicks, clicks per day, top referrers, top countries
- Rate limit: 100 links/day per user, 1000 redirects/min per IP

## Tech
Node 22, Express 5, PostgreSQL + Prisma, Redis, Zod, Jest + Supertest, Docker, GitHub Actions, Render

## API
(see below)

## Running locally
docker compose up -d && npm ci && npx prisma migrate dev && npm run dev
```

## 3. Data model (URL shortener example)

```prisma
model User {
  id        Int      @id @default(autoincrement())
  email     String   @unique
  password  String
  role      Role     @default(USER)
  links     Link[]
  createdAt DateTime @default(now())
}

model Link {
  id        Int       @id @default(autoincrement())
  code      String    @unique          // "aZ3k9Q"
  url       String
  userId    Int
  user      User      @relation(fields: [userId], references: [id], onDelete: Cascade)
  expiresAt DateTime?
  clicks    Click[]
  createdAt DateTime  @default(now())

  @@index([userId, createdAt])
}

model Click {
  id        BigInt   @id @default(autoincrement())
  linkId    Int
  link      Link     @relation(fields: [linkId], references: [id], onDelete: Cascade)
  referrer  String?
  country   String?
  userAgent String?
  createdAt DateTime @default(now())

  @@index([linkId, createdAt])
}

enum Role { USER ADMIN }
```

Why `Click` is its own table: **unbounded** (millions of rows), queried with aggregations.

## 4. Endpoints

```
POST   /api/v1/auth/signup
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
POST   /api/v1/auth/logout
GET    /api/v1/me

POST   /api/v1/links                   { url, alias?, expiresAt? }       201 | 400 | 409 alias taken
GET    /api/v1/links?page=&limit=      my links                          200 { data, meta }
GET    /api/v1/links/:id               one of mine                       200 | 403 | 404
DELETE /api/v1/links/:id                                                 204 | 403 | 404
GET    /api/v1/links/:id/stats?from=&to=   clicks per day, referrers     200

GET    /:code                          302 redirect | 404 | 410 expired
GET    /health
```

## 5. Key design decisions (prepare to defend these)

**Short code generation**

| Option | Pros | Cons |
|---|---|---|
| random 7 chars base62 (`nanoid`) | simple, unguessable | tiny collision chance -> retry on unique violation |
| base62(auto-increment id) | no collisions, short | guessable / reveals volume |
| hash of URL (first 7 chars) | same URL = same code | collisions to handle, can't have 2 codes per URL |

62^7 = 3.5 trillion codes, so collisions are rare; the DB **unique constraint** + retry handles them.

**Redirect path must be fast**: `GET /:code` checks **Redis** first (`code -> url`), falls back to Postgres, caches the result. Click logging must **not slow the redirect**: write it asynchronously (fire-and-forget into a queue or a batch insert).

**301 vs 302**: 301 (permanent) gets cached by browsers, so you **lose analytics** on repeat clicks. Use **302**.

## 6. Repo setup (end of Day 22)

```
snip/
  .github/workflows/ci.yml     from Day 20
  prisma/schema.prisma
  src/
    config/env.js              validated env (Day 17)
    modules/auth/ links/ redirect/ stats/
    middleware/ auth.js requireRole.js validate.js errorHandler.js
    utils/ AppError.js logger.js
    app.js
    server.js                  graceful shutdown (Day 20)
  tests/
  Dockerfile  .dockerignore  docker-compose.yml
  .env.example  .nvmrc  README.md
```

Checklist for today:

- [ ] README with features, model, endpoints
- [ ] Prisma schema + first migration
- [ ] Route files with stub handlers returning 501
- [ ] Docker + docker-compose run the app and DB
- [ ] CI passes with one placeholder test

## 7. Defence questions to prepare

- Why Postgres and not Mongo for this?
- How do you generate codes and handle collisions?
- What happens if Redis goes down? (fall back to DB; cache is an optimisation, not the source of truth)
- How would you handle 10,000 redirects per second? (Redis, horizontal scaling, async click writes, CDN)
- How do you stop people shortening malware links? (URL validation, blocklist, rate limits)
- Why 302 not 301?

## Interview lines

- "I designed the data model and API **before** writing code, and documented them in the README."
- "Clicks are a separate table because they're **unbounded** and aggregated; links are cached in Redis because the redirect is the hot path."
- "I use **302 redirects** so every click reaches the server for analytics."
