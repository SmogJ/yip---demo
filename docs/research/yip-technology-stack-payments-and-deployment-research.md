# YIP Technology Stack, Payments, and Deployment Research

**Checked:** 29 October 2026  
**Status:** Research and recommendations for discussion, not approved vendor or architecture decisions.  
**Scope:** Prototype-to-production technology choices for the Youth Impact Project (YIP); API, database, authentication, authorization, security, payment provider, hosting, testing, cost, free-tier expiry, and portability considerations.

## Executive recommendation

**Prototype:** keep the existing static HTML/CSS/JavaScript site and GitHub Pages workflow. Use fictional data and visibly simulated registration, quizzes, points, and payments. No provider free database or client-side storage should be treated as the production source of truth.

**Production web/PWA:** build a modular monolith backed by PostgreSQL, with a server-owned API for accounts, events, quizzes, rewards, billing, and admin actions. Do not rewrite the current site in React/Vue just to create a backend. The backend framework should follow the team's strongest maintained language:

- If the team has Python experience or no established backend preference, **Django + Django REST Framework (DRF) + PostgreSQL** is a strong default to evaluate. Django includes authentication, groups/permissions, migrations, and an admin; DRF adds JSON API patterns. Use server-rendered pages or keep the current static frontend and add a same-origin API.
- If the team is strongest in JavaScript, choose **Node.js/TypeScript + a maintained web/API framework + PostgreSQL** instead. This matches the existing browser code, but the team must deliberately select and maintain authentication, admin, validation, and authorization components; Express alone does not provide a complete product/security stack.

**Hosting:** prototype on GitHub Pages. For a conventional paid backend plus managed PostgreSQL, evaluate Render; for an integrated database/auth/storage/API quick start, evaluate Supabase Pro; for a portable serverless PostgreSQL option, evaluate Neon with an application host; Vercel is strongest for static/front-end delivery and previews, not as the only home for YIP's business-critical transactional system. Railway is a practical container alternative, but its free/trial terms and data-retention rules need attention.

**Payments:** retain Paystack as the first Nigeria integration, using hosted checkout/server-side initialization, verification, and signed webhooks. Compare Flutterwave for international cards and regional payment methods, Monnify for Nigerian bank-transfer/direct-debit and fast local settlement, and Interswitch if institutional onboarding/channel fit warrants it. For a Nigerian entity, Stripe's current global availability page routes Nigeria through Paystack's Extended Network; it does not list Nigeria as a standard direct Stripe account country. A foreign-incorporated entity is a separate legal and operational decision, not a quick integration workaround.

## 1. Product and stack context

YIP's repository is currently a front-end-only static demo. It has no production database, account system, API, payment processing, live video, or authoritative event/reward logic ([README](../../README.md), [current application requirements](yip-website-application-requirements-and-architecture.md)). The existing website uses plain HTML/CSS/JavaScript and GitHub Pages deploys the static site. Preserve that as the prototype and avoid real participant records until privacy, age, access, payment, and support policies are approved.

The expected production workflows are not merely content pages: registrations, timed event/quiz eligibility, scoring, point issuance/reversals, subscriptions, provider webhooks, and admin decisions all need durable, auditable state. A relational database with transactions and constraints is a better initial fit than splitting user/profile data into MongoDB and payment/ledger data into PostgreSQL. PostgreSQL transactions make multi-step changes atomic; unique, foreign-key, and check constraints encode important invariants ([PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)).

### Recommended boundaries

- **Browser:** renders public pages and account flows; sends user input; shows progress. Browser state is never authoritative for price, payment, time, permission, score, eligibility, or points.
- **Application/API:** owns account access, registration/event lifecycle, quiz scoring, ledger entries, membership entitlements, payment reconciliation, administrative actions, and audit records.
- **PostgreSQL:** primary transaction store for users, registrations, quiz attempts/results, point ledger, payment references, entitlements, webhooks, and audit events.
- **External services:** Paystack/payment adapter, video embed/player, email or explicitly opted-in messaging, hosting/monitoring. Keep secrets server-side and integrate by narrow interfaces.
- **Analytics:** optional and distinct from the ledger. It measures product use; it does not decide eligibility or pay awards ([engagement and rewards research](user-engagement-tracking-and-rewards.md)).

A modular monolith is recommended before microservices: keep product domains separated in code, but deploy one backend and operate one transactional database until scale, team ownership, or independent release requirements justify splitting services.

## 2. APIs, database, authentication, authorization, and security

### API design

A versioned HTTPS JSON REST API is sufficient for the first production web/PWA. Likely resource areas:

- `/accounts`, `/profile`, `/privacy-requests`
- `/programs`, `/content`, `/events`, `/registrations`
- `/quizzes`, `/attempts`, `/submissions`, `/results`
- `/points`, `/rewards`, `/claims`
- `/billing/checkout`, `/billing/webhooks`, `/memberships`
- restricted `/admin/...` workflows

Use provider APIs only from server code for secret-key actions. Client-side SDKs can present hosted checkout if designed so secrets never reach the browser. Video should use official embed/player endpoints rather than copying or re-streaming platform content. Never rely on client success callbacks or a return URL to prove payment.

### Authentication and authorization

Authentication answers “who is this?”; authorization answers “may this account perform this action on this resource, in its current state?” They are separate checks ([OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)).

For a same-origin web/PWA, server-managed session cookies are a sound default. Django provides cookie sessions, account/group/permission models, and password hashing; DRF supports session authentication and explains the CSRF requirements for unsafe requests ([Django auth](https://docs.djangoproject.com/en/6.0/topics/auth/), [Django security](https://docs.djangoproject.com/en/6.0/topics/security/), [DRF authentication](https://www.django-rest-framework.org/api-guide/authentication/)). JWT is not required simply because the app has JSON endpoints. If a separate native/mobile client is later built, revisit token/OAuth requirements with expiry, revocation, secure storage, and threat model in view.

Authorization should use:

- **Broad roles:** participant, content/event staff, finance/support, and operator, with least privilege.
- **Object ownership and relationship checks:** e.g., a participant sees only their own registrations, answers, payment history, and private reward records.
- **State-dependent rules:** a registered participant may submit only when that event/quiz is open and attempt limits remain; payment entitlement changes only after verified settlement status.
- **Deny by default and authorize every request:** do not accept role, user ID, price, score, or ownership merely because the UI hid a button. DRF notes that object permission classes do not automatically filter list endpoints; filter querysets as well as checking individual objects ([DRF permissions](https://www.django-rest-framework.org/api-guide/permissions/)).
- **Audit trail:** record privileged changes to event times, quiz/rule versions, scores, prizes, refunds, and entitlements.

### Security baseline

1. HTTPS everywhere; secure, HttpOnly, SameSite session cookies; CSRF protection; secure headers; explicit allowed hosts; secrets managed outside source control.
2. Validate input and permissions on the server. Use parameterized ORM/database operations; avoid raw SQL unless necessary and parameterized.
3. Model workflows as explicit server-side state machines. Use database transactions and unique constraints for one-time registrations, awards, and payment fulfillment. Make webhook and retry processing idempotent ([OWASP business logic guidance](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)).
4. Keep payment, email, and provider credentials out of client code and logs. Verify webhook signatures before processing; verify critical payment status, amount, reference, and currency with the provider before granting value.
5. Add per-feature rate limits for login/recovery, event registration, quiz submissions, prize claims, and webhook replays. Monitor dependency/security updates, access changes, failed operations, webhook lag, and payment reconciliation discrepancies.
6. Minimize personal data, define retention/deletion, and review minors/guardian handling with Nigerian counsel before a real participant pilot ([NDPC resources](https://ndpc.gov.ng/resources/)).

If Supabase is selected and the browser accesses its Data API, use both PostgreSQL grants and row-level-security policies; policies do not remove table grants. The service/secret key bypasses RLS and must never ship to the browser. Test allow and deny cases for each exposed table ([Supabase RLS guidance](https://supabase.com/docs/guides/database/postgres/row-level-security)).

## 3. Payment provider comparison

All published prices below were checked 29 October 2026 and can change. They are provider-stated collection fees, not a complete cost model; taxes, disputes, settlement conversion, volume terms, payment method, and merchant eligibility may affect actual cost. Accepting a foreign card is not the same as a guaranteed foreign-currency bank settlement.

| Provider | Fit for YIP | Public terms/limitations to check |
| --- | --- | --- |
| **Paystack (current choice)** | Recommended first gateway for Nigeria: local cards, bank account, transfer/virtual-account flows, and USSD; international cards are an option for overseas supporters. | Nigeria pricing lists local transactions at **1.5% + ₦100**, with ₦100 waived under ₦2,500 and fees capped at ₦2,000; international cards are **3.9% + ₦100**. International cards settle NGN by default; USD settlement is described as a public pilot to eligible Zenith domiciliary accounts. Standard settlement is next working day. Country-specific channels vary: bank transfer is listed for Nigeria and Ghana; Nigerian USSD is for Nigerian customers; mobile money is available for businesses in Ghana, Kenya, and Côte d’Ivoire. Subscriptions support cards and Nigerian direct debit; a failed subscription charge is not retried. Confirm live-account, foreign-card, currency and settlement eligibility with Paystack ([Nigeria pricing](https://paystack.com/pricing), [channels](https://paystack.com/docs/payments/payment-channels/), [subscriptions](https://paystack.com/docs/payments/subscriptions/), [test payments](https://paystack.com/docs/payments/test-payments/)). |
| **Flutterwave** | Strong comparison if YIP needs broad regional channels and international card acceptance; recurring payment plans are card-based. | Nigeria pricing lists local collection at **2%** and international card collection at **4.8%**; fee may be passed to payer or merchant per settings. Public docs say local settlement T+1 and international Nigeria settlement T+5 business days, possibly T+7 around holidays. International card proceeds settle in local currency by default; other currency settlement depends on configured accounts/payout balance and provider rules. Live settlements require account approval/KYC and settlement setup. Recurring plans require tokenizable card payments; verify exact methods, market eligibility, limits, FX, VAT, and settlement terms ([Nigeria pricing](https://flutterwave.com/ng/pricing), [global settlement schedule](https://flutterwave.com/ng/support/payments/settlement-schedule), [settlements](https://developer.flutterwave.com/docs/settlements), [currencies](https://flutterwave.com/ng/support/payments/settlement-in-different-currencies), [recurring](https://developer.flutterwave.com/docs/recurring-payments)). |
| **Monnify** | Nigeria-focused option worth comparing for bank transfers, virtual accounts, USSD and direct debit mandates; local settlement is attractive when cash-flow timing matters. | Public pricing lists local cards/USSD at **1.5% capped at ₦2,000**, international cards **4%**, and bank transfer/direct debit pricing separately. The pricing page says local collection settles same day by 10 p.m., with express settlement options. Its international-payment page says it accepts worldwide cards and can enable USD card acceptance; public docs reviewed do not establish a complete worldwide settlement matrix. Live service requires compliance activation, correct live keys/contract code, webhook setup, and a verified settlement account ([pricing](https://monnify.com/pricing), [international payments](https://monnify.com/products/accept-payments/international-payments), [methods](https://developers.monnify.com/docs/collections/payment-methods), [go live](https://developers.monnify.com/docs/live)). |
| **Interswitch / Quickteller Business IPG** | Consider if YIP has a strong institutional/enterprise relationship or requires its checkout channels. Supports hosted redirect and inline integration; public docs mention cards, transfer, USSD, wallets, Google Pay and other channels. | Public pages reviewed do not establish a current all-in merchant fee table or an exhaustive international payer/currency/settlement matrix. KYC and an approval process are required before live transactions. The checkout callback is not authoritative; perform server-side transaction requery and compare the paid amount before fulfilment. Direct card collection APIs have additional PCI requirements; hosted checkout avoids needing to handle raw card data directly ([IPG](https://interswitchgroup.com/ipg), [KYC](https://docs.interswitchgroup.com/docs/kyc-requirements), [web checkout and requery](https://docs.interswitchgroup.com/docs/web-checkout), [webhooks](https://docs.interswitchgroup.com/docs/webhooks.md)). |
| **Stripe** | Relevant if YIP later has a legal entity in a Stripe-supported country, or uses the listed Nigeria Extended Network path. | Stripe lists Nigeria as **Extended Network via Paystack**, not standard direct Stripe availability. A Nigerian entity should evaluate the Paystack route first. Stripe Atlas offers US company formation and associated services/fees; it is not legal or tax advice, and incorporation creates ongoing obligations. Do not form an overseas entity solely to bypass provider onboarding without professional advice ([Stripe global availability](https://stripe.com/global), [Stripe Atlas](https://stripe.com/atlas)). |

**Recommendation:** begin with Paystack in test mode and design a provider adapter boundary, but do not build multiple live gateways before there is demand. Maintain provider-neutral internal transaction, payment-event, refund, and entitlement records so switching processors does not rewrite program logic. Before choosing a recurring-payment provider, compare failed-charge behavior, authorization reuse, cancellation, refunds/disputes, and subscription status synchronization, not only the headline fee.

## 4. Prototype, staging, and production deployment options

Terms below describe published plans/pages checked 29 October 2026. A zero-dollar tier is not necessarily a trial, and a trial is not a permanent free service. Free plan credits, compute, bandwidth, and databases have different timers. Providers can change terms; recheck before production.

| Platform | Prototype/testing use | Published free/paid terms checked 2026-10-29 | Expiry, lock-in, and production notes |
| --- | --- | --- | --- |
| **GitHub Pages** | Best fit now for the existing static HTML/CSS/JS demo and a public information site. GitHub serves files from the repository and can publish via a workflow. | Static hosting from GitHub repository; no application server or database is supplied ([GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages)). | No database/backend/payment webhook support. Easy source portability because files live in Git; visitor IPs are logged by GitHub for security. Keep forms demo-only or link to a secure backend when commissioned. |
| **Supabase** | Fastest integrated backend prototype: managed PostgreSQL, Auth, REST/Data API, Storage, Realtime and Edge Functions; local development tools are available. | **Free $0 ongoing:** 2 active projects, 500 MB DB/project, 5 GB egress, 1 GB file storage; free projects pause after 1 week inactivity. **Pro starts at $25/month/org**, includes $10/month compute credit, enough for one Micro compute; a second Micro project adds its compute price (currently $10/month). Pro has 8 GB disk/project included, daily backups 7 days, and no inactivity pause ([pricing](https://supabase.com/pricing)). | PostgreSQL is portable with `pg_dump`; Supabase Auth, object Storage files, Edge Functions, policies and platform configuration require separate migration work. Backups exclude file objects stored through Storage; Free has no automated backups (export manually). Keep an independent backup and test export/restore ([backup docs](https://supabase.com/docs/guides/platform/backups)). A convenient full-stack backend can accelerate a small team, but careless RLS/grants or service-role key exposure can create serious access errors. |
| **Render** | Strong fit for a conventional Django/Node backend plus managed PostgreSQL, background workers, and static site in one provider. | **Hobby workspace $0/month + service compute.** Static site free; compute currently starts at **$7/month** for a small web service and **$6/month** for small Postgres, before usage. **Pro workspace is $25/month + compute**, with more team/workspace functions. Free web compute is 512 MB; services sleep after 15 minutes without inbound traffic and wake-up can take about a minute. Free Postgres is 1 GB and expires **30 days after creation**; after a 14-day grace period it is deleted. Free compute has no DB backups. Render's pricing currently includes separate workspace, compute, bandwidth, build, storage and other meters ([pricing](https://render.com/pricing), [free limits](https://render.com/docs/free)). | A standard PostgreSQL database can be exported with `pg_dump`/logical backups; paid Render DBs support PITR and downloadable logical exports. Hobby currently has a 3-day PITR window; Pro has 7 days, and exports are retained 7 days. Store additional backups off-provider ([backup docs](https://render.com/docs/postgresql-backups)). Region cannot be changed in place; migration to a new service/region is required (currently US, Frankfurt, Singapore) ([regions](https://render.com/docs/regions)). Paid Render is the strongest candidate here for a conventional first production backend, but estimate workspace fee plus service/database compute and usage rather than assuming “$7 total.” |
| **Vercel** | Excellent static frontend hosting, preview deployments, and frontend analytics/performance. Not recommended as the only production home for a conventional Django app, database, long-lived jobs, and event/payment processing. | **Hobby $0** is explicitly restricted to personal, non-commercial use. **Pro $20/month per developer seat**, with a $20 included monthly usage credit and usage-based charges beyond plan allowance. Function body/response max is 4.5 MB; Hobby functions can run up to 5 minutes. Vercel Postgres is no longer available directly; new databases come from Marketplace providers ([pricing](https://vercel.com/pricing), [fair-use/commercial rule](https://vercel.com/docs/limits/fair-use-guidelines#commercial-usage), [function limits](https://vercel.com/docs/functions/limitations), [Postgres](https://vercel.com/docs/postgres)). | Use for frontend separately if desired; use an external backend/Postgres. This splits logs, billing, secrets, and service ownership. Hobby over-limit usage cannot be purchased as overage; use Pro for commercial deployment. Do not assume the Pro included credit rolls over; confirm current billing terms. |
| **Neon** | Strong managed PostgreSQL for a portable API/backend hosted elsewhere, and for preview/staging branches. | **Free $0 ongoing, not a trial:** 100 CU-hours/project, 1 GB/project (20 GB/account total), 5 GB egress/project; compute scales to zero after 5 minutes. Limits suspend compute/writes rather than automatically deleting data. **Launch** is pay-as-you-go with no monthly minimum; pricing currently lists $0.106/CU-hour and $0.35/GB-month storage ([pricing](https://neon.com/pricing)). | Standard PostgreSQL export/import with `pg_dump`/`pg_restore` is documented. Neon-specific branching, auth, functions, and object storage require separate migration. A project's region is fixed at creation; region migration requires a new project and data migration. Listed AWS regions include US, Europe, Singapore, Sydney, São Paulo; no Nigeria region ([regions](https://neon.com/docs/introduction/regions), [migration](https://neon.com/docs/import/import-from-postgres)). Good portability for core database records; plan for scale-to-zero pauses in non-production and no local proximity to Nigeria. |
| **Railway** | Convenient way to deploy a containerized app and PostgreSQL together; useful for quick prototypes and team previews. | New-account trial is **$5 one-time credit for 30 days**, then converts to Free. Free is **$1/month credit**, up to 1 vCPU/0.5 GB per service, one replica and no custom domains. Hobby is **$5/month including $5 usage credit**; Pro is **$20/month including $20 credit**; overage is metered per second. Trial storage volumes are deleted 30 days after credit expiry ([pricing](https://railway.com/pricing), [trial terms](https://docs.railway.com/reference/pricing/free-trial)). | PostgreSQL is standard but Railway's default database template is a single node; backups/high availability require deliberate setup. Railway notes that template changes may move database operations/support responsibility to the user ([Postgres guide](https://docs.railway.com/guides/postgresql)). Confirm custom domain, backup, recovery, region, and billing requirements before selecting it for production. |

**Deployment stages recommended for YIP**

1. **Prototype:** GitHub Pages static site with demo-only interactions and no real personal data.
2. **Developer/local:** local API and PostgreSQL, seeded fictional data, local payment-provider sandbox, and migration files in version control. Supabase local stack is an alternative if Supabase is selected.
3. **Preview/staging:** isolated database and sandbox payment credentials; password-protected or otherwise access-controlled previews for admin/payment flows; no copied production PII. Run DB migrations and end-to-end flows before merging/releasing.
4. **Production:** paid application runtime and paid/managed database, separate production secrets, HTTPS, off-provider backups, tested restoration, deploy rollback, alerting, payment webhook reconciliation, and an owner on call for live events.
5. **Scale:** add queue/workers, cache, replicas, CDN/media strategy, or separate services only after measured traffic, event concurrency, support capacity, or team ownership demonstrates the need.

Render and Neon currently list no Nigerian deployment region; Supabase/Vercel region choices also require live verification at project creation. Choose application and DB regions together to reduce round-trip delay, and document the data-location/privacy decision. Multi-region hosting is not the first milestone for this project.

## 5. Testing, debugging, and maintenance

### Tests to build as backend features arrive

- **Unit/business-rule tests:** event state transitions; registration opening/closing boundary; quiz attempt limits; scoring and ties; point award/reversal; membership access dates; refund and cancellation behavior.
- **Authorization tests:** anonymous vs participant vs staff; one participant attempting to read another participant's resources; admins permitted only for assigned operations; object list endpoints filtered by ownership. DRF provides `APIClient`/`APITestCase`, and notes that CSRF checks need explicit enforcement in tests in some cases ([DRF testing](https://www.django-rest-framework.org/api-guide/testing/)).
- **Concurrency/idempotency tests:** two requests registering for a final slot; duplicate quiz submission; double award/claim; replayed webhook; simultaneous entitlement update. The database, not just application code, should enforce unique one-time effects.
- **Payment sandbox tests:** success, failure, pending, timeout, refund, amount/currency mismatch, duplicate or invalid webhook signature, and reconciliation after lost callback. Paystack, Flutterwave, Monnify and Interswitch each document test/sandbox modes; do not use live payment data for test fixtures ([Paystack test payments](https://paystack.com/docs/payments/test-payments/), [Flutterwave testing](https://developer.flutterwave.com/docs/testing), [Interswitch checkout test/live URLs](https://docs.interswitchgroup.com/docs/web-checkout), [Monnify go-live/sandbox credentials](https://developers.monnify.com/docs/live)).
- **End-to-end browser tests:** registration/login, event enrollment, quiz submission/results, account deletion request, checkout handoff, return status, mobile layout, and keyboard/screen-reader critical paths. Playwright is one candidate; Django/DRF's API test clients can complement it.
- **Load and recovery tests:** rehearse expected event concurrency in staging; test backup restore to a separate database before promising recovery. Monitor performance, API errors, DB connections, webhook retries, reconciliation discrepancies, and spend.

### CI and routine operations

GitHub Actions can run checks on push/pull request and deploy a successful main-branch release. Standard GitHub-hosted runner usage is free for public repositories; private repositories have plan-included usage and metered rates beyond it. Use protected environments/approvals for production secrets and budget alerts for CI usage ([Actions quickstart](https://docs.github.com/en/actions/writing-workflows/quickstart), [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).

Maintain a staging/prod release checklist, dependency and runtime updates, database migrations, secret rotation, role audits, backup/restore drills, incident contact list, service status/watch, and documented provider reconciliation process. For YIP's event model, schedule staff coverage for event start/end, quiz deadline, payment webhooks, and prize result review rather than relying on automated dashboards alone.

## 6. Decisions to resolve before choosing vendors

1. Who will maintain the backend: Python/Django or JavaScript/TypeScript, and what skills are already available?
2. Does the first backend need a participant dashboard, only registration + event/quiz, or paid membership too?
3. What is the approved age range, territory, and privacy/safeguarding process?
4. Which payment methods and settlement currency are essential for launch: Nigerian cards, bank transfer, USSD, direct debit, foreign cards, USD settlement?
5. What are the acceptable monthly floor and peak costs after free-tier use, including backups, email, CI, domains, and platform plan fees?
6. Is provider-managed Auth acceptable, or does YIP require its own identity control and export path?
7. What service region/data-location is acceptable, given providers' published region lists and the Nigerian audience?
8. Who owns production incidents, payment disputes/refunds, event support, privacy requests, data export, and account deletion?

## 7. Primary sources

### Stack, security, and testing

- [Django authentication](https://docs.djangoproject.com/en/6.0/topics/auth/), [Django security](https://docs.djangoproject.com/en/6.0/topics/security/)
- [Django REST Framework authentication](https://www.django-rest-framework.org/api-guide/authentication/), [permissions](https://www.django-rest-framework.org/api-guide/permissions/), [testing](https://www.django-rest-framework.org/api-guide/testing/)
- [PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
- [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [Business Logic Security](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html), [Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security), [backups](https://supabase.com/docs/guides/platform/backups)

### Payments

- [Paystack pricing](https://paystack.com/pricing), [channels](https://paystack.com/docs/payments/payment-channels/), [subscriptions](https://paystack.com/docs/payments/subscriptions/), [testing](https://paystack.com/docs/payments/test-payments/)
- [Flutterwave Nigeria pricing](https://flutterwave.com/ng/pricing), [settlements](https://developer.flutterwave.com/docs/settlements), [settlement schedule](https://flutterwave.com/ng/support/payments/settlement-schedule), [currencies](https://flutterwave.com/ng/support/payments/settlement-in-different-currencies), [recurring payments](https://developer.flutterwave.com/docs/recurring-payments), [webhooks](https://developer.flutterwave.com/docs/webhooks), [testing](https://developer.flutterwave.com/docs/testing)
- [Monnify pricing](https://monnify.com/pricing), [international payments](https://monnify.com/products/accept-payments/international-payments), [methods](https://developers.monnify.com/docs/collections/payment-methods), [webhook events/signature](https://developers.monnify.com/docs/webhooks/event-types), [go-live](https://developers.monnify.com/docs/live)
- [Interswitch IPG](https://interswitchgroup.com/ipg), [KYC](https://docs.interswitchgroup.com/docs/kyc-requirements), [web checkout/requery](https://docs.interswitchgroup.com/docs/web-checkout), [webhooks](https://docs.interswitchgroup.com/docs/webhooks.md)
- [Stripe availability](https://stripe.com/global), [Stripe Atlas](https://stripe.com/atlas)

### Hosting, database, and CI

- [Supabase pricing](https://supabase.com/pricing), [backup/export docs](https://supabase.com/docs/guides/platform/backups)
- [Render pricing](https://render.com/pricing), [free-tier limits](https://render.com/docs/free), [database backup/export](https://render.com/docs/postgresql-backups), [regions](https://render.com/docs/regions)
- [Vercel pricing](https://vercel.com/pricing), [commercial-use policy](https://vercel.com/docs/limits/fair-use-guidelines#commercial-usage), [function limits](https://vercel.com/docs/functions/limitations), [Postgres/Marketplace](https://vercel.com/docs/postgres)
- [Neon pricing](https://neon.com/pricing), [regions](https://neon.com/docs/introduction/regions), [Postgres migration](https://neon.com/docs/import/import-from-postgres)
- [Railway pricing](https://railway.com/pricing), [trial terms/data retention](https://docs.railway.com/reference/pricing/free-trial), [PostgreSQL deployment](https://docs.railway.com/guides/postgresql)
- [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages), [GitHub Actions](https://docs.github.com/en/actions/writing-workflows/quickstart), [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

*Pricing, regions, feature limits, international collection, and settlement terms are time-sensitive. This is a technical/product comparison, not legal, tax, investment, or payment-provider onboarding advice. Obtain written merchant approval and current fee/settlement terms before production.*
