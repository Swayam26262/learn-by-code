class InventoryService {
    checkStock(productId: number): boolean {
        console.log(`Checking stock for ${productId}`);
        return true;
    }

    updateStock(productId: number): void {
        console.log("Stock updated");
    }
}

class PaymentService {
    processPayment(amount: number): boolean {
        console.log(`Payment of ₹${amount} processed`);
        return true;
    }
}

class ShippingService {
    createShipment(productId: number): void {
        console.log(`Shipment created for ${productId}`);
    }
}

class EmailService {
    sendConfirmation(): void {
        console.log("Confirmation email sent");
    }
}

class OrderFacade {

    private inventory = new InventoryService();
    private payment = new PaymentService();
    private shipping = new ShippingService();
    private email = new EmailService();

    placeOrder(productId: number, amount: number): void {

        if (!this.inventory.checkStock(productId)) {
            console.log("Product unavailable");
            return;
        }

        if (!this.payment.processPayment(amount)) {
            console.log("Payment failed");
            return;
        }

        this.inventory.updateStock(productId);

        this.shipping.createShipment(productId);

        this.email.sendConfirmation();

        console.log("Order placed successfully!");
    }
}

const orderFacade = new OrderFacade();

orderFacade.placeOrder(101, 2000);