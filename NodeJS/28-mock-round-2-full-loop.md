# Day 28: Mock Round 2 (Full Loop) + Final Gap Review

![Day 28 cheat sheet](sketches/28-mock-round-2-full-loop.svg)

Format (about 90 minutes):

| Part | Time | What |
|---|---|---|
| 1. Project walk-through | 20 min | present your capstone, answer deep-dive questions |
| 2. System design | 30 min | design one system end to end |
| 3. Behavioral | 20 min | 5 STAR stories |
| 4. Gap review | 20 min | list your 3 weakest areas and a re-study plan |

## Part 1: Project walk-through (the 5-minute pitch)

Structure:

1. **What and why** (30s): "Snip is a URL shortener with click analytics. I built it to learn caching and analytics at scale."
2. **Architecture** (1 min): draw it. Express 5 API, Postgres via Prisma, Redis cache, BullMQ worker for click events, Docker on Render, CI on GitHub Actions.
3. **One interesting problem** (2 min): "Redirects must be fast, but every click needs to be recorded. I cached code -> URL in Redis and pushed click events to a queue, so the redirect doesn't wait for a DB write. p95 went from 40ms to 6ms."
4. **Trade-offs** (1 min): "302 instead of 301 so clicks aren't cached by browsers. Random codes with a unique constraint instead of a counter: simpler, and collisions are rare at 62^7."
5. **What's next** (30s): "Batch click inserts, a per-plan rate limit, and moving analytics to a time-series store."

Deep-dive questions to expect:

- Why did you choose X over Y? (DB, ORM, JWT vs sessions)
- What happens if Redis / the DB / the worker goes down?
- How is it tested? What isn't tested?
- How would you handle 100x traffic?
- Show me the code for auth / error handling. Why is it written like this?
- What would you do differently if you started again?

## Part 2: System design prompts (pick one)

1. **Notification service**: send email + push + in-app notifications for a task app with 1M users. (Queues, fan-out, user preferences, retries, idempotency, WebSocket/SSE for in-app.)
2. **File upload service**: users upload images up to 20 MB, need thumbnails. (Presigned S3 URLs, queue a resize job, worker with sharp, CDN for delivery, status polling.)
3. **Rate limiter** or **URL shortener** from Day 26 (if you want to rehearse).

Use the Day 26 6-step structure: requirements, estimates, API + data model, diagram, deep dive, trade-offs.

<details><summary>Sketch answer: file upload service</summary>

- Requirements: upload ≤ 20 MB images, generate 3 thumbnail sizes, show progress, secure access.
- Flow: client asks `POST /uploads` -> API validates type/size, creates DB row `status=pending`, returns a **presigned S3 PUT URL** -> client uploads **directly to S3** (API never handles the bytes) -> S3 event or client `POST /uploads/:id/complete` -> enqueue `resize` job -> worker downloads, resizes with `sharp` (CPU work off the API), stores thumbnails, sets `status=ready` -> client polls or gets an SSE/WebSocket event.
- Delivery via **CDN** with long cache headers; private files via short-lived presigned GET URLs.
- Failures: job retries with backoff; dead-letter queue; cleanup cron for abandoned pending uploads.
- Security: content-type check + magic-byte check in worker, size limit in presigned policy, random keys, virus scan if needed.
</details>

## Part 3: Behavioral (STAR method)

**S**ituation, **T**ask, **A**ction, **R**esult. 1-2 minutes each. Use real stories from work, college or this capstone.

Prepare one story for each:

1. **"Tell me about a bug you fixed."** Show your debugging process: reproduce, isolate, hypothesis, fix, prevent (test/alert).
2. **"Tell me about a time you disagreed with someone."** Show you listened, used data, and committed to the decision.
3. **"A project you're proud of."** Your capstone or a work feature: impact in numbers.
4. **"A time you learned something quickly."** This 28-day plan is a great answer.
5. **"A mistake you made."** Own it, what you changed afterwards.

Example (bug story):

> **S**: In my URL shortener, some users saw "link not found" right after creating a link.
> **T**: I had to find why newly created links weren't resolving.
> **A**: I reproduced it, checked logs by request id, and saw the redirect read a cached "not found" result. My cache stored misses for 1 hour (to protect the DB from random codes), so a code checked before creation stayed "missing". I changed negative caching to 30 seconds and deleted the cache key when a link is created, then added an integration test for create-then-redirect.
> **R**: The issue disappeared and the test prevents it from coming back. I learned to think about invalidation for negative cache entries too.

Also prepare: "Why this company?", "Where do you see yourself in 2 years?", and **2-3 questions to ask them** (team's stack, how they do code review, what a good first 90 days looks like).

## Part 4: Final gap review

Fill this in honestly after both mocks:

| Area | Score 1-5 | Evidence (what went wrong) | Re-study |
|---|---|---|---|
| Event loop + async | | | Days 3, 19 |
| Modules + npm | | | Days 1, 2 |
| Streams + files | | | Days 4, 5 |
| HTTP + Express + middleware | | | Days 6, 8, 9 |
| REST + validation + errors | | | Day 10 |
| Databases (Mongo / SQL) | | | Days 11, 12 |
| Architecture + patterns | | | Day 13 |
| Auth (JWT, sessions, OAuth) | | | Days 15, 16 |
| Security | | | Day 17 |
| Testing | | | Day 18 |
| Deployment | | | Day 20 |
| Real-time + queues | | | Day 24 |
| System design | | | Day 26 |
| Explaining your project | | | Days 22, 23 |

Pick the **3 lowest**. For each: re-read the day's notes and cheat sheet, redo its task, and answer its interview lines out loud until they're smooth.

## Interview-day checklist

- [ ] Capstone live URL works, README polished, demo account ready
- [ ] Can draw your architecture in 1 minute
- [ ] 5 STAR stories ready
- [ ] Re-read all 28 cheat sheets (15 minutes total)
- [ ] Questions for the interviewer ready
- [ ] Sleep

## Interview lines

- "Let me first clarify the requirements and scale, then I'll sketch the API and data model."
- "The trade-off here is..." (say it often and mean it).
- "I'm not sure, but here's how I'd find out..." beats guessing.
