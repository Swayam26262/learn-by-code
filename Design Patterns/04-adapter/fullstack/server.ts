import http from "node:http";
import fs from "node:fs";
import path from "node:path";

// ---------- Third-party SDKs (Adaptees) - we can't change these ----------

// Razorpay: takes paise, returns its own response shape
class RazorpaySDK {
    createOrder(amountInPaise: number) {
        return { order_id: "rzp_" + Date.now(), amount_paise: amountInPaise, state: "captured" };
    }
}

// Stripe: takes an options object, returns a different shape
class StripeSDK {
    charge(opts: { cents: number; currency: string }) {
        return { chargeId: "ch_" + Date.now(), amountCents: opts.cents, paid: true };
    }
}

// ---------- Target interface - the one shape our app uses ----------

interface PaymentResult {
    gateway: string;
    transactionId: string;
    amount: number; // rupees
    success: boolean;
}

interface PaymentProcessor {
    pay(amount: number): PaymentResult;
}

// ---------- Adapters ----------

class RazorpayAdapter implements PaymentProcessor {
    private sdk = new RazorpaySDK();

    pay(amount: number): PaymentResult {
        const res = this.sdk.createOrder(amount * 100); // rupees -> paise
        return {
            gateway: "Razorpay",
            transactionId: res.order_id,
            amount: res.amount_paise / 100,
            success: res.state === "captured",
        };
    }
}

class StripeAdapter implements PaymentProcessor {
    private sdk = new StripeSDK();

    pay(amount: number): PaymentResult {
        const res = this.sdk.charge({ cents: amount * 100, currency: "inr" });
        return {
            gateway: "Stripe",
            transactionId: res.chargeId,
            amount: res.amountCents / 100,
            success: res.paid,
        };
    }
}

// Gateway registry - add a new gateway by adding one adapter here
const processors: Record<string, PaymentProcessor> = {
    razorpay: new RazorpayAdapter(),
    stripe: new StripeAdapter(),
};

// ---------- Client - booking logic only knows PaymentProcessor ----------

function bookParking(amount: number, payment: PaymentProcessor): PaymentResult {
    // ...save booking to DB, etc.
    return payment.pay(amount);
}

// ---------- HTTP server ----------

const server = http.createServer((req, res) => {
    // Serve frontend
    if (req.method === "GET" && req.url === "/") {
        res.writeHead(200, { "Content-Type": "text/html" });
        res.end(fs.readFileSync(path.join(__dirname, "index.html")));
        return;
    }

    // Booking API
    if (req.method === "POST" && req.url === "/api/book") {
        let body = "";
        req.on("data", (chunk) => (body += chunk));
        req.on("end", () => {
            const { amount, gateway } = JSON.parse(body);
            const processor = processors[gateway];

            if (!processor) {
                res.writeHead(400, { "Content-Type": "application/json" });
                res.end(JSON.stringify({ error: "Unknown gateway" }));
                return;
            }

            const result = bookParking(Number(amount), processor);
            res.writeHead(200, { "Content-Type": "application/json" });
            res.end(JSON.stringify(result));
        });
        return;
    }

    res.writeHead(404);
    res.end();
});

server.listen(3000, () => console.log("Open http://localhost:3000"));
