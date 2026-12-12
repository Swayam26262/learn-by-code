# Day 18: Testing (Jest / Vitest, Supertest, Mocking, node:test)

![Day 18 cheat sheet](sketches/18-testing.svg)

## 1. Why test?

So you can change code **without fear**. Interviewers ask "how do you know it works?" and "how did you test it?".

## 2. Kinds of tests (the pyramid)

```
        /\        E2E        few, slow: real browser/client -> real server -> real DB
       /  \
      /----\      Integration  some: route + middleware + DB together (Supertest)
     /      \
    /--------\    Unit         many, fast: one function, dependencies faked
```

| | Unit | Integration | E2E |
|---|---|---|---|
| Tests | one function / class | several parts together (HTTP + DB) | whole system like a user |
| Speed | ms | 10s-100s of ms | seconds |
| Tools | Jest, Vitest, node:test | + Supertest + test DB | Playwright, Cypress |
| Catches | logic bugs | wiring bugs (wrong status, missing middleware) | "the app doesn't actually work" |

## 3. Setup (Jest or Vitest)

```
npm i -D jest            # or: npm i -D vitest
```

```json
"scripts": {
  "test": "jest",
  "test:watch": "jest --watch",
  "test:cov": "jest --coverage"
}
```

Test files: `*.test.js` (or inside `__tests__/`). Vitest uses the **same API** (`describe`, `it`, `expect`, `vi` instead of `jest`) and is faster with ESM/TypeScript.

## 4. Unit test

```js
// utils/pagination.js
function paginate(page = 1, limit = 20) {
    const p = Math.max(1, Number(page) || 1);
    const l = Math.min(100, Math.max(1, Number(limit) || 20));
    return { skip: (p - 1) * l, take: l };
}
module.exports = paginate;
```

```js
// utils/pagination.test.js
const paginate = require("./pagination");

describe("paginate", () => {
    it("uses defaults", () => {
        expect(paginate()).toEqual({ skip: 0, take: 20 });
    });

    it("calculates skip for page 3", () => {
        expect(paginate(3, 10)).toEqual({ skip: 20, take: 10 });
    });

    it("caps limit at 100", () => {
        expect(paginate(1, 5000).take).toBe(100);
    });

    it.each([["0"], ["-4"], ["abc"]])("treats bad page %s as page 1", (page) => {
        expect(paginate(page).skip).toBe(0);
    });
});
```

Pattern: **Arrange** (set up), **Act** (call it), **Assert** (check). Test **edge cases**: empty, zero, negative, huge, wrong type.

Useful matchers: `toBe` (===), `toEqual` (deep equal), `toMatchObject` (partial), `toContain`, `toHaveLength`, `toBeNull`, `toThrow`, `resolves` / `rejects`.

```js
await expect(service.getById(999)).rejects.toThrow("Note not found");
await expect(service.getById(999)).rejects.toMatchObject({ status: 404 });
```

## 5. Integration test with Supertest

Supertest sends real HTTP requests to your Express app **without** calling `listen` (that's why `app.js` and `server.js` are separate).

```
npm i -D supertest
```

```js
// tests/notes.test.js
const request = require("supertest");
const app = require("../src/app");

describe("Notes API", () => {
    it("GET /api/notes returns a list", async () => {
        const res = await request(app).get("/api/notes");
        expect(res.status).toBe(200);
        expect(Array.isArray(res.body)).toBe(true);
    });

    it("POST /api/notes creates a note", async () => {
        const res = await request(app).post("/api/notes").send({ text: "test note" });
        expect(res.status).toBe(201);
        expect(res.body).toMatchObject({ id: expect.any(Number), text: "test note" });
    });

    it("POST /api/notes without text returns 400", async () => {   // failing path!
        const res = await request(app).post("/api/notes").send({});
        expect(res.status).toBe(400);
        expect(res.body.error).toBeDefined();
    });

    it("GET /api/me without a token returns 401", async () => {
        const res = await request(app).get("/api/me");
        expect(res.status).toBe(401);
    });

    it("GET /api/me with a token returns the user", async () => {
        const login = await request(app).post("/api/auth/login")
            .send({ email: "test@example.com", password: "password123" });
        const res = await request(app).get("/api/me")
            .set("Authorization", `Bearer ${login.body.accessToken}`);
        expect(res.status).toBe(200);
        expect(res.body.email).toBe("test@example.com");
    });
});
```

**Always test failing paths**: 400 invalid input, 401 no token, 403 wrong role/owner, 404 missing, 409 duplicate. Most bugs live there.

## 6. Mocking

Replace a real dependency (email, payment, external API, time) with a fake you control.

```js
// jest.fn(): a fake function that records calls
const send = jest.fn().mockResolvedValue(true);
await notifyUser({ send }, 1, "hi");     // DI makes this easy (Day 13)
expect(send).toHaveBeenCalledWith(1, "hi");
expect(send).toHaveBeenCalledTimes(1);

// jest.mock(): replace a whole module
jest.mock("../src/services/email.service", () => ({
    sendWelcome: jest.fn().mockResolvedValue(undefined),
}));
const email = require("../src/services/email.service");
// ... call signup ...
expect(email.sendWelcome).toHaveBeenCalled();

// jest.spyOn(): watch / override one method of a real object
const spy = jest.spyOn(console, "error").mockImplementation(() => {});
// ... later
spy.mockRestore();

// fake timers
jest.useFakeTimers();
jest.advanceTimersByTime(60_000);
```

**Don't over-mock.** Mock things that are slow, random, cost money or leave your system (email, payments, third-party APIs, time). Use a **real test database** for DB logic, because mocked queries can't catch wrong queries.

## 7. Test database setup

- Use a **separate DB** (`DATABASE_URL` from `.env.test`), never your dev or prod DB.
- Options: Docker Postgres/Mongo, `mongodb-memory-server`, Testcontainers.
- Reset data between tests so they don't depend on each other.

```js
// tests/setup.js
const prisma = require("../src/db");

beforeAll(async () => { /* run migrations once: npx prisma migrate deploy */ });
beforeEach(async () => {
    await prisma.task.deleteMany();
    await prisma.project.deleteMany();
    await prisma.user.deleteMany();
});
afterAll(async () => { await prisma.$disconnect(); });
```

Hooks: `beforeAll`, `beforeEach`, `afterEach`, `afterAll`.

## 8. Coverage

```
npx jest --coverage
```

```
File               | % Stmts | % Branch | % Funcs | % Lines
auth.service.js    |   92.3  |   85.7   |  100    |   92.3
task.service.js    |   78.1  |   66.6   |   87.5  |   78.1
```

- **Branch coverage** matters most (did you test both sides of every `if`?).
- 70 to 80% on business logic is a healthy target. **100% coverage doesn't mean bug-free**; it only means lines ran.
- Can enforce in CI: `coverageThreshold: { global: { lines: 70 } }`.

## 9. Built-in `node:test` (no dependencies)

```js
// math.test.js   Run: node --test
const { test, describe, mock } = require("node:test");
const assert = require("node:assert/strict");

const add = (a, b) => a + b;

describe("add", () => {
    test("adds numbers", () => {
        assert.equal(add(2, 3), 5);
    });

    test("deep equal", () => {
        assert.deepEqual({ a: [1, 2] }, { a: [1, 2] });
    });

    test("async rejects", async () => {
        await assert.rejects(Promise.reject(new Error("nope")), /nope/);
    });

    test("mock function", () => {
        const fn = mock.fn(() => 42);
        fn();
        assert.equal(fn.mock.callCount(), 1);
    });
});
```

`node --test` finds `*.test.js` files; `node --test --watch` and `--experimental-test-coverage` exist too. Good for libraries and small projects; Jest/Vitest have richer mocking and watch mode.

## 10. TDD in one line

**Red** (write a failing test) -> **Green** (simplest code to pass) -> **Refactor**. Great for bug fixes: first write a test that reproduces the bug.

## Interview lines

- "**Unit tests** check one function with dependencies faked; **integration tests** check routes, middleware and DB together with **Supertest**; **E2E** tests the whole app like a user."
- "I separate `app` from `listen` so Supertest can hit the app directly."
- "I always test **failing paths**: validation errors, 401, 403, 404, 409."
- "I mock things that are external, slow or random (email, payments, time) and use a **real test database** for data logic, reset between tests."
- "Coverage is a guide, not a goal. I look at **branch coverage** on business logic; 100% lines doesn't mean no bugs."
- "Node has a built-in test runner, **`node:test`** with `node:assert`, so small projects need no dependencies."
