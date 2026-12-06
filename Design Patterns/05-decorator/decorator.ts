interface Coffee{
    cost(): number;
    description(): string;
}

class SimpleCoffee implements Coffee{

    cost(): number {
        return 100;
    }
    description(): string {
        return "Simple Coffee";
    }
}

class CoffeeDecorator implements Coffee{

    constructor(protected coffee: Coffee){}

    cost(): number {
        return this.coffee.cost();
    }
    description(): string {
        return this.coffee.description();
    }
}

class MilkDecorator extends CoffeeDecorator{
    cost(): number{
        return this.coffee.cost() + 20;
    }

    description(): string {
        return this.coffee.description() + " + Milk";
    }
    
}

class ChocolateDecorator extends CoffeeDecorator{
    cost(): number {
        return this.coffee.cost() + 30;
    }

    description(): string {
        return this.coffee.description() + " + Chocolate";
    }
}


let coffee: Coffee = new SimpleCoffee();

coffee = new MilkDecorator(coffee);

coffee = new ChocolateDecorator(coffee);

console.log(coffee.description());
console.log(coffee.cost());