# Day 10: REST Design, Validation with Zod, Central Error Handling

![Day 10 cheat sheet](sketches/10-rest-validation-errors.svg)

## 1. REST in one line

**Resources** (nouns) live at **URLs**, and the **HTTP method** says what to do with them.

## 2. Resource naming

| Good | Bad | Why |
|---|---|---|
| `GET /users` | `GET /getUsers` | the method is already the verb |
| `POST /users` | `POST /createUser` | |
| `GET /users/42` | `GET /user?id=42` | id of a resource goes in the path |
| `GET /users/42/orders` | `GET /getOrdersOfUser/42` | nest for "belongs to" |
| `PATCH /orders/7` | `POST /orders/7/update` | |
| `POST /orders/7/cancel` | | OK for actions that aren't CRUD |

Rules: **plural nouns**, **lowercase**, **kebab-case** (`/order-items`), nest only **1 level** deep (`/users/42/orders`, not `/users/42/orders/7/items/3`).

## 3. Correct status codes for CRUD

| Action | Success | Common errors |
|---|---|---|
| `GET /notes` | 200 + list | |
| `GET /notes/:id` | 200 + item | 404 |
| `POST /notes` | **201** + created item (+ `Location` header) | 400 / 422 validation, 409 duplicate |
| `PUT/PATCH /notes/:id` | 200 + updated item | 400, 404 |
| `DELETE /notes/:id` | **204** no body | 404 |
| Any | | 401 not logged in, 403 not allowed, 429 too many, 500 bug |

Never return **200 with `{ success: false }`**. Use the status code.

## 4. Pagination, filtering, sorting

```
GET /api/v1/notes?page=2&limit=20&done=false&sort=-createdAt&search=milk
```

```js
// offset pagination
const page = Math.max(1, Number(req.query.page) || 1);
const limit = Math.min(100, Number(req.query.limit) || 20); // cap it!
const skip = (page - 1) * limit;

res.json({
    data: items.slice(skip, skip + limit),
    meta: { page, limit, total: items.length, totalPages: Math.ceil(items.length / limit) },
});
```

| | Offset (`page`, `limit`) | Cursor (`after=<lastId>`) |
|---|---|---|
| Jump to page 7 | Yes | No |
| Big tables | slow (DB still skips rows) | **fast** (uses index) |
| New rows while paging | can show duplicates / skip items | stable |
| Use for | admin tables, small data | infinite scroll, feeds, big data |

Sorting convention: `sort=createdAt` ascending, `sort=-createdAt` descending. **Always whitelist** sortable fields.

## 5. Versioning

```js
app.use("/api/v1", v1Router);
app.use("/api/v2", v2Router); // breaking changes go to a new version
```

URL versioning (`/api/v1`) is the most common and easiest to see. Alternatives: a header (`Accept-Version: 2`).

## 6. Validation with Zod

**Never trust `req.body`.** Validate the shape, types and rules before using it.

```
npm i zod
```

```js
const { z } = require("zod");

const signupSchema = z.object({
    name: z.string().trim().min(2, "Name too short").max(50),
    email: z.email("Invalid email").toLowerCase(),
    password: z.string().min(8, "Password must be at least 8 characters")
        .regex(/[0-9]/, "Password needs a number"),
    age: z.number().int().min(13).optional(),
    role: z.enum(["member", "admin"]).default("member"),
});

const result = signupSchema.safeParse({ name: "Sw", email: "A@B.COM", password: "abc" });
if (!result.success) {
    console.log(result.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`));
    // [ 'password: Password must be at least 8 characters', 'password: Password needs a number' ]
} else {
    console.log(result.data); // cleaned data: trimmed, lowercased, defaults filled
}
```

- `parse()` throws a `ZodError`; `safeParse()` returns `{ success, data | error }`.
- Zod **strips unknown keys** by default (`{ isAdmin: true }` disappears). Good for security.
- Query strings are strings, so use **`z.coerce.number()`** for `?page=2`.

### Reusable validate middleware

```js
const validate = (schema, source = "body") => (req, res, next) => {
    const result = schema.safeParse(req[source]);
    if (!result.success) {
        return next(new AppError(400, "Validation failed", result.error.issues.map((i) => ({
            field: i.path.join("."),
            message: i.message,
        }))));
    }
    if (source === "body") req.body = result.data;
    else req.valid = result.data; // req.query is read-only in Express 5
    next();
};

const listQuery = z.object({
    page: z.coerce.number().int().min(1).default(1),
    limit: z.coerce.number().int().min(1).max(100).default(20),
});

app.post("/api/v1/auth/signup", validate(signupSchema), signupController);
app.get("/api/v1/notes", validate(listQuery, "query"), listNotes); // uses req.valid
```

## 7. Central error handling with AppError

One error class, one handler, **the same error JSON everywhere**.

```js
// utils/AppError.js
class AppError extends Error {
    constructor(status, message, details) {
        super(message);
        this.status = status;
        this.details = details;
        this.isOperational = true; // expected error (bad input, not found), not a bug
    }
}
module.exports = AppError;
```

```js
// in a service or controller
const note = await Note.findById(id);
if (!note) throw new AppError(404, "Note not found");
```

```js
// middleware/errorHandler.js (registered last)
module.exports = (err, req, res, next) => {
    if (err.isOperational) {
        return res.status(err.status).json({
            error: { message: err.message, details: err.details },
        });
    }
    if (err.type === "entity.parse.failed") { // bad JSON from express.json()
        return res.status(400).json({ error: { message: "Invalid JSON body" } });
    }
    console.error(err); // a real bug: log the full error
    res.status(500).json({ error: { message: "Something went wrong" } }); // hide details
};
```

**Operational errors** (expected: validation, not found, unauthorized) -> send the message. **Programmer errors** (bugs) -> log everything, send a generic 500. Never leak stack traces to clients.

## 8. "Bad API" review (assessment practice)

```
POST /getAllNotes           -> GET /notes
GET  /notes/delete?id=4     -> DELETE /notes/4
200 { error: "not found" }  -> 404 { error: { message: "Note not found" } }
GET  /notes  returns 50,000 rows -> paginate: ?page=1&limit=20, max 100
errors sometimes "msg", sometimes "error", sometimes plain text -> one error format
no validation, trusts req.body.role -> Zod schema, strip unknown keys
POST /Users_Create          -> POST /users
```

## Interview lines

- "REST URLs are **plural nouns**; the HTTP method is the verb. Nest one level for relationships, like `/users/42/orders`."
- "POST that creates returns **201**, DELETE returns **204**, validation errors **400 or 422**, duplicates **409**."
- "I always **paginate** list endpoints and cap the limit. **Cursor pagination** scales better than offset for big or fast-changing data."
- "I validate every input with **Zod** at the edge; it also strips unknown fields, which blocks mass-assignment like `isAdmin: true`."
- "Errors go through **one central error handler** with a custom `AppError`, so every error response has the same JSON shape. Operational errors show their message; unknown errors log fully and return a generic 500."
- "I version APIs with **`/api/v1`** so breaking changes don't break existing clients."
