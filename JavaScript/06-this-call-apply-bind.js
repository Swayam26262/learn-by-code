// ============================================================
// 06. this, call, apply & bind
// Run: node "JavaScript/06-this-call-apply-bind.js"
// ============================================================
//
// `this` = "which object is this function working for right now?"
//
// THE TWO RULES:
//   Regular function -> `this` = whatever is LEFT OF THE DOT when it is CALLED
//   Arrow function   -> has NO `this` of its own. It BORROWS `this` from the
//                       code around where it was WRITTEN.
//
//   Regular asks: "who CALLED me?"
//   Arrow asks:   "where was I WRITTEN?"
//
// call / apply / bind let YOU choose `this` instead of relying on the dot:
//   fn.call(obj, a, b)     -> run NOW, args one by one     (Call = Commas)
//   fn.apply(obj, [a, b])  -> run NOW, args as an array    (Apply = Array)
//   fn.bind(obj, a, b)     -> DON'T run. Return a NEW function with `this` locked.


// ---------- 1. Regular method: left of the dot ----------

const user = {
    name: "Swayam",
    regular() {
        return this.name;
    },
    arrow: () => this.name, // written at the top of the file, not inside a function
};

console.log("1. user.regular():", user.regular()); // "Swayam" (user is left of the dot)


// ---------- 2. Arrow as a method: doesn't work ----------

console.log("2. user.arrow():", user.arrow()); // undefined
// The object's { } is NOT a scope. The arrow looks outward to the top of
// the file, where `this` is an empty object in Node. So: undefined.
// Lesson: don't use arrow functions as object methods.


// ---------- 3. Losing `this` ----------

const lost = user.regular; // copied the function away from its object
console.log("3. lost():", lost()); // undefined. Nothing is left of the dot now!
// (Happens a lot when passing methods as callbacks: setTimeout(user.regular, 100))


// ---------- 4. call / apply / bind ----------

function greet(city, country) {
    return `Hi, I'm ${this.name} from ${city}, ${country}`;
}

const person = { name: "Amit" };

console.log("4. call: ", greet.call(person, "Pune", "India"));
console.log("4. apply:", greet.apply(person, ["Pune", "India"]));

const greetAmit = greet.bind(person, "Pune", "India"); // nothing runs yet
console.log("4. bind: ", greetAmit()); // runs now


// ---------- 5. Fixing the lost `this` with bind ----------

const fixed = user.regular.bind(user);
console.log("5. fixed():", fixed()); // "Swayam"

// bind is permanent: you can't re-bind a bound function
const tryAgain = fixed.bind({ name: "Someone else" });
console.log("5. rebind attempt:", tryAgain()); // still "Swayam"


// ---------- 6. Arrow functions ignore call / apply / bind ----------

console.log("6. arrow.call(user):", user.arrow.call(user)); // still undefined


// ---------- 7. Where arrows SHINE: callbacks inside methods ----------

const team = {
    name: "Swayam",
    friends: ["Amit", "Riya"],

    withRegular() {
        this.friends.forEach(function (f) {
            // forEach calls this function with nothing left of the dot,
            // so it gets its own empty `this`
            console.log("7. regular callback:", this?.name, "knows", f);
        });
    },

    withArrow() {
        this.friends.forEach((f) => {
            // arrow borrows `this` from withArrow(), where this = team
            console.log("7. arrow callback:  ", this.name, "knows", f);
        });
    },
};

team.withRegular(); // undefined knows ...
team.withArrow(); // Swayam knows ...


// ---------- 8. `new` sets `this` to the brand new object ----------

function Car(brand) {
    this.brand = brand; // `this` = the new object being built
}
const car = new Car("Tata");
console.log("8. new:", car.brand); // "Tata"  (more on this in file 07)


// ---------- 9. Handy real use: borrowing methods ----------

const numbers = [5, 1, 9, 3];
console.log("9. Math.max.apply:", Math.max.apply(null, numbers)); // 9
// (Modern way: Math.max(...numbers))

// SUMMARY: how to find `this`, in priority order
// 1. Arrow function?          -> borrowed from where it was written. Nothing changes it.
// 2. Called with `new`?       -> the new object
// 3. call / apply / bind?     -> the object you passed
// 4. obj.method()?            -> obj (left of the dot)
// 5. Plain call fn()?         -> undefined in strict mode / global object otherwise
