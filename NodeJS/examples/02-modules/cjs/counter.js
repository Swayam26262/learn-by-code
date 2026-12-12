console.log("counter.js loaded"); // prints only once (require cache)

let count = 0;
module.exports = {
    inc: () => ++count,
};
