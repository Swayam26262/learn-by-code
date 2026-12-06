// ============================================================
// 01. EXECUTION CONTEXT & CALL STACK
// Run: node "JavaScript/01-execution-context-and-call-stack.js"
// ============================================================
//
// EXECUTION CONTEXT = the "box" JS creates to run a piece of code.
// The box holds: the variables, the functions, and the value of `this`.
//
// There are 2 kinds of boxes:
//   1. Global context   -> created ONCE, when the file starts
//   2. Function context -> created EVERY TIME a function is called
//
// Every box is built in 2 phases:
//   Phase 1 (Memory / Creation): JS scans the code first and reserves
//            space for variables and functions. Nothing runs yet.
//            (This is why "hoisting" happens -> see file 02)
//   Phase 2 (Execution): JS runs the code line by line.
//
// CALL STACK = a pile of these boxes. JS only works on the TOP box.
//   - Call a function    -> push a new box on top
//   - Function returns   -> pop that box off
//   Last in, first out. Like a stack of plates.


// ---------- 1. Watching the stack grow and shrink ----------

function first() {
    console.log("first: start");
    second(); // push second() on top. first() WAITS here.
    console.log("first: end"); // runs only after second() is popped
}

function second() {
    console.log("  second: start");
    third();
    console.log("  second: end");
}

function third() {
    console.log("    third: I am on top of the stack");
}

first();

// What the stack looks like over time:
//   [global]
//   [global, first]
//   [global, first, second]
//   [global, first, second, third]   <- third runs
//   [global, first, second]          <- third returned, popped
//   [global, first]                  <- second returned, popped
//   [global]                         <- first returned, popped


// ---------- 2. Every call gets a FRESH box ----------

function counter() {
    let count = 0; // created new on every call
    count++;
    return count;
}

console.log("\ncounter():", counter()); // 1
console.log("counter():", counter()); // 1 again, because the old box was thrown away
// (Want it to remember? That needs a closure. See file 03.)


// ---------- 3. Stack overflow ----------
// A function that calls itself forever keeps pushing boxes
// until the stack is full and JS gives up.

function forever() {
    forever();
}

try {
    forever();
} catch (err) {
    console.log("\nStack overflow:", err.message); // Maximum call stack size exceeded
}

// SUMMARY
// - Execution context = box with variables + functions + `this`.
// - Built in 2 phases: memory first, then execution.
// - Call stack = pile of boxes. Call = push, return = pop.
// - JS has ONE call stack, so it does ONE thing at a time (single-threaded).
