import math, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Preformatted,
                                Table, TableStyle, PageBreak, KeepTogether)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

OUT = sys.argv[1]

# ---------------- styles ----------------
ss = getSampleStyleSheet()
INK = colors.HexColor("#1f2937")
BLUE = colors.HexColor("#2563eb"); LBLUE = colors.HexColor("#dbeafe")
GREEN = colors.HexColor("#059669"); LGREEN = colors.HexColor("#d1fae5")
AMBER = colors.HexColor("#d97706"); LAMBER = colors.HexColor("#fef3c7")
RED = colors.HexColor("#dc2626"); LRED = colors.HexColor("#fee2e2")
PURP = colors.HexColor("#7c3aed"); LPURP = colors.HexColor("#ede9fe")
GREY = colors.HexColor("#f3f4f6")

H1 = ParagraphStyle("H1", parent=ss["Title"], fontSize=26, leading=32, textColor=INK, spaceAfter=10)
SUB = ParagraphStyle("SUB", parent=ss["Normal"], fontSize=12, textColor=colors.HexColor("#6b7280"),
                     alignment=1, spaceAfter=14)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=16, textColor=BLUE, spaceBefore=12, spaceAfter=6, keepWithNext=1)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontSize=12.5, textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=1)
BODY = ParagraphStyle("B", parent=ss["Normal"], fontSize=10.5, leading=15, textColor=INK, spaceAfter=5)
BUL = ParagraphStyle("BUL", parent=BODY, leftIndent=14, bulletIndent=4, spaceAfter=3)
CODE = ParagraphStyle("CODE", fontName="Courier", fontSize=8.8, leading=11.5, textColor=INK)
CAP = ParagraphStyle("CAP", parent=BODY, fontSize=9, textColor=colors.HexColor("#6b7280"), alignment=1)

def p(t): return Paragraph(t, BODY)
def h2(t): return Paragraph(t, H2)
def h3(t): return Paragraph(t, H3)
def bullets(items): return [Paragraph(i, BUL, bulletText="•") for i in items]

def code(src, title=None):
    pre = Preformatted(src.strip("\n"), CODE)
    rows = []
    if title:
        rows.append([Paragraph(f"<font color='white'><b>{title}</b></font>",
                               ParagraphStyle("ct", fontSize=9, textColor=colors.white))])
    rows.append([pre])
    t = Table(rows, colWidths=[170 * mm])
    st = [("BACKGROUND", (0, 0), (-1, -1), GREY), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
          ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]
    if title: st.append(("BACKGROUND", (0, 0), (-1, 0), INK))
    t.setStyle(TableStyle(st))
    return KeepTogether([t, Spacer(1, 8)])

def callout(text, kind="tip"):
    bg, fg, label = {"tip": (LGREEN, GREEN, "TIP"), "warn": (LAMBER, AMBER, "WATCH OUT"),
                     "ts": (LPURP, PURP, "TYPESCRIPT vs OTHER LANGUAGES"),
                     "idea": (LBLUE, BLUE, "IN ONE SENTENCE")}[kind]
    t = Table([[Paragraph(f"<font color='#{fg.hexval()[2:]}'><b>{label}</b></font><br/>{text}",
                          BODY)]], colWidths=[170 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 4, fg),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 7),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return KeepTogether([t, Spacer(1, 8)])

def table(rows, widths, head=BLUE):
    data = [[Paragraph(c, BODY) for c in r] for r in rows]
    data[0] = [Paragraph(f"<font color='white'><b>{c}</b></font>", BODY) for c in rows[0]]
    t = Table(data, colWidths=[w * mm for w in widths])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), head),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GREY]),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4)]))
    return KeepTogether([t, Spacer(1, 10)])

# ---------------- diagram helpers ----------------
def box(d, x, y, w, h, text, fill=LBLUE, stroke=BLUE, size=9.5, bold=True):
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1.3))
    lines = text.split("\n")
    lh = size + 2.5
    top = y + h / 2 + (len(lines) - 1) * lh / 2 - size / 3
    for i, ln in enumerate(lines):
        d.add(String(x + w / 2, top - i * lh, ln, textAnchor="middle",
                     fontName="Helvetica-Bold" if (bold and i == 0) else "Helvetica",
                     fontSize=size if i == 0 else size - 1, fillColor=INK))

def arrow(d, x1, y1, x2, y2, label=None, color=INK, dash=None, lx=0, ly=4):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.3, strokeDashArray=dash))
    a = math.atan2(y2 - y1, x2 - x1); s = 7
    d.add(Polygon([x2, y2, x2 - s * math.cos(a - .4), y2 - s * math.sin(a - .4),
                   x2 - s * math.cos(a + .4), y2 - s * math.sin(a + .4)], fillColor=color, strokeColor=color))
    if label:
        d.add(String((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, textAnchor="middle",
                     fontName="Helvetica-Oblique", fontSize=8, fillColor=colors.HexColor("#4b5563")))

def label(d, x, y, t, size=9, color=INK, anchor="middle", font="Helvetica-Bold"):
    d.add(String(x, y, t, textAnchor=anchor, fontName=font, fontSize=size, fillColor=color))

def build(story, title):
    def footer(c, doc):
        c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.HexColor("#9ca3af"))
        c.drawString(20 * mm, 10 * mm, title); c.drawRightString(190 * mm, 10 * mm, f"Page {doc.page}")
        c.restoreState()
    doc = SimpleDocTemplate(OUT_PATH, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=16 * mm, bottomMargin=18 * mm, title=title)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)

import os
# ======================================================================
#                              SINGLETON
# ======================================================================
def singleton():
    s = [Paragraph("Singleton Pattern", H1),
         Paragraph("Creational pattern &middot; “There can be only one”", SUB),
         callout("A Singleton makes sure a class has <b>exactly one object</b> in the whole app, "
                 "and gives everyone the <b>same way to get it</b> (<font face='Courier'>getInstance()</font>).", "idea"),
         h2("1. The real-world analogy"),
         p("Think of a <b>building's notice board</b>. There is one board in the lobby. The booking desk, the "
           "payments desk and the security desk all pin their notes on <i>that same board</i>. If every desk had "
           "its own board, nobody could see the full picture. A Singleton is that one shared notice board."),
         h2("2. The picture")]
    d = Drawing(170 * mm, 70 * mm)
    W = 170 * mm
    for i, (n, y) in enumerate([("BookingServices", 150), ("PaymentServices", 95), ("Confirmation", 40)]):
        box(d, 5, y, 120, 36, n + "\nLogger.getInstance()", LGREEN, GREEN, 9.5)
        arrow(d, 125, y + 18, 300, 105 + 18 - (i - 1) * 4, "same object" if i == 0 else None)
    box(d, 300, 80, 170, 90, "Logger (the ONE instance)\n\nlogs = [\n 'Created a new booking',\n"
                             " 'Payment Completed',\n 'Booking Confirmed' ]", LAMBER, AMBER, 9.5)
    label(d, 385, 60, "new Logger()  →  ❌ blocked (private constructor)", 8.5, RED,
          font="Helvetica-Oblique")
    s += [d, Paragraph("All three services ask for the logger and all three get the very same object.", CAP)]

    s += [h2("3. How it works (3 simple rules)"),
          table([["Rule", "Code", "Why"],
                 ["Hide the constructor", "<font face='Courier'>private constructor() {}</font>",
                  "Nobody outside can write <font face='Courier'>new Logger()</font>, so no second copy can appear."],
                 ["Store one copy inside the class", "<font face='Courier'>private static readonly instance = new Logger()</font>",
                  "<font face='Courier'>static</font> means it belongs to the class itself, not to an object, so there is only one."],
                 ["Give one way in", "<font face='Courier'>static getInstance()</font>",
                  "Everyone calls this and always receives the same stored copy."]], [38, 62, 70]),
          h2("4. TypeScript code (from your project)"),
          code("""
class Logger {
  // Rule 2: the ONE copy, created as soon as the class loads ("eager")
  private static readonly instance: Logger = new Logger();
  private logs: string[] = [];

  // Rule 1: nobody outside can call `new Logger()`
  private constructor() {}

  // Rule 3: the only door in
  static getInstance(): Logger {
    return Logger.instance;
  }

  log(msg: string): void { this.logs.push(msg); }
  showlogs(): void { console.log(this.logs); }
}

class BookingServices {
  private logger = Logger.getInstance();
  book() { this.logger.log("Created a new booking"); }
}

class PaymentServices {
  private logger = Logger.getInstance();
  pay() { this.logger.log("Payment Successfully Completed"); }
}

new BookingServices().book();
new PaymentServices().pay();

Logger.getInstance().showlogs();
// -> [ 'Created a new booking', 'Payment Successfully Completed' ]

console.log(Logger.getInstance() === Logger.getInstance()); // true
""", "Singleton/logger.ts"),
          h3("Eager vs. lazy: when is the one object created?"),
          table([["Style", "When it is created", "Use it when"],
                 ["Eager (your code)", "As soon as the class loads", "Creating it is cheap and you will always need it."],
                 ["Lazy", "The first time someone calls <font face='Courier'>getInstance()</font>",
                  "Creating it is expensive (e.g. opens a database connection) and might not be needed."]],
                [35, 60, 75]),
          code("""
class Logger {
  private static instance: Logger | null = null;   // no `readonly`, starts empty
  private constructor() {}

  static getInstance(): Logger {
    if (!Logger.instance) {          // first call only
      Logger.instance = new Logger();
    }
    return Logger.instance;          // every later call reuses it
  }
}
""", "Lazy version"),
          h2("5. TypeScript vs. other OOP languages"),
          p("This is where Singleton is different in TypeScript. The idea is the same everywhere, but the details are not."),
          h3("a) The easiest TypeScript singleton is just a module"),
          p("In TypeScript/JavaScript, a file (module) runs <b>only once</b>, no matter how many files import it. "
            "So exporting an object from a file already gives you a singleton, with no class rules needed:"),
          code("""
// logger.ts
class Logger {
  private logs: string[] = [];
  log(msg: string) { this.logs.push(msg); }
}
export const logger = new Logger();   // created once, shared by every importer

// booking.ts
import { logger } from "./logger";
logger.log("Created a new booking");  // same object everywhere
""", "Module singleton (very common in real TS projects)"),
          p("Python behaves the same way: a module is imported once, so a module-level object is the "
            "usual Python singleton. In Java and C# there are no module-level objects, so you <i>must</i> use "
            "the class-based version."),
          h3("b) private is only checked while compiling"),
          callout("TypeScript's <font face='Courier'>private</font> is removed when the code is turned into JavaScript. "
                  "The TS compiler blocks <font face='Courier'>new Logger()</font>, but at runtime someone could still do "
                  "<font face='Courier'>new (Logger as any)()</font>. In Java and C# a private constructor is enforced when "
                  "the program runs too. If you need real runtime protection in TS, throw inside the constructor when an "
                  "instance already exists, or use a module singleton.", "ts"),
          h3("c) Python has no private constructor at all"),
          p("Python cannot hide a constructor, so a Python singleton usually overrides <font face='Courier'>__new__</font> "
            "(the method that actually makes the object):"),
          code("""
class Logger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.logs = []
        return cls._instance

a = Logger()
b = Logger()
print(a is b)   # True  - calling Logger() looks normal, but returns the same object
""", "Python version (for comparison)"),
          p("Notice the difference: in Python you still write <font face='Courier'>Logger()</font> and it quietly returns the "
            "same object. In TypeScript you must call <font face='Courier'>Logger.getInstance()</font> instead."),
          h3("d) Threads: a Java/C# problem that TypeScript mostly doesn't have"),
          p("In Java, two threads could call the lazy <font face='Courier'>getInstance()</font> at the same moment, both see "
            "<font face='Courier'>null</font>, and create <b>two</b> objects. Java needs <font face='Courier'>synchronized</font>, "
            "double-checked locking or an <font face='Courier'>enum</font> singleton to fix it. JavaScript runs your code on "
            "one thread, so the simple lazy check is already safe."),
          table([["", "TypeScript", "Python", "Java / C#"],
                 ["Private constructor", "Yes, compile-time only", "No (use __new__)", "Yes, enforced at runtime"],
                 ["Module-level singleton", "Yes (most common)", "Yes (most common)", "No"],
                 ["Thread-safety worries", "Rarely (one thread)", "Some (GIL helps)", "Yes, must handle"],
                 ["How you get it", "Logger.getInstance()", "Logger()", "Logger.getInstance()"]],
                [38, 44, 40, 48]),
          callout("“One instance” in TypeScript really means <b>one per JavaScript runtime</b>. Each browser tab, each "
                  "Web Worker, each Node worker thread and each serverless function instance gets its own copy. In dev mode, "
                  "tools like Next.js hot reload can also re-run the module and create a second copy (people store it on "
                  "<font face='Courier'>globalThis</font> to avoid this).", "warn"),
          h2("6. Where it's used in real projects"),
          table([["Real use", "Why one instance?"],
                 ["Logger", "All logs go to one place, in order (your example)."],
                 ["Database connection pool", "Opening connections is slow; share one pool across the whole app."],
                 ["App configuration / env settings", "Read the settings once and everyone sees the same values."],
                 ["Cache (in-memory)", "If each service had its own cache, they would not share hits."],
                 ["API client (e.g. an axios/fetch wrapper with auth token)", "Set the token once, every request uses it."],
                 ["Prisma / Redis / Mongo clients in Node", "Libraries warn you about “too many connections” if you create many."]],
                [70, 100]),
          h2("7. When to use it (and when not)"),
          h3("Use it when"),
          *bullets(["there must truly be <b>one</b> of something (one pool, one config, one log)",
                    "creating it is <b>expensive</b> and you want to reuse it",
                    "many unrelated parts of the app need the <b>same shared state</b>"]),
          h3("Avoid it when"),
          *bullets(["you just want a “global variable” for convenience: singletons are global state, and that makes "
                    "bugs harder to trace",
                    "you need to <b>unit-test</b> code in isolation: tests share the one instance, so state leaks between "
                    "tests. Passing the logger in through the constructor (<i>dependency injection</i>) is easier to test",
                    "you might later need two (e.g. two databases): changing a singleton into a normal class is painful"]),
          callout("In modern TypeScript apps (NestJS, Angular), the framework's dependency-injection container creates "
                  "services as singletons for you. You write a normal class and the framework makes sure only one exists.", "tip"),
          h2("8. Quick recap"),
          *bullets(["<b>Goal:</b> one object, shared by everyone.",
                    "<b>How:</b> private constructor + static instance + <font face='Courier'>getInstance()</font>.",
                    "<b>TS shortcut:</b> <font face='Courier'>export const logger = new Logger()</font>.",
                    "<b>TS difference:</b> <font face='Courier'>private</font> is compile-time only; one thread, so no locking needed.",
                    "<b>Careful:</b> it's global state, so it can make testing harder."])]
    return s

# ======================================================================
#                            FACTORY METHOD
# ======================================================================
def factory():
    s = [Paragraph("Factory Method Pattern", H1),
         Paragraph("Creational pattern &middot; “Let someone else decide what to create”", SUB),
         callout("A Factory Method moves the <font face='Courier'>new SomeClass()</font> call into a special method, so "
                 "<b>subclasses decide which object to create</b> and the rest of your code never needs to know.", "idea"),
         h2("1. The real-world analogy"),
         p("Think of a <b>courier company</b>. You hand over a parcel and say “send it”. Whether it goes by bike, "
           "van or plane is decided by the branch you gave it to, not by you. You only care that it gets <i>sent</i>. "
           "The branch is the <b>factory</b>, the vehicle is the <b>product</b>."),
         h2("2. The picture")]
    d = Drawing(170 * mm, 95 * mm)
    box(d, 150, 225, 180, 36, "NotificationFactory (abstract)\ncreateNotification()  +  sent()", LBLUE, BLUE, 9.5)
    fx = [10, 170, 330]
    names = ["Email", "SMS", "Whatsapp"]
    for x, n in zip(fx, names):
        box(d, x, 150, 140, 32, f"{n}NotificationFactory\ncreateNotification()", LBLUE, BLUE, 8.5)
        arrow(d, x + 70, 182, 240, 225, None, BLUE)
        box(d, x, 70, 140, 32, f"{n}Notification\nsend(message)", LGREEN, GREEN, 8.5)
        arrow(d, x + 70, 150, x + 70, 102, "creates", GREEN, lx=18, ly=-2)
        arrow(d, x + 70, 70, 240, 30, None, GREEN, dash=[3, 2])
    box(d, 160, 2, 160, 28, "AppNotification (interface)\nsend(message: string)", LGREEN, GREEN, 8.5)
    label(d, 480, 245, "Creators", 9, BLUE, "end"); label(d, 480, 50, "Products", 9, GREEN, "end")
    s += [d, Paragraph("Each factory subclass creates one kind of notification. All notifications share the same "
                       "<font face='Courier'>send()</font> contract, so <font face='Courier'>sent()</font> works with any of them.", CAP)]

    s += [h2("3. How it works (step by step)"),
          *bullets(["<b>Product interface</b> (<font face='Courier'>AppNotification</font>): what every product can do: "
                    "<font face='Courier'>send()</font>.",
                    "<b>Concrete products</b> (<font face='Courier'>EmailNotification</font>, ...): the real classes.",
                    "<b>Creator</b> (<font face='Courier'>NotificationFactory</font>): has the abstract "
                    "<font face='Courier'>createNotification()</font> method <i>plus</i> shared logic "
                    "(<font face='Courier'>sent()</font>) that uses whatever product it gets.",
                    "<b>Concrete creators</b> (<font face='Courier'>EmailNotificationFactory</font>, ...): each one overrides "
                    "<font face='Courier'>createNotification()</font> to return its product.",
                    "<b>Client</b>: picks a factory and calls <font face='Courier'>sent()</font>. It never writes "
                    "<font face='Courier'>new EmailNotification()</font> itself."]),
          h2("4. TypeScript code (from your project)"),
          code("""
interface AppNotification {
  send(message: string): void;
}

class EmailNotification implements AppNotification {
  send(message: string) { console.log(`Email: ${message}`); }
}
class SMSNotification implements AppNotification {
  send(message: string) { console.log(`SMS: ${message}`); }
}

abstract class NotificationFactory {
  abstract createNotification(): AppNotification;   // <- the FACTORY METHOD

  sent(message: string): void {                      // shared logic
    const n = this.createNotification();             // "give me a notification"
    n.send(message);                                 // works for ANY type
  }
}

class EmailNotificationFactory extends NotificationFactory {
  createNotification() { return new EmailNotification(); }
}
class SMSNotificationFactory extends NotificationFactory {
  createNotification() { return new SMSNotification(); }
}

// Client code
function notifyUser(factory: NotificationFactory) {
  factory.sent("Your parking slot is booked");
}
notifyUser(new EmailNotificationFactory());   // Email: Your parking slot is booked
notifyUser(new SMSNotificationFactory());     // SMS: Your parking slot is booked
""", "Factory Method/factory.ts"),
          h3("Adding a new type: nothing old changes"),
          p("To add Push notifications you add <b>two new classes</b> and touch nothing else. "
            "This is the <b>Open/Closed Principle</b>: open for extension, closed for modification."),
          code("""
class PushNotification implements AppNotification {
  send(message: string) { console.log(`Push: ${message}`); }
}
class PushNotificationFactory extends NotificationFactory {
  createNotification() { return new PushNotification(); }
}
""", "New feature, zero edits to existing code"),
          h2("5. TypeScript vs. other OOP languages"),
          h3("a) Interfaces disappear at runtime"),
          callout("TypeScript <font face='Courier'>interface</font>s exist only while compiling. At runtime there is no "
                  "<font face='Courier'>AppNotification</font>, so <font face='Courier'>x instanceof AppNotification</font> is an error. "
                  "In Java and C#, interfaces are real at runtime and you can check them. In TS, check for a class instead, or "
                  "use a type guard (<font face='Courier'>'send' in x</font>).", "ts"),
          h3("b) Structural typing: implements is optional"),
          p("TypeScript checks the <b>shape</b> of an object, not its declared type. Any object with a matching "
            "<font face='Courier'>send(message)</font> method counts as an <font face='Courier'>AppNotification</font>, "
            "even a plain object literal. Java/C# require the class to explicitly say <font face='Courier'>implements</font>. "
            "Python is similar to TS here (“duck typing”), but nothing is checked until the code runs."),
          code("""
// Valid in TypeScript - no class, no `implements`:
const quickNotif: AppNotification = { send: (m) => console.log(m) };
""", "Structural typing"),
          h3("c) Classes are values, so you often don't need subclasses"),
          p("In TypeScript and Python you can store classes or functions in a map. That gives you a simpler "
            "“factory” with no subclass per type. In classic Java you would need the full subclass "
            "hierarchy (or a <font face='Courier'>switch</font>)."),
          code("""
const creators: Record<string, () => AppNotification> = {
  email:    () => new EmailNotification(),
  sms:      () => new SMSNotification(),
  whatsapp: () => new WhatsappNotification(),
};

function createNotification(type: string): AppNotification {
  const make = creators[type];
  if (!make) throw new Error(`Unknown type: ${type}`);
  return make();
}

createNotification("sms").send("Hi");   // pick the type from a string (e.g. user settings)
""", "Lightweight TS factory (“simple factory”)"),
          h3("d) Abstract classes"),
          p("TypeScript and Java/C# have the <font face='Courier'>abstract</font> keyword built in. Python needs "
            "<font face='Courier'>from abc import ABC, abstractmethod</font> to get the same effect."),
          table([["", "TypeScript", "Python", "Java / C#"],
                 ["Interface at runtime", "No (erased)", "No (Protocol / ABC)", "Yes"],
                 ["Must write implements", "No (shape is enough)", "No (duck typing)", "Yes"],
                 ["abstract keyword", "Yes", "Via abc module", "Yes"],
                 ["Map of constructors", "Easy", "Easy", "Possible but wordier"]], [38, 44, 44, 44]),
          h2("6. Where it's used in real projects"),
          table([["Real use", "What the factory decides"],
                 ["Notifications (your example)", "Email vs SMS vs WhatsApp vs Push"],
                 ["Payment gateways", "Razorpay vs Stripe vs PayPal object, chosen by country/settings"],
                 ["Database drivers / ORMs", "Postgres vs MySQL vs SQLite connection (e.g. TypeORM, Knex)"],
                 ["File exporters", "PDF vs CSV vs Excel report generator"],
                 ["UI component libraries", "Light vs dark button, iOS vs Android style widgets"],
                 ["Loggers", "Console logger in development, file/cloud logger in production"]],
                [65, 105]),
          h2("7. When to use it (and when not)"),
          h3("Use it when"),
          *bullets(["you don't know in advance <b>which exact class</b> you will need (it depends on config, user choice, environment)",
                    "you expect to <b>add new types later</b> and don't want to edit old code each time",
                    "creating the object involves setup (API keys, options) you want to keep in one place"]),
          h3("Avoid it when"),
          *bullets(["there is only one type and probably always will be: just use <font face='Courier'>new</font>",
                    "a simple map of creator functions (section 5c) is enough: in TypeScript it often is"]),
          callout("If your code has a growing <font face='Courier'>if (type === 'email') ... else if (type === 'sms') ...</font> "
                  "chain that creates objects, that's a sign a factory would help.", "tip"),
          h2("8. Quick recap"),
          *bullets(["<b>Goal:</b> hide which class gets created.",
                    "<b>How:</b> an abstract <font face='Courier'>createX()</font> method that each subclass overrides.",
                    "<b>Benefit:</b> add new types without touching old code.",
                    "<b>TS difference:</b> interfaces vanish at runtime; structural typing; a map of functions is often enough."])]
    return s

# ======================================================================
#                              STRATEGY
# ======================================================================
def strategy():
    s = [Paragraph("Strategy Pattern", H1),
         Paragraph("Behavioral pattern &middot; “Swap the algorithm, keep the code”", SUB),
         callout("Strategy puts each version of an algorithm (each pricing rule) in its <b>own small class</b> with the same "
                 "method, so you can <b>swap them at runtime</b> instead of writing a big if/else.", "idea"),
         h2("1. The real-world analogy"),
         p("Think of <b>Google Maps</b>. The destination is the same, but you can choose <i>Car</i>, <i>Bike</i> or "
           "<i>Walk</i>. Each one calculates the route differently, yet the app just calls “calculate route”. "
           "Each travel mode is a <b>strategy</b>; the app is the <b>context</b>."),
         h2("2. The picture")]
    d = Drawing(170 * mm, 88 * mm)
    box(d, 5, 190, 130, 44, "PriceCalculator\n(context)\ngetPrice(booking)", LBLUE, BLUE, 9.5)
    box(d, 190, 200, 150, 30, "PricingStrategy (interface)\ncalculate(booking, parking)", LPURP, PURP, 9)
    arrow(d, 135, 215, 190, 215, "uses", PURP)
    st = [("HourlyPricing", "ceil(hours) x hourlyRate"), ("DailyPricing", "days x dailyRate"),
          ("MonthlyPricing", "flat monthlyRate")]
    for i, (n, f) in enumerate(st):
        x = 140 + i * 120
        box(d, x, 120, 110, 36, n + "\n" + f, LGREEN, GREEN, 8.5)
        arrow(d, x + 55, 156, 265, 200, None, GREEN, dash=[3, 2])
    box(d, 200, 30, 150, 40, "WeekendSurgePricing\nwraps ANY strategy\nresult x 1.5", LAMBER, AMBER, 8.5)
    arrow(d, 275, 70, 195, 120, "wraps", AMBER, lx=-14)
    label(d, 5, 165, "booking.type = 'hourly'", 8.5, INK, "start", "Courier")
    label(d, 5, 152, "  -> picks HourlyPricing", 8.5, INK, "start", "Courier")
    label(d, 5, 130, "is it the weekend?", 8.5, INK, "start", "Courier")
    label(d, 5, 117, "  -> wrap in WeekendSurge", 8.5, INK, "start", "Courier")
    label(d, 5, 50, "2.5 hrs, weekday:", 8.5, INK, "start", "Courier")
    label(d, 5, 38, "  3 x 40 = 120", 8.5, GREEN, "start", "Courier")
    label(d, 5, 22, "2.5 hrs, weekend:", 8.5, INK, "start", "Courier")
    label(d, 5, 10, "  120 x 1.5 = 180", 8.5, AMBER, "start", "Courier")
    s += [d, Paragraph("The calculator only knows <font face='Courier'>calculate()</font>. Which rule actually runs "
                       "is decided at runtime.", CAP)]

    s += [h2("3. Without vs. with Strategy"),
          code("""
function getPrice(b: Booking, p: Parking): number {
  let price;
  if (b.type === "hourly")       price = Math.ceil(b.hours) * p.hourlyRate;
  else if (b.type === "daily")   price = b.days * p.dailyRate;
  else if (b.type === "monthly") price = p.monthlyRate;
  else throw new Error("Unknown type");
  if (isWeekend()) price = Math.round(price * 1.5);
  return price;
  // Every new rule = edit this function again. It keeps growing, gets
  // harder to test, and one mistake breaks all pricing.
}
""", "Without Strategy: one growing if/else"),
          p("With Strategy, each rule is its own small class that can be tested alone, and adding a rule means adding "
            "a class, not editing the calculator."),
          h2("4. TypeScript code (from your project)"),
          code("""
interface PricingStrategy {
  calculate(booking: Booking, parking: Parking): number;
}

class HourlyPricing implements PricingStrategy {
  calculate(b: Booking, p: Parking) { return Math.ceil(b.hours) * p.hourlyRate; }
}
class DailyPricing implements PricingStrategy {
  calculate(b: Booking, p: Parking) { return b.days * p.dailyRate; }
}
class MonthlyPricing implements PricingStrategy {
  calculate(_b: Booking, p: Parking) { return p.monthlyRate; }
}

// A strategy that WRAPS another strategy
class WeekendSurgePricing implements PricingStrategy {
  constructor(private base: PricingStrategy, private multiplier = 1.5) {}
  calculate(b: Booking, p: Parking) {
    return Math.round(this.base.calculate(b, p) * this.multiplier);
  }
}

class PriceCalculator {                       // the CONTEXT
  private strategies: Record<string, PricingStrategy> = {
    hourly: new HourlyPricing(),
    daily: new DailyPricing(),
    monthly: new MonthlyPricing(),
  };

  getPrice(booking: Booking, parking: Parking): number {
    let strategy = this.strategies[booking.type];               // 1. pick
    if (!strategy) throw new Error(`Unknown type: ${booking.type}`);
    if (isWeekend()) strategy = new WeekendSurgePricing(strategy); // 2. swap
    return strategy.calculate(booking, parking);                 // 3. delegate
  }
}

const calc = new PriceCalculator();
const parking = { hourlyRate: 40, dailyRate: 300, monthlyRate: 3000 };
calc.getPrice({ type: "hourly", hours: 2.5, days: 0 }, parking); // 120 (weekday)
""", "Strategy/pricing.ts"),
          h2("5. TypeScript vs. other OOP languages"),
          h3("a) A strategy can just be a function"),
          p("In TypeScript (and Python, and modern Java/C# with lambdas) functions are values. A strategy with "
            "one method can simply be a <b>function type</b>. Older Java had no lambdas, which is why the classic "
            "pattern uses a class for every strategy."),
          code("""
type PricingFn = (b: Booking, p: Parking) => number;

const hourly:  PricingFn = (b, p) => Math.ceil(b.hours) * p.hourlyRate;
const daily:   PricingFn = (b, p) => b.days * p.dailyRate;
const monthly: PricingFn = (_b, p) => p.monthlyRate;

const surge = (base: PricingFn, x = 1.5): PricingFn =>
  (b, p) => Math.round(base(b, p) * x);

const strategies: Record<string, PricingFn> = { hourly, daily, monthly };
let fn = strategies[booking.type];
if (isWeekend()) fn = surge(fn);
fn(booking, parking);
""", "Function-based strategy (idiomatic TypeScript)"),
          callout("Use <b>classes</b> when a strategy needs its own settings or several methods (e.g. "
                  "<font face='Courier'>calculate()</font> + <font face='Courier'>describe()</font>). Use <b>functions</b> "
                  "when it is one small calculation.", "tip"),
          h3("b) Parameter properties are TypeScript-only"),
          callout("<font face='Courier'>constructor(private base: PricingStrategy, private multiplier = 1.5) {}</font> "
                  "declares <b>and</b> assigns two fields in one line. Java, C# and Python need you to write each field and "
                  "each <font face='Courier'>this.base = base</font> yourself. (C# 12 primary constructors are similar.)", "ts"),
          h3("c) Structural typing again"),
          p("Any object with a matching <font face='Courier'>calculate(b, p)</font> method is accepted as a "
            "<font face='Courier'>PricingStrategy</font>, even without <font face='Courier'>implements</font>. "
            "Java/C# require the class to declare it."),
          table([["", "TypeScript", "Python", "Java / C#"],
                 ["Strategy as a function", "Yes, very common", "Yes, very common", "Yes (lambdas, Java 8+)"],
                 ["Needs implements", "No", "No", "Yes"],
                 ["Short field syntax", "Parameter properties", "dataclasses", "Records / C# primary ctors"]],
                [38, 44, 44, 44]),
          h2("6. Where it's used in real projects"),
          table([["Real use", "The interchangeable strategies"],
                 ["Pricing (your example)", "Hourly, daily, monthly, surge, coupon, membership discount"],
                 ["Payments at checkout", "Card, UPI, wallet, cash on delivery"],
                 ["Sorting / filtering in a UI", "Sort by price, by distance, by rating"],
                 ["Authentication (e.g. Passport.js)", "Google login, GitHub login, email+password: literally called “strategies”"],
                 ["Compression / file upload", "Zip vs gzip; upload to S3 vs local disk"],
                 ["Retry / caching policies", "Retry immediately, exponential backoff, never"]],
                [62, 108]),
          h2("7. When to use it (and when not)"),
          h3("Use it when"),
          *bullets(["you have <b>several ways to do the same job</b> and pick one at runtime",
                    "your function has a growing <font face='Courier'>if/else</font> or "
                    "<font face='Courier'>switch</font> on a “type”",
                    "you want to <b>test each rule separately</b>",
                    "you want to <b>combine</b> rules (surge on top of hourly)"]),
          h3("Avoid it when"),
          *bullets(["there are only 2 simple cases that will never change: a plain <font face='Courier'>if</font> is clearer",
                    "the “strategies” don't actually share the same inputs and output"]),
          callout("<b>Strategy vs. Factory:</b> Factory decides <i>which object to create</i>. Strategy decides "
                  "<i>which algorithm to run</i>. They are often used together: a factory can pick the right strategy.", "warn"),
          h2("8. Quick recap"),
          *bullets(["<b>Goal:</b> swap algorithms without changing the code that uses them.",
                    "<b>How:</b> one interface, one class per algorithm, a context that picks and delegates.",
                    "<b>Bonus:</b> strategies can wrap each other (weekend surge).",
                    "<b>TS difference:</b> a strategy is often just a function; parameter properties; structural typing."])]
    return s

# ======================================================================
#                              OBSERVER
# ======================================================================
def observer():
    s = [Paragraph("Observer Pattern", H1),
         Paragraph("Behavioral pattern &middot; “Don't call us, we'll call you”", SUB),
         callout("Observer lets one object (the <b>subject</b>) keep a list of interested objects (the <b>observers</b>) "
                 "and <b>automatically notify all of them</b> whenever its state changes.", "idea"),
         h2("1. The real-world analogy"),
         p("Think of a <b>YouTube channel</b>. You hit <i>Subscribe</i> once. From then on, every time a video is uploaded "
           "you get a notification. You don't have to keep checking the channel. The channel doesn't know or care "
           "what each subscriber does with the notification. It just sends it to everyone on the list. "
           "The channel is the <b>subject</b>, the subscribers are the <b>observers</b>."),
         h2("2. The picture")]
    d = Drawing(170 * mm, 82 * mm)
    box(d, 5, 150, 150, 70, "WeatherStation (subject)\n\nobservers = [display, fan]\ntemperature = 26\nsetTemperature(26)",
        LBLUE, BLUE, 9.5)
    box(d, 320, 185, 150, 36, "TemperatureDisplay\nupdate(26) -> show it", LGREEN, GREEN, 9)
    box(d, 320, 125, 150, 36, "Fan\nupdate(26) -> 26 > 25, turn ON", LGREEN, GREEN, 9)
    box(d, 320, 65, 150, 36, "(any future observer)\nupdate(26) -> ...", GREY, colors.HexColor("#9ca3af"), 9)
    arrow(d, 155, 195, 320, 203, "update(26)", GREEN)
    arrow(d, 155, 180, 320, 143, "update(26)", GREEN, ly=-12)
    arrow(d, 155, 165, 320, 83, None, colors.HexColor("#9ca3af"), dash=[3, 2])
    box(d, 5, 40, 150, 50, "Observer (interface)\nupdate(temp: number)", LPURP, PURP, 9.5)
    label(d, 80, 25, "every observer only promises this ONE method", 8, PURP, font="Helvetica-Oblique")
    label(d, 80, 132, "1. state changes", 8.5, INK, font="Helvetica-Oblique")
    label(d, 80, 119, "2. loop over the list", 8.5, INK, font="Helvetica-Oblique")
    label(d, 80, 106, "3. call update() on each", 8.5, INK, font="Helvetica-Oblique")
    s += [d, Paragraph("One change, many reactions. The station never mentions Fan or Display by name; "
                       "it only loops over a list of <font face='Courier'>Observer</font>s.", CAP)]

    s += [KeepTogether([h2("3. Without vs. with Observer"),
          code("""
class WeatherStation {
  private display = new TemperatureDisplay();
  private fan = new Fan();

  setTemperature(temp: number) {
    this.temperature = temp;
    this.display.show(temp);      // station must know about the display
    this.fan.check(temp);         // ...and the fan
    // Add an AC, a phone alert, a logger? Edit this class every time.
  }
}
""", "Without Observer: the subject is hard-wired to every listener")]),
          p("With Observer, the station only holds a list. New listeners <b>subscribe themselves</b>, and the station's "
            "code never changes. This is the <b>Open/Closed Principle</b> again, plus <b>loose coupling</b>: "
            "the subject and observers only know each other through tiny interfaces."),
          h2("4. The four roles"),
          table([["Role", "In your code", "Job"],
                 ["Subject interface", "<font face='Courier'>Subject</font>",
                  "register / remove / notify: the subscription rules."],
                 ["Concrete subject", "<font face='Courier'>WeatherStation</font>",
                  "Holds the state (temperature) and the list of observers. Calls notify when the state changes."],
                 ["Observer interface", "<font face='Courier'>Observer</font>",
                  "Just <font face='Courier'>update(temp)</font>. The subject only depends on this."],
                 ["Concrete observers", "<font face='Courier'>TemperatureDisplay</font>, <font face='Courier'>Fan</font>",
                  "Decide for themselves how to react. The fan ignores anything up to 25 degrees."]], [36, 52, 82]),
          KeepTogether([h2("5. TypeScript code (from your project)"),
          code("""
interface Subject {
  registerObserver(o: Observer): void;
  removeObserver(o: Observer): void;
  notifyObservers(): void;
}
interface Observer {
  update(temp: number): void;
}

class WeatherStation implements Subject {
  private observers: Observer[] = [];
  private temperature = 0;

  registerObserver(o: Observer) { this.observers.push(o); }

  removeObserver(o: Observer) {
    const i = this.observers.indexOf(o);
    if (i !== -1) this.observers.splice(i, 1);    // guard: see "Watch out"
  }

  notifyObservers() {
    for (const o of this.observers) o.update(this.temperature);
  }

  setTemperature(temp: number) {
    this.temperature = temp;
    this.notifyObservers();                        // change + notify together
  }
}

class Fan implements Observer {
  constructor(station: Subject) { station.registerObserver(this); }
  update(temp: number) {
    if (temp > 25) console.log("Its Hot!!! Im turning ON");
  }
}

const station = new WeatherStation();
new TemperatureDisplay(station);
new Fan(station);

station.setTemperature(20);   // display updates, fan stays off
station.setTemperature(26);   // display updates, fan turns ON
""", "Observer/whether.ts (shortened)")]),
          callout("<font face='Courier'>indexOf()</font> returns <b>-1</b> when the item isn't in the array, and "
                  "<font face='Courier'>splice(-1, 1)</font> removes the <b>last</b> element. So removing an observer that "
                  "was never registered would silently unsubscribe someone else. Always check for -1 first "
                  "(your file now does).", "warn"),
          h3("Push vs. pull"),
          table([["Style", "How", "Trade-off"],
                 ["Push (your code)", "Subject sends the data: <font face='Courier'>update(temp)</font>",
                  "Simple. But if you later add humidity, every observer's signature changes."],
                 ["Pull", "Subject sends itself: <font face='Courier'>update(station)</font>; observer calls "
                  "<font face='Courier'>station.getTemperature()</font>",
                  "Observers take only what they need; adding new data doesn't break them."]], [30, 70, 70]),
          h2("6. TypeScript vs. other OOP languages"),
          h3("a) An observer can just be a callback function"),
          p("Since functions are values in TypeScript, an observer with a single <font face='Courier'>update()</font> "
            "method is often written as a plain function. This is how most JavaScript APIs work, and "
            "returning an <b>unsubscribe function</b> is a very common TS idiom:"),
          code("""
type Listener = (temp: number) => void;

class WeatherStation {
  private listeners = new Set<Listener>();   // Set: no duplicates, easy delete

  subscribe(fn: Listener): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);  // caller keeps this to unsubscribe
  }

  setTemperature(t: number) {
    this.listeners.forEach(fn => fn(t));
  }
}

const station = new WeatherStation();
const stop = station.subscribe(t => console.log(`Display: ${t} C`));
station.subscribe(t => { if (t > 25) console.log("Fan ON"); });

station.setTemperature(26);
stop();   // display unsubscribes
""", "Idiomatic TypeScript: callbacks + unsubscribe"),
          h3("b) It's built into the platform"),
          callout("JavaScript is full of Observer: <font face='Courier'>button.addEventListener('click', fn)</font> in the "
                  "browser, <font face='Courier'>EventEmitter</font> (<font face='Courier'>emitter.on('data', fn)</font>) in Node, "
                  "and <font face='Courier'>EventTarget</font> everywhere. Java has listener interfaces (and the old, deprecated "
                  "<font face='Courier'>java.util.Observable</font>). C# has the <font face='Courier'>event</font> keyword built "
                  "into the language. Python has no built-in, so you usually write it yourself or use a library.", "ts"),
          h3("c) Single thread = no locking, but watch async"),
          p("In Java/C#, notifying observers from several threads needs locks or a thread-safe list. JavaScript runs on one "
            "thread, so the loop is safe. The catch: if an observer's <font face='Courier'>update()</font> is "
            "<font face='Courier'>async</font>, the subject does <b>not</b> wait for it, and errors in it won't reach the subject."),
          table([["", "TypeScript", "Python", "Java / C#"],
                 ["Observer as a function", "Yes, the usual way", "Yes (callables)", "Yes (lambdas / delegates)"],
                 ["Built-in support", "addEventListener, EventEmitter", "None (DIY / libraries)",
                  "Java: listeners; C#: event keyword"],
                 ["Thread-safety worries", "No (one thread)", "Some", "Yes"]], [38, 44, 40, 48]),
          h2("7. Where it's used in real projects"),
          table([["Real use", "Subject → Observers"],
                 ["DOM events", "A button → every click handler attached to it"],
                 ["Node.js EventEmitter / streams", "A file stream → 'data', 'end', 'error' listeners"],
                 ["React state (Redux, Zustand, MobX)", "The store → every component that subscribed to it"],
                 ["RxJS / Angular", "An Observable → its subscribers (Observer pattern on steroids)"],
                 ["WebSockets / live dashboards", "Server price feed → every open chart"],
                 ["Your parking app", "A slot becomes free → waiting users, the map view, the analytics logger"]],
                [65, 105]),
          h2("8. When to use it (and when not)"),
          h3("Use it when"),
          *bullets(["<b>one change</b> must trigger reactions in <b>many</b> places",
                    "you don't know in advance <b>who</b> (or how many) will be interested",
                    "you want to add new reactions <b>without editing</b> the subject"]),
          h3("Watch out for"),
          *bullets(["<b>Memory leaks:</b> the subject holds a reference to each observer, so a forgotten observer is never "
                    "garbage-collected. Always unsubscribe (React: return the cleanup from <font face='Courier'>useEffect</font>).",
                    "<b>Hard to trace:</b> a single <font face='Courier'>setTemperature()</font> can trigger a long chain of "
                    "updates that are hard to follow in a debugger.",
                    "<b>Order:</b> observers run in subscription order. Don't write code that depends on that.",
                    "<b>Infinite loops:</b> an observer that changes the subject's state inside "
                    "<font face='Courier'>update()</font> triggers another notify."]),
          callout("<b>Observer vs. Strategy:</b> Strategy picks <i>one</i> algorithm to run. Observer tells <i>all</i> "
                  "listeners that something happened. Strategy is “how do I do this?”; Observer is “who needs to "
                  "know?”.", "tip"),
          h2("9. Quick recap"),
          *bullets(["<b>Goal:</b> when one thing changes, everyone interested hears about it automatically.",
                    "<b>How:</b> subject keeps a list; observers implement <font face='Courier'>update()</font>; "
                    "notify loops over the list.",
                    "<b>Benefit:</b> subject and observers are loosely coupled; add listeners without touching the subject.",
                    "<b>TS difference:</b> usually just callbacks + an unsubscribe function; built into DOM and Node.",
                    "<b>Careful:</b> unsubscribe to avoid leaks; guard <font face='Courier'>indexOf() === -1</font>."])]
    return s


# ======================================================================
#                              ADAPTER
# ======================================================================
def adapter():
    C = lambda t: f"<font face='Courier'>{t}</font>"
    s = [Paragraph("Adapter Pattern", H1),
         Paragraph("Structural pattern &middot; “Make it fit without changing it”", SUB),
         callout("Adapter wraps a class whose methods <b>don't match</b> what your code expects, and exposes the "
                 "<b>interface your code already uses</b>. Neither side has to change.", "idea"),
         h2("1. The real-world analogy"),
         p("You fly from India to the UK with your laptop charger. The UK socket has a different shape. You don't "
           "rewire the hotel wall, and you don't cut the plug off your charger. You buy a small <b>travel adapter</b>: "
           "one side fits the UK socket, the other side fits your Indian plug. The socket is the <b>adaptee</b>, your "
           "plug is the <b>client</b>, and the little plastic block in the middle is the <b>adapter</b>."),
         h2("2. The picture")]
    d = Drawing(170 * mm, 80 * mm)
    box(d, 5, 165, 130, 44, "ParkingBooking\n(client)\nbookParking(500)", LBLUE, BLUE, 9.5)
    box(d, 190, 170, 160, 36, "PaymentProcessor (target)\npay(amount)", LPURP, PURP, 9.5)
    arrow(d, 135, 188, 190, 188, "calls", PURP)
    box(d, 150, 90, 120, 40, "RazorpayPayment\nalready has pay()", LGREEN, GREEN, 9)
    box(d, 300, 90, 140, 40, "StripeAdapter\npay(rupees)", LAMBER, AMBER, 9.5)
    arrow(d, 210, 130, 250, 170, None, GREEN, dash=[3, 2])
    arrow(d, 370, 130, 300, 170, "implements", AMBER, dash=[3, 2], lx=28)
    box(d, 300, 10, 140, 40, "Stripe (adaptee)\nmakePayment(paise)", LRED, RED, 9.5)
    arrow(d, 370, 90, 370, 50, "rupees x 100", AMBER, lx=-34, ly=-2)
    label(d, 5, 130, "Client never sees Stripe.", 8.5, INK, "start", "Helvetica-Oblique")
    label(d, 5, 117, "It only calls pay(amount).", 8.5, INK, "start", "Helvetica-Oblique")
    label(d, 5, 50, "pay(500)", 8.5, AMBER, "start", "Courier")
    label(d, 5, 38, "  -> makePayment(50000)", 8.5, RED, "start", "Courier")
    label(d, 5, 20, "Different name, different unit,", 8.5, INK, "start", "Helvetica-Oblique")
    label(d, 5, 8, "fixed in one place.", 8.5, INK, "start", "Helvetica-Oblique")
    s += [d, Paragraph("Razorpay already fits, so it plugs in directly. Stripe doesn't, so it goes through the adapter.", CAP)]

    s += [KeepTogether([h2("3. Without vs. with Adapter"),
          code("""
class ParkingBooking {
  bookParking(amount: number, gateway: string) {
    if (gateway === "razorpay") {
      razorpay.pay(amount);
    } else if (gateway === "stripe") {
      stripe.makePayment(amount * 100);   // Stripe wants paise
    }
    // Every new gateway = another branch here, with its own quirks.
    // Booking logic now knows about every SDK's method names and units.
  }
}
""", "Without Adapter: booking code knows every SDK")]),
          p("With Adapter, the booking code talks to <b>one interface</b>. Each SDK's quirks (method name, units, "
            "response shape) live inside its own adapter. Swapping or adding a gateway never touches the booking code."),
          h2("4. The four roles"),
          table([["Role", "In your code", "Job"],
                 ["Target", C("PaymentProcessor"), "The interface your app wants: " + C("pay(amount)") + "."],
                 ["Adaptee", C("Stripe"), "Existing / third-party class you can't or don't want to change. "
                  "Has " + C("makePayment(paise)") + " instead."],
                 ["Adapter", C("StripeAdapter"), "Implements the target, holds an adaptee, and translates each call."],
                 ["Client", C("ParkingBooking"), "Uses only the target interface. Doesn't know adapters exist."]],
                [26, 46, 98]),
          KeepTogether([h2("5. TypeScript code (from your project)"),
          code("""
interface PaymentProcessor {                  // Target
  pay(amount: number): void;
}

class Stripe {                                // Adaptee (third-party)
  makePayment(amountInPaise: number): void {
    console.log(`Paid Rs ${amountInPaise / 100} using Stripe`);
  }
}

class StripeAdapter implements PaymentProcessor {   // Adapter
  constructor(private stripe: Stripe) {}
  pay(amount: number): void {
    this.stripe.makePayment(amount * 100);    // translate name + unit
  }
}

class ParkingBooking {                        // Client
  constructor(private payment: PaymentProcessor) {}
  bookParking(amount: number) {
    console.log("Booking parking...");
    this.payment.pay(amount);
    console.log("Booking successful!");
  }
}

new ParkingBooking(new RazorpayPayment()).bookParking(500);
new ParkingBooking(new StripeAdapter(new Stripe())).bookParking(500);
""", "Adapter/adapter.ts (shortened)")]),
          h2("6. Backend to frontend (Adapter/fullstack)"),
          p("The " + C("fullstack") + " folder runs the same idea as a tiny web app. Run "
            + C("npx tsx server.ts") + " inside it and open " + C("http://localhost:3000") + "."),
          h3("a) What's a REST API?"),
          p("The browser and the server are separate programs. A <b>REST API</b> is how they talk: the browser sends an "
            "HTTP request to a URL, the server replies with JSON. A request has a <b>method</b> (" + C("GET") +
            " = give me something, " + C("POST") + " = do something), a <b>URL</b> (" + C("/api/book") +
            ") and a <b>body</b> (the data, e.g. " + C("{ amount: 500, gateway: 'stripe' }") + ")."),
          h3("b) What's a controller?"),
          p("The function that handles one request. Like a receptionist, it: (1) <b>reads</b> the request, "
            "(2) <b>checks</b> the input, (3) <b>calls</b> the real logic, (4) <b>sends</b> the response. "
            "It doesn't do the payment itself."),
          h3("c) How the layers stack up")]
    d = Drawing(170 * mm, 30 * mm)
    names = [("Browser", "fetch()"), ("Route", "/api/book"), ("Controller", "req -> res"),
             ("Service", "bookParking()"), ("Adapter", "StripeAdapter"), ("SDK", "Stripe")]
    fills = [(GREY, INK), (LBLUE, BLUE), (LBLUE, BLUE), (LGREEN, GREEN), (LAMBER, AMBER), (LRED, RED)]
    for i, ((n, sub), (f, st)) in enumerate(zip(names, fills)):
        x = 2 + i * 80
        box(d, x, 30, 68, 36, n + "\n" + sub, f, st, 8.5)
        if i < 5: arrow(d, x + 68, 48, x + 80, 48)
    label(d, 240, 10, "the same { gateway, transactionId, amount, success } JSON goes back for every gateway",
          8, INK, font="Helvetica-Oblique")
    s += [d,
          code("""
class StripeAdapter implements PaymentProcessor {
  private sdk = new StripeSDK();
  pay(amount: number): PaymentResult {
    const res = this.sdk.charge({ cents: amount * 100, currency: "inr" });
    return {                                  // Stripe's shape -> our shape
      gateway: "Stripe",
      transactionId: res.chargeId,
      amount: res.amountCents / 100,
      success: res.paid,
    };
  }
}

const processors: Record<string, PaymentProcessor> = {
  razorpay: new RazorpayAdapter(),
  stripe: new StripeAdapter(),                // add a gateway = add one line
};
""", "Adapter/fullstack/server.ts (adapter part)"),
          callout("In a real app the adapter converts <b>both ways</b>: your input into the SDK's format, and the "
                  "SDK's response back into your format. That's why the frontend shows every gateway the same way.", "tip"),
          table([["Layer", "Job", "In server.ts"],
                 ["Route", "Matches a URL to a controller", C("if (req.url === '/api/book')")],
                 ["Controller", "Reads request, validates, sends response", "the " + C("req.on('end', ...)") + " block"],
                 ["Service", "Business logic", C("bookParking()")],
                 ["Adapter", "Translates to / from third-party code", C("StripeAdapter") + ", " + C("RazorpayAdapter")]],
                [28, 62, 80]),
          h2("7. TypeScript vs. other OOP languages"),
          h3("a) An adapter can just be a function"),
          p("If the target is a single method, you don't need a class. A function that returns an object with the right "
            "shape is an adapter too:"),
          code("""
const fromStripe = (stripe: Stripe): PaymentProcessor => ({
  pay: (amount) => stripe.makePayment(amount * 100),
});

new ParkingBooking(fromStripe(new Stripe())).bookParking(500);
""", "Function adapter (idiomatic TypeScript)"),
          KeepTogether([h3("b) Structural typing: sometimes no adapter at all"),
          callout("TypeScript checks <b>shape</b>, not names. If a third-party class already has a "
                  + C("pay(amount: number)") + " method, it already <i>is</i> a " + C("PaymentProcessor") +
                  ", even without " + C("implements") + ". In Java/C# you'd still need an adapter just to "
                  "declare the interface.", "ts")]),
          h3("c) Object adapter vs. class adapter"),
          p("Your " + C("StripeAdapter") + " <b>holds</b> a Stripe object (composition): an <b>object adapter</b>. "
            "Languages with multiple inheritance (C++, Python) can also write a <b>class adapter</b> that inherits from "
            "both the target and the adaptee. TypeScript, Java and C# allow only one base class, so object adapters "
            "are the norm, and they're usually the better choice anyway."),
          table([["", "TypeScript", "Python", "Java / C#"],
                 ["Adapter as a function", "Yes, common", "Yes", "Yes (lambdas) for 1-method interfaces"],
                 ["Needs implements", "No (shape match)", "No (duck typing)", "Yes"],
                 ["Class adapter possible", "No", "Yes (multiple inheritance)", "No"]], [42, 40, 44, 44]),
          h2("8. Where it's used in real projects"),
          table([["Real use", "What's being adapted"],
                 ["Payment gateways (your example)", "Stripe, Razorpay, PayPal SDKs -> one " + C("PaymentProcessor")],
                 ["SMS / email providers", "Twilio, MSG91, SendGrid -> one " + C("send(to, text)")],
                 ["File storage", "AWS S3, Google Cloud Storage, local disk -> one " + C("upload(file)")],
                 ["API response mapping", "A backend's " + C("snake_case") + " JSON -> the frontend's " + C("camelCase") + " models"],
                 ["Database drivers / ORMs", "Prisma, TypeORM adapt MySQL, Postgres, SQLite to one query API"],
                 ["Legacy code", "An old module with a clunky API wrapped behind a clean interface"]],
                [62, 108]),
          h2("9. When to use it (and when not)"),
          h3("Use it when"),
          *bullets(["you want to use a class whose interface <b>doesn't match</b> yours, and you <b>can't change it</b> "
                    "(third-party SDK, legacy code)",
                    "you may <b>swap providers</b> later (Stripe today, Razorpay tomorrow)",
                    "you want to keep vendor-specific details out of your business logic"]),
          h3("Avoid it when"),
          *bullets(["you own both sides: just change one of them to match",
                    "the interfaces already match (TypeScript's structural typing often makes this true)"]),
          callout("<b>Adapter vs. Facade vs. Decorator:</b> Adapter <i>changes</i> an interface to one the client expects. "
                  "Facade <i>simplifies</i> a whole complicated subsystem behind one easy interface. Decorator <i>keeps</i> "
                  "the same interface and <i>adds behaviour</i>.", "warn"),
          h2("10. Quick recap"),
          *bullets(["<b>Goal:</b> make an incompatible class work with your code without changing either.",
                    "<b>How:</b> a class that implements your interface and translates each call to the adaptee.",
                    "<b>Full stack:</b> adapters live in the backend; the frontend only sees one consistent JSON shape.",
                    "<b>TS difference:</b> often just a function; structural typing can make it unnecessary."])]
    return s

# ======================================================================
#                              STATE
# ======================================================================
def state():
    C = lambda t: f"<font face='Courier'>{t}</font>"
    s = [Paragraph("State Pattern", H1),
         Paragraph("Behavioral pattern &middot; “Same button, different behaviour”", SUB),
         callout("State puts the behaviour for each situation (each <b>state</b>) in its <b>own class</b>. The object "
                 "forwards every action to its current state, and the states <b>switch it to the next state</b> themselves.",
                 "idea"),
         h2("1. The real-world analogy"),
         p("Think of your <b>phone's power button</b>. When the screen is off, pressing it wakes the phone. When it's "
           "on the lock screen, pressing it turns the screen off. During a call, it mutes the ringer. Same button, "
           "different result, depending on what the phone is <i>currently doing</i>. A <b>vending machine</b> works the same "
           "way: “insert coin” means something different before and after you've picked an item."),
         h2("2. The picture")]
    d = Drawing(170 * mm, 72 * mm)
    box(d, 10, 130, 110, 40, "IdleState\nwaiting", LBLUE, BLUE, 9.5)
    box(d, 185, 130, 120, 40, "ItemSelectedState\nwaiting for money", LBLUE, BLUE, 9.5)
    box(d, 365, 130, 110, 40, "HasMoneyState\nready to dispense", LBLUE, BLUE, 9.5)
    box(d, 185, 25, 120, 40, "DispensingState\nbusy", LAMBER, AMBER, 9.5)
    arrow(d, 120, 150, 185, 150, "selectItem()", GREEN)
    arrow(d, 305, 150, 365, 150, "insertCoin()", GREEN)
    arrow(d, 420, 130, 305, 50, "dispenseItem()", GREEN, lx=40)
    arrow(d, 185, 45, 65, 130, "reset()", GREEN, lx=-28)
    label(d, 240, 190, "VendingMachine.currentState points to exactly ONE of these at a time",
          8.5, INK, font="Helvetica-Oblique")
    label(d, 245, 5, "Any other action: print a message and stay in the same state.",
          8.5, colors.HexColor("#6b7280"), font="Helvetica-Oblique")
    s += [d, Paragraph("Each arrow is a " + C("context.setState(new NextState())") + " call inside a state class.", CAP)]

    s += [KeepTogether([h2("3. Without vs. with State"),
          code("""
class VendingMachine {
  state = "idle";

  insertCoin(amount: number) {
    if (this.state === "idle") console.log("Select an item first");
    else if (this.state === "selected") { this.amount = amount; this.state = "paid"; }
    else if (this.state === "paid") console.log("Money already inserted");
    else if (this.state === "dispensing") console.log("Please wait");
  }
  selectItem(code: string)  { /* the same 4-way if/else again */ }
  dispenseItem()            { /* ...and again */ }
  // Add a "SoldOut" state? Edit EVERY method. Easy to miss one.
}
""", "Without State: every method switches on a string")]),
          p("With State, each state is one class that answers all three actions for <i>its</i> situation. Adding a "
            "new state means adding one class. The machine's own methods never change: they just delegate."),
          h2("4. The three roles"),
          table([["Role", "In your code", "Job"],
                 ["State interface", C("MachineState"), "The actions every state must handle: "
                  + C("selectItem") + ", " + C("insertCoin") + ", " + C("dispenseItem") + "."],
                 ["Concrete states", C("IdleState") + ", " + C("ItemSelectedState") + ", " + C("HasMoneyState") + ", "
                  + C("DispensingState"), "Each decides what an action means right now, and which state comes next."],
                 ["Context", C("VendingMachine"), "Holds the data and " + C("currentState") +
                  ". Its public methods just forward to the current state."]], [32, 58, 80]),
          KeepTogether([h2("5. TypeScript code (from your project)"),
          code("""
interface MachineState {
  selectItem(ctx: VendingMachine, itemCode: string): void;
  insertCoin(ctx: VendingMachine, amount: number): void;
  dispenseItem(ctx: VendingMachine): void;
}

class IdleState implements MachineState {
  selectItem(ctx: VendingMachine, itemCode: string) {
    ctx.setSelectedItem(itemCode);
    ctx.setState(new ItemSelectedState());        // the state moves the machine on
  }
  insertCoin()   { console.log("Please select an item before inserting coins."); }
  dispenseItem() { console.log("No item selected. Nothing to dispense."); }
}
// ItemSelectedState, HasMoneyState, DispensingState follow the same idea

class VendingMachine {                            // Context
  private currentState: MachineState = new IdleState();
  setState(s: MachineState) { this.currentState = s; }

  selectItem(code: string) { this.currentState.selectItem(this, code); }
  insertCoin(amt: number)  { this.currentState.insertCoin(this, amt); }
  dispenseItem()           { this.currentState.dispenseItem(this); }
}

const vm = new VendingMachine();
vm.insertCoin(1);      // "Please select an item before inserting coins."
vm.selectItem("A1");   // Idle -> ItemSelected
vm.insertCoin(10);     // ItemSelected -> HasMoney
vm.dispenseItem();     // HasMoney -> Dispensing -> Idle
""", "State/state.ts (shortened)")]),
          h3("Every action in every state"),
          table([["State", "selectItem()", "insertCoin()", "dispenseItem()"],
                 ["Idle", "<b>save item -> ItemSelected</b>", "“select an item first”", "“nothing to dispense”"],
                 ["ItemSelected", "“already selected”", "<b>save amount -> HasMoney</b>", "“insert coin first”"],
                 ["HasMoney", "“can't change item”", "“money already inserted”", "<b>dispense -> Idle</b>"],
                 ["Dispensing", "“please wait”", "“please wait”", "“already dispensing”"]], [30, 46, 47, 47]),
          p("This grid is the whole design. Each <b>row</b> is one class. In the if/else version, each <b>column</b> is "
            "one method full of branches."),
          callout("Two things in your file to notice: (1) " + C("insertedAmount") + " is saved but never checked "
                  "against a price, so any amount buys the item. A real machine would compare it and return change. "
                  "(2) " + C("DispensingState") + " is set and then " + C("reset()") + " runs on the very next line, so its "
                  "methods never get a chance to run. It only matters if dispensing is slow / " + C("async") +
                  " (e.g. waiting for a motor).", "warn"),
          h2("6. TypeScript vs. other OOP languages"),
          h3("a) States can be plain objects"),
          p("States usually have no fields of their own, so creating " + C("new IdleState()") + " on every transition "
            "is wasteful. In TypeScript you can make each state a single shared object:"),
          code("""
const Idle: MachineState = {
  selectItem(ctx, code) { ctx.setSelectedItem(code); ctx.setState(ItemSelected); },
  insertCoin()          { console.log("Select an item first"); },
  dispenseItem()        { console.log("Nothing to dispense"); },
};
// ItemSelected, HasMoney, Dispensing: same shape, defined once and reused
""", "State objects instead of classes"),
          h3("b) For simple cases: a union type + switch"),
          callout("If the states have little behaviour, TypeScript's union types give you type safety without classes: "
                  + C("type Status = 'idle' | 'selected' | 'paid'") + ". The compiler warns you if a " + C("switch") +
                  " misses a case. Java/C# use " + C("enum") + "s for this; Python uses " + C("Enum") + " or "
                  + C("Literal") + ". For complex machines in JS/TS, the <b>XState</b> library is popular.", "ts"),
          h3("c) Classes that point at each other"),
          p("States reference " + C("VendingMachine") + " and the machine references the states. TypeScript and "
            "Java handle this fine. In Python you'd write the type hint as a string (" + C("'VendingMachine'") +
            ") because the class isn't defined yet."),
          table([["", "TypeScript", "Python", "Java / C#"],
                 ["States as shared objects", "Object literals", "Module-level instances", "Singletons / enum with methods"],
                 ["Lightweight alternative", "Union type + switch", "Enum + match", "enum + switch"],
                 ["Library", "XState", "transitions", "Spring Statemachine / Stateless"]], [42, 40, 44, 44]),
          h2("7. Where it's used in real projects"),
          table([["Real use", "The states"],
                 ["Parking slot", "Free -> Reserved -> Occupied -> Free (can't reserve an occupied slot)"],
                 ["Order / booking status", "Placed -> Paid -> Confirmed -> Completed / Cancelled"],
                 ["Payment", "Pending -> Authorized -> Captured / Failed / Refunded"],
                 ["UI data loading", "Idle -> Loading -> Success / Error (what the screen shows)"],
                 ["Media player", "Stopped, Playing, Paused: the play button acts differently in each"],
                 ["Documents / PRs", "Draft -> In review -> Approved -> Published"]], [50, 120]),
          h2("8. When to use it (and when not)"),
          h3("Use it when"),
          *bullets(["an object's behaviour <b>depends on what it's currently doing</b>",
                    "many methods have the same " + C("if (state === ...)") + " checks",
                    "some actions must be <b>blocked</b> in some states (no refund before payment)",
                    "you expect to <b>add more states</b> later"]),
          h3("Avoid it when"),
          *bullets(["there are only 2 states and a couple of methods: a boolean or a union type is clearer",
                    "the states don't really change behaviour, they're just a label to display"]),
          callout("<b>State vs. Strategy:</b> the code looks almost identical (an interface + several classes + a context "
                  "that delegates). The difference is <i>who switches</i>. In Strategy, the <b>caller</b> picks the algorithm "
                  "from outside. In State, the <b>states switch themselves</b> as things happen.", "warn"),
          h2("9. Quick recap"),
          *bullets(["<b>Goal:</b> same action, different behaviour depending on the current state, without if/else everywhere.",
                    "<b>How:</b> one class per state; the context forwards actions; states call " + C("setState()") + ".",
                    "<b>Benefit:</b> add a state by adding a class; illegal actions are handled in one obvious place.",
                    "<b>TS difference:</b> states can be shared object literals; union types for simple cases."])]
    return s


BASE = OUT
for folder, fname, fn, title in [("Singleton", "Singleton-Pattern.pdf", singleton, "Singleton Pattern"),
                                 ("Factory Method", "Factory-Method-Pattern.pdf", factory, "Factory Method Pattern"),
                                 ("Strategy", "Strategy-Pattern.pdf", strategy, "Strategy Pattern"),
                                 ("Observer", "Observer-Pattern.pdf", observer, "Observer Pattern"),
                                 ("Adapter", "Adapter-Pattern.pdf", adapter, "Adapter Pattern"),
                                 ("State", "State-Pattern.pdf", state, "State Pattern")]:
    if len(sys.argv) > 2 and folder not in sys.argv[2:]:
        continue   # e.g. `python make_pdfs.py . Observer` builds only that one
    OUT_PATH = os.path.join(BASE, folder, fname)
    build(fn(), title)
    print("wrote", OUT_PATH)
