# Youth Impact Project (`yip---demo`)

Static front-end prototype and emerging Django + PostgreSQL modular monolith for the **Youth Impact Project (YIP)** — empowering Nigerian youths with financial literacy, entrepreneurship training, and structured learning assessments.

## Repository layout

- `index.html` — Public prototype homepage
- `asset/about.html` — About (story, mission, values, team)
- `asset/videos.html` — Video library & category filtering (demo placeholders)
- `asset/register.html` — Registration UI (demo-only)
- `asset/contact.html` — Contact form UI (demo-only)
- `styles/style.css` — Shared design system (navy / coral / aqua / gold, Fraunces + Inter)
- `scripts/main.js` — Navigation toggle, video category tabs, demo form states, reduced-motion counters
- `backend/` — Django modular monolith (`accounts`, `content`, `quizzes`, `rewards`, `core`)
- `docs/` — Architecture Decision Records (`docs/adr/`), product discovery & requirements (`docs/design/`), and research (`docs/research/`)
- `GLOSSARY.md` — Shared domain terminology

## Static prototype vs. backend

The static site (`index.html` and `asset/*.html`) is deployed via `.github/workflows/static.yml` (which stages only `index.html`, `asset/`, `scripts/`, and `styles/` to GitHub Pages). Forms, video players, and metrics on the static prototype are **simulated for demonstration only** and do not persist real participant data.

## Approved architecture & Pilot #1 direction

Per `docs/adr/0001-server-rendered-modular-monolith.md` and `docs/design/yip-product-discovery-brief.md`:

- **Architecture:** Server-rendered **Django + PostgreSQL** modular monolith with same-origin sessions and CSRF protection.
- **Pilot #1 scope:** Ages **18–30**, featuring one free recorded lesson paired with one free weekly quiz occurrence (payments/subscriptions and prize campaigns are deferred to post-pilot phases).
- **Local backend setup & docs:** See [backend/README.md](backend/README.md) for setup, `seed_pilot`, routes, and PostgreSQL CI details.