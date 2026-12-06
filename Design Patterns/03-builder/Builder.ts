class Burger{
    constructor(
        public bun: string,
        public patty: string,
        public cheese: boolean,
        public lettuce: boolean,
        public tomato: boolean,
        public sauce: string,
    ){} 
}


class BurgerBuilder{
    private bun: string = "";
    private patty: string = "";
    private cheese: boolean = false;
    private lettuce: boolean = false;
    private tomato: boolean = false;
    private sauce: string = "None"; 

    setBun(b: string): this{
        this.bun = b;
        return this;
    }

    setPatty(p: string): this{
        this.patty = p;
        return this;
    }

    addCheese(): this{
        this.cheese = true;
        return this;
    }

    addLettuce(): this{
        this.lettuce = true;
        return this;
    }

    addTomato(): this{
        this.tomato = true;
        return this;
    }

    setSauce(s: string): this{
        this.sauce = s;
        return this;
    }

    Build(): Burger{
        if (!this.setBun || !this.setPatty){
            throw new Error("Bun and Patty are required!!!");
        }
        return new Burger(
            this.bun,
            this.patty,
            this.cheese,
            this.lettuce,
            this.tomato,
            this.sauce,
        );
    }
}


const burger = new BurgerBuilder().setBun("Sesame")
                    .setPatty('Veg')
                    .addCheese()
                    .addLettuce()
                    .setSauce("Mayo")
                    .Build();

console.log(burger);