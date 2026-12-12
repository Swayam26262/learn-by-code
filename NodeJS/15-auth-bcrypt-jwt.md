# Day 15: Authentication with bcrypt and JWT

![Day 15 cheat sheet](sketches/15-auth-bcrypt-jwt.svg)

**Authentication** = who are you? (login). **Authorization** = what are you allowed to do? (Day 16).

## 1. Never store plain passwords

If your DB leaks:

| Stored as | What the attacker gets |
|---|---|
| plain text | every password, instantly |
| SHA-256 hash | most passwords in hours: SHA-256 is **designed to be fast** (billions/sec on a GPU), and the same password always gives the same hash, so **rainbow tables** work |
| **bcrypt** hash | very slow to crack: **salted** + **deliberately slow** |

## 2. bcrypt: salt + cost factor

```
npm i bcrypt        # (or bcryptjs: pure JS, slower, no native build)
```

```js
const bcrypt = require("bcrypt");

const hash = await bcrypt.hash("myPassword1", 12); // 12 = cost factor
// $2b$12$SQSB0GzagPqMWSiKWYqG6eZlqWcX3zdhakGVFzesImTIXFl2PKxFi
//  │   │  └──── 22-char salt ────┘└────── 31-char hash ──────┘
//  │   └─ cost (2^12 rounds)
//  └─ algorithm version

await bcrypt.compare("myPassword1", hash);  // true
await bcrypt.compare("wrong", hash);        // false
```

- **Salt**: random data added to each password before hashing. Two users with the same password get **different hashes**, so precomputed tables are useless. bcrypt stores the salt **inside** the hash string, so you don't store it separately.
- **Cost factor**: each +1 **doubles** the work. 10 to 12 is typical (about 100 to 300 ms per hash). Slow for attackers, fine for one login.
- Use the **async** versions; `hashSync` blocks the event loop (it runs on the libuv thread pool when async).
- Alternatives: **argon2** (modern winner), scrypt (built into `node:crypto`).

## 3. JWT: JSON Web Token

A signed string that says "this is user 42, role member, valid until X". The server can **verify** it without a DB lookup.

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0MiIsInJvbGUiOiJtZW1iZXIiLCJpYXQiOjE3NjU1MzQ0MDAsImV4cCI6MTc2NTUzNTMwMH0.3x8Yc...
└──────────── header ──────────────┘ └────────────────────────── payload ─────────────────────────────────┘ └ signature ┘
```

Three **base64url** parts separated by dots:

| Part | Content |
|---|---|
| Header | `{ "alg": "HS256", "typ": "JWT" }` |
| Payload (claims) | `{ "sub": "42", "role": "member", "iat": 1765534400, "exp": 1765535300 }` |
| Signature | `HMAC-SHA256(header + "." + payload, SECRET)` |

### Decode by hand

```js
const [header, payload] = token.split(".");
JSON.parse(Buffer.from(header, "base64url").toString());  // { alg: 'HS256', typ: 'JWT' }
JSON.parse(Buffer.from(payload, "base64url").toString()); // { sub: '42', role: 'member', iat, exp }
```

> The payload is **encoded, not encrypted**. Anyone can read it. **Never put passwords or secrets in a JWT.**
> The **signature** is what stops tampering: change one character of the payload and verification fails.

Standard claims: `sub` (subject / user id), `iat` (issued at), `exp` (expires), `iss` (issuer), `aud` (audience). Times are in **seconds**.

### Sign and verify

```
npm i jsonwebtoken
```

```js
const jwt = require("jsonwebtoken");

const token = jwt.sign(
    { sub: String(user.id), role: user.role },
    process.env.JWT_SECRET,             // long random string, from env
    { expiresIn: "15m" },
);

try {
    const payload = jwt.verify(token, process.env.JWT_SECRET, { algorithms: ["HS256"] });
    console.log(payload.sub);
} catch (err) {
    // err.name: 'TokenExpiredError' or 'JsonWebTokenError'
}
```

- `jwt.decode()` does **not** check the signature. Never trust it for auth.
- **HS256** = one shared secret (signs and verifies). **RS256** = private key signs, public key verifies (good when other services verify tokens).
- Pin `algorithms` in `verify` (prevents "alg: none" and algorithm-confusion tricks).

## 4. Access token vs refresh token

| | Access token | Refresh token |
|---|---|---|
| Lifetime | **short** (5 to 15 min) | **long** (7 to 30 days) |
| Sent with | every API request | only to `/auth/refresh` |
| Used for | proving who you are | getting a new access token |
| Stored on server? | no (stateless) | **yes** (hashed, so it can be revoked) |

Why two? JWTs **can't be revoked** before they expire. A short access token limits damage if stolen; the refresh token (which the server tracks) lets you log out and revoke.

## 5. Where to store tokens in the browser

| | localStorage | httpOnly cookie |
|---|---|---|
| JS can read it? | **yes** -> any **XSS** can steal it | **no** |
| Sent automatically? | no (you add `Authorization` header) | yes -> need **CSRF** protection |
| Works across domains | easy | needs CORS `credentials` + cookie settings |

Common good setup: **access token in memory** (JS variable), **refresh token in an httpOnly, Secure, SameSite cookie**.

```js
res.cookie("refreshToken", token, {
    httpOnly: true,                 // JS can't read it
    secure: true,                   // HTTPS only
    sameSite: "strict",             // not sent on cross-site requests (CSRF defence)
    path: "/api/v1/auth",           // only sent to auth routes
    maxAge: 7 * 24 * 60 * 60 * 1000,
});
```

## 6. Signup, login, auth middleware, /me

```js
// auth.service.js
const bcrypt = require("bcrypt");
const jwt = require("jsonwebtoken");
const AppError = require("../../utils/AppError");

exports.signup = async ({ name, email, password }) => {
    const exists = await User.findOne({ email });
    if (exists) throw new AppError(409, "Email already registered");
    const passwordHash = await bcrypt.hash(password, 12);
    const user = await User.create({ name, email, passwordHash });
    return { id: user.id, name, email };
};

exports.login = async ({ email, password }) => {
    const user = await User.findOne({ email }).select("+passwordHash");
    // same message for "no user" and "wrong password" -> don't reveal which emails exist
    if (!user || !(await bcrypt.compare(password, user.passwordHash))) {
        throw new AppError(401, "Invalid email or password");
    }
    const accessToken = jwt.sign({ sub: String(user.id), role: user.role }, process.env.JWT_SECRET, {
        expiresIn: "15m",
    });
    return { accessToken };
};
```

```js
// middleware/auth.js
const jwt = require("jsonwebtoken");
const AppError = require("../utils/AppError");

module.exports = function auth(req, res, next) {
    const header = req.get("Authorization") || "";
    const [scheme, token] = header.split(" ");
    if (scheme !== "Bearer" || !token) return next(new AppError(401, "Login required"));
    try {
        const payload = jwt.verify(token, process.env.JWT_SECRET, { algorithms: ["HS256"] });
        req.user = { id: payload.sub, role: payload.role };
        next();
    } catch (err) {
        next(new AppError(401, err.name === "TokenExpiredError" ? "Token expired" : "Invalid token"));
    }
};
```

```js
// routes
router.post("/auth/signup", validate(signupSchema), async (req, res) => {
    res.status(201).json(await authService.signup(req.body));
});
router.post("/auth/login", validate(loginSchema), async (req, res) => {
    res.json(await authService.login(req.body));
});
router.get("/me", auth, async (req, res) => {
    const user = await User.findById(req.user.id);
    res.json(user);
});
```

Client usage:

```
curl -X POST localhost:3000/api/v1/auth/login -H "Content-Type: application/json" \
     -d '{"email":"s@example.com","password":"myPassword1"}'
# { "accessToken": "eyJ..." }

curl localhost:3000/api/v1/me -H "Authorization: Bearer eyJ..."
```

## Interview lines

- "I hash passwords with **bcrypt** (or argon2): it's **salted** so equal passwords get different hashes, and **slow by design** with a tunable cost factor. Plain SHA-256 is too fast and unsalted."
- "A **JWT** is header.payload.signature in base64url. The payload is **readable by anyone**; the signature only proves it wasn't changed."
- "I keep **access tokens short-lived** and use a **refresh token** stored server-side so sessions can be revoked."
- "localStorage is exposed to **XSS**; httpOnly cookies aren't readable by JS but need **CSRF** protection like `SameSite`."
- "On login I return the **same error for unknown email and wrong password** so attackers can't enumerate users."
- "The auth middleware reads the `Bearer` token, **verifies** it with pinned algorithms, and sets `req.user`; `jwt.decode` alone is never trusted."
