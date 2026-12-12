# Day 21: Week 3 Review (Days 15 to 20)

![Day 21 cheat sheet](sketches/21-week-3-review.svg)

## Summary in 12 lines

1. **bcrypt/argon2** for passwords: salted + slow (cost factor). Never plain or SHA-256.
2. **JWT** = header.payload.signature (base64url). Payload is readable; signature prevents tampering. Verify with pinned algorithms.
3. **Short access token** (15 min) + **refresh token** stored hashed on the server (revocable).
4. localStorage = XSS risk; **httpOnly + Secure + SameSite** cookie = safe from JS, needs CSRF thought.
5. **RBAC** with `requireRole`, plus **ownership checks** (BOLA). 401 = who are you, 403 = not allowed.
6. **Refresh rotation** + reuse detection revokes the token family. Sessions = easy revoke; JWT = stateless.
7. Password reset: random, hashed, single-use, short-lived token; same response for unknown emails. OAuth = auth code + PKCE; OIDC id_token = identity.
8. Security: parameterized queries, Zod types (no `$ne` objects), helmet, allowlist CORS, rate limits, validated env config, `npm audit`.
9. Testing: unit (fast, faked deps), integration (**Supertest** + test DB), E2E. Test failing paths. `node:test` built in.
10. Async: `all` fails fast, `allSettled` never rejects, `race` first settled, `any` first success. Limit concurrency. Retry with backoff + jitter. `AbortSignal.timeout`.
11. Perf: Redis cache-aside + TTL + invalidate; multer limits; pino JSON logs; cluster/PM2 = cores, workers = CPU tasks.
12. Deploy: Dockerfile (cached deps layer, non-root, `CMD node`), `.dockerignore`, CI on push, `/health`, **graceful SIGTERM**.

## Practice test (15 questions)

**1.** Why is SHA-256 bad for passwords?
<details><summary>Answer</summary>It's built to be fast (billions of guesses per second on GPUs) and unsalted it allows rainbow tables. bcrypt is salted and deliberately slow.</details>

**2.** What does the bcrypt cost factor do?
<details><summary>Answer</summary>Sets the work as 2^cost rounds; +1 doubles the time. Typical 10-12.</details>

**3.** Can a client read a JWT's payload? Can they change it?
<details><summary>Answer</summary>Read: yes (base64url). Change: they can, but the signature check fails, so the server rejects it.</details>

**4.** Why use a refresh token at all?
<details><summary>Answer</summary>JWT access tokens can't be revoked, so they're kept short. The server-tracked refresh token renews them and can be revoked (logout, theft).</details>

**5.** What's refresh-token reuse detection?
<details><summary>Answer</summary>If an already-rotated refresh token is used again, it was probably stolen, so revoke all tokens in that family and force login.</details>

**6.** Logged-in member calls `GET /orders/99` belonging to another user and gets it. Name the bug.
<details><summary>Answer</summary>BOLA (Broken Object Level Authorization). Fix: check ownership.</details>

**7.** `{ "password": { "$ne": null } }` logs in. Why, and fix?
<details><summary>Answer</summary>NoSQL injection: the object becomes a Mongo operator. Validate types (z.string()) and compare with bcrypt, never in the query.</details>

**8.** When is CSRF a risk?
<details><summary>Answer</summary>When auth is sent automatically by the browser (cookies). Mitigate with SameSite cookies / CSRF tokens, no state changes on GET.</details>

**9.** Why validate env vars at startup?
<details><summary>Answer</summary>Fail fast with a clear message instead of crashing later in production with undefined config; also converts types (PORT to number).</details>

**10.** Unit vs integration test?
<details><summary>Answer</summary>Unit: one function, dependencies faked, very fast. Integration: real parts together, e.g. HTTP route + middleware + DB via Supertest.</details>

**11.** `Promise.all` vs `allSettled` for sending 500 emails?
<details><summary>Answer</summary>allSettled (with a concurrency limit): one failure shouldn't hide the others' results; you report which failed.</details>

**12.** Which errors should you retry?
<details><summary>Answer</summary>Transient ones: network errors, timeouts, 5xx, 429. Not 4xx like 400/401/404. Only idempotent operations (or with idempotency keys).</details>

**13.** Cache-aside in 3 steps?
<details><summary>Answer</summary>Read cache; on miss read DB and store with TTL; invalidate (delete key) on writes.</details>

**14.** What happens on SIGTERM in your app?
<details><summary>Answer</summary>Stop accepting new connections (server.close), let in-flight requests finish, close DB/Redis, exit 0; force exit after a timeout.</details>

**15.** Why copy `package.json` before the rest of the code in a Dockerfile?
<details><summary>Answer</summary>Layer caching: npm ci only reruns when dependencies change, not on every code change.</details>

## Security code review

```js
app.get("/api/users", async (req, res) => {
    const sort = req.query.sort;
    const users = await db.query(`SELECT * FROM users ORDER BY ${sort}`);
    res.json(users.rows);
});

app.post("/api/upload", upload.single("file"), (req, res) => {
    fs.renameSync(req.file.path, "public/" + req.file.originalname);
    res.send("ok");
});

app.use((err, req, res, next) => res.status(500).json({ error: err.stack }));
```

<details><summary>Answers</summary>

1. SQL injection through `ORDER BY ${sort}`: whitelist allowed sort columns (values can't be parameterized in ORDER BY).
2. `SELECT *` returns password hashes and private fields: select only safe columns.
3. No auth or role check on listing all users (function-level authorization).
4. No pagination: unrestricted resource consumption.
5. Upload: no size/type limits, original filename allows path traversal (`../../`) and overwriting files; stored in `public/` so uploaded HTML/JS is served from your domain (XSS). Use random names, limits, object storage.
6. `renameSync` blocks the event loop.
7. Error handler leaks stack traces to clients.
</details>

## Testing task

Write tests for `requireRole("admin")` without starting a server.

<details><summary>Answer</summary>

```js
const requireRole = require("../src/middleware/requireRole");

const run = (user) => {
    const req = { user };
    const res = {};
    const next = jest.fn();
    requireRole("admin")(req, res, next);
    return next;
};

test("admin passes", () => {
    expect(run({ role: "admin" })).toHaveBeenCalledWith(); // next() with no error
});

test("member gets 403", () => {
    const next = run({ role: "member" });
    expect(next.mock.calls[0][0]).toMatchObject({ status: 403 });
});

test("no user gets 401", () => {
    const next = run(undefined);
    expect(next.mock.calls[0][0]).toMatchObject({ status: 401 });
});
```
</details>
