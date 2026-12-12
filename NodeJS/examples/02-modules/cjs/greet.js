function hello(name) {
    return `Hello, ${name}`;
}

// add to the shared object (fine)
exports.hello = hello;

// exports = { hello }; // BROKEN: would only change the local variable
