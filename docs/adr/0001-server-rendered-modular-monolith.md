# Server-rendered Django modular monolith

**Status:** Accepted (2 December 2026) — approved for Pilot #1 backend scaffolding.

YIP will build a same-origin, server-rendered Django modular monolith backed by PostgreSQL for the first production web application, while keeping the existing static site as a demo until the backend is deployed. This fits the current product direction: an administrator-managed quiz setup, explicit quiz windows, separately published quiz occurrences, transactional scoring/points, and future subscription checks need one authoritative application; server-rendered pages with progressive enhancement avoid requiring a separate client/API stack before a mobile app or independent client exists. A separate SPA with DRF remains a valid alternative if the product later needs an independently deployed client or stable public API, but adds deployment, session/CSRF, and integration work now. Hosting, payment provider (deferred post-pilot), and production rollout remain subject to operational readiness gates.

## Consequences

- Preserve clear modules for identity/privacy, content, events, quizzes, subscriptions/billing, rewards, notifications, support, and audit.
- Keep quiz schedules, subscription eligibility, scores, and points authoritative on the server; browser state is presentation only.
- Model weekly quizzes as distinct occurrences with explicit windows; keep score visibility separate from answer reveal.
- Use same-origin sessions and CSRF protections for browser flows; add JSON endpoints only for concrete interaction needs.
- Keep the public static demo intact until an approved migration path exists.
- Revisit the choice if team skills, operational cost, client requirements, or deployment evidence favor another stack.
