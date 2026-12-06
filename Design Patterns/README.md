# Design Patterns: Revision Notes

Grouped the classic way: Creational, then Structural, then Behavioral. Each folder has a runnable TypeScript example; some also have a PDF explainer.

| # | Pattern | Type | Files | One-line idea |
|---|---------|------|-------|---------------|
| 01 | [Singleton](01-singleton/) | Creational | `logger.ts`, PDF | Only one instance exists, and everyone shares it |
| 02 | [Factory Method](02-factory-method/) | Creational | `factory.ts`, PDF | Subclasses decide which object gets created |
| 03 | [Builder](03-builder/) | Creational | `Builder.ts`, `game.ts` | Build a complex object step by step, then call `build()` |
| 04 | [Adapter](04-adapter/) | Structural | `adapter.ts`, `fullstack/`, PDF | Wrap an incompatible class so it fits the interface you already use |
| 05 | [Decorator](05-decorator/) | Structural | `decorator.ts` | Wrap an object to add behaviour without changing its class |
| 06 | [Facade](06-facade/) | Structural | `facade.ts` | One simple front door over several complicated services |
| 07 | [Strategy](07-strategy/) | Behavioral | `pricing.ts`, PDF | Swap the algorithm at runtime without touching the caller |
| 08 | [Observer](08-observer/) | Behavioral | `weather.ts`, PDF | When the subject changes, every subscriber gets notified |
| 09 | [State](09-state/) | Behavioral | `state.ts`, PDF | Behaviour changes with the current state, without big if/else blocks |
| 10 | [Chain of Responsibility](10-chain-of-responsibility/) | Behavioral | `CoR.ts`, `withoutCoR.ts` | Pass a request along a chain until a handler deals with it |

Run any example:

```
npx tsx "Design Patterns/08-observer/weather.ts"
```

The Adapter full-stack demo runs as a server on http://localhost:3000:

```
npx tsx "Design Patterns/04-adapter/fullstack/server.ts"
```


