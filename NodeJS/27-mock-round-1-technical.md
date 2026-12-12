# Day 27: Mock Round 1 (Technical)

![Day 27 cheat sheet](sketches/27-mock-round-1-technical.svg)

Format (about 75 minutes, use a timer):

| Part | Time | What |
|---|---|---|
| 1. Theory | 15 min | 8 questions, answer out loud |
| 2. Output puzzles | 15 min | 3 snippets, predict exact output |
| 3. Live coding | 45 min | build an endpoint with validation and tests |

Scoring: **correctness**, **speed**, **explanation** (could a teammate follow your thinking?). Each 1-5.

## Part 1: Theory (2 minutes each)

1. Walk me through what happens from `fetch('/api/tasks')` in React to the response arriving, on the Node side.
2. Why is Node good for an API server but bad for image processing? What would you do if you needed image processing?
3. Explain the difference between `Promise.all` and `Promise.allSettled` with a real use case for each.
4. Your API's p99 latency jumped from 80ms to 2s after a deploy. How do you investigate?
5. How do you make sure users can only edit their own tasks?
6. What's the difference between 401 and 403, and 400 and 422?
7. Explain how your refresh-token flow works and how logout works.
8. How would you design the database for comments on tasks, in SQL and in Mongo?

<details><summary>Hints for Q4 (debugging answer structure)</summary>

Check what changed (the diff, new dependency, config). Look at metrics (CPU, memory, event loop lag, DB time). Find slow routes in logs (pino responseTime) / APM traces. Check DB: new query without index (EXPLAIN), N+1. Check for sync calls or CPU-heavy code blocking the loop. Roll back if users are hurt, then fix and add a test or alert.
</details>

## Part 2: Output puzzles

**Puzzle 1**

```js
console.log("start");
setTimeout(() => console.log("timeout"), 0);
setImmediate(() => console.log("immediate"));
process.nextTick(() => console.log("tick"));
(async () => {
    console.log("async start");
    await null;
    console.log("after await");
})();
Promise.resolve().then(() => console.log("then"));
console.log("end");
```

<details><summary>Answer</summary>

```
start
async start
end
tick
after await
then
timeout     } these two can come in
immediate   } either order
```

`async start` is sync (code before the first await runs immediately). nextTick before promises. `after await` was queued before `then`. timeout vs immediate in the main module is **not guaranteed** (Day 3), so a good answer says so.
</details>

**Puzzle 2**

```js
// counter.js
let count = 0;
exports.count = count;
exports.inc = () => { count++; exports.count = count; };

// main.js
const c = require("./counter");
const { count } = require("./counter");
c.inc();
c.inc();
console.log(c.count, count);
```

<details><summary>Answer</summary>

`2 0`: `c` is the cached exports object, which `inc` updates; `count` was destructured (copied) when it was 0.
</details>

**Puzzle 3**

```js
const EventEmitter = require("node:events");
const e = new EventEmitter();

e.on("x", () => console.log("A"));
e.once("x", () => console.log("B"));
e.prependListener("x", () => console.log("C"));

console.log("1");
e.emit("x");
console.log("2");
e.emit("x");
console.log("3");
```

<details><summary>Answer</summary>

```
1
C
A
B
2
C
A
3
```

emit is synchronous; prependListener puts C first; once listener B runs only the first time.
</details>

## Part 3: Live coding (45 minutes)

**Task**: Add `PATCH /api/v1/tasks/:id` to the Task Manager.

- Body may contain `title` (1-200 chars), `status` (`todo` | `in_progress` | `done`), `priority` (1-3). At least one field required. Unknown fields rejected or stripped.
- Only the **owner of the task's project** (or an admin) can update it.
- Responses: 200 updated task, 400 validation, 401 no token, 403 not owner, 404 not found.
- Write tests for: success, validation error, not owner, not found.

<details><summary>Reference solution</summary>

```js
// task.schema.js
const { z } = require("zod");

exports.updateTask = z
    .object({
        title: z.string().trim().min(1).max(200).optional(),
        status: z.enum(["todo", "in_progress", "done"]).optional(),
        priority: z.number().int().min(1).max(3).optional(),
    })
    .strict() // reject unknown keys
    .refine((d) => Object.keys(d).length > 0, { message: "Provide at least one field" });

exports.idParam = z.object({ id: z.coerce.number().int().positive() });
```

```js
// task.service.js
exports.update = async (user, taskId, data) => {
    const task = await prisma.task.findUnique({
        where: { id: taskId },
        include: { project: { select: { ownerId: true } } },
    });
    if (!task) throw new AppError(404, "Task not found");
    if (task.project.ownerId !== user.id && user.role !== "admin") {
        throw new AppError(403, "Not allowed to edit this task");
    }
    return prisma.task.update({ where: { id: taskId }, data });
};
```

```js
// task.routes.js
router.patch("/tasks/:id", auth, validate(idParam, "params"), validate(updateTask), async (req, res) => {
    const task = await taskService.update(req.user, req.valid.id, req.body);
    res.json(task);
});
```

```js
// tests/tasks.patch.test.js
const request = require("supertest");
const app = require("../src/app");
const { seedUserWithTask, tokenFor } = require("./helpers");

describe("PATCH /api/v1/tasks/:id", () => {
    let owner, other, task;

    beforeEach(async () => {
        ({ owner, other, task } = await seedUserWithTask());
    });

    it("updates the task for the owner", async () => {
        const res = await request(app).patch(`/api/v1/tasks/${task.id}`)
            .set("Authorization", `Bearer ${tokenFor(owner)}`)
            .send({ status: "done" });
        expect(res.status).toBe(200);
        expect(res.body.status).toBe("done");
    });

    it("rejects an invalid status", async () => {
        const res = await request(app).patch(`/api/v1/tasks/${task.id}`)
            .set("Authorization", `Bearer ${tokenFor(owner)}`)
            .send({ status: "finished" });
        expect(res.status).toBe(400);
    });

    it("forbids other users", async () => {
        const res = await request(app).patch(`/api/v1/tasks/${task.id}`)
            .set("Authorization", `Bearer ${tokenFor(other)}`)
            .send({ status: "done" });
        expect(res.status).toBe(403);
    });

    it("returns 404 for a missing task", async () => {
        const res = await request(app).patch("/api/v1/tasks/999999")
            .set("Authorization", `Bearer ${tokenFor(owner)}`)
            .send({ status: "done" });
        expect(res.status).toBe(404);
    });
});
```
</details>

## Live-coding tips

- **Talk while you code**: "First I'll validate, then check ownership, then update."
- Start with the happy path, then add error cases.
- Name things clearly; don't optimise early.
- If stuck, say what you'd look up and make a reasonable assumption.
- Leave 5 minutes to run tests and explain what you'd add with more time.

## Interview lines

- "I'll start with the schema, then the service with the ownership check, then the route, then tests for each status code."
- "For a latency regression, I check what changed, then metrics, slow logs/traces, DB query plans, and event-loop blocking, and roll back first if users are affected."
