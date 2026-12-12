# Day 13: Putting It Together (Layers, Dependency Injection, Patterns)

![Day 13 cheat sheet](sketches/13-layering-and-di.svg)

Today you pick **one database** for the rest of the plan (Mongo or Postgres) and build a **Task Manager API**: users, projects, tasks, with validation, pagination and errors.

## 1. The layers

```
HTTP request
   │
   ▼
routes          URL + method -> middleware + controller        (no logic)
   │
   ▼
middleware      auth, validate(schema), rate limit             (reusable checks)
   │
   ▼
controller      read req, call service, send res               (HTTP only)
   │
   ▼
service         business rules: "only project owner can add tasks"   (no req/res)
   │
   ▼
repository      DB queries (Mongoose / Prisma)                 (no business rules)
   │
   ▼
database
```

| Layer | Knows about HTTP? | Knows about the DB? |
|---|---|---|
| route / controller | **yes** | no |
| service | no | no (talks to a repository) |
| repository | no | **yes** |

Benefit: swap Mongo for Postgres by rewriting **only the repository**. Test services without a server or a DB.

## 2. Folder structure

```
task-manager/
  src/
    config/         env.js (validated config), db.js
    modules/
      users/        user.routes.js  user.controller.js  user.service.js  user.repository.js  user.schema.js
      projects/     ...
      tasks/        ...
    middleware/     auth.js  validate.js  errorHandler.js  notFound.js
    utils/          AppError.js  pagination.js  logger.js
    app.js          builds the express app (no listen)
    server.js       connects DB, calls listen, graceful shutdown
  tests/
  .env.example
  package.json
```

**Feature folders** (`modules/tasks/...`) scale better than type folders (`controllers/`, `services/`) once you have many features: everything about tasks is in one place.

## 3. Dependency injection (DI) basics

**Without DI**, a service creates or imports its own dependencies, so it's stuck with them:

```js
// task.service.js
const TaskRepo = require("./task.repository"); // hard-wired to the real DB

exports.complete = async (id) => TaskRepo.update(id, { done: true });
```

**With DI**, dependencies are **passed in**:

```js
// task.service.js
function createTaskService({ taskRepo, projectRepo, notifier }) {
    return {
        async create(userId, projectId, data) {
            const project = await projectRepo.findById(projectId);
            if (!project) throw new AppError(404, "Project not found");
            if (project.ownerId !== userId) throw new AppError(403, "Not your project");
            const task = await taskRepo.create({ ...data, projectId });
            await notifier.send(userId, `Task "${task.title}" created`);
            return task;
        },
    };
}
module.exports = createTaskService;
```

```js
// app wiring (composition root): the ONE place that picks real implementations
const taskService = createTaskService({
    taskRepo: require("./task.repository"),
    projectRepo: require("../projects/project.repository"),
    notifier: emailNotifier,
});
```

```js
// in a test: pass fakes, no DB needed
const service = createTaskService({
    taskRepo: { create: async (t) => ({ id: 1, ...t }) },
    projectRepo: { findById: async () => ({ id: 9, ownerId: 1 }) },
    notifier: { send: async () => {} },
});
```

DI = "**don't create what you need, ask for it**". No framework needed; a factory function taking an object is enough.

## 4. Reusing your design patterns

From your [Design Patterns](../Design%20Patterns/) folder:

**Singleton** (`01-singleton`): the DB connection / Prisma client / logger. Node's require cache already gives you this.

```js
// db.js
const prisma = new PrismaClient({ adapter });
module.exports = prisma; // every require gets the same instance
```

**Factory** (`02-factory-method`): `createTaskService(deps)` above, or choosing an implementation by config:

```js
function createStorage(type) {
    if (type === "s3") return new S3Storage();
    if (type === "local") return new LocalStorage();
    throw new Error(`Unknown storage ${type}`);
}
const storage = createStorage(process.env.STORAGE ?? "local");
```

**Strategy** (`07-strategy`): swap an algorithm at runtime, e.g. task sorting or notifications:

```js
const sorters = {
    priority: (a, b) => b.priority - a.priority,
    dueDate: (a, b) => new Date(a.dueDate) - new Date(b.dueDate),
    newest: (a, b) => new Date(b.createdAt) - new Date(a.createdAt),
};
const sortTasks = (tasks, by = "newest") => [...tasks].sort(sorters[by] ?? sorters.newest);
```

**Observer** (`08-observer`): EventEmitter for side effects ("task completed" -> send email, update stats) without the service knowing who listens.

**Chain of Responsibility** (`10-chain-of-responsibility`): that's literally Express middleware.

## 5. Task Manager API: endpoints

```
POST   /api/v1/auth/signup
POST   /api/v1/auth/login

GET    /api/v1/projects                     my projects (paginated)
POST   /api/v1/projects
GET    /api/v1/projects/:projectId
PATCH  /api/v1/projects/:projectId
DELETE /api/v1/projects/:projectId

GET    /api/v1/projects/:projectId/tasks?status=todo&sort=-dueDate&page=1&limit=20
POST   /api/v1/projects/:projectId/tasks
PATCH  /api/v1/tasks/:taskId
DELETE /api/v1/tasks/:taskId
```

Data model:

```
User     { id, name, email, passwordHash, role }
Project  { id, name, ownerId -> User }
Task     { id, title, status: todo|in_progress|done, priority 1-3, dueDate?, projectId -> Project }
```

## 6. One full slice (tasks)

```js
// tasks/task.schema.js
const { z } = require("zod");
exports.createTask = z.object({
    title: z.string().trim().min(1).max(200),
    priority: z.number().int().min(1).max(3).default(2),
    dueDate: z.coerce.date().optional(),
});
exports.listTasks = z.object({
    status: z.enum(["todo", "in_progress", "done"]).optional(),
    page: z.coerce.number().int().min(1).default(1),
    limit: z.coerce.number().int().min(1).max(100).default(20),
});
```

```js
// tasks/task.routes.js
const router = require("express").Router({ mergeParams: true }); // see :projectId from parent
const auth = require("../../middleware/auth");
const validate = require("../../middleware/validate");
const schema = require("./task.schema");
const controller = require("./task.controller");

router.get("/", auth, validate(schema.listTasks, "query"), controller.list);
router.post("/", auth, validate(schema.createTask), controller.create);
module.exports = router;

// app.js
app.use("/api/v1/projects/:projectId/tasks", require("./modules/tasks/task.routes"));
```

```js
// tasks/task.controller.js
const taskService = require("./index"); // the wired-up service

exports.list = async (req, res) => {
    const result = await taskService.list(req.user.id, req.params.projectId, req.valid);
    res.json(result); // { data, meta }
};

exports.create = async (req, res) => {
    const task = await taskService.create(req.user.id, req.params.projectId, req.body);
    res.status(201).json(task);
};
```

Controllers are tiny; errors thrown in services (`AppError`) reach the central handler automatically (Express 5).

## 7. 10-point self-review checklist

1. URLs are plural nouns, versioned under `/api/v1`.
2. Correct status codes (201, 204, 400, 401, 403, 404, 409).
3. Every body and query is validated with Zod.
4. All list routes are paginated with a max limit.
5. One error format via `AppError` + central handler; no stack traces leak.
6. Controllers have no business logic; services have no `req`/`res`.
7. Ownership checks: users can't read or edit other users' projects (**403/404**).
8. Indexes on foreign keys and common filters (`projectId`, `status`).
9. No secrets in code; config comes from validated env vars.
10. `app.js` and `server.js` are split so tests can import the app.

## Interview lines

- "I structure APIs in layers: **routes, controllers, services, repositories**. Only controllers know HTTP; only repositories know the database."
- "**Dependency injection** means passing dependencies in instead of creating them inside, so I can swap implementations and test with fakes."
- "Node's module cache makes things like the DB client natural **singletons**."
- "Express middleware is the **chain of responsibility** pattern; EventEmitter is **observer**; swapping algorithms by key is **strategy**."
- "For authorization I always check **ownership** in the service, not just that the user is logged in."
