# Day 11: MongoDB + Mongoose

![Day 11 cheat sheet](sketches/11-mongodb-mongoose.svg)

## 1. MongoDB in plain words

MongoDB stores **documents** (JSON-like objects, saved as BSON) inside **collections**.

| SQL word | MongoDB word |
|---|---|
| database | database |
| table | **collection** |
| row | **document** |
| column | field |
| primary key | `_id` (ObjectId, auto-created) |
| JOIN | `$lookup` / Mongoose `populate` |

```js
// one document in the "users" collection
{
  _id: ObjectId("665f1c..."),
  name: "Swayam",
  email: "swayam@example.com",
  skills: ["node", "react"],          // arrays are normal
  address: { city: "Pune" },          // nested objects are normal
  createdAt: ISODate("2026-12-12T10:00:00Z")
}
```

No fixed schema in the database itself. **Mongoose** adds schemas in your Node code.

Setup: local install, Docker (`docker run -d -p 27017:27017 mongo`), or a free **MongoDB Atlas** cluster.

```
npm i mongoose
```

## 2. Connect

```js
// db.js
const mongoose = require("mongoose");

async function connectDB() {
    await mongoose.connect(process.env.MONGO_URI); // e.g. mongodb://127.0.0.1:27017/notes
    console.log("MongoDB connected");
}
module.exports = connectDB;
```

```js
// server.js
connectDB().then(() => app.listen(3000)).catch((err) => {
    console.error(err);
    process.exit(1);
});
```

Connect **once** at startup; Mongoose keeps a **connection pool** and reuses it (require cache = singleton, Day 2).

## 3. Schema and Model

```js
// models/user.model.js
const { Schema, model } = require("mongoose");

const userSchema = new Schema(
    {
        name: { type: String, required: true, trim: true },
        email: { type: String, required: true, unique: true, lowercase: true },
        password: { type: String, required: true, select: false }, // hidden by default
        role: { type: String, enum: ["member", "admin"], default: "member" },
    },
    { timestamps: true }, // adds createdAt, updatedAt
);

module.exports = model("User", userSchema); // collection name: "users"
```

```js
// models/note.model.js
const { Schema, model } = require("mongoose");

const noteSchema = new Schema(
    {
        text: { type: String, required: true, maxlength: 500 },
        done: { type: Boolean, default: false },
        tags: [String],
        user: { type: Schema.Types.ObjectId, ref: "User", required: true }, // reference
    },
    { timestamps: true },
);

noteSchema.index({ user: 1, createdAt: -1 }); // compound index for "my notes, newest first"

module.exports = model("Note", noteSchema);
```

**Schema** = shape + rules. **Model** = the class you use to query a collection.

## 4. CRUD

```js
const Note = require("./models/note.model");

// Create
const note = await Note.create({ text: "learn mongo", user: userId });

// Read
await Note.find({ user: userId, done: false });          // array
await Note.findById(id);                                 // one or null
await Note.findOne({ text: "learn mongo" });
await Note.find({ tags: "work" }).sort({ createdAt: -1 }).skip(0).limit(20);
await Note.find().select("text done");                   // only these fields
await Note.countDocuments({ user: userId });

// Query operators
await Note.find({ createdAt: { $gte: new Date("2026-12-01") } }); // $gt $gte $lt $lte $ne
await Note.find({ tags: { $in: ["work", "urgent"] } });
await Note.find({ text: { $regex: "milk", $options: "i" } });

// Update
await Note.findByIdAndUpdate(id, { done: true }, { new: true, runValidators: true });
await Note.updateMany({ user: userId }, { $set: { done: true } });
await Note.updateOne({ _id: id }, { $push: { tags: "new" }, $inc: { views: 1 } });

// Delete
await Note.findByIdAndDelete(id);
await Note.deleteMany({ done: true });
```

- `{ new: true }` returns the **updated** document (default returns the old one).
- `runValidators: true`: updates **skip schema validation** unless you turn this on.
- An invalid id string throws a **CastError**; handle it as a 400/404.

## 5. Indexes

Without an index, MongoDB scans **every document** (COLLSCAN). With one, it jumps straight to matches (IXSCAN).

```js
userSchema.index({ email: 1 }, { unique: true });   // also created by unique: true
noteSchema.index({ user: 1, createdAt: -1 });        // compound
noteSchema.index({ text: "text" });                  // full-text search
```

- Index fields you **filter and sort on often**.
- Compound index order matters: `{ user, createdAt }` helps "filter by user, sort by date", but not "filter by date only".
- Indexes make **writes slower** and use memory. Don't index everything.
- Check with `Note.find({...}).explain("executionStats")`.

## 6. Embedding vs referencing

**Embed** (put it inside the document):

```js
{ _id: 1, title: "Post", comments: [{ text: "nice", by: "A" }, { text: "cool", by: "B" }] }
```

**Reference** (store the id, keep separate collection):

```js
{ _id: 1, text: "note", user: ObjectId("665f...") }  // like a foreign key
```

| Embed when | Reference when |
|---|---|
| data is **read together** always | data is used **on its own** too |
| "has a few" (address, a few comments) | "has many / unbounded" (user's 10,000 notes) |
| child never needs its own queries | many-to-many (students <-> courses) |
| small, rarely changes | shared by many parents, changes often |

Remember: a document max is **16 MB**. Unbounded arrays (all orders of a user) must be **referenced**.

## 7. populate (join referenced docs)

```js
const notes = await Note.find({ done: false }).populate("user", "name email");
// note.user is now { _id, name, email } instead of just an ObjectId
```

`populate` runs **a second query** behind the scenes (not a real DB join). Fine for small lists, but watch out for nested populates on huge lists.

## 8. lean queries

```js
const notes = await Note.find({ user: userId }).lean();
```

Returns **plain JS objects** instead of full Mongoose documents: much **faster and less memory**, but no `.save()`, no virtuals, no getters. Use `.lean()` for **read-only** API responses.

## 9. Aggregation pipeline

A list of **stages**; documents flow through them like a stream.

```js
// count notes per user, with the user's name, most notes first
const stats = await Note.aggregate([
    { $match: { done: false } },                          // WHERE
    { $group: { _id: "$user", count: { $sum: 1 } } },     // GROUP BY user
    { $sort: { count: -1 } },                             // ORDER BY
    { $limit: 10 },
    { $lookup: {                                          // JOIN users
        from: "users", localField: "_id", foreignField: "_id", as: "user" } },
    { $unwind: "$user" },                                 // array -> object
    { $project: { _id: 0, name: "$user.name", count: 1 } }, // SELECT
]);
// [ { count: 12, name: 'Swayam' }, { count: 3, name: 'Riya' } ]
```

Common stages: `$match`, `$group`, `$sort`, `$limit`, `$skip`, `$project`, `$lookup`, `$unwind`, `$count`. Put `$match` **first** so indexes are used and fewer docs flow through.

## 10. Hooks and methods (useful later for auth)

```js
userSchema.pre("save", async function () {
    if (!this.isModified("password")) return;
    this.password = await bcrypt.hash(this.password, 12);
});

userSchema.methods.checkPassword = function (plain) {
    return bcrypt.compare(plain, this.password);
};
```

## Interview lines

- "MongoDB stores **documents** in **collections**; Mongoose adds **schemas, validation and models** on top."
- "I **embed** data that's read together and bounded, and **reference** data that's large, unbounded, shared or queried on its own. Documents are capped at **16 MB**."
- "`populate` does a **second query**, not a real join; for analytics I use the aggregation pipeline with `$lookup`."
- "**Indexes** turn collection scans into index scans. I index fields I filter and sort on, and I know they slow down writes."
- "I use **`.lean()`** for read-only queries because plain objects are much faster than hydrated documents."
- "Update queries **skip validators** unless `runValidators: true`, and need `{ new: true }` to return the updated doc."
