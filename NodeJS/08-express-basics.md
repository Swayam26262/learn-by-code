# Day 8: Express 5 Basics

![Day 8 cheat sheet](sketches/08-express-basics.svg)

Express is a thin layer over the `http` module from Day 6: it gives you **routing**, **middleware**, **body parsing** and helpers like `res.json()`.

```
npm i express        # installs Express 5 (current major)
npm i -D nodemon     # restarts the server when files change
```

## 1. Hello Express

```js
// app.js
const express = require("express");

const app = express();
app.use(express.json()); // parse JSON bodies into req.body

app.get("/", (req, res) => {
    res.send("Hello Express");
});

app.listen(3000, () => console.log("http://localhost:3000"));
```

Compare with Day 6: no manual `URL` parsing, no collecting chunks, no `writeHead`.

## 2. Routing

```js
app.get("/notes", handler);      // read list
app.get("/notes/:id", handler);  // read one
app.post("/notes", handler);     // create
app.put("/notes/:id", handler);  // replace
app.patch("/notes/:id", handler);// update part
app.delete("/notes/:id", handler);
app.all("/health", handler);     // any method
```

Routes are matched **top to bottom**; the first match wins (unless it calls `next()`).

## 3. params vs query vs body

```
PATCH /users/42/notes?sort=desc&limit=5
Body: { "text": "new text" }
```

| | What | Example | Type |
|---|---|---|---|
| `req.params` | parts of the **path** (`:name`) | `{ id: "42" }` | always **strings** |
| `req.query` | after the `?` | `{ sort: "desc", limit: "5" }` | strings (or arrays) |
| `req.body` | request **body** (needs `express.json()`) | `{ text: "new text" }` | parsed JSON |

```js
app.patch("/users/:userId/notes", (req, res) => {
    const userId = Number(req.params.userId);     // "42" -> 42
    const limit = Number(req.query.limit) || 10;  // query is a string too
    const { text } = req.body;
    res.json({ userId, limit, text });
});
```

Rule of thumb: **params** = which resource, **query** = how to filter/sort/page it, **body** = the data you're sending.

> Without `app.use(express.json())`, `req.body` is **`undefined`** in Express 5.

## 4. Response helpers

```js
res.status(201).json({ id: 1 });  // sets Content-Type and stringifies
res.sendStatus(204);               // status + default text
res.status(404).send("Not found");
res.redirect("/login");            // 302
res.set("X-Request-Id", "abc");    // header
res.cookie("theme", "dark", { httpOnly: true });
res.sendFile(path.join(__dirname, "public", "index.html"));
```

Send **only one** response per request. Use `return res.json(...)` to stop the function.

## 5. Router: split routes into files

```js
// routes/notes.routes.js
const express = require("express");
const controller = require("../controllers/notes.controller");

const router = express.Router();

router.get("/", controller.list);
router.get("/:id", controller.getOne);
router.post("/", controller.create);
router.delete("/:id", controller.remove);

module.exports = router;
```

```js
// app.js
app.use("/api/notes", require("./routes/notes.routes"));
// GET /api/notes/5 -> router sees "/5"
```

## 6. Static files

```js
app.use(express.static(path.join(__dirname, "public")));
// public/logo.png is served at /logo.png
app.use("/assets", express.static("public")); // served at /assets/logo.png
```

## 7. Folder structure (routes -> controllers -> services)

```
src/
  app.js              creates the app, middleware, mounts routes (no listen)
  server.js           imports app, calls listen (makes testing easier)
  routes/
    notes.routes.js   URL + method -> controller function
  controllers/
    notes.controller.js  reads req, calls service, sends res
  services/
    notes.service.js  business logic + data access, knows nothing about req/res
```

**Why split?** Each layer has one job. Services can be reused (from a cron job, a CLI, tests) because they don't touch `req`/`res`.

```js
// services/notes.service.js
let notes = [{ id: 1, text: "learn express", done: false }];
let nextId = 2;

exports.list = ({ done } = {}) =>
    done === undefined ? notes : notes.filter((n) => n.done === done);
exports.getById = (id) => notes.find((n) => n.id === id);
exports.create = (text) => {
    const note = { id: nextId++, text, done: false };
    notes.push(note);
    return note;
};
exports.remove = (id) => {
    const before = notes.length;
    notes = notes.filter((n) => n.id !== id);
    return notes.length < before;
};
```

```js
// controllers/notes.controller.js
const service = require("../services/notes.service");

exports.list = (req, res) => {
    const done = req.query.done === undefined ? undefined : req.query.done === "true";
    res.json(service.list({ done }));
};

exports.getOne = (req, res) => {
    const note = service.getById(Number(req.params.id));
    if (!note) return res.status(404).json({ error: "Note not found" });
    res.json(note);
};

exports.create = (req, res) => {
    if (!req.body?.text) return res.status(400).json({ error: "text is required" });
    res.status(201).json(service.create(req.body.text));
};

exports.remove = (req, res) => {
    const ok = service.remove(Number(req.params.id));
    if (!ok) return res.status(404).json({ error: "Note not found" });
    res.sendStatus(204);
};
```

`GET /api/notes?done=false` is the **filtered list route** from the assessment.

## 8. Express 5 changes worth knowing

| Express 4 | Express 5 |
|---|---|
| async errors needed try/catch + `next(err)` | **rejected promises go to the error handler automatically** |
| `app.get("*")` | `app.get("/*splat")` (wildcards need a name) |
| `/:id?` optional | `{/:id}` optional |
| `req.body` = `{}` without parser | `req.body` = **`undefined`** without parser |
| `res.status(200).send(404)` style number bodies | removed, use `sendStatus` |

## Interview lines

- "Express is a minimal framework over Node's `http`: routing, middleware, and helpers like `res.json`."
- "**`req.params`** identifies the resource from the path, **`req.query`** filters/sorts/paginates, **`req.body`** carries data and needs `express.json()`. Params and query are always strings."
- "I split code into **routes, controllers and services**. Services hold business logic and don't know about HTTP, so they're reusable and easy to test."
- "I keep `app.js` (configure app) separate from `server.js` (listen) so tests can import the app without opening a port."
- "In **Express 5**, errors thrown in async handlers are passed to the error middleware automatically."
