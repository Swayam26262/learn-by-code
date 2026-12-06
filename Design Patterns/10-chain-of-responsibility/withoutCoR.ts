class RequestProcessor {
    processRequest(request: any) {

        if (!request.isAuthenticated) {
            throw new Error("Unauthorized");
        }

        if (!request.isAdmin) {
            throw new Error("Forbidden");
        }

        if (request.requestCount > 100) {
            throw new Error("Too many requests");
        }

        if (!request.body) {
            throw new Error("Invalid request");
        }

        console.log("Processing request...");
    }
}

// This works, but imagine adding:
// - Logging
// - CORS checks
// - IP blocking
// - Fraud detection
// - API key verification
// Your processRequest() method keeps growing.

// It becomes difficult to maintain and test.

// The solution: Give every processing step its own handler