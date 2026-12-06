// Adapter Pattern: make an incompatible class fit the interface our code already uses.

// Target interface: what our app expects from any payment gateway
interface PaymentProcessor {
    pay(amount: number): void;
}

// Adaptee: third-party class with a different method name and unit (paise)
class Stripe {
    makePayment(amountInPaise: number): void {
        console.log(
            `Paid ₹${amountInPaise / 100} using Stripe`
        );
    }
}

// Already fits the target interface, so no adapter needed
class RazorpayPayment implements PaymentProcessor {
    pay(amount: number): void {
        console.log(`Paid ₹${amount} using Razorpay`);
    }
}

// Adapter: looks like a PaymentProcessor, calls Stripe inside
class StripeAdapter implements PaymentProcessor {

    constructor(private stripe: Stripe) {}

    pay(amount: number): void {
        const amountInPaise = amount * 100;          // rupees -> paise

        this.stripe.makePayment(amountInPaise);      // translate pay() -> makePayment()
    }
}

// Client: only knows PaymentProcessor, never Stripe or Razorpay
class ParkingBooking {

    constructor(
        private payment: PaymentProcessor
    ) {}

    bookParking(amount: number): void {
        console.log("Booking parking...");

        this.payment.pay(amount);

        console.log("Booking successful!");
    }
}

// Usage: Razorpay directly
const razorpay = new RazorpayPayment();
const booking1 = new ParkingBooking(razorpay);

booking1.bookParking(500);

console.log("----------------");

// Usage: Stripe wrapped in the adapter
const stripe = new Stripe();
const stripeAdapter = new StripeAdapter(stripe);

const booking2 = new ParkingBooking(stripeAdapter);

booking2.bookParking(500);
