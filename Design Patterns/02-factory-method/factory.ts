// Factory Method Pattern: subclasses decide which object gets created.

// Product interface: every notification must have send()
interface AppNotification{
    send(message: string): void;
}

// Concrete product: sends by email
class EmailNotification implements AppNotification{
    send(message: string): void {
        console.log(`Email Notification: ${message}`);
    }
}

// Concrete product: sends by SMS
class SMSNotification implements AppNotification{
    send(message: string): void {
        console.log(`SMS Notification: ${message}`);
    }
}

// Concrete product: sends by WhatsApp
class WhatsappNotification implements AppNotification{
    send(message: string): void {
        console.log(`Whatsapp Notification: ${message}`);
    }
}

// Creator: abstract factory with the factory method
abstract class NotificationFactory{
    // Factory method: subclasses return the notification type
    abstract createNotification(): AppNotification;

    // Shared logic: works with any notification the factory creates
    sent(message: string): void{
        const notification = this.createNotification();
        notification.send(message);
    }
}

// Concrete creator: makes email notifications
class EmailNotificationFactory extends NotificationFactory{
    createNotification(): AppNotification {
        return new EmailNotification();
    }
}

// Concrete creator: makes SMS notifications
class SMSNotificationFactory extends NotificationFactory{
    createNotification(): AppNotification {
        return new SMSNotification();
    }
}

// Concrete creator: makes WhatsApp notifications
class WhatsappNotificationFactory extends NotificationFactory{
    createNotification(): AppNotification {
        return new WhatsappNotification();
    }
}

// Client code: picks a factory, never uses `new` on a notification directly
const emailFactory = new EmailNotificationFactory();
emailFactory.sent("This is an email notification");

const smsFactory = new SMSNotificationFactory();
smsFactory.sent("This is an SMS notification");

const whatsappFactory = new WhatsappNotificationFactory();
whatsappFactory.sent("This is a Whatsapp notification");
