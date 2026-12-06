// ============================================================
// 07. PROTOTYPES & PROTOTYPAL INHERITANCE
// Run: node "JavaScript/07-prototypes-and-inheritance.js"
// ============================================================
//
// THE BIG IDEA (one sentence):
//   Every object has a hidden link to ANOTHER object, called its PROTOTYPE.
//   If you ask an object for something it doesn't have, JS follows that
//   link and looks there instead.
//
// If the prototype doesn't have it either, JS follows ITS link, and so on,
// until it reaches null. This chain of links is the PROTOTYPE CHAIN.
//
// Analogy: you need a pen.
//   You check your own bag   -> not there
//   You ask your parent      -> not there
//   You ask your grandparent -> found it! Use that one.
//   Nobody has it            -> undefined
//
// That's all "inheritance" means in JS: objects BORROWING from other objects
// through this chain. There is no copying.


// ---------- 1. You already use prototypes every day ----------

const arr = [1, 2, 3];
arr.push(4); // where does push come from? arr doesn't have it!

console.log("1. arr has its own push?", arr.hasOwnProperty("push")); // false
console.log("1. push lives in Array.prototype?", Array.prototype.hasOwnProperty("push")); // true
console.log("1. arr's prototype is Array.prototype?", Object.getPrototypeOf(arr) === Array.prototype); // true

// The chain: arr -> Array.prototype -> Object.prototype -> null
// That's why arr.push (from Array.prototype) AND arr.hasOwnProperty
// (from Object.prototype) both work.


// ---------- 2. Making the link yourself with Object.create ----------

const animal = {
    eats: true,
    walk() {
        return `${this.name} is walking`;
    },
};

const dog = Object.create(animal); // new empty object whose prototype is animal
dog.name = "Tommy";
dog.barks = true;

console.log("\n2. dog.barks:", dog.barks); // true  (own property)
console.log("2. dog.eats:", dog.eats); // true  (borrowed from animal)
console.log("2. dog.walk():", dog.walk()); // "Tommy is walking"
// walk lives in animal, but `this` is still dog. Why? dog is LEFT OF THE DOT (file 06).
console.log("2. dog's own keys:", Object.keys(dog)); // ['name', 'barks'] only


// ---------- 3. Shadowing: your own property wins ----------

dog.eats = "only bones"; // creates an OWN property on dog. animal is not touched.
console.log("\n3. dog.eats:", dog.eats); // "only bones"
console.log("3. animal.eats:", animal.eats); // true (unchanged)
// Reading goes UP the chain. Writing always happens on the object itself.


// ---------- 4. The confusing names: __proto__ vs .prototype ----------
//
//   obj.__proto__   -> EVERY object has this. It's the link UP to its prototype.
//                      (Old way. Prefer Object.getPrototypeOf(obj).)
//
//   Fn.prototype    -> only FUNCTIONS have this. It's NOT Fn's own prototype.
//                      It's the object that will BECOME the prototype of
//                      everything created with `new Fn()`.
//
// Think of Fn.prototype as a "shared toolbox" handed to every object Fn builds.


// ---------- 5. Constructor functions + prototype ----------

function Person(name) {
    this.name = name; // own data: each person gets their own name
}

// shared methods: put them in the toolbox ONCE
Person.prototype.greet = function () {
    return `Hi, I'm ${this.name}`;
};

const p1 = new Person("Swayam");
const p2 = new Person("Amit");

console.log("\n5.", p1.greet(), "|", p2.greet());
console.log("5. same greet function shared?", p1.greet === p2.greet); // true
console.log("5. p1's prototype is Person.prototype?", Object.getPrototypeOf(p1) === Person.prototype); // true

// Why not put greet inside the constructor? Every object would get its OWN copy.
function WastefulPerson(name) {
    this.name = name;
    this.greet = function () {
        return `Hi, I'm ${this.name}`;
    };
}
const w1 = new WastefulPerson("A");
const w2 = new WastefulPerson("B");
console.log("5. wasteful copies shared?", w1.greet === w2.greet); // false (1000 people = 1000 copies)


// ---------- 6. What `new` actually does (4 steps) ----------
//   1. Make an empty object {}
//   2. Link its prototype to Person.prototype
//   3. Run Person with `this` = that new object
//   4. Return the object
// We can build our own `new` to prove it:

function myNew(Constructor, ...args) {
    const obj = Object.create(Constructor.prototype); // steps 1 + 2
    Constructor.apply(obj, args); // step 3 (apply from file 06!)
    return obj; // step 4
}

const p3 = myNew(Person, "Riya");
console.log("\n6. myNew:", p3.greet()); // "Hi, I'm Riya"


// ---------- 7. Prototypal inheritance (the old, manual way) ----------

function Employee(name, role) {
    Person.call(this, name); // run the parent constructor on THIS object (call!)
    this.role = role;
}

// Make Employee's toolbox link to Person's toolbox
Employee.prototype = Object.create(Person.prototype);
Employee.prototype.constructor = Employee; // repair the pointer we just overwrote

Employee.prototype.work = function () {
    return `${this.name} works as a ${this.role}`;
};

const emp = new Employee("Swayam", "Developer");
console.log("\n7.", emp.greet()); // from Person.prototype
console.log("7.", emp.work()); // from Employee.prototype
// Chain: emp -> Employee.prototype -> Person.prototype -> Object.prototype -> null


// ---------- 8. class: the SAME thing, nicer syntax ----------

class Animal {
    constructor(name) {
        this.name = name;
    }
    speak() {
        // goes into Animal.prototype automatically
        return `${this.name} makes a sound`;
    }
}

class Cat extends Animal {
    // extends = links Cat.prototype -> Animal.prototype
    speak() {
        return `${super.speak()}: meow`; // super = look in the parent's toolbox
    }
}

const kitty = new Cat("Kitty");
console.log("\n8.", kitty.speak());
console.log("8. typeof Animal:", typeof Animal); // "function". A class is a function underneath!
console.log("8. Cat.prototype -> Animal.prototype?", Object.getPrototypeOf(Cat.prototype) === Animal.prototype); // true


// ---------- 9. instanceof just walks the chain ----------

console.log("\n9. kitty instanceof Cat:", kitty instanceof Cat); // true
console.log("9. kitty instanceof Animal:", kitty instanceof Animal); // true
console.log("9. kitty instanceof Array:", kitty instanceof Array); // false
// "Is Animal.prototype anywhere in kitty's chain?" -> yes -> true


// ---------- 10. Print the whole chain ----------

function showChain(obj) {
    const steps = [];
    let current = Object.getPrototypeOf(obj);
    while (current !== null) {
        steps.push(current.constructor.name + ".prototype");
        current = Object.getPrototypeOf(current);
    }
    steps.push("null");
    return steps.join(" -> ");
}

console.log("\n10. kitty:", showChain(kitty)); // Cat.prototype -> Animal.prototype -> Object.prototype -> null
console.log("10. emp:  ", showChain(emp));
console.log("10. arr:  ", showChain(arr));


// ---------- 11. Adding to built-in prototypes (understand it, don't do it) ----------

Array.prototype.last = function () {
    return this[this.length - 1];
};
console.log("\n11. [1, 2, 3].last():", [1, 2, 3].last()); // 3. EVERY array got it instantly!
delete Array.prototype.last; // clean up
// This proves arrays borrow from Array.prototype. But in real code, don't
// change built-ins: it can clash with libraries or future JS features.

// SUMMARY
// - Every object has a hidden link to its prototype (Object.getPrototypeOf).
// - Missing property? JS walks UP the chain until it finds it or hits null.
// - Reading walks up the chain. Writing always lands on the object itself.
// - Fn.prototype = the shared toolbox for objects made with `new Fn()`.
// - Put data in the constructor (this.x) and methods on the prototype (shared).
// - class / extends / super = nicer syntax for the exact same prototype chain.
