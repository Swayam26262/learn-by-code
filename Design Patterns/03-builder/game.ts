// Product
class Character{
    constructor(
        public name: string,
        public health: number,
        public isMagical: boolean,
        public weapon?: string,
        public armor?: string,
    ){}
}

// Builder
class CharacterBuilder{
    private name: string = "";
    private health: number = 100;
    private weapon?: string;
    private armor?: string;
    private isMagical: boolean = false;

    setName(n: string): this{
        this.name = n;
        return this;
    }

    setHealth(h: number): this{
        if (h <= 0){
            throw new Error("Health must be greater than 0!!!");
        }
        this.health = h;
        return this;
    }

    setWeapon(w: string): this{
        this.weapon = w;
        return this;
    }

    setArmor(a: string): this{
        this.armor = a;
        return this;
    }

    enableMagic(): this{
        this.isMagical = true;
        return this;
    }

    build(): Character{
        if (!this.name){
            throw new Error("Name is required!!!");
        }
        return new Character(
            this.name,
            this.health,
            this.isMagical,
            this.weapon,
            this.armor,
        );
    }
}


// const warrior = new CharacterBuilder()
//                     .setName("Arthur")
//                     .setHealth(150)
//                     .setWeapon("Sword")
//                     .setArmor("Iron Armor")
//                     .build();

// const wizard = new CharacterBuilder()
//                     .setName("Merlin")
//                     .setWeapon("Staff")
//                     .enableMagic()
//                     .build();

// console.log(warrior);
// console.log(wizard);


const character = new CharacterBuilder()
    .setName("Archer")
    .setHealth(150)
    .setWeapon("Bow")
    .setArmor("Shield")
    .enableMagic()
    .build();

console.log(character);