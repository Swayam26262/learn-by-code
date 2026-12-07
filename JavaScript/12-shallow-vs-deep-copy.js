// ============================================================
// 12. SHALLOW COPY vs DEEP COPY
// Run: node "JavaScript/12-shallow-vs-deep-copy.js"
// ============================================================
//
// Recall file 09: primitives are copied by VALUE, objects are shared by REFERENCE.
//   const b = a;  // for an object, b and a point at the SAME thing
//
// So how do you make a real copy?
//
// SHALLOW COPY: a new OUTER object, but nested objects are still SHARED.
//   Only the top level is copied. Like photocopying a folder's index page:
//   the page is new, but it still points to the same files inside.
//   Ways: { ...obj }, Object.assign({}, obj), [...arr], arr.slice(), Array.from(arr)
//
// DEEP COPY: copies EVERYTHING, all the way down. Nothing is shared.
//   Ways: structuredClone(obj)  (built in, the modern answer)
//         JSON.parse(JSON.stringify(obj))  (old trick, loses a lot, see section 4)
//         your own recursive function (the interview question, section 5)


// ---------- 1. Assignment is NOT a copy ----------

const original = { name: "Swayam", address: { city: "Pune" } };
const sameThing = original;
sameThing.name = "Changed";
console.log("1. assignment:", original.name); // Changed (same object!)
original.name = "Swayam"; // put it back


// ---------- 2. Shallow copy: top level is new, nested is shared ----------

const shallow = { ...original }; // or Object.assign({}, original)

shallow.name = "Rahul"; // top level -> only the copy changes
shallow.address.city = "Mumbai"; // nested -> BOTH change (shared object)

console.log("2. original.name:", original.name); // Swayam  (safe)
console.log("2. original.address.city:", original.address.city); // Mumbai  (oops!)
console.log("2. same nested object?", shallow.address === original.address); // true

// Arrays behave the same way
const matrix = [[1, 2], [3, 4]];
const matrixCopy = [...matrix];
matrixCopy[0].push(99);
console.log("2. array shallow copy:", matrix[0]); // [ 1, 2, 99 ]  (inner array shared)

original.address.city = "Pune"; // reset for the next sections


// ---------- 3. Deep copy with structuredClone (use this) ----------
//
// Built into browsers and Node 17+. Handles nested objects, arrays,
// Date, Map, Set, RegExp, and even circular references.
// It does NOT copy functions (throws), DOM nodes, or class prototypes
// (a class instance comes back as a plain object).

const deep = structuredClone(original);
deep.address.city = "Delhi";
console.log("3. structuredClone original:", original.address.city); // Pune (safe)
console.log("3. same nested object?", deep.address === original.address); // false

const rich = { when: new Date("2026-01-01"), tags: new Set(["js"]), map: new Map([["k", 1]]) };
const richCopy = structuredClone(rich);
console.log("3. keeps types:", richCopy.when instanceof Date, richCopy.tags instanceof Set); // true true

try {
    structuredClone({ fn() {} });
} catch (err) {
    console.log("3. functions:", err.name); // DataCloneError
}


// ---------- 4. JSON.parse(JSON.stringify(x)): the old trick and its traps ----------

const tricky = {
    date: new Date("2026-01-01"),
    nothing: undefined,
    fn() {},
    notANumber: NaN,
    big: Infinity,
    set: new Set([1, 2]),
};
const viaJson = JSON.parse(JSON.stringify(tricky));
console.log("4. JSON copy:", viaJson);
// {
//   date: '2026-01-01T00:00:00.000Z',  <- Date became a STRING
//   notANumber: null,                  <- NaN became null
//   big: null,                         <- Infinity became null
//   set: {}                            <- Set became an empty object
// }
// undefined and the function are simply GONE.
// And a circular reference throws: "Converting circular structure to JSON".
// Fine for plain data (numbers, strings, arrays, plain objects). Risky otherwise.


// ---------- 5. Write your own deepClone (interview question) ----------
//
// Recursive idea:
//   - primitive (or function)? -> return it as is
//   - Date / RegExp / Map / Set? -> make a new one of the same kind
//   - array or object? -> make a new empty one, deep clone each value into it
//   - circular reference? -> remember what we've already cloned in a WeakMap
//     (WeakMap so it doesn't keep anything alive, see file 09)

function deepClone(value, seen = new WeakMap()) {
    if (value === null || typeof value !== "object") {
        return value; // primitives and functions
    }

    if (seen.has(value)) return seen.get(value); // already cloned -> reuse (handles cycles)

    if (value instanceof Date) return new Date(value);
    if (value instanceof RegExp) return new RegExp(value.source, value.flags);

    if (value instanceof Map) {
        const copy = new Map();
        seen.set(value, copy);
        value.forEach((v, k) => copy.set(deepClone(k, seen), deepClone(v, seen)));
        return copy;
    }
    if (value instanceof Set) {
        const copy = new Set();
        seen.set(value, copy);
        value.forEach((v) => copy.add(deepClone(v, seen)));
        return copy;
    }

    // Arrays and plain objects (keeps the prototype, so class instances keep their methods)
    const copy = Array.isArray(value) ? [] : Object.create(Object.getPrototypeOf(value));
    seen.set(value, copy); // register BEFORE recursing, or a cycle loops forever

    for (const key of Reflect.ownKeys(value)) {
        // ownKeys also includes Symbol keys
        copy[key] = deepClone(value[key], seen);
    }
    return copy;
}

const nested = {
    user: { name: "Swayam", skills: ["js", "java"] },
    joined: new Date("2026-01-01"),
    greet() {
        return "hi " + this.user.name;
    },
};
nested.self = nested; // circular reference!

const cloned = deepClone(nested);
cloned.user.skills.push("go");

console.log("5. original skills:", nested.user.skills); // [ 'js', 'java' ]  (untouched)
console.log("5. cloned skills:  ", cloned.user.skills); // [ 'js', 'java', 'go' ]
console.log("5. date copied:", cloned.joined instanceof Date, cloned.joined !== nested.joined); // true true
console.log("5. cycle kept:", cloned.self === cloned); // true (points to the CLONE, not the original)
console.log("5. method still works:", cloned.greet()); // hi Swayam


// ---------- 6. Bonus: Object.freeze is shallow too ----------

const config = Object.freeze({ debug: false, db: { host: "localhost" } });
config.debug = true; // ignored (throws in strict mode)
config.db.host = "prod-server"; // nested object is NOT frozen
console.log("6. freeze:", config.debug, config.db.host); // false prod-server

// SUMMARY
// | Method                       | Depth   | Keeps Date/Map/Set | Cycles | Functions |
// |------------------------------|---------|--------------------|--------|-----------|
// | b = a                        | no copy | -                  | -      | -         |
// | { ...a }, Object.assign, [...a] | shallow | (shared)       | -      | shared    |
// | JSON.parse(JSON.stringify)   | deep    | no                 | throws | dropped   |
// | structuredClone(a)           | deep    | yes                | yes    | throws    |
// | custom deepClone             | deep    | if you handle them | WeakMap| kept (shared) |
