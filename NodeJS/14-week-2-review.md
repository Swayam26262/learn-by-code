# Day 14: Week 2 Review (Days 8 to 13)

![Day 14 cheat sheet](sketches/14-week-2-review.svg)

## Summary in 12 lines

1. Express = routing + middleware + helpers on top of `http`. `express.json()` or `req.body` is undefined.
2. **params** = which resource (`/notes/:id`), **query** = filter/sort/page, **body** = data. Params and query are strings.
3. Layers: **routes -> controllers -> services -> repositories**. `app.js` (no listen) vs `server.js`.
4. Middleware `(req, res, next)`: respond, `next()`, or `next(err)`. **Order matters.**
5. Error handler has **4 args** and goes **last**; 404 handler goes after routes.
6. Express 5 forwards **async errors** automatically.
7. REST: plural nouns, methods as verbs, 201 create, 204 delete, `/api/v1`.
8. Paginate every list and cap `limit`; cursor pagination for big/live data.
9. Validate with **Zod** (`safeParse`, `z.coerce` for query); unknown keys stripped.
10. **AppError** + central handler = same error JSON everywhere; hide internals on 500.
11. Mongo: embed bounded/read-together data, reference unbounded/shared. `populate` = 2nd query, `.lean()` = fast reads, aggregation pipeline for stats.
12. SQL: FKs, JOINs, GROUP BY/HAVING, **transactions (ACID)**, migrations, **N+1** fix with include/JOIN.

## Practice test (15 questions)

**1.** `GET /users/7/orders?status=paid`: where do `7` and `paid` come from?
<details><summary>Answer</summary><code>req.params.userId</code> = "7" (string), <code>req.query.status</code> = "paid".</details>

**2.** Why is `req.body` undefined in a POST handler?
<details><summary>Answer</summary><code>express.json()</code> isn't registered, or it's registered after the route, or the client didn't send <code>Content-Type: application/json</code>.</details>

**3.** A middleware neither responds nor calls `next()`. What happens?
<details><summary>Answer</summary>The request hangs until the client times out.</details>

**4.** How does Express know a middleware is an error handler?
<details><summary>Answer</summary>It has exactly 4 parameters: (err, req, res, next).</details>

**5.** Status code for: created, deleted, validation failed, duplicate email?
<details><summary>Answer</summary>201, 204, 400 (or 422), 409.</details>

**6.** Offset vs cursor pagination: when cursor?
<details><summary>Answer</summary>Large tables or feeds/infinite scroll where data changes while paging: cursor uses an index and doesn't skip/duplicate items.</details>

**7.** `z.number()` on `?page=2` fails. Fix?
<details><summary>Answer</summary>Query values are strings; use <code>z.coerce.number()</code>.</details>

**8.** Operational vs programmer errors?
<details><summary>Answer</summary>Operational: expected (bad input, not found, unauthorized), send the message with the right status. Programmer: bugs, log fully and return a generic 500.</details>

**9.** Embed or reference: a user's orders (could be thousands)?
<details><summary>Answer</summary>Reference: unbounded data, and the 16 MB document limit.</details>

**10.** What does `.lean()` do?
<details><summary>Answer</summary>Returns plain JS objects instead of Mongoose documents: faster, less memory, but no save/virtuals.</details>

**11.** `findByIdAndUpdate` returns the old document. Why?
<details><summary>Answer</summary>Default returns the pre-update doc; pass <code>{ new: true }</code> (and <code>runValidators: true</code> to validate).</details>

**12.** WHERE vs HAVING?
<details><summary>Answer</summary>WHERE filters rows before GROUP BY; HAVING filters groups after aggregation.</details>

**13.** What is the N+1 problem?
<details><summary>Answer</summary>1 query for a list + 1 query per item. Fix with include/populate, a JOIN, or batching with IN (...).</details>

**14.** What does ACID's "A" guarantee?
<details><summary>Answer</summary>Atomicity: all statements in the transaction succeed, or none are applied.</details>

**15.** Why split `app.js` and `server.js`?
<details><summary>Answer</summary>Tests (Supertest) can import the app without opening a port or connecting at import time.</details>

## Design task: 4 endpoints for "comments on tasks"

<details><summary>Answer</summary>

```
GET    /api/v1/tasks/:taskId/comments?page=1&limit=20   200 { data, meta }
POST   /api/v1/tasks/:taskId/comments   body { text }    201 comment | 400 | 404 task
PATCH  /api/v1/comments/:commentId      body { text }    200 | 403 not author | 404
DELETE /api/v1/comments/:commentId                       204 | 403 | 404
```

Comment { id, text, taskId -> Task, authorId -> User, createdAt }. Index on (taskId, createdAt). Reference, not embed (unbounded).
</details>

## Query task

Write a query that returns each project's name and how many tasks are `done`.

<details><summary>SQL answer</summary>

```sql
SELECT p.name, COUNT(t.id) AS done_tasks
FROM projects p
LEFT JOIN tasks t ON t.project_id = p.id AND t.status = 'done'
GROUP BY p.id, p.name
ORDER BY done_tasks DESC;
```

(The status filter is in the JOIN, not WHERE, so projects with 0 done tasks still show up.)
</details>

<details><summary>Mongo answer</summary>

```js
await Task.aggregate([
    { $match: { status: "done" } },
    { $group: { _id: "$project", doneTasks: { $sum: 1 } } },
    { $lookup: { from: "projects", localField: "_id", foreignField: "_id", as: "project" } },
    { $unwind: "$project" },
    { $project: { _id: 0, name: "$project.name", doneTasks: 1 } },
    { $sort: { doneTasks: -1 } },
]);
```
</details>
