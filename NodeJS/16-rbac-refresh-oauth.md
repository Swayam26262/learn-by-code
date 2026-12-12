# Day 16: Roles, Refresh-Token Rotation, Sessions vs JWT, Password Reset, OAuth

![Day 16 cheat sheet](sketches/16-rbac-refresh-oauth.svg)

## 1. Role-based access control (RBAC)

Each user has a **role**; each role allows certain actions.

```js
// middleware/requireRole.js
const AppError = require("../utils/AppError");

module.exports = (...allowed) => (req, res, next) => {
    if (!req.user) return next(new AppError(401, "Login required"));
    if (!allowed.includes(req.user.role)) return next(new AppError(403, "Forbidden"));
    next();
};
```

```js
router.get("/admin/users", auth, requireRole("admin"), listUsers);
router.delete("/projects/:id", auth, requireRole("admin", "member"), deleteProject);
```

**Roles are not enough.** A `member` may delete **their own** project but not someone else's. That's an **ownership check** in the service:

```js
if (project.ownerId !== user.id && user.role !== "admin") {
    throw new AppError(403, "Not your project");
}
```

Skipping ownership checks = **Broken Object Level Authorization (BOLA)**, the #1 API vulnerability (Day 17).

Order: `auth` (401 if not logged in) -> `requireRole` (403 if wrong role) -> handler (403/404 if not owner).

## 2. Refresh-token rotation and logout

```
1. POST /auth/login     -> access token (15m) in body + refresh token (7d) in httpOnly cookie
2. API calls            -> Authorization: Bearer <access>
3. access expires (401) -> POST /auth/refresh (cookie sent automatically)
4. server checks refresh token in DB -> issues NEW access + NEW refresh, deletes the old one
5. POST /auth/logout    -> delete refresh token in DB, clear cookie
```

**Rotation** = every refresh gives a **new** refresh token and **invalidates the old one**.

**Reuse detection**: if an **already-used** refresh token shows up again, someone stole it (either the attacker or the real user is using an old copy). Revoke **the whole family** (all of that user's sessions) and force a new login.

```js
const crypto = require("node:crypto");
const sha256 = (t) => crypto.createHash("sha256").update(t).digest("hex");

async function issueTokens(user, familyId = crypto.randomUUID()) {
    const accessToken = jwt.sign({ sub: String(user.id), role: user.role }, process.env.JWT_SECRET, {
        expiresIn: "15m",
    });
    const refreshToken = crypto.randomBytes(48).toString("base64url"); // random, not a JWT
    await RefreshToken.create({
        tokenHash: sha256(refreshToken),   // store only the hash (like a password)
        userId: user.id,
        familyId,
        expiresAt: new Date(Date.now() + 7 * 864e5),
    });
    return { accessToken, refreshToken };
}

async function refresh(oldToken) {
    const stored = await RefreshToken.findOne({ tokenHash: sha256(oldToken) });
    if (!stored || stored.expiresAt < new Date()) throw new AppError(401, "Invalid refresh token");

    if (stored.usedAt) {
        // REUSE: token was already rotated -> likely stolen
        await RefreshToken.deleteMany({ familyId: stored.familyId });
        throw new AppError(401, "Session revoked, please log in again");
    }

    stored.usedAt = new Date();
    await stored.save();
    const user = await User.findById(stored.userId);
    return issueTokens(user, stored.familyId);
}

async function logout(token) {
    await RefreshToken.deleteOne({ tokenHash: sha256(token) });
}
```

```js
router.post("/auth/refresh", async (req, res) => {
    const { accessToken, refreshToken } = await refresh(req.cookies.refreshToken); // cookie-parser
    res.cookie("refreshToken", refreshToken, cookieOptions);
    res.json({ accessToken });
});

router.post("/auth/logout", async (req, res) => {
    if (req.cookies.refreshToken) await logout(req.cookies.refreshToken);
    res.clearCookie("refreshToken", cookieOptions);
    res.sendStatus(204);
});
```

Why SHA-256 is fine here but not for passwords: refresh tokens are **long random strings** (can't be guessed or found in a dictionary), so fast hashing is OK.

## 3. Sessions vs JWT

**Session**: server creates a session in a store (Redis/DB) and sends a random **session id** in a cookie. Each request: look up the id.

**JWT**: server signs a token with the user info. Each request: **verify signature**, no lookup.

| | Sessions | JWT (stateless) |
|---|---|---|
| State | on server (Redis/DB) | in the token |
| Logout / revoke | **instant** (delete session) | hard until expiry (short exp + refresh tokens / denylist) |
| Per request cost | store lookup | CPU to verify signature |
| Scaling | shared store needed (Redis) | any server can verify |
| Good for | classic web apps, same domain | APIs, mobile apps, microservices |
| Size | tiny cookie | bigger token on every request |

Honest answer: **sessions are simpler and safer for a normal web app**. JWTs shine when many services must verify identity without a shared store. Most real systems end up hybrid (short JWT + stateful refresh token).

## 4. Password-reset flow

```
1. POST /auth/forgot-password { email }
   - ALWAYS respond 200 "If that email exists, we sent a link" (no user enumeration)
   - if user exists: token = randomBytes(32); store sha256(token) + expiry (15-60 min)
   - email link: https://app.com/reset?token=<token>
2. POST /auth/reset-password { token, newPassword }
   - find by sha256(token), check not expired and not used
   - bcrypt the new password, save
   - delete the reset token (single use)
   - revoke all refresh tokens (log out everywhere)
```

Rules: random token (not a JWT with the user id), **hashed** in DB, **short expiry**, **single use**, rate-limit the forgot endpoint.

## 5. OAuth 2.0 and "Login with Google" (concept)

OAuth lets a user give your app access **without giving you their Google password**.

Roles: **Resource owner** (user), **Client** (your app), **Authorization server** (Google login), **Resource server** (Google APIs).

**Authorization Code flow (+ PKCE)**:

```
1. User clicks "Login with Google"
2. Your app redirects to Google:
   accounts.google.com/o/oauth2/v2/auth?client_id=..&redirect_uri=..&response_type=code
     &scope=openid email profile&state=<random>&code_challenge=<pkce>
3. User logs in at Google and clicks "Allow"
4. Google redirects back: https://yourapp.com/auth/google/callback?code=XYZ&state=<same random>
5. Your SERVER checks state, then exchanges code (+ client_secret + code_verifier) for tokens
   POST oauth2.googleapis.com/token  -> { access_token, id_token, refresh_token? }
6. Read the id_token (OpenID Connect): email, name, Google user id ("sub")
7. Find or create the user in YOUR DB, then issue YOUR OWN session/JWT
```

- **OAuth 2.0** = authorization (access to APIs). **OpenID Connect (OIDC)** = identity layer on top (the `id_token` says who the user is). "Login with Google" uses OIDC.
- **state** prevents CSRF on the callback. **PKCE** protects the code from being stolen (required for mobile/SPA, recommended for all).
- The code exchange happens **server-side** because it uses the **client secret**.
- Libraries: Passport.js, `openid-client`, Auth.js, or a provider like Auth0/Clerk.

## Interview lines

- "RBAC checks the user's **role**; I also check **ownership** of each resource, otherwise it's broken object-level authorization."
- "401 = who are you? 403 = I know you, but no."
- "With **refresh-token rotation**, every refresh issues a new token and invalidates the old one. If an old token is reused, I revoke the whole token family because it was likely stolen."
- "I store refresh and reset tokens **hashed**, like passwords, so a DB leak doesn't leak live tokens."
- "**Sessions** are easy to revoke but need a shared store; **JWTs** are stateless and easy to verify anywhere but hard to revoke, so I keep them short-lived."
- "Password reset: random single-use token, hashed, short expiry, and the same response whether or not the email exists."
- "OAuth 2.0 **Authorization Code + PKCE**: redirect to the provider, get a code, exchange it server-side for tokens; **OIDC's id_token** tells me who the user is, then I issue my own session."
