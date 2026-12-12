# Day 23: Capstone Build

![Day 23 cheat sheet](sketches/23-capstone-build.svg)

Build order matters: get a **thin vertical slice** working end to end, then widen it.

## 1. Build order

1. **Auth** (copy and adapt from Days 15-16): signup, login, refresh, logout, `/me`.
2. **Core create + read** (e.g. create link, list my links).
3. **The hot path** (redirect `/:code` with Redis cache).
4. **Validation + errors** on every route (Zod, AppError).
5. **Tests**: auth, core routes, failing paths.
6. **Analytics / extra features**.
7. **Deploy** (Day 20 pipeline), then connect the frontend.
8. **README + API docs**.

Commit after each step with clear messages. Interviewers do look at commit history.

## 2. Core code (URL shortener example)

```js
// modules/links/link.service.js
const { customAlphabet } = require("nanoid");
const prisma = require("../../db");
const redis = require("../../redis");
const AppError = require("../../utils/AppError");

const makeCode = customAlphabet("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ", 7);

exports.create = async (userId, { url, alias, expiresAt }) => {
    for (let attempt = 0; attempt < 3; attempt++) {
        try {
            return await prisma.link.create({
                data: { code: alias ?? makeCode(), url, userId, expiresAt },
            });
        } catch (err) {
            if (err.code !== "P2002") throw err;                   // P2002 = unique violation
            if (alias) throw new AppError(409, "Alias already taken");
        }
    }
    throw new AppError(500, "Could not generate a unique code");
};

exports.resolve = async (code) => {
    const cached = await redis.get(`link:${code}`);
    if (cached) return JSON.parse(cached);

    const link = await prisma.link.findUnique({ where: { code }, select: { id: true, url: true, expiresAt: true } });
    if (!link) throw new AppError(404, "Link not found");
    await redis.set(`link:${code}`, JSON.stringify(link), { EX: 3600 });
    return link;
};
```

```js
// modules/redirect/redirect.routes.js
router.get("/:code", async (req, res) => {
    const link = await linkService.resolve(req.params.code);
    if (link.expiresAt && new Date(link.expiresAt) < new Date()) {
        throw new AppError(410, "Link expired");
    }
    // don't make the user wait for analytics
    clickQueue.add({ linkId: link.id, referrer: req.get("referer"), ua: req.get("user-agent") })
        .catch((err) => logger.error({ err }, "click log failed"));
    res.redirect(302, link.url);
});
```

```js
// modules/stats/stats.service.js: clicks per day for one link
exports.clicksPerDay = (linkId, from, to) => prisma.$queryRaw`
    SELECT date_trunc('day', "createdAt") AS day, COUNT(*)::int AS clicks
    FROM "Click"
    WHERE "linkId" = ${linkId} AND "createdAt" BETWEEN ${from} AND ${to}
    GROUP BY day
    ORDER BY day`;
```

(Tagged template `$queryRaw` = parameterized, safe from SQL injection.)

## 3. Tests to have before calling it done

- signup: 201, duplicate email 409, bad body 400
- login: 200 with token, wrong password 401
- create link: 201, invalid URL 400, alias taken 409, no token 401
- list links: only **my** links, paginated
- delete someone else's link: **403/404**
- redirect: 302 with `Location`, unknown code 404, expired 410
- one unit test for code generation / collision retry (mock prisma to throw P2002 once)

## 4. API docs

Options: a clear **README table**, a **Postman/Bruno collection** in the repo, or **OpenAPI** (Swagger UI) generated from Zod schemas (`zod-to-openapi`). Include example requests and responses, and the error format.

## 5. Connecting a frontend

- Set `CORS_ORIGINS` to the frontend URL; `credentials: true` for the refresh cookie.
- Frontend keeps the access token **in memory**, calls `/auth/refresh` on load and on 401, then retries the request once.
- `fetch(url, { credentials: "include" })` so the cookie is sent.
- Cookie with `SameSite=None; Secure` if frontend and API are on **different sites** (e.g. vercel.app and onrender.com).

## 6. README checklist (what recruiters see)

- [ ] One-line description + **live URL** + demo credentials
- [ ] Architecture diagram (even a simple box diagram)
- [ ] Tech stack and **why** (one line each)
- [ ] Endpoints table
- [ ] How to run locally (3 commands)
- [ ] Tests: how to run, coverage badge
- [ ] Design decisions and trade-offs (codes, caching, 302)
- [ ] What you'd do next (queues, sharding, metrics)

## 7. Project deep-dive questions (Day 23 assessment)

1. Walk me through what happens when someone opens a short link.
2. Why Postgres? Would Mongo work?
3. How do you handle code collisions?
4. What happens if Redis is down?
5. How do you keep the redirect fast while recording clicks?
6. How do you secure the API? (auth, ownership, rate limit, validation, helmet)
7. How did you test it? What's not tested?
8. How is it deployed? What happens on a new deploy?
9. How would you scale it to 100x traffic?
10. What was the hardest bug and how did you find it?

Write your answers in the README's "Design decisions" section; it doubles as interview prep.

## Interview lines

- "I built it as a thin vertical slice first: auth, create, redirect, then analytics."
- "The redirect is the hot path: Redis cache-aside, click logging done asynchronously, 302 status."
- "Unique-code collisions are handled by the DB unique constraint plus a retry."
- "It's deployed with Docker on Render, CI runs tests on every push, and the README documents the design decisions."
