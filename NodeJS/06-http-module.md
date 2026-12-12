# Day 6: The `http` Module (a server without Express)

![Day 6 cheat sheet](sketches/06-http-module.svg)

> Express is built on top of this. Knowing it shows you understand what Express hides.

## 1. Smallest server

```js
const http = require("node:http");

const server = http.createServer((req, res) => {
    res.statusCode = 200;
    res.setHeader("Content-Type", "text/plain");
    res.end("Hello from Node");
});

server.listen(3000, () => console.log("http://localhost:3000"));
```

- The callback runs **once per request**.
- `req` = **IncomingMessage** (a **Readable stream**): method, url, headers, body.
- `res` = **ServerResponse** (a **Writable stream**): status, headers, body.
- **Always end the response** (`res.end`), or the client hangs until timeout.

## 2. Request and response basics

```js
http.createServer((req, res) => {
    console.log(req.method);              // 'GET'
    console.log(req.url);                 // '/notes?tag=work'
    console.log(req.headers["user-agent"]); // header names are lowercase

    const url = new URL(req.url, `http://${req.headers.host}`);
    console.log(url.pathname);            // '/notes'
    console.log(url.searchParams.get("tag")); // 'work'

    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ ok: true }));
});
```

## 3. HTTP methods

| Method | Use | Safe? (no change) | Idempotent? (same result if repeated) |
|---|---|---|---|
| GET | read | Yes | Yes |
| POST | create | No | **No** (2 calls = 2 items) |
| PUT | replace whole thing | No | Yes |
| PATCH | update some fields | No | Not guaranteed |
| DELETE | delete | No | Yes (already gone = same state) |

**Idempotent** = doing it 1 time or 10 times leaves the server in the **same state**. Matters for retries: safe to retry GET/PUT/DELETE, careful with POST.

## 4. Status codes you must know

| Code | Meaning | When |
|---|---|---|
| 200 | OK | successful GET/PUT/PATCH |
| 201 | Created | POST created something |
| 204 | No Content | DELETE worked, no body |
| 301 / 302 | Moved (permanent / temporary) | redirects |
| 304 | Not Modified | cache still valid |
| 400 | Bad Request | invalid body / validation failed |
| 401 | Unauthorized | **not logged in** (no/invalid token) |
| 403 | Forbidden | logged in but **not allowed** |
| 404 | Not Found | no such resource |
| 409 | Conflict | duplicate email, version clash |
| 422 | Unprocessable Entity | valid JSON but fails rules (some APIs use this instead of 400) |
| 429 | Too Many Requests | rate limited |
| 500 | Internal Server Error | bug on the server |
| 502 / 503 | Bad Gateway / Service Unavailable | upstream down / overloaded |

Memory trick: **2xx** worked, **3xx** go elsewhere, **4xx** client's fault, **5xx** server's fault.

## 5. Headers

```js
res.setHeader("Content-Type", "application/json");
res.setHeader("Cache-Control", "no-store");
res.setHeader("Set-Cookie", "theme=dark; HttpOnly");
```

Common ones: `Content-Type`, `Content-Length`, `Authorization: Bearer <token>`, `Cookie` / `Set-Cookie`, `Cache-Control`, `Location` (with 201/3xx).

Headers must be set **before** the body is sent. Setting a header after `res.end()` throws **`ERR_HTTP_HEADERS_SENT`** ("Cannot set headers after they are sent"). Classic cause: forgetting `return` after sending a response.

## 6. Reading a JSON body (the request is a stream)

There's no `req.body` in plain Node. You collect the chunks:

```js
function readJson(req, limit = 1e6) {
    return new Promise((resolve, reject) => {
        let size = 0;
        const chunks = [];
        req.on("data", (chunk) => {
            size += chunk.length;
            if (size > limit) {
                reject(Object.assign(new Error("Body too large"), { status: 413 }));
                req.destroy();
                return;
            }
            chunks.push(chunk);
        });
        req.on("end", () => {
            const raw = Buffer.concat(chunks).toString("utf8");
            if (!raw) return resolve({});
            try {
                resolve(JSON.parse(raw));
            } catch {
                reject(Object.assign(new Error("Invalid JSON"), { status: 400 }));
            }
        });
        req.on("error", reject);
    });
}
```

This is exactly what `express.json()` does for you.

## 7. Task: in-memory notes CRUD API, no Express

```js
// server.js   Run: node server.js
const http = require("node:http");

let notes = [{ id: 1, text: "learn streams" }];
let nextId = 2;

function send(res, status, data) {
    res.writeHead(status, { "Content-Type": "application/json" });
    res.end(data === undefined ? undefined : JSON.stringify(data));
}

// readJson from section 6 goes here
function readJson(req) {
    return new Promise((resolve, reject) => {
        const chunks = [];
        req.on("data", (c) => chunks.push(c));
        req.on("end", () => {
            try { resolve(chunks.length ? JSON.parse(Buffer.concat(chunks)) : {}); }
            catch { reject(Object.assign(new Error("Invalid JSON"), { status: 400 })); }
        });
        req.on("error", reject);
    });
}

const server = http.createServer(async (req, res) => {
    try {
        const { pathname } = new URL(req.url, "http://localhost");
        const match = pathname.match(/^\/notes\/(\d+)$/); // manual "route param"
        const id = match ? Number(match[1]) : null;

        if (req.method === "GET" && pathname === "/notes") {
            return send(res, 200, notes);
        }
        if (req.method === "GET" && id) {
            const note = notes.find((n) => n.id === id);
            return note ? send(res, 200, note) : send(res, 404, { error: "Not found" });
        }
        if (req.method === "POST" && pathname === "/notes") {
            const body = await readJson(req);
            if (!body.text) return send(res, 400, { error: "text is required" });
            const note = { id: nextId++, text: body.text };
            notes.push(note);
            return send(res, 201, note);
        }
        if (req.method === "PUT" && id) {
            const body = await readJson(req);
            const note = notes.find((n) => n.id === id);
            if (!note) return send(res, 404, { error: "Not found" });
            note.text = body.text ?? note.text;
            return send(res, 200, note);
        }
        if (req.method === "DELETE" && id) {
            const before = notes.length;
            notes = notes.filter((n) => n.id !== id);
            return notes.length < before ? send(res, 204) : send(res, 404, { error: "Not found" });
        }
        send(res, 404, { error: "Route not found" });
    } catch (err) {
        send(res, err.status || 500, { error: err.status ? err.message : "Internal error" });
    }
});

server.listen(3000, () => console.log("Notes API on http://localhost:3000"));
```

Try it:

```
curl localhost:3000/notes
curl -X POST localhost:3000/notes -H "Content-Type: application/json" -d '{"text":"buy milk"}'
curl localhost:3000/notes/2
curl -X PUT localhost:3000/notes/2 -H "Content-Type: application/json" -d '{"text":"buy oat milk"}'
curl -X DELETE localhost:3000/notes/2 -i
```

## 8. CORS basics

Browsers block JS on `http://localhost:5173` from reading responses from `http://localhost:3000` (different **origin** = scheme + host + port) unless the server allows it.

```js
res.setHeader("Access-Control-Allow-Origin", "http://localhost:5173");
res.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE");
res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");

// "Preflight": for non-simple requests (JSON body, custom headers, PUT/DELETE)
// the browser first sends OPTIONS. Answer it:
if (req.method === "OPTIONS") {
    res.writeHead(204);
    return res.end();
}
```

- CORS is enforced by the **browser**, not the server. curl and Postman ignore it.
- CORS is **not security** for your API. It only controls which websites' JS can read responses.

## 9. HTTP/1.1 keep-alive

Opening a TCP connection is slow (handshake, plus TLS for HTTPS). With **keep-alive** (default in HTTP/1.1), one connection is **reused** for many requests.

- Node's server keeps idle connections open for `server.keepAliveTimeout` (**5 seconds** by default).
- Behind a load balancer, set it **higher than the LB's idle timeout** (e.g. AWS ALB is 60s) to avoid random 502 errors.
- Node 19+ HTTP clients (`http.globalAgent`, `fetch`) keep connections alive by default.

## Interview lines

- "`http.createServer` gives a callback per request. `req` is a **Readable stream**, `res` is a **Writable stream**."
- "There's no `req.body` in raw Node: you collect the `data` chunks and `JSON.parse` them on `end`. That's what `express.json()` does."
- "**401** means not authenticated, **403** means authenticated but not allowed."
- "GET, PUT and DELETE are **idempotent**; POST is not, so retries can create duplicates."
- "`ERR_HTTP_HEADERS_SENT` happens when you send twice, usually a missing `return`."
- "CORS is a **browser** rule; a preflight `OPTIONS` request checks permission before non-simple requests."
- "Keep-alive reuses TCP connections; the server's `keepAliveTimeout` should exceed the load balancer's idle timeout."
