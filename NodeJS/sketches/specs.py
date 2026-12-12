# One dict per day. See make_sketches.py for the format.
# "!" = highlighted line, "$" = code line, "-" = bullet.

SPECS = []

SPECS += [
    {
        "file": "01-what-is-node-and-npm", "day": 1, "title": "What Node is + npm",
        "sub": "JavaScript outside the browser. A runtime, not a language or framework.",
        "flow": {"label": "Node =", "steps": ["V8 (runs your JS)", "libuv (event loop + async I/O)", "4-thread pool (fs, crypto, zlib, dns)", "built-in modules (fs, http, path)"]},
        "cards": [
            {"t": "One thread", "c": "yellow", "l": [
                "!Great at I/O: APIs, chat, streaming",
                "!Bad at heavy CPU: big loops block everyone",
                "- I/O goes to libuv, callback comes back via the event loop",
                "- CPU work? use worker_threads"]},
            {"t": "Node vs Browser", "c": "blue", "l": [
                "- Browser: window, document, DOM",
                "- Node: process, fs, require, global",
                "!globalThis works in both",
                "$typeof window  // 'undefined' in Node"]},
            {"t": "process", "c": "green", "l": [
                "$node app.js build --fast",
                "!argv: your args start at index 2",
                "$process.argv.slice(2) // ['build','--fast']",
                "!process.env values are ALWAYS strings",
                "$'5000' + 1 -> '50001'",
                "$Number(process.env.PORT) || 3000"]},
            {"t": "__dirname vs cwd()", "c": "pink", "l": [
                "- __dirname = folder of THIS file (fixed)",
                "- process.cwd() = where you ran the command",
                "$path.join(__dirname, 'config.json')"]},
            {"t": "package.json", "c": "purple", "l": [
                "- dependencies: needed at runtime (express, mongoose, bcrypt)",
                "- devDependencies: dev/test only (jest, eslint, nodemon)",
                "$npm i express      npm i -D jest",
                "!Ask: would prod crash without it?"]},
            {"t": "semver  MAJOR.MINOR.PATCH", "c": "orange", "l": [
                "$^4.19.2  ->  >=4.19.2 <5.0.0",
                "$~4.19.2  ->  >=4.19.2 <4.20.0",
                "!^ = minor + patch,  ~ = patch only"]},
            {"t": "lockfile + npm ci", "c": "teal", "l": [
                "- package-lock.json = exact version of EVERY package",
                "- commit it to Git",
                "!npm ci: lockfile only, deletes node_modules, fails on mismatch",
                "- use npm ci in CI / Docker / deploys"]},
            {"t": "scripts, npx, nvm", "c": "red", "l": [
                "$npm start   npm test   (no 'run')",
                "$npm run dev",
                "$npm run build -- --watch",
                "- npx = run a package without global install",
                "- nvm use + .nvmrc = right Node version",
                "!node_modules/ goes in .gitignore"]},
        ],
        "tip": "REPL: type `node` alone to try code. _ = last result, .exit to quit.",
    },
    {
        "file": "02-modules", "day": 2, "title": "Modules (CommonJS + ESM)",
        "sub": "One file = one module. Private by default, share only what you export.",
        "flow": {"label": "require('x') looks in:", "steps": ["node:fs built-in", "./local file path", "node_modules (then parent folders)"]},
        "cards": [
            {"t": "CommonJS", "c": "yellow", "l": [
                "$module.exports = { add };",
                "$const { add } = require('./math');",
                "- synchronous, runs at runtime",
                "- .js (default) or .cjs"]},
            {"t": "ES Modules", "c": "blue", "l": [
                "$export function add() {}",
                "$export default multiply;",
                "$import multiply, { add } from './math.mjs';",
                "- static, top-level await, strict mode",
                "!.mjs or \"type\": \"module\""]},
            {"t": "exports trap", "c": "red", "l": [
                "$exports = module.exports = {}",
                "!require() returns module.exports",
                "$exports.add = fn      // OK",
                "$module.exports = {..} // OK",
                "$exports = {..}        // BROKEN"]},
            {"t": "Wrapper function", "c": "green", "l": [
                "$(function (exports, require, module,",
                "$          __filename, __dirname) { ... })",
                "- that's why these exist in every CJS file",
                "- and why file variables are private"]},
            {"t": "Require cache", "c": "purple", "l": [
                "- code runs ONCE, first require",
                "- later requires get the SAME object",
                "!modules are singletons (one DB connection)"]},
            {"t": "Copy vs live binding", "c": "orange", "l": [
                "- CJS: const { count } = require(..) copies 0",
                "- ESM: import { count } is LIVE, sees updates",
                "- ESM imports are read-only"]},
            {"t": "Circular deps", "c": "pink", "l": [
                "- a requires b, b requires a",
                "!b gets a's HALF-FINISHED exports",
                "- symptom: x is not a function",
                "- fix: move shared code to a 3rd file"]},
            {"t": "No __dirname in ESM", "c": "teal", "l": [
                "$import.meta.dirname",
                "$import.meta.filename",
                "- older: fileURLToPath(import.meta.url)"]},
        ],
        "tip": "Built-in modules: always use the node: prefix, e.g. require('node:fs').",
    },
]

SPECS += [
    {
        "file": "03-event-loop-and-threads", "day": 3, "title": "Event loop, nextTick, threads",
        "sub": "Sync code first, then the loop goes round the phases while work is waiting.",
        "flow": {"label": "One loop round:", "steps": ["timers (setTimeout)", "pending (sys errors)", "poll (I/O callbacks)", "check (setImmediate)", "close ('close' events)"]},
        "cards": [
            {"t": "Between EVERY callback", "c": "yellow", "l": [
                "!1. nextTick queue (all)",
                "!2. promise queue (all)",
                "- then the next callback / phase",
                "$sync > nextTick > promise > timeout > immediate"]},
            {"t": "setImmediate vs setTimeout(0)", "c": "blue", "l": [
                "- main file: order NOT guaranteed",
                "!inside I/O callback: setImmediate first",
                "- because poll -> check -> (next round) timers"]},
            {"t": "nextTick starvation", "c": "red", "l": [
                "$function loop() { process.nextTick(loop) }",
                "- queue never empties",
                "!timers + I/O never run",
                "- use setImmediate for 'later'"]},
            {"t": "libuv thread pool = 4", "c": "green", "l": [
                "- uses pool: fs, crypto (pbkdf2, scrypt), zlib, dns.lookup",
                "- NOT pool: network sockets (OS async), timers",
                "$UV_THREADPOOL_SIZE=8 node app.js",
                "- 6 pbkdf2 calls: 4 finish, then 2"]},
            {"t": "Blocking the loop", "c": "orange", "l": [
                "- big loops, huge JSON.parse, *Sync calls in routes, bad regex",
                "!blocks EVERY user, timers fire late"]},
            {"t": "worker_threads", "c": "purple", "l": [
                "- own V8 + own event loop per worker",
                "- talk with postMessage / on('message')",
                "!use for CPU-heavy JS",
                "- cluster = processes for all CPU cores"]},
        ],
        "tip": "Puzzle rule: a nextTick added while promises drain waits until the promise queue is empty.",
    },
    {
        "file": "04-fs-path-os-events", "day": 4, "title": "fs, path, os, EventEmitter",
        "sub": "Files, paths, machine info, and Node's built-in pub/sub.",
        "cards": [
            {"t": "fs: 3 styles", "c": "yellow", "l": [
                "$fs.readFile(p, 'utf8', (err, data) => {})",
                "$fs.readFileSync(p, 'utf8')   // BLOCKS",
                "$await fsp.readFile(p, 'utf8') // fs/promises",
                "!Sync only at startup / scripts",
                "- no 'utf8' = Buffer"]},
            {"t": "path", "c": "blue", "l": [
                "$path.join(__dirname, 'data', 'a.json')",
                "$path.resolve('a.json') // absolute",
                "$basename / extname / dirname / parse",
                "!never glue paths with + strings"]},
            {"t": "os", "c": "green", "l": [
                "$os.cpus().length  os.totalmem()",
                "$os.platform()  os.homedir()  os.EOL"]},
            {"t": "Error-first callbacks", "c": "pink", "l": [
                "$cb(err, result)",
                "- check err first, return after",
                "- never call cb twice"]},
            {"t": "promisify (by hand)", "c": "purple", "l": [
                "$(...args) => new Promise((res, rej) =>",
                "$  fn(...args, (err, r) => err ? rej(err) : res(r)))",
                "$util.promisify(fs.readFile)"]},
            {"t": "EventEmitter", "c": "orange", "l": [
                "$on / once / emit / off",
                "!emit is SYNC",
                "!no 'error' listener = crash",
                "- >10 listeners = MaxListeners leak warning"]},
            {"t": "fs error codes", "c": "red", "l": [
                "- ENOENT: file not found",
                "- EEXIST: already exists",
                "- EACCES: permission denied"]},
        ],
        "tip": "mkdir(path, { recursive: true }) never fails if the folder already exists.",
    },
    {
        "file": "05-buffers-and-streams", "day": 5, "title": "Buffers + Streams",
        "sub": "Bytes, and handling data chunk by chunk so memory stays small.",
        "flow": {"label": "pipeline:", "steps": ["Readable (createReadStream)", "Transform (gzip / upper)", "Writable (createWriteStream)"]},
        "cards": [
            {"t": "Buffer", "c": "yellow", "l": [
                "$Buffer.from('Hi!') // <Buffer 48 69 21>",
                "!length = BYTES ('₹' is 3)",
                "$buf.toString('base64' | 'hex')"]},
            {"t": "4 stream types", "c": "blue", "l": [
                "- Readable: file read, req, stdin",
                "- Writable: file write, res, stdout",
                "- Duplex: TCP socket",
                "- Transform: gzip, encrypt"]},
            {"t": "Why streams", "c": "green", "l": [
                "- readFile(2 GB) = 2 GB RAM",
                "!stream = 64 KB chunks, constant memory",
                "$for await (const chunk of stream) {}"]},
            {"t": "Backpressure", "c": "red", "l": [
                "!write() returns false = I'm full",
                "- pause reading, wait for 'drain'",
                "- pipe / pipeline do it for you"]},
            {"t": "pipe vs pipeline", "c": "purple", "l": [
                "- pipe: no error forwarding, leaks on error",
                "!pipeline: one error handler + cleanup",
                "$await pipeline(a, b, c) // stream/promises"]},
            {"t": "highWaterMark", "c": "orange", "l": [
                "- 64 KB fs streams, 16 KB others",
                "- 16 objects in objectMode",
                "- threshold, not a hard limit"]},
            {"t": "Transform", "c": "teal", "l": [
                "$new Transform({ transform(chunk, enc, cb) {",
                "$  cb(null, chunk.toString().toUpperCase()) } })"]},
        ],
        "tip": "On an HTTP server, req is a Readable stream and res is a Writable stream.",
    },
    {
        "file": "06-http-module", "day": 6, "title": "http module (no Express)",
        "sub": "What Express hides: one callback per request, req in, res out.",
        "flow": {"label": "A request:", "steps": ["client sends method + url + headers + body", "createServer callback (req, res)", "route by method + pathname", "res.writeHead + res.end(JSON)"]},
        "cards": [
            {"t": "Status codes", "c": "yellow", "l": [
                "- 200 OK, 201 Created, 204 No Content",
                "- 400 bad input, 404 not found, 409 conflict",
                "!401 = not logged in, 403 = not allowed",
                "- 429 rate limited, 500 server bug"]},
            {"t": "Idempotent?", "c": "blue", "l": [
                "!GET, PUT, DELETE: yes",
                "- POST: no (2 calls = 2 items)",
                "- PATCH: not guaranteed",
                "- safe to retry idempotent ones"]},
            {"t": "JSON body by hand", "c": "green", "l": [
                "$req.on('data', c => chunks.push(c))",
                "$req.on('end', () => JSON.parse(",
                "$  Buffer.concat(chunks)))",
                "- = what express.json() does"]},
            {"t": "Headers", "c": "pink", "l": [
                "$res.setHeader('Content-Type', 'application/json')",
                "!set BEFORE body",
                "- ERR_HTTP_HEADERS_SENT = sent twice (missing return)"]},
            {"t": "CORS", "c": "purple", "l": [
                "- origin = scheme + host + port",
                "$Access-Control-Allow-Origin: http://localhost:5173",
                "- preflight = OPTIONS first, answer 204",
                "!browser rule, not API security"]},
            {"t": "Keep-alive", "c": "orange", "l": [
                "- reuse one TCP connection",
                "- keepAliveTimeout default 5s",
                "- set > load balancer idle timeout"]},
        ],
        "tip": "Parse URLs with new URL(req.url, 'http://localhost') to get pathname and searchParams.",
    },
    {
        "file": "07-week-1-review", "day": 7, "title": "Week 1 review",
        "sub": "Node core without frameworks: the stuff Express hides.",
        "flow": {"label": "Week 1 path:", "steps": ["1 runtime + npm", "2 modules", "3 event loop", "4 fs + events", "5 streams", "6 http"]},
        "cards": [
            {"t": "Runtime + npm", "c": "yellow", "l": [
                "- V8 + libuv, 1 JS thread, 4-thread pool",
                "- argv from index 2, env = strings",
                "- ^ minor, ~ patch, npm ci in CI"]},
            {"t": "Modules", "c": "blue", "l": [
                "- require returns module.exports",
                "- cached = singleton",
                "- ESM live bindings, import.meta.dirname",
                "- circular = half-finished exports"]},
            {"t": "Event loop", "c": "green", "l": [
                "- timers > pending > poll > check > close",
                "!nextTick > promises between callbacks",
                "- in I/O: setImmediate before timeout"]},
            {"t": "fs + events", "c": "pink", "l": [
                "- no Sync in routes",
                "- error-first callbacks, promisify",
                "- emit is sync, 'error' crashes"]},
            {"t": "Streams", "c": "purple", "l": [
                "- chunks, constant memory",
                "- backpressure: false + 'drain'",
                "- pipeline > pipe"]},
            {"t": "http", "c": "orange", "l": [
                "- req Readable, res Writable",
                "- 401 vs 403, idempotency",
                "- CORS preflight = OPTIONS"]},
        ],
        "tip": "Do the 15-question test in the notes without peeking, then redo any day you missed 2+ on.",
    },
]

SPECS += [
    {
        "file": "08-express-basics", "day": 8, "title": "Express 5 basics",
        "sub": "Routing + middleware + helpers on top of Node's http module.",
        "flow": {"label": "Layers:", "steps": ["routes (URL -> handler)", "controllers (req/res only)", "services (business logic)", "data (DB / memory)"]},
        "cards": [
            {"t": "params vs query vs body", "c": "yellow", "l": [
                "$PATCH /users/42/notes?sort=desc",
                "!params = which thing { userId: '42' }",
                "!query = filter/sort/page { sort: 'desc' }",
                "!body = the data (needs express.json())",
                "- params + query are always strings"]},
            {"t": "Hello Express", "c": "blue", "l": [
                "$const app = express();",
                "$app.use(express.json());",
                "$app.get('/', (req, res) => res.send('hi'));",
                "$app.listen(3000);"]},
            {"t": "Responses", "c": "green", "l": [
                "$res.status(201).json(note)",
                "$res.sendStatus(204)",
                "$res.redirect('/login')",
                "!one response per request: return res..."]},
            {"t": "Router", "c": "pink", "l": [
                "$const router = express.Router();",
                "$router.get('/:id', ctrl.getOne);",
                "$app.use('/api/notes', router);"]},
            {"t": "Express 5 changes", "c": "purple", "l": [
                "!async errors -> error handler automatically",
                "$'*' is now '/*splat'",
                "$'/:id?' is now '{/:id}'",
                "- no parser = req.body undefined"]},
            {"t": "app.js vs server.js", "c": "orange", "l": [
                "- app.js builds + exports the app",
                "- server.js calls listen",
                "- tests import app, no port needed"]},
        ],
        "tip": "Static files: app.use(express.static('public')) serves public/logo.png at /logo.png.",
    },
    {
        "file": "09-middleware", "day": 9, "title": "Middleware",
        "sub": "(req, res, next): respond, call next(), or call next(err). Nothing = request hangs.",
        "flow": {"label": "Order:", "steps": ["helmet / cors / logger", "express.json()", "routes (+ auth)", "404 handler", "error handler (4 args)"]},
        "cards": [
            {"t": "Order matters", "c": "yellow", "l": [
                "- runs in the order you app.use() it",
                "!parsers first, 404 after routes, errors LAST",
                "- first matching route wins unless next()"]},
            {"t": "Where to attach", "c": "blue", "l": [
                "$app.use(fn)          // every request",
                "$app.use('/api', fn)  // path prefix",
                "$router.use(fn)       // one router",
                "$app.get('/x', auth, handler) // one route"]},
            {"t": "Write your own", "c": "green", "l": [
                "$req.id = randomUUID(); next();",
                "$res.on('finish', () => log(ms))",
                "- before next() = way in",
                "- res 'finish' = way out"]},
            {"t": "Error handler", "c": "red", "l": [
                "$app.use((err, req, res, next) => {",
                "$  res.status(err.status || 500).json(..)",
                "$})",
                "!4 params is how Express knows"]},
            {"t": "Middleware factory", "c": "purple", "l": [
                "$const requireRole = role =>",
                "$  (req, res, next) => req.user.role === role",
                "$    ? next() : res.status(403).end();"]},
            {"t": "Third-party", "c": "orange", "l": [
                "- helmet: security headers",
                "- cors: cross-origin + preflight",
                "- morgan / pino-http: request logs"]},
        ],
        "tip": "Express 5: a rejected promise in an async handler goes straight to your error handler.",
    },
    {
        "file": "10-rest-validation-errors", "day": 10, "title": "REST, Zod, errors",
        "sub": "Nouns in URLs, methods as verbs, validate everything, one error format.",
        "flow": {"label": "Request path:", "steps": ["validate(schema)", "controller", "service throws AppError", "central error handler", "{ error: { message, details } }"]},
        "cards": [
            {"t": "Naming", "c": "yellow", "l": [
                "$GET /users  POST /users  GET /users/42",
                "$GET /users/42/orders",
                "- not /getUsers, /createUser",
                "!plural, lowercase, kebab-case, 1 level nesting"]},
            {"t": "Status codes", "c": "blue", "l": [
                "- POST create -> 201, DELETE -> 204",
                "- 400/422 invalid, 404, 409 duplicate",
                "!never 200 { success: false }"]},
            {"t": "Pagination", "c": "green", "l": [
                "$?page=2&limit=20&sort=-createdAt",
                "${ data, meta: { page, limit, total } }",
                "!always cap limit (max 100)",
                "- cursor (?after=id) for big / live data"]},
            {"t": "Zod", "c": "purple", "l": [
                "$z.object({ email: z.email(),",
                "$  password: z.string().min(8) })",
                "$schema.safeParse(req.body)",
                "- strips unknown keys (no isAdmin hacks)",
                "$z.coerce.number() for query strings"]},
            {"t": "AppError", "c": "red", "l": [
                "$class AppError extends Error {",
                "$  constructor(status, message, details) }",
                "$throw new AppError(404, 'Note not found')",
                "- operational: show message",
                "!bug: log it, send generic 500"]},
            {"t": "Versioning", "c": "orange", "l": [
                "$app.use('/api/v1', v1Router)",
                "- breaking change = new version"]},
        ],
        "tip": "Validate at the edge (middleware) so services can trust their input.",
    },
    {
        "file": "11-mongodb-mongoose", "day": 11, "title": "MongoDB + Mongoose",
        "sub": "Documents in collections. Mongoose adds schemas, validation and models.",
        "flow": {"label": "Aggregation pipeline:", "steps": ["$match (filter first)", "$group", "$sort / $limit", "$lookup (join)", "$project (shape)"]},
        "cards": [
            {"t": "Schema + Model", "c": "yellow", "l": [
                "$new Schema({ email: { type: String,",
                "$  required: true, unique: true } },",
                "$  { timestamps: true })",
                "$model('User', userSchema) // 'users'"]},
            {"t": "CRUD", "c": "blue", "l": [
                "$Note.create({...})  Note.find({ done: false })",
                "$Note.findById(id)  .sort().skip().limit()",
                "$findByIdAndUpdate(id, data,",
                "$  { new: true, runValidators: true })",
                "$Note.findByIdAndDelete(id)"]},
            {"t": "Embed vs Reference", "c": "green", "l": [
                "- embed: read together, small, bounded",
                "- reference: unbounded, shared, queried alone",
                "!doc limit = 16 MB"]},
            {"t": "populate + lean", "c": "pink", "l": [
                "$.populate('user', 'name email')",
                "- populate = 2nd query, not a real join",
                "$.lean() // plain objects, fast reads"]},
            {"t": "Indexes", "c": "purple", "l": [
                "$schema.index({ user: 1, createdAt: -1 })",
                "- COLLSCAN -> IXSCAN",
                "- index what you filter + sort on",
                "!slows writes, don't index everything"]},
            {"t": "Operators", "c": "orange", "l": [
                "$$gt $gte $lt $lte $ne $in",
                "$$set $inc $push $pull",
                "$$regex for search"]},
        ],
        "tip": "Connect once at startup; Mongoose keeps a connection pool for you.",
    },
    {
        "file": "12-sql-postgres-prisma", "day": 12, "title": "SQL + Postgres + Prisma",
        "sub": "Tables, keys and JOINs. Prisma = schema file + migrations + typed client.",
        "flow": {"label": "Prisma flow:", "steps": ["edit schema.prisma", "prisma migrate dev", "SQL migration in Git", "migrate deploy in prod", "prisma.user.findMany()"]},
        "cards": [
            {"t": "Keys", "c": "yellow", "l": [
                "- primary key: unique row id",
                "- foreign key: points to another table",
                "!Postgres does NOT index FKs for you"]},
            {"t": "JOIN + GROUP BY", "c": "blue", "l": [
                "$SELECT u.name, COUNT(n.id)",
                "$FROM users u LEFT JOIN notes n",
                "$  ON n.user_id = u.id",
                "$GROUP BY u.id HAVING COUNT(n.id) > 1",
                "!WHERE = rows before, HAVING = groups after"]},
            {"t": "Transactions (ACID)", "c": "green", "l": [
                "- Atomic: all or nothing",
                "- Consistent, Isolated, Durable",
                "$prisma.$transaction(async (tx) => {..})",
                "- throw inside = rollback"]},
            {"t": "N+1 problem", "c": "red", "l": [
                "- 1 query for list + 1 per item",
                "$findMany({ include: { notes: true } })",
                "!fix: include / JOIN / IN (...) / DataLoader"]},
            {"t": "Relations", "c": "purple", "l": [
                "- 1-1: FK + UNIQUE",
                "- 1-many: FK on the many side",
                "- many-many: join table"]},
            {"t": "SQL vs NoSQL", "c": "orange", "l": [
                "- SQL: relations, integrity, money, orders",
                "- Mongo: flexible docs, easy sharding",
                "!default: Postgres unless a reason not to"]},
        ],
        "tip": "Subquery: SELECT name FROM users WHERE id IN (SELECT user_id FROM notes WHERE done = false).",
    },
    {
        "file": "13-layering-and-di", "day": 13, "title": "Layers, DI, patterns",
        "sub": "Build the Task Manager API: users, projects, tasks.",
        "flow": {"label": "Layers:", "steps": ["routes", "middleware (auth, validate)", "controller (HTTP)", "service (rules)", "repository (DB)"]},
        "cards": [
            {"t": "Who knows what", "c": "yellow", "l": [
                "- controller: knows HTTP, not DB",
                "- service: knows rules, not HTTP or DB",
                "- repository: knows DB only",
                "!swap DB = rewrite repository only"]},
            {"t": "Dependency injection", "c": "blue", "l": [
                "$function createTaskService({ taskRepo, notifier })",
                "!don't create what you need, ask for it",
                "- tests pass fakes, no DB needed"]},
            {"t": "Patterns in Node", "c": "green", "l": [
                "- Singleton: DB client (require cache)",
                "- Factory: createStorage(type)",
                "- Strategy: sorters[by]",
                "- Observer: EventEmitter",
                "- Chain of resp.: middleware"]},
            {"t": "Feature folders", "c": "pink", "l": [
                "$modules/tasks/ routes controller",
                "$  service repository schema",
                "- everything about tasks in one place"]},
            {"t": "Checklist", "c": "purple", "l": [
                "- /api/v1, plural nouns, right codes",
                "- Zod everywhere, paginate + cap",
                "- AppError + one handler",
                "!ownership checks (403/404)",
                "- indexes on FKs + filters, env config"]},
        ],
        "tip": "Router({ mergeParams: true }) lets a nested router read :projectId from the parent path.",
    },
    {
        "file": "14-week-2-review", "day": 14, "title": "Week 2 review",
        "sub": "Express, REST and databases.",
        "flow": {"label": "Week 2 path:", "steps": ["8 Express", "9 middleware", "10 REST + Zod", "11 Mongo", "12 SQL + Prisma", "13 layers + DI"]},
        "cards": [
            {"t": "Express", "c": "yellow", "l": [
                "- params / query / body",
                "- routes > controllers > services",
                "- Express 5: async errors forwarded"]},
            {"t": "Middleware", "c": "blue", "l": [
                "- order matters",
                "- 404 after routes",
                "- error handler: 4 args, last"]},
            {"t": "REST", "c": "green", "l": [
                "- nouns + methods, /api/v1",
                "- 201 / 204 / 400 / 409",
                "- paginate + cap, Zod, AppError"]},
            {"t": "Mongo", "c": "pink", "l": [
                "- embed vs reference (16 MB)",
                "- populate = 2nd query, lean = fast",
                "- $match first in pipelines"]},
            {"t": "SQL", "c": "purple", "l": [
                "- JOIN, GROUP BY, HAVING",
                "- ACID transactions, migrations",
                "- N+1 -> include / JOIN"]},
            {"t": "Architecture", "c": "orange", "l": [
                "- DI = pass deps in",
                "- ownership checks in services",
                "- app.js vs server.js"]},
        ],
        "tip": "Practice: design 4 endpoints for a new feature in 5 minutes, with status codes.",
    },
]

SPECS += [
    {
        "file": "15-auth-bcrypt-jwt", "day": 15, "title": "Auth: bcrypt + JWT",
        "sub": "Authentication = who are you? Hash passwords, sign tokens, guard routes.",
        "flow": {"label": "Login flow:", "steps": ["POST /login email + password", "find user, bcrypt.compare", "jwt.sign({ sub, role }, 15m)", "client sends Bearer token", "auth middleware: jwt.verify -> req.user"]},
        "cards": [
            {"t": "Passwords", "c": "yellow", "l": [
                "- plain: leaked instantly",
                "- SHA-256: too FAST, no salt, rainbow tables",
                "!bcrypt / argon2: salted + slow",
                "$await bcrypt.hash(pw, 12)",
                "$await bcrypt.compare(pw, hash)"]},
            {"t": "JWT = 3 parts", "c": "blue", "l": [
                "$header.payload.signature",
                "- header: { alg: 'HS256' }",
                "- payload: { sub, role, iat, exp }",
                "!payload is READABLE, not encrypted",
                "- signature stops tampering"]},
            {"t": "Access vs Refresh", "c": "green", "l": [
                "- access: 15 min, every request",
                "- refresh: 7-30 days, only /auth/refresh",
                "!refresh stored (hashed) on server = revocable"]},
            {"t": "Where to store", "c": "pink", "l": [
                "- localStorage: XSS can steal it",
                "- httpOnly cookie: JS can't read it",
                "!httpOnly + Secure + SameSite",
                "- access token in memory"]},
            {"t": "Verify safely", "c": "purple", "l": [
                "$jwt.verify(t, secret, { algorithms: ['HS256'] })",
                "!jwt.decode() does NOT check signature",
                "- TokenExpiredError -> 401"]},
            {"t": "Login rules", "c": "red", "l": [
                "!same error for bad email + bad password",
                "- no secrets in payload",
                "- secret from env, 32+ chars"]},
        ],
        "tip": "Decode a JWT by hand: JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString()).",
    },
    {
        "file": "16-rbac-refresh-oauth", "day": 16, "title": "Roles, refresh, OAuth",
        "sub": "Authorization = what are you allowed to do?",
        "flow": {"label": "Refresh rotation:", "steps": ["access expires -> 401", "POST /auth/refresh (cookie)", "check hash in DB, mark used", "issue NEW access + NEW refresh", "old one reused? revoke family"]},
        "cards": [
            {"t": "RBAC", "c": "yellow", "l": [
                "$const requireRole = (...roles) =>",
                "$  (req, res, next) => roles.includes(",
                "$    req.user.role) ? next() : 403",
                "!+ ownership check in the service (BOLA)"]},
            {"t": "401 vs 403", "c": "blue", "l": [
                "- 401: who are you? (no/bad token)",
                "- 403: I know you, but no",
                "- auth -> requireRole -> owner check"]},
            {"t": "Sessions vs JWT", "c": "green", "l": [
                "- session: id in cookie, data in Redis",
                "!session: instant logout, needs a store",
                "- JWT: stateless, any server verifies",
                "!JWT: hard to revoke -> keep short"]},
            {"t": "Password reset", "c": "pink", "l": [
                "- always 200 'if it exists we emailed'",
                "- random token, store sha256(token)",
                "- 15-60 min expiry, single use",
                "- after reset: revoke all sessions"]},
            {"t": "OAuth 2.0 + OIDC", "c": "purple", "l": [
                "- redirect to Google (client_id, scope, state, PKCE)",
                "- user allows -> back with ?code=",
                "- SERVER swaps code + secret for tokens",
                "!id_token (OIDC) = who the user is",
                "- then issue YOUR own session/JWT"]},
        ],
        "tip": "state param = CSRF protection for the OAuth callback. PKCE = stolen code is useless.",
    },
    {
        "file": "17-security-basics", "day": 17, "title": "API security basics",
        "sub": "OWASP API Top 10, injection, XSS, CSRF, rate limits, headers, config.",
        "cards": [
            {"t": "OWASP API top hits", "c": "red", "l": [
                "!1 BOLA: /orders/6 isn't yours -> check owner",
                "- 2 broken auth: no rate limit, weak tokens",
                "- 3 property level: leaks passwordHash / accepts isAdmin",
                "- 4 no limits: huge pages, uploads",
                "- 5 function level: member calls admin route",
                "- 7 SSRF: fetch(userUrl) hits internal IPs"]},
            {"t": "Injection", "c": "yellow", "l": [
                "$`WHERE email = '${email}'`  // BAD",
                "$query('WHERE email = $1', [email]) // GOOD",
                "!Mongo: { password: { $ne: null } }",
                "- fix: Zod types, bcrypt.compare"]},
            {"t": "XSS vs CSRF", "c": "blue", "l": [
                "- XSS: their script runs on your page",
                "- fix: escape output, CSP, httpOnly",
                "- CSRF: their site uses your cookie",
                "- fix: SameSite cookies, no GET changes"]},
            {"t": "Middleware armor", "c": "green", "l": [
                "$app.use(helmet())",
                "$cors({ origin: allowlist, credentials: true })",
                "$rateLimit({ windowMs: 15m, limit: 100 })",
                "$express.json({ limit: '100kb' })",
                "!login limiter: 5 per 15 min"]},
            {"t": "Config + secrets", "c": "purple", "l": [
                "- .env ignored, .env.example committed",
                "- validate env with Zod, exit(1) if bad",
                "!leaked secret = ROTATE it",
                "- redact tokens in logs"]},
            {"t": "Dependencies", "c": "orange", "l": [
                "$npm audit   npm audit fix",
                "- Dependabot / Renovate",
                "- watch for typosquats"]},
        ],
        "tip": "CORS protects browsers, not your API. Server-side auth on every route is still required.",
    },
    {
        "file": "18-testing", "day": 18, "title": "Testing",
        "sub": "Change code without fear. Test the happy path AND the failing paths.",
        "flow": {"label": "Test pyramid:", "steps": ["many unit tests (fast, fakes)", "some integration (Supertest + test DB)", "few E2E (whole app)"]},
        "cards": [
            {"t": "Unit (Jest / Vitest)", "c": "yellow", "l": [
                "$describe('paginate', () => {",
                "$  it('caps limit', () =>",
                "$    expect(paginate(1, 5000).take).toBe(100))",
                "$})",
                "- Arrange, Act, Assert"]},
            {"t": "Supertest", "c": "blue", "l": [
                "$const res = await request(app)",
                "$  .post('/api/notes').send({})",
                "$expect(res.status).toBe(400)",
                "!import app, no listen()"]},
            {"t": "Failing paths", "c": "red", "l": [
                "!400 invalid, 401 no token, 403 not owner",
                "!404 missing, 409 duplicate",
                "- most bugs live here"]},
            {"t": "Mocking", "c": "green", "l": [
                "$jest.fn().mockResolvedValue(x)",
                "$jest.mock('./email.service')",
                "$jest.spyOn(obj, 'method')",
                "- mock: email, payments, time, 3rd-party",
                "!real test DB for queries"]},
            {"t": "Coverage", "c": "purple", "l": [
                "$jest --coverage",
                "- branch coverage matters most",
                "- 70-80% on logic is healthy",
                "- 100% != bug free"]},
            {"t": "node:test", "c": "orange", "l": [
                "$const { test } = require('node:test')",
                "$const assert = require('node:assert/strict')",
                "$node --test"]},
        ],
        "tip": "Test DB: separate DATABASE_URL, migrate once, wipe tables in beforeEach.",
    },
    {
        "file": "19-async-patterns-performance", "day": 19, "title": "Async patterns + perf",
        "sub": "Combinators, concurrency limits, retries, timeouts, caching, logs, cores.",
        "cards": [
            {"t": "Promise combinators", "c": "yellow", "l": [
                "!all: all succeed, fails FAST",
                "!allSettled: never rejects, status per item",
                "- race: first to settle (timeouts)",
                "- any: first success, AggregateError if all fail"]},
            {"t": "Concurrency limit", "c": "blue", "l": [
                "- 10k requests at once = blocked / crash",
                "- N runners pull from a shared index",
                "$await mapLimit(jobs, 3, worker)",
                "- libs: p-limit, p-map"]},
            {"t": "Retry + backoff", "c": "green", "l": [
                "$delay = base * 2 ** attempt + jitter",
                "- retry: network, 5xx, 429",
                "!don't retry 4xx; idempotent only",
                "- cap attempts"]},
            {"t": "Timeouts", "c": "red", "l": [
                "$fetch(url, { signal: AbortSignal.timeout(3000) })",
                "$controller.abort()",
                "!every outgoing call needs a timeout"]},
            {"t": "Redis cache-aside", "c": "purple", "l": [
                "- 1. get key -> hit? return",
                "- 2. miss: DB, set with EX ttl",
                "- 3. write: del key",
                "- also: sessions, rate limits, queues"]},
            {"t": "Uploads + logs", "c": "orange", "l": [
                "- multer: size + type limits, random names",
                "- prod: S3 / presigned URLs",
                "- pino: JSON logs, levels, redact, reqId"]},
            {"t": "cluster / PM2", "c": "teal", "l": [
                "- 1 process = 1 core",
                "$pm2 start server.js -i max",
                "!workers don't share memory -> Redis",
                "- worker_threads = CPU tasks"]},
        ],
        "tip": "await in forEach doesn't wait. Use for...of (in order) or Promise.all(arr.map()) (parallel).",
    },
    {
        "file": "20-deployment", "day": 20, "title": "Deployment",
        "sub": "Docker, CI, health checks, graceful shutdown, a public URL.",
        "flow": {"label": "Pipeline:", "steps": ["git push", "GitHub Actions: npm ci + test", "Docker build", "migrate deploy", "/health OK -> traffic"]},
        "cards": [
            {"t": "Dockerfile", "c": "yellow", "l": [
                "$FROM node:22-alpine",
                "$COPY package*.json ./",
                "$RUN npm ci --omit=dev",
                "$COPY . .",
                "$USER node",
                "$CMD [\"node\", \"src/server.js\"]",
                "!deps layer before source = cache"]},
            {"t": ".dockerignore", "c": "blue", "l": [
                "$node_modules  .env  .git  coverage",
                "!keeps secrets + wrong binaries out"]},
            {"t": "SIGTERM", "c": "red", "l": [
                "- 1. server.close(): no new connections",
                "- 2. finish in-flight requests",
                "- 3. close DB / Redis",
                "- 4. exit(0), force after 10s",
                "!SIGKILL can't be caught"]},
            {"t": "Health checks", "c": "green", "l": [
                "- /health = liveness (restart if dead)",
                "- /ready = readiness (DB ok? send traffic)"]},
            {"t": "Env per stage", "c": "purple", "l": [
                "- dev / test / prod: same code",
                "- config from env vars (12-factor)",
                "!listen on process.env.PORT"]},
            {"t": "CI (GitHub Actions)", "c": "orange", "l": [
                "- on: push + pull_request",
                "- services: postgres",
                "$npm ci -> migrate -> lint -> test",
                "- branch protection: red CI = no merge"]},
        ],
        "tip": "CMD node (not npm start) so node is PID 1 and receives SIGTERM directly.",
    },
    {
        "file": "21-week-3-review", "day": 21, "title": "Week 3 review",
        "sub": "Auth, security, testing, performance, deployment.",
        "flow": {"label": "Week 3 path:", "steps": ["15 bcrypt + JWT", "16 roles + refresh", "17 security", "18 testing", "19 async + perf", "20 deploy"]},
        "cards": [
            {"t": "Auth", "c": "yellow", "l": [
                "- bcrypt (salt + cost)",
                "- JWT readable, signed",
                "- short access + revocable refresh"]},
            {"t": "Authorization", "c": "blue", "l": [
                "- requireRole + ownership (BOLA)",
                "- rotation + reuse detection",
                "- OAuth code + PKCE, OIDC id_token"]},
            {"t": "Security", "c": "red", "l": [
                "- parameterized queries, Zod types",
                "- helmet, allowlist CORS, rate limit",
                "- validated env, rotate leaks"]},
            {"t": "Testing", "c": "green", "l": [
                "- unit / Supertest / E2E",
                "- failing paths, real test DB",
                "- mock external only"]},
            {"t": "Async + perf", "c": "purple", "l": [
                "- all vs allSettled vs race vs any",
                "- limit, retry + jitter, timeouts",
                "- Redis, pino, cluster"]},
            {"t": "Deploy", "c": "orange", "l": [
                "- cached Docker layers, non-root",
                "- CI on push, /health",
                "- graceful SIGTERM"]},
        ],
        "tip": "Practice the 2-minute deploy pipeline explanation out loud until it's smooth.",
    },
]

SPECS += [
    {
        "file": "22-capstone-design", "day": 22, "title": "Capstone design",
        "sub": "Design first, code second. A small project done properly beats a big unfinished one.",
        "flow": {"label": "Today:", "steps": ["pick a project", "README first", "data model", "endpoints", "repo + Docker + CI"]},
        "cards": [
            {"t": "Pick one", "c": "yellow", "l": [
                "- URL shortener + analytics: caching, perf",
                "- mini e-commerce: transactions, roles",
                "- job board: roles, uploads, search, queues",
                "!pick what you can defend"]},
            {"t": "Data model", "c": "blue", "l": [
                "- User 1-many Link 1-many Click",
                "!Click = own table (unbounded)",
                "- indexes: (userId, createdAt), (linkId, createdAt)"]},
            {"t": "Hot path: GET /:code", "c": "green", "l": [
                "- Redis first, DB fallback",
                "- log click async (queue)",
                "!302 not 301 (keep analytics)"]},
            {"t": "Short codes", "c": "pink", "l": [
                "- 7 chars base62 = 3.5 trillion",
                "- random + unique constraint + retry",
                "- or base62(counter): no collisions, guessable"]},
            {"t": "Setup checklist", "c": "purple", "l": [
                "- README: features, model, endpoints",
                "- schema + first migration",
                "- stub routes (501)",
                "- docker compose + CI green"]},
        ],
        "tip": "Write down every design decision with one 'because'. That list is your interview prep.",
    },
    {
        "file": "23-capstone-build", "day": 23, "title": "Capstone build",
        "sub": "Thin vertical slice first, then widen. Commit after each step.",
        "flow": {"label": "Build order:", "steps": ["auth", "create + list", "hot path + cache", "validation + errors", "tests", "deploy + docs"]},
        "cards": [
            {"t": "Collision retry", "c": "yellow", "l": [
                "$try { create({ code: makeCode() }) }",
                "$catch (e) { if (e.code !== 'P2002') throw e }",
                "- P2002 = Prisma unique violation",
                "- alias taken -> 409"]},
            {"t": "Must-have tests", "c": "blue", "l": [
                "- signup 201 / 409 / 400",
                "- login 200 / 401",
                "- create 201 / 400 / 401 / 409",
                "!other user's link -> 403/404",
                "- redirect 302 / 404 / 410"]},
            {"t": "Frontend hookup", "c": "green", "l": [
                "- CORS_ORIGINS + credentials: true",
                "- access token in memory",
                "- on 401: /auth/refresh, retry once",
                "$fetch(url, { credentials: 'include' })"]},
            {"t": "README", "c": "pink", "l": [
                "- live URL + demo login",
                "- architecture diagram",
                "- stack + WHY, endpoints table",
                "- run in 3 commands, tests",
                "!design decisions + trade-offs"]},
            {"t": "API docs", "c": "purple", "l": [
                "- README table, or",
                "- Postman / Bruno collection, or",
                "- OpenAPI from Zod (Swagger UI)"]},
        ],
        "tip": "Safe raw SQL in Prisma: the tagged template prisma.$queryRaw`... ${value}` is parameterized.",
    },
    {
        "file": "24-realtime-queues-cron-graphql", "day": 24, "title": "Real-time + background work",
        "sub": "Push updates, move slow work out of requests, run things on a schedule.",
        "flow": {"label": "Queue flow:", "steps": ["request", "API adds job, returns 202", "Redis (BullMQ)", "worker process", "retry with backoff / done"]},
        "cards": [
            {"t": "Polling vs SSE vs WS", "c": "yellow", "l": [
                "- polling: ask every N sec (simple)",
                "- SSE: server -> client only, plain HTTP",
                "- WebSocket: both ways (chat, live edit)",
                "!one-way push? SSE. two-way? WS"]},
            {"t": "Socket.io", "c": "blue", "l": [
                "$io.use(authMiddleware)",
                "$socket.join(`user:${id}`)",
                "$io.to(room).emit('notification', data)",
                "!many servers: Redis adapter + sticky"]},
            {"t": "Why a queue", "c": "green", "l": [
                "- survives crashes + deploys",
                "- retries + backoff",
                "- rate limit + concurrency",
                "- scale workers separately"]},
            {"t": "10,000 emails", "c": "pink", "l": [
                "- 202 + one fan-out job",
                "- 1 job per email, jobId = idempotent",
                "- limiter = provider's rate",
                "- failed set = dead letter, track progress"]},
            {"t": "Cron", "c": "purple", "l": [
                "$*/5 * * * *   every 5 min",
                "$0 2 * * *     daily 02:00",
                "!3 instances = runs 3x",
                "- fix: repeatable jobs / platform cron / lock"]},
            {"t": "GraphQL vs REST", "c": "orange", "l": [
                "- 1 endpoint, client picks fields",
                "- fixes over/under-fetching",
                "- harder caching, needs DataLoader (N+1)",
                "- schema + resolvers + mutations"]},
        ],
        "tip": "SSE: Content-Type text/event-stream, write 'data: ...\\n\\n', clean up on req 'close'.",
    },
    {
        "file": "25-interview-question-bank", "day": 25, "title": "Interview question bank",
        "sub": "40 questions. Answer out loud in 30-60 seconds, then check.",
        "cards": [
            {"t": "Runtime", "c": "yellow", "l": [
                "- 1 thread for JS, I/O handed off",
                "- phases + nextTick > promises",
                "- what blocks the loop + fixes",
                "- thread pool: fs, crypto, zlib, dns",
                "- cluster (cores) vs workers (CPU)"]},
            {"t": "Modules + npm", "c": "blue", "l": [
                "- CJS vs ESM (static, live, TLA)",
                "- exports trap, cache, circular",
                "- ^ vs ~, lockfile, npm ci"]},
            {"t": "Streams + memory", "c": "green", "l": [
                "- 4 types, backpressure, pipeline",
                "- leaks: caches, listeners, timers",
                "- heap snapshots, --inspect",
                "- unhandledRejection = log + exit"]},
            {"t": "Express + REST", "c": "pink", "l": [
                "- middleware chain, 4-arg errors",
                "- routes > controllers > services",
                "- PUT vs PATCH, idempotency, Zod"]},
            {"t": "Auth + security", "c": "purple", "l": [
                "- JWT vs sessions, refresh tokens",
                "- bcrypt, httpOnly cookies",
                "- BOLA, injection, XSS, CSRF, CORS"]},
            {"t": "DB + scale", "c": "orange", "l": [
                "- SQL vs NoSQL, N+1, indexes",
                "- cache-aside + invalidation",
                "- stateless + LB + Redis + replicas",
                "- monolith first"]},
        ],
        "tip": "Rapid-fire: 20 questions in 30 minutes. Anything under half marks goes on the re-study list.",
    },
    {
        "file": "26-system-design-basics", "day": 26, "title": "System design basics",
        "sub": "Request flow, scaling, caching, databases, and two classic designs.",
        "flow": {"label": "Request flow:", "steps": ["DNS + TLS", "CDN", "load balancer", "stateless Node servers", "Redis / DB / queue / S3"]},
        "cards": [
            {"t": "Scaling", "c": "yellow", "l": [
                "- vertical: bigger box, has a ceiling",
                "- horizontal: more boxes + LB",
                "!servers must be STATELESS",
                "- LB: round robin, least conn, health checks"]},
            {"t": "Caching layers", "c": "blue", "l": [
                "- browser -> CDN -> Redis -> DB",
                "- cache-aside, write-through, TTL",
                "!hard parts: invalidation, stampede"]},
            {"t": "DB scaling order", "c": "green", "l": [
                "- 1 indexes + queries",
                "- 2 cache, 3 pooling",
                "- 4 read replicas (lag!)",
                "- 5 bigger box, 6 sharding (last)"]},
            {"t": "CAP", "c": "pink", "l": [
                "- partition happens -> pick C or A",
                "- CP: payments, inventory",
                "- AP: feeds, likes, analytics"]},
            {"t": "URL shortener", "c": "purple", "l": [
                "- read heavy (100:1)",
                "- base62 7 chars, unique + retry",
                "- Redis in front, 302, async clicks"]},
            {"t": "Rate limiter", "c": "red", "l": [
                "- fixed window: INCR + EXPIRE",
                "- token bucket: bursts OK",
                "!Redis shared, 429 + Retry-After",
                "- fail open (or closed for login)"]},
        ],
        "tip": "15 min answer: requirements, estimates, API + model, diagram, deep dive, trade-offs.",
    },
    {
        "file": "27-mock-round-1-technical", "day": 27, "title": "Mock round 1: technical",
        "sub": "Theory, output puzzles, live coding. Scored on correctness, speed, explanation.",
        "flow": {"label": "75 minutes:", "steps": ["theory 15 min", "output puzzles 15 min", "live coding 45 min"]},
        "cards": [
            {"t": "Puzzle rules", "c": "yellow", "l": [
                "- sync first (incl. code before 1st await)",
                "- nextTick, then promises",
                "- timeout vs immediate: random in main",
                "- emit is sync, once = first time only"]},
            {"t": "Live coding order", "c": "blue", "l": [
                "- 1 Zod schema (.strict, refine)",
                "- 2 service: 404 then owner 403",
                "- 3 route: auth + validate",
                "- 4 tests: 200, 400, 403, 404"]},
            {"t": "Debug a slow API", "c": "green", "l": [
                "- what changed? (diff, deps, config)",
                "- metrics: CPU, memory, loop lag, DB",
                "- slow logs / traces, EXPLAIN",
                "!roll back first if users hurt"]},
            {"t": "While coding", "c": "pink", "l": [
                "!talk out loud",
                "- happy path, then errors",
                "- assume + say it when stuck",
                "- 5 min at end: run + explain"]},
        ],
        "tip": "CJS destructuring copies the value at that moment; the exports object itself stays live.",
    },
    {
        "file": "28-mock-round-2-full-loop", "day": 28, "title": "Mock round 2: full loop",
        "sub": "Project pitch, system design, behavioral, then fix your 3 weakest areas.",
        "flow": {"label": "90 minutes:", "steps": ["project walk-through 20", "system design 30", "behavioral 20", "gap review 20"]},
        "cards": [
            {"t": "5-minute pitch", "c": "yellow", "l": [
                "- what + why (30s)",
                "- architecture drawing (1m)",
                "- one hard problem + numbers (2m)",
                "- trade-offs (1m), what's next (30s)"]},
            {"t": "STAR stories", "c": "blue", "l": [
                "- Situation, Task, Action, Result",
                "- bug fixed, disagreement, proud of",
                "- learned fast, mistake made",
                "!real stories, numbers in Result"]},
            {"t": "Design prompts", "c": "green", "l": [
                "- notifications for 1M users",
                "- image uploads + thumbnails",
                "!presigned S3 URL + queue + worker + CDN"]},
            {"t": "Gap review", "c": "pink", "l": [
                "- score 14 areas 1-5",
                "- 3 lowest: re-read, redo task",
                "- say interview lines until smooth"]},
            {"t": "Interview day", "c": "purple", "l": [
                "- live URL + demo login work",
                "- architecture in 1 minute",
                "- 15 min: flip all 28 cheat sheets",
                "- questions for them, sleep"]},
        ],
        "tip": "\"I'm not sure, but here's how I'd find out\" beats guessing every time.",
    },
]
