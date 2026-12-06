// Singleton Pattern: only one Logger exists, and everyone shares it.

// Singleton class
class Logger{
    // The one shared instance, created when the class loads
    private static readonly instance: Logger = new Logger();

    // Shared list of log messages
    private logs: string[] = [];

    // Private constructor: no one outside can call `new Logger()`
    private constructor(){}

    // Returns the same Logger every time
    static getInstance(): Logger {
        // Lazy version (create on first use instead):
        // if (!Logger.instance){
        //     Logger.instance = new Logger();
        // }
        return Logger.instance;
    }

    // Add a message
    log(msg: string): void{
        this.logs.push(msg);
    }

    // Print all messages
    showlogs(): void{
        console.log(this.logs);
    }
}

// Client: booking service uses the shared logger
class BookingServices{
    private booking = Logger.getInstance();

    book(): void{
        this.booking.log("Created a new booking");
    }
}

// Client: payment service uses the same logger
class PaymentServices{
    private payment = Logger.getInstance();

    pay(): void{
        this.payment.log("Payment Successfully Completed....");
    }

}

// Client: confirmation service uses the same logger
class Confirmation{
    private final = Logger.getInstance();

    confirm(): void{
        this.final.log("Booking Confimed!!");
    }
}

// Usage
const b1 = new BookingServices();

const p1 = new PaymentServices();

const c1 = new Confirmation();

b1.book()
p1.pay();
c1.confirm();


// Same logger, so it has all 3 logs
const log =  Logger.getInstance();

log.showlogs();

// console.log(Logger.getInstance() === log);   // true
