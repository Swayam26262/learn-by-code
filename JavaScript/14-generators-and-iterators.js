// ============================================================
// 14. ITERATORS & GENERATORS
// Run: node "JavaScript/14-generators-and-iterators.js"
// ============================================================
//
// ITERATOR: an object with a next() method that returns { value, done }.
//   Call next() again and again to get values one by one.
//   done: true means "no more values".
//
// ITERABLE: an object with a [Symbol.iterator]() method that RETURNS an iterator.
//   Arrays, strings, Maps, Sets are iterable. Plain objects are NOT.
//   Anything iterable works with: for...of, spread [...x], destructuring,
//   Array.from(x), new Set(x), Promise.all(x).
//
// GENERATOR: a function* that can PAUSE with `yield` and RESUME later.
//   Calling it doesn't run the body. It returns a generator object,
//   which is BOTH an iterator and an iterable.
//   It's the easy way to write iterators.
//
// Analogy: a normal function is a movie you watch start to finish.
//          A generator is a TV series: you watch one episode (yield),
//          pause, and continue from the same spot whenever you want.


// ---------- 1. Using an iterator by hand ----------

const fruits = ["apple", "mango"];
const it = fruits[Symbol.iterator](); // ask the array for its iterator

console.log("1.", it.next()); // { value: 'apple', done: false }
console.log("1.", it.next()); // { value: 'mango', done: false }
console.log("1.", it.next()); // { value: undefined, done: true }
// for...of just does this loop for you until done is true.


// ---------- 2. Make your own object iterable (no generator) ----------

const range = {
    from: 1,
    to: 4,
    [Symbol.iterator]() {
        let current = this.from;
        const last = this.to;
        return {
            next() {
                if (current <= last) {
                    return { value: current++, done: false };
                }
                return { value: undefined, done: true };
            },
        };
    },
};

console.log("2. for...of:", [...range]); // [ 1, 2, 3, 4 ]
const [first, second] = range;
console.log("2. destructuring:", first, second); // 1 2


// ---------- 3. Same thing with a generator (much shorter) ----------

const range2 = {
    from: 1,
    to: 4,
    *[Symbol.iterator]() {
        for (let i = this.from; i <= this.to; i++) {
            yield i;
        }
    },
};
console.log("3. generator range:", [...range2]); // [ 1, 2, 3, 4 ]


// ---------- 4. How a generator pauses and resumes ----------

function* steps() {
    console.log("   (body starts)");
    yield "step 1";
    console.log("   (resumed after step 1)");
    yield "step 2";
    console.log("   (resumed after step 2)");
    return "finished"; // return value shows up with done: true
}

const gen = steps(); // NOTHING printed yet: the body hasn't started
console.log("4. created generator, body not started");
console.log("4.", gen.next()); // runs until first yield -> { value: 'step 1', done: false }
console.log("4.", gen.next()); // { value: 'step 2', done: false }
console.log("4.", gen.next()); // { value: 'finished', done: true }
console.log("4.", gen.next()); // { value: undefined, done: true }  (stays done)

// Gotcha: for...of and spread IGNORE the `return` value (they stop when done is true)
console.log("4. spread:", [...steps()].length, "values"); // 2 values (no "finished")


// ---------- 5. Lazy and infinite sequences ----------
//
// A generator only computes the next value when you ask for it.
// So an infinite loop inside is fine, as long as you stop asking.

function* idGenerator(prefix) {
    let id = 1;
    while (true) {
        yield `${prefix}-${id++}`;
    }
}
const orderIds = idGenerator("ORD");
console.log("5. ids:", orderIds.next().value, orderIds.next().value, orderIds.next().value); // ORD-1 ORD-2 ORD-3

function* fibonacci() {
    let [a, b] = [0, 1];
    while (true) {
        yield a;
        [a, b] = [b, a + b];
    }
}

// Helper: take the first n values from any iterable
function* take(iterable, n) {
    if (n <= 0) return;
    for (const value of iterable) {
        yield value;
        if (--n <= 0) return; // stop pulling from the infinite source
    }
}
console.log("5. first 10 fibonacci:", [...take(fibonacci(), 10)]); // [ 0, 1, 1, 2, 3, 5, 8, 13, 21, 34 ]

// Lazy pipeline: nothing runs until we pull values out
function* filterGen(iterable, test) {
    for (const v of iterable) if (test(v)) yield v;
}
function* mapGen(iterable, fn) {
    for (const v of iterable) yield fn(v);
}
const evenSquares = take(mapGen(filterGen(fibonacci(), (n) => n % 2 === 0), (n) => n * n), 4);
console.log("5. even fib squared:", [...evenSquares]); // [ 0, 4, 64, 1156 ]


// ---------- 6. Two-way talk: sending values IN with next(value) ----------
//
// `yield` is an expression. Whatever you pass to the NEXT next(x) call
// becomes the result of the yield that paused.
// The first next() just starts the generator, its argument is ignored.

function* conversation() {
    const name = yield "What's your name?";
    const lang = yield `Hi ${name}! Favourite language?`;
    return `${name} likes ${lang}`;
}
const chat = conversation();
console.log("6.", chat.next().value); // What's your name?
console.log("6.", chat.next("Swayam").value); // Hi Swayam! Favourite language?
console.log("6.", chat.next("JavaScript").value); // Swayam likes JavaScript


// ---------- 7. yield* delegates to another iterable ----------

function* inner() {
    yield "b";
    yield "c";
}
function* outer() {
    yield "a";
    yield* inner(); // yields everything from inner()
    yield* ["d", "e"]; // works with any iterable
}
console.log("7. yield*:", [...outer()]); // [ 'a', 'b', 'c', 'd', 'e' ]

// Classic use: walking a tree recursively
function* walk(node) {
    yield node.name;
    for (const child of node.children ?? []) yield* walk(child);
}
const tree = { name: "src", children: [{ name: "app.js" }, { name: "utils", children: [{ name: "math.js" }] }] };
console.log("7. tree walk:", [...walk(tree)]); // [ 'src', 'app.js', 'utils', 'math.js' ]


// ---------- 8. return() and throw(), and cleanup with finally ----------

function* withCleanup() {
    try {
        yield 1;
        yield 2;
        yield 3;
    } finally {
        console.log("   (cleanup ran)"); // runs even if the consumer stops early
    }
}

for (const n of withCleanup()) {
    console.log("8. got", n);
    if (n === 2) break; // break calls gen.return() -> finally runs
}

const g = withCleanup();
g.next();
try {
    g.throw(new Error("bad input")); // throws INSIDE the generator at the paused yield
} catch (err) {
    console.log("8. throw():", err.message); // not caught inside, so it comes back out
}


// ---------- 9. Async generators: for await...of ----------
//
// async function* can await AND yield. Perfect for paginated APIs / streams.

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function* fetchPages(totalPages) {
    for (let page = 1; page <= totalPages; page++) {
        await sleep(100); // pretend network call
        yield { page, items: [`item${page}a`, `item${page}b`] };
    }
}

async function asyncDemo() {
    for await (const { page, items } of fetchPages(3)) {
        console.log(`9. page ${page}:`, items);
    }
}

asyncDemo();

// SUMMARY
// | Term            | What it is                                    | Key API                 |
// |-----------------|-----------------------------------------------|-------------------------|
// | Iterator        | object with next() -> { value, done }         | it.next()               |
// | Iterable        | has [Symbol.iterator]() returning an iterator | for...of, [...x]        |
// | Generator       | function* that pauses at yield                | yield, next(), return() |
// | yield*          | hand over to another iterable                 | yield* other()          |
// | next(value)     | send a value back in, becomes yield's result  | const x = yield ...     |
// | Async generator | async function* + for await...of              | paginated APIs, streams |
// Generators are LAZY: values are made only when asked for.
