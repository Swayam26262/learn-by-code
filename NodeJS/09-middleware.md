# Day 9: Middleware

![Day 9 cheat sheet](sketches/09-middleware.svg)

## 1. What is middleware?

A function that runs **between** the request arriving and the response going out.

```js
function middleware(req, res, next) {
    // 1. look at / change req or res
    // 2. then EITHER send a response OR call next()
    next();
}
```

Every request walks through a **chain** of middleware in the order you `app.use()`d them. Each one decides:

- `next()` -> pass to the next one
- `res.send/json(...)` -> stop here, respond
- `next(err)` -> skip to the **error handler**

If a middleware does **none** of these, the request **hangs** forever.

## 2. Order matters

```js
const express = require("express");
const app = express();

app.use((req, res, next) => { console.log("1 global"); next(); });

app.get("/a", (req, res, next) => { console.log("2 route /a"); next(); });

app.use((req, res, next) => { console.log("3 second global"); next(); });

app.get("/a", (req, res) => { console.log("4 route /a again"); res.send("A"); });

app.use((req, res) => { console.log("5 not found"); res.status(404).send("404"); });
```

| Request | Logs |
|---|---|
| `GET /a` | 1, 2, 3, 4 |
| `GET /b` | 1, 3, 5 |
| `POST /a` | 1, 3, 5 |

So: **body parser before routes, 404 handler after routes, error handler last.**

## 3. Where middleware can be attached

```js
app.use(fn);                       // app-level: every request
app.use("/api", fn);               // every request starting with /api
router.use(fn);                    // router-level: only this router's routes
app.get("/admin", auth, handler);  // route-level: just this route
app.get("/x", [a, b, c], handler); // several
```

## 4. Built-in and third-party middleware

```js
app.use(express.json({ limit: "1mb" }));        // JSON body -> req.body
app.use(express.urlencoded({ extended: true })); // HTML form bodies
app.use(express.static("public"));              // static files

const cors = require("cors");
const morgan = require("morgan");
const helmet = require("helmet");

app.use(helmet());                               // security headers
app.use(cors({ origin: "http://localhost:5173" })); // CORS headers + preflight
app.use(morgan("dev"));                          // logs: GET /notes 200 4.1 ms
```

## 5. Writing your own

### Request ID

```js
const { randomUUID } = require("node:crypto");

function requestId(req, res, next) {
    req.id = req.get("X-Request-Id") || randomUUID();
    res.set("X-Request-Id", req.id);
    next();
}
```

### Logger + timer

```js
function timer(req, res, next) {
    const start = process.hrtime.bigint();
    res.on("finish", () => {   // runs AFTER the response is sent
        const ms = Number(process.hrtime.bigint() - start) / 1e6;
        console.log(`[${req.id}] ${req.method} ${req.originalUrl} ${res.statusCode} ${ms.toFixed(1)}ms`);
    });
    next();
}
```

Code **before** `next()` runs on the way **in**. To run something on the way **out**, listen for `res.on("finish")`.

### Auth guard (stub)

```js
function requireAuth(req, res, next) {
    const header = req.get("Authorization") || "";
    const token = header.startsWith("Bearer ") ? header.slice(7) : null;
    if (!token) return res.status(401).json({ error: "Login required" });
    // real version (Day 15): verify JWT, load user
    req.user = { id: 1, role: "member" };
    next();
}

app.get("/api/me", requireAuth, (req, res) => res.json(req.user));
```

### Configurable middleware (a function that returns middleware)

```js
function requireRole(role) {
    return (req, res, next) => {
        if (req.user?.role !== role) return res.status(403).json({ error: "Forbidden" });
        next();
    };
}
app.delete("/api/users/:id", requireAuth, requireRole("admin"), deleteUser);
```

## 6. 404 handler and error handler

```js
// after all routes
app.use((req, res) => {
    res.status(404).json({ error: `Route ${req.method} ${req.originalUrl} not found` });
});

// error handler: exactly 4 arguments, registered LAST
app.use((err, req, res, next) => {
    console.error(err);
    res.status(err.status || 500).json({ error: err.status ? err.message : "Internal server error" });
});
```

Express knows it's an error handler **only because it has 4 parameters**. Keep `next` even if unused.

## 7. Async errors in Express 5

```js
app.get("/users/:id", async (req, res) => {
    const user = await db.findUser(req.params.id); // if this rejects...
    res.json(user);
});
// Express 5: ...the rejection goes to the error handler automatically.
// Express 4: the request would hang (unhandled rejection) unless you
//            wrapped it in try/catch and called next(err).
```

Throwing on purpose:

```js
app.get("/boom", async () => {
    const err = new Error("Something broke");
    err.status = 503;
    throw err; // -> error handler, responds 503
});
```

## 8. Full example (task: request ID, logging, timing, 404)

```js
const express = require("express");
const { randomUUID } = require("node:crypto");

const app = express();

app.use((req, res, next) => {
    req.id = randomUUID();
    res.set("X-Request-Id", req.id);
    next();
});

app.use((req, res, next) => {
    const start = Date.now();
    res.on("finish", () =>
        console.log(`[${req.id.slice(0, 8)}] ${req.method} ${req.originalUrl} -> ${res.statusCode} (${Date.now() - start}ms)`),
    );
    next();
});

app.use(express.json());

app.get("/api/hello", (req, res) => res.json({ hello: "world" }));
app.get("/api/fail", async () => { throw new Error("db down"); });

app.use((req, res) => res.status(404).json({ error: "Not found" }));
app.use((err, req, res, next) => {
    console.error(`[${req.id.slice(0, 8)}]`, err.message);
    res.status(err.status || 500).json({ error: "Internal server error", requestId: req.id });
});

app.listen(3000);
```

## Interview lines

- "Middleware is a function `(req, res, next)` in a chain. It either responds, calls `next()`, or calls `next(err)` to jump to error handling."
- "**Order matters**: middleware runs in the order it's registered, so body parsers go first, the 404 handler after routes, the error handler last."
- "An error handler is recognised by having **four arguments**: `(err, req, res, next)`."
- "Code before `next()` runs on the way in; for the way out, I listen to `res.on('finish')`."
- "In **Express 5**, rejected promises in async handlers are forwarded to the error handler automatically; in Express 4 you needed try/catch or a wrapper."
- "I use `helmet` for security headers, `cors` for cross-origin rules, and `morgan` or `pino-http` for request logs."
