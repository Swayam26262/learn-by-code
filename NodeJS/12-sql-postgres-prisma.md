# Day 12: SQL + PostgreSQL + Prisma

![Day 12 cheat sheet](sketches/12-sql-postgres-prisma.svg)

## 1. Relational database in plain words

Data lives in **tables** (rows and columns) with a **fixed schema**. Tables are linked with **keys**.

```
users                              notes
+----+--------+-----------------+  +----+---------------+------+---------+
| id | name   | email           |  | id | text          | done | user_id |
+----+--------+-----------------+  +----+---------------+------+---------+
| 1  | Swayam | s@example.com   |  | 1  | learn sql     | f    | 1       |
| 2  | Riya   | r@example.com   |  | 2  | buy milk      | t    | 1       |
+----+--------+-----------------+  | 3  | gym           | f    | 2       |
                                   +----+---------------+------+---------+
```

- **Primary key** (`id`): unique id of each row.
- **Foreign key** (`user_id`): points to a row in another table. The DB **refuses** a note whose `user_id` doesn't exist.
- **Constraints**: `NOT NULL`, `UNIQUE`, `CHECK`, `DEFAULT`.

Run Postgres locally: `docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=pass postgres`

## 2. SQL you must be able to write

```sql
CREATE TABLE users (
  id         SERIAL PRIMARY KEY,
  name       TEXT NOT NULL,
  email      TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE notes (
  id      SERIAL PRIMARY KEY,
  text    TEXT NOT NULL,
  done    BOOLEAN DEFAULT false,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE
);

INSERT INTO users (name, email) VALUES ('Swayam', 's@example.com');
SELECT id, text FROM notes WHERE done = false ORDER BY id DESC LIMIT 10 OFFSET 0;
UPDATE notes SET done = true WHERE id = 2;
DELETE FROM notes WHERE id = 3;
```

### JOINs

```sql
-- INNER JOIN: only rows that match in both tables
SELECT u.name, n.text
FROM notes n
JOIN users u ON u.id = n.user_id;

-- LEFT JOIN: all users, even those with no notes (text = NULL)
SELECT u.name, n.text
FROM users u
LEFT JOIN notes n ON n.user_id = u.id;
```

### GROUP BY + HAVING

```sql
-- notes per user, only users with more than 1 note
SELECT u.name, COUNT(n.id) AS note_count
FROM users u
LEFT JOIN notes n ON n.user_id = u.id
GROUP BY u.id, u.name
HAVING COUNT(n.id) > 1
ORDER BY note_count DESC;
```

`WHERE` filters **rows before** grouping, `HAVING` filters **groups after**.

### Subquery

```sql
-- users who have at least one unfinished note
SELECT name FROM users
WHERE id IN (SELECT user_id FROM notes WHERE done = false);

-- notes longer than the average note length
SELECT text FROM notes
WHERE length(text) > (SELECT AVG(length(text)) FROM notes);
```

## 3. Relations

| Type | Example | How |
|---|---|---|
| One-to-one | user <-> profile | FK + `UNIQUE` on profile.user_id |
| One-to-many | user -> notes | FK on the "many" side (`notes.user_id`) |
| Many-to-many | students <-> courses | **join table** `enrollments(student_id, course_id)` |

## 4. Indexes

```sql
CREATE INDEX idx_notes_user_id ON notes(user_id);
CREATE INDEX idx_notes_user_created ON notes(user_id, created_at DESC);
EXPLAIN ANALYZE SELECT * FROM notes WHERE user_id = 1; -- Seq Scan vs Index Scan
```

Primary keys and `UNIQUE` columns get indexes automatically. **Foreign keys do NOT** in Postgres: index them yourself.

## 5. Transactions and ACID

A **transaction** = several statements that succeed **all together or not at all**.

```sql
BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 1;
UPDATE accounts SET balance = balance + 500 WHERE id = 2;
COMMIT;   -- or ROLLBACK; if anything failed
```

| Letter | Meaning |
|---|---|
| **A**tomicity | all or nothing |
| **C**onsistency | constraints always hold (no negative balance if CHECK says so) |
| **I**solation | concurrent transactions don't see each other's half-done work |
| **D**urability | once committed, it survives a crash |

## 6. Prisma (ORM)

Prisma = you describe tables in a **schema file**, it creates **migrations** and a **type-safe client**.

```
npm i -D prisma
npm i @prisma/client @prisma/adapter-pg
npx prisma init
```

> Prisma's setup files change between major versions (v7 uses `prisma.config.ts` and a driver adapter). The **schema language and query API below stay the same**. Follow the output of `npx prisma init` for your version.

```prisma
// prisma/schema.prisma
generator client {
  provider = "prisma-client"
  output   = "../generated/prisma"
}

datasource db {
  provider = "postgresql"
}

model User {
  id        Int      @id @default(autoincrement())
  name      String
  email     String   @unique
  role      Role     @default(MEMBER)
  notes     Note[]                       // one-to-many
  createdAt DateTime @default(now())
}

model Note {
  id        Int      @id @default(autoincrement())
  text      String
  done      Boolean  @default(false)
  user      User     @relation(fields: [userId], references: [id], onDelete: Cascade)
  userId    Int
  createdAt DateTime @default(now())

  @@index([userId, createdAt])
}

enum Role {
  MEMBER
  ADMIN
}
```

### Migrations

```
npx prisma migrate dev --name add_notes   # dev: create SQL migration + apply it
npx prisma migrate deploy                 # prod/CI: apply pending migrations only
npx prisma studio                         # browse data in the browser
```

A **migration** is a versioned SQL file in `prisma/migrations/` that's **committed to Git**. Every environment applies the same migrations in order, so DB schemas never drift.

### Queries

```js
// Prisma 7 style client (generated into ../generated/prisma)
const { PrismaClient } = require("../generated/prisma/client");
const { PrismaPg } = require("@prisma/adapter-pg");

const prisma = new PrismaClient({
    adapter: new PrismaPg({ connectionString: process.env.DATABASE_URL }),
});

// Create
const user = await prisma.user.create({ data: { name: "Swayam", email: "s@example.com" } });

// Create with nested relation
await prisma.user.create({
    data: { name: "Riya", email: "r@example.com", notes: { create: [{ text: "gym" }] } },
});

// Read
await prisma.note.findMany({
    where: { userId: 1, done: false, text: { contains: "milk", mode: "insensitive" } },
    orderBy: { createdAt: "desc" },
    skip: 0,
    take: 20,
    select: { id: true, text: true },
});
await prisma.user.findUnique({ where: { email: "s@example.com" }, include: { notes: true } });

// Update / delete
await prisma.note.update({ where: { id: 2 }, data: { done: true } });
await prisma.note.deleteMany({ where: { done: true } });

// Group by
await prisma.note.groupBy({ by: ["userId"], _count: { _all: true } });
```

### Transactions in Prisma

```js
// 1. Array form: independent queries, all-or-nothing
await prisma.$transaction([
    prisma.account.update({ where: { id: 1 }, data: { balance: { decrement: 500 } } }),
    prisma.account.update({ where: { id: 2 }, data: { balance: { increment: 500 } } }),
]);

// 2. Interactive form: logic in between, throw to roll back
await prisma.$transaction(async (tx) => {
    const from = await tx.account.update({
        where: { id: 1 },
        data: { balance: { decrement: 500 } },
    });
    if (from.balance < 0) throw new Error("Insufficient funds"); // rolls back everything
    await tx.account.update({ where: { id: 2 }, data: { balance: { increment: 500 } } });
});
```

## 7. The N+1 problem

```js
// BAD: 1 query for users + N queries for notes (100 users = 101 queries)
const users = await prisma.user.findMany();
for (const u of users) {
    u.notes = await prisma.note.findMany({ where: { userId: u.id } });
}

// GOOD: 2 queries total (Prisma batches the relation)
const users = await prisma.user.findMany({ include: { notes: true } });
```

Same problem in Mongoose (query in a loop) and in GraphQL resolvers. Fix with `include`/`populate`, a JOIN, `WHERE id IN (...)`, or DataLoader.

## 8. SQL vs NoSQL

| | SQL (Postgres, MySQL) | NoSQL document (MongoDB) |
|---|---|---|
| Schema | fixed, enforced by DB | flexible per document |
| Relations | **JOINs, foreign keys** | embed or reference, `$lookup` |
| Transactions | strong ACID, core feature | supported (multi-doc since 4.0), used less |
| Scaling | vertical first, read replicas | horizontal **sharding** built in |
| Great for | money, orders, inventory, anything relational | catalogs, content, logs, fast-changing shapes |

Default answer in interviews: **"Postgres unless there's a reason not to"**, because most business data is relational and needs integrity. Pick Mongo for flexible/nested documents or very high write scale.

## Interview lines

- "Primary keys identify rows, **foreign keys** enforce relationships. In Postgres, foreign keys **aren't indexed automatically**."
- "`WHERE` filters rows before grouping, `HAVING` filters groups after."
- "A **transaction** is all-or-nothing: **ACID** = atomicity, consistency, isolation, durability. In Prisma I use `$transaction`."
- "**Migrations** are versioned schema changes committed to Git: `migrate dev` locally, `migrate deploy` in production."
- "The **N+1 problem** is one query for a list plus one per item. I fix it with `include`/JOINs or batching."
- "I choose **SQL** for relational data needing integrity, **MongoDB** for flexible document shapes or easy horizontal scaling."
