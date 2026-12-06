// Observer Pattern: when the subject changes, all its observers get notified.

// Subject interface: lets observers subscribe, unsubscribe and get notified
interface Subject {
    registerObserver(o: Observer): void;
    removeObserver(o: Observer): void;
    notifyObservers(): void;
}

// Observer interface: every observer must have update()
interface Observer {
    update(temp: number): void;
}

// Concrete subject: holds the temperature and the list of observers
class WeatherStation implements Subject {
    private observers: Observer[];
    private temperature: number;

    constructor() {
        this.observers = [];
        this.temperature = 0;
    }

    // Unsubscribe an observer (skip if it was never added)
    removeObserver(o: Observer): void {
        let index = this.observers.indexOf(o);
        if (index !== -1) {
            this.observers.splice(index, 1);
        }
    }

    // Send the new temperature to every observer
    notifyObservers(): void {
        for (let observer of this.observers) {
            observer.update(this.temperature);
        }
    }

    // Subscribe an observer
    registerObserver(o: Observer): void {
        this.observers.push(o);
    }

    // Change the temperature and notify everyone
    setTemperature(temp: number): void {
        console.log("Temperature has Changed!!!");
        this.temperature = temp;
        this.notifyObservers();
    }
}

// Concrete observer: a display that shows the temperature
class TemperatureDisplay implements Observer {
    private subject: Subject;

    // Subscribes itself when created
    constructor(weatherStation: Subject) {
        this.subject = weatherStation;
        weatherStation.registerObserver(this);
    }

    // Runs every time the temperature changes
    update(temperature: number) {
        console.log("Updating the Temperature!!")
    }
}

// Concrete observer: a fan that turns on when it's hot
class Fan implements Observer {
    private subject: Subject;

    // Subscribes itself when created
    constructor(weatherStation: Subject) {
        this.subject = weatherStation;
        weatherStation.registerObserver(this);
    }

    // Turns on only above 25 degrees
    update(temperature: number): void {
        if (temperature > 25) {
            console.log("Its Hot!!! Im turning ONNNNNN");
        }
    }
}

// Usage
let weatherstation = new WeatherStation();

let tempDisplay = new TemperatureDisplay(weatherstation);
let fan = new Fan(weatherstation);

weatherstation.setTemperature(20);   // display updates, fan stays off
weatherstation.setTemperature(26);   // display updates, fan turns on
