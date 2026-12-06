// ============================================================
// 03. LEXICAL SCOPE & CLOSURES
// Run: node "JavaScript/03-closures-and-lexical-scope.js"
// ============================================================
//
// LEXICAL SCOPE = a function can see variables based on where it was
// WRITTEN in the code, not where it is called from.
// ("Lexical" just means "based on where it sits in the code".)
//
// Lookup always goes INSIDE -> OUTSIDE (this is the "scope chain").
// Inner code can see outer variables. Outer code can NOT see inner ones.
//
// CLOSURE = a function REMEMBERS the variables around it,
// even after the outer function has finished running.
// Think of it as a backpack the function carries everywhere.


// ---------- 1. Scope chain: inside -> outside ----------

const country = "India";

function outer() {
    const city = "Pune";

    function inner() {
        const area = "Kothrud";
        console.log("1.", area, city, country); // inner sees all 3
    }

    inner();
    // console.log(area); // Error: outer can't look INSIDE inner
}
outer();


// ---------- 2. "Where written" beats "where called" ----------

const label = "global";

function printLabel() {
    console.log("2.", label); // looks where printLabel was WRITTEN -> global
}

function caller() {
    const label = "caller"; // printLabel does NOT see this
    printLabel();
}
caller(); // "global"


// ---------- 3. Block scope: let/const stay inside {}, var ignores {} ----------

if (true) {
    var v = "var escapes the block";
    let l = "let stays inside";
}
console.log("3.", v);
// console.log(l); // Error: l is not defined


// ---------- 4. Closure: the classic counter ----------

function makeCounter() {
    let count = 0; // private. Nobody outside can touch it directly.

    return function () {
        count++; // still has access, even though makeCounter already returned
        return count;
    };
}

const counterA = makeCounter();
const counterB = makeCounter(); // separate call = separate backpack

console.log("4. A:", counterA()); // 1
console.log("4. A:", counterA()); // 2
console.log("4. B:", counterB()); // 1 (B has its own count)


// ---------- 5. Closure use: private data ----------

function createBankAccount(startingBalance) {
    let balance = startingBalance; // hidden

    return {
        deposit(amount) {
            balance += amount;
            return balance;
        },
        getBalance() {
            return balance;
        },
    };
}

const account = createBankAccount(100);
account.deposit(50);
console.log("5. balance:", account.getBalance()); // 150
console.log("5. direct access:", account.balance); // undefined, it's private!


// ---------- 6. Closure use: function factory ----------

function multiplier(x) {
    return (n) => n * x; // remembers x
}

const double = multiplier(2);
const triple = multiplier(3);
console.log("6.", double(5), triple(5)); // 10 15


// ---------- 7. Classic interview gotcha: var vs let in loops ----------

for (var i = 1; i <= 3; i++) {
    setTimeout(() => console.log("7. var:", i), 0); // 4 4 4
}
for (let j = 1; j <= 3; j++) {
    setTimeout(() => console.log("7. let:", j), 0); // 1 2 3
}
// var -> ONE shared i for the whole loop. By the time the timeouts run, i is 4.
// let -> a NEW j for every loop round, so each closure remembers its own j.

// SUMMARY
// - Lexical scope: what a function can see depends on where it's WRITTEN.
// - Scope chain: look in own scope, then outer, then outer... then global.
// - Closure: a function + the outer variables it remembers.
// - Used for: private data, counters, factories, debounce/throttle (file 08).
