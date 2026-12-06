// Strategy Pattern: swap the pricing rule at runtime without changing the calculator.

interface Booking { type: string; hours: number; days: number; }
interface Parking { hourlyRate: number; dailyRate: number; monthlyRate: number; }

// Strategy interface: every pricing rule must have calculate()
interface PricingStrategy {
  calculate(booking: Booking, parking: Parking): number;
}

// Concrete strategy: charge per hour
class HourlyPricing implements PricingStrategy {
  calculate(b: Booking, p: Parking) {
    return Math.ceil(b.hours) * p.hourlyRate;          // a part-hour is charged as a full hour
  }
}

// Concrete strategy: charge per day
class DailyPricing implements PricingStrategy {
  calculate(b: Booking, p: Parking) {
    return b.days * p.dailyRate;
  }
}

// Concrete strategy: flat monthly price
class MonthlyPricing implements PricingStrategy {
  calculate(_b: Booking, p: Parking) {
    return p.monthlyRate;                               // flat fee
  }
}

// Concrete strategy: wraps another strategy and adds a 1.5x surge
class WeekendSurgePricing implements PricingStrategy {
  constructor(private base: PricingStrategy, private multiplier = 1.5) {}
  calculate(b: Booking, p: Parking) {
    return Math.round(this.base.calculate(b, p) * this.multiplier);
  }
}

// Context: picks a strategy and uses it
class PriceCalculator {
  private strategies: Record<string, PricingStrategy> = {
    hourly:  new HourlyPricing(),
    daily:   new DailyPricing(),
    monthly: new MonthlyPricing(),
  };

  getPrice(booking: Booking, parking: Parking): number {
    let strategy = this.strategies[booking.type];
    if (!strategy) throw new Error(`Unknown booking type: ${booking.type}`);

    if (isWeekend()) strategy = new WeekendSurgePricing(strategy);  // switched at runtime

    return strategy.calculate(booking, parking);
  }
}

// True on Saturday or Sunday
function isWeekend() {
  const d = new Date().getDay();
  return d === 0 || d === 6;
}

// Usage
const calc = new PriceCalculator();
const parking = { hourlyRate: 40, dailyRate: 300, monthlyRate: 3000 };
let ans1 = calc.getPrice({ type: 'hourly', hours: 2.5, days: 0 }, parking);   // 120 on a weekday (3 × 40)
let ans2 = calc.getPrice({ type: 'monthly', hours: 0, days: 0 }, parking);    // 3000 on a weekday

console.log(ans1);
console.log(ans2);