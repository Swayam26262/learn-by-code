
// Step 1: Define the AppRequest
// First, let's define what information our handlers will receive.
// Why an interface?
// Because every handler needs to receive the same type of AppRequest.
interface AppRequest {
    isAuthenticated: boolean;
    isAdmin: boolean;
    AppRequestCount: number;
    body: any;
}

// Step 2: Create the Handler interface
interface Handler {
    setNext(handler: Handler): Handler; //This method connects the current handler to the next handler.
    handle(AppRequest: AppRequest): void; //This is where the actual processing happens.
}

// Step 3: Create an abstract BaseHandler
// One important distinction: this base implementation simply forwards the AppRequest. Concrete handlers will override handle() to perform their own checks first.
abstract class BaseHandler implements Handler {

    private nextHandler: Handler | null = null;

    setNext(handler: Handler): Handler {
        this.nextHandler = handler;
        return handler;
    }

    handle(AppRequest: AppRequest): void {
        this.nextHandler?.handle(AppRequest);
        //The ?. is optional chaining.
        // It means:
        // if (this.nextHandler !== null) {
        //     this.nextHandler.handle(AppRequest);
        // }
    }
}

// Step 4: Create concrete handlers

// A. AuthenticationHandler
class AuthenticationHandler extends BaseHandler {

    handle(AppRequest: AppRequest): void {

        console.log("Checking authentication...");

        if (!AppRequest.isAuthenticated) {
            console.log("Authentication failed!");
            return;
        }

        console.log("Authentication successful!");

        super.handle(AppRequest);
    }
}

// B. AuthorizationHandler
class AuthorizationHandler extends BaseHandler {

    handle(AppRequest: AppRequest): void {

        console.log("Checking authorization...");

        if (!AppRequest.isAdmin) {
            console.log("Access denied!");
            return;
        }

        console.log("Authorization successful!");

        super.handle(AppRequest);
    }
}

// C. RateLimitHandler
class RateLimitHandler extends BaseHandler {

    handle(AppRequest: AppRequest): void {

        console.log("Checking rate limit...");

        if (AppRequest.AppRequestCount > 100) {
            console.log("Rate limit exceeded!");
            return;
        }

        console.log("Rate limit passed!");

        super.handle(AppRequest);
    }
}

// D. ValidationHandler
class ValidationHandler extends BaseHandler {

    handle(AppRequest: AppRequest): void {

        console.log("Validating AppRequest...");

        if (!AppRequest.body) {
            console.log("Invalid AppRequest body!");
            return;
        }

        console.log("Validation successful!");

        super.handle(AppRequest);
    }
}

// Step 5: Create the final handler
class BusinessLogicHandler extends BaseHandler {

    handle(AppRequest: AppRequest): void {

        console.log("All checks passed!");

        console.log("Processing business logic...");
    }
}

// 5. Connect everything together

const auth = new AuthenticationHandler();
const authorization = new AuthorizationHandler();
const rateLimit = new RateLimitHandler();
const validation = new ValidationHandler();
const business = new BusinessLogicHandler();

auth
    .setNext(authorization)
    .setNext(rateLimit)
    .setNext(validation)
    .setNext(business);



// Now the client only needs to call the first handler.
const AppRequest: AppRequest = {
    isAuthenticated: true,
    isAdmin: true,
    AppRequestCount: 50,
    body: { productId: 101 }
};

auth.handle(AppRequest);