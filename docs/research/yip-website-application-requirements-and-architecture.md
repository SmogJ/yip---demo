# YIP Website and Application Requirements and Architecture

**Status:** Research synthesis and proposed baseline; not an approved production specification  
**Prepared:** 28 October 2026  
**Scope:** Consolidates the current static-site MVP, the existing development specification, and research on engagement, event quizzes, prizes, payments, privacy, and platform strategy. Legal conclusions and business-policy choices remain subject to review.

## 1. Purpose and status of recommendations

The current YIP repository is a static HTML/CSS/JavaScript demo. Its registration/contact forms, video cards, and payment selector do not connect to a backend. The product described below is a proposed future application, not functionality already delivered. Preserve the static site as the public information and prototype layer until a backend is intentionally commissioned ([README](../../README.md), [development specification](../../yip---demo/Specification%20Development%20Document.md)).

Use these labels throughout planning:

- **Baseline requirement:** a product behavior needed if the corresponding feature launches.
- **Recommendation:** an architecture/product choice supported by this research but not approved by YIP.
- **Decision required:** a policy or scope choice that owners must make before production implementation.
- **Launch gate:** review or control that must be complete before handling real participant data, accepting live payments, or announcing prizes.

The proposed technical direction is a responsive web application/PWA backed by a modular monolith and one PostgreSQL database. This avoids adopting separate databases, microservices, and native apps before actual scale or product evidence justifies them. These are recommendations, not user-approved commitments. The earlier spec's React/Vue, Express, JWT, MongoDB, hosting, and color selections are options, not settled requirements.

## 2. Product scope and users

### Initial product surfaces

1. **Public information site:** Home, About, Videos/Learning, Contact, and Registration/Plans pages, preserving the existing site navigation and mission-led tone.
2. **Participant account area:** account/profile, enrolled programs, upcoming events, learning progress, quiz access/results, reward history, membership status if offered, and privacy/account controls.
3. **Admin workspace:** role-restricted management of content, event schedules and lifecycle, registration lists, quiz versions, prize campaigns, support/dispute cases, and audit history.
4. **External services:** video hosting/player, email or opted-in messaging, and payment provider. Social platforms promote YIP content but do not determine participant identity, eligibility, or rewards.

### User roles

- **Visitor:** can browse public pages and available learning content without an account where practical.
- **Participant:** can register for applicable programs and use authorized account features.
- **Content/event administrator:** can publish approved content and manage event records within assigned permissions.
- **Finance/support administrator:** can review payment, refund, membership, prize-claim, and participant support records as needed.
- **System operator:** can manage deployment, security, backups, and monitoring; privileged access must be limited and auditable.

**Decision required:** YIP materials conflict on audience age: 13-25, 16-25, 18-30, and 18-29 appear in different documents. Select the launch age range, territory, and whether under-18 participants are in scope before collecting production data or promoting rewards. Do not infer consent or guardian rules from an age field alone; have Nigerian counsel review the Nigeria Data Protection Act and applicable NDPC guidance ([NDPC resources](https://ndpc.gov.ng/resources/), [social-to-native review](YIP%20Social-to-Native%20Engagement%20Strategy%20Research%20Review.md)).

## 3. Functional requirements

### Accounts, registration, and privacy

- The system shall explain what is free and what requires payment before a participant creates an account or enrolls.
- It shall collect only fields needed for the selected account, program, payment, safeguarding, or legal purpose. Avoid collecting full date of birth unless age handling requires it; use an approved age-band or verification flow where feasible.
- It shall verify control of the selected contact channel before relying on it for account recovery or event notices.
- Authenticated actions shall be authorized on the server for the current account and current resource state. Client-submitted user IDs, roles, eligibility flags, prices, point balances, and event deadlines are untrusted input.
- The service shall provide an accessible privacy notice, retention/deletion process, and participant-facing account deletion request flow. Retain only records YIP has a reviewed legal/business basis to retain and explain exceptions. Apple and Google require account deletion paths for apps that support account creation; Google also requires an external web resource for deletion requests ([Apple account deletion](https://developer.apple.com/support/offering-account-deletion-in-your-app/), [Google Play account deletion](https://support.google.com/googleplay/android-developer/answer/13327111?hl=en)).
- Authentication technology is an implementation decision. If using cookies for a web session, use established framework/session controls, HTTPS, secure cookie attributes, server-side expiry and revocation, and CSRF defenses as applicable; do not assume JWT is required. See [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

### Learning content and video

- Content shall be organized by approved themes such as financial literacy, entrepreneurship, and empowerment stories, with accurate descriptions and content owners.
- Use official YouTube/Vimeo embeds or player APIs for the MVP; do not build a custom video streaming server. Store YIP metadata and authorized embed identifiers, not copied media. Confirm platform terms, privacy effects, content rights, and player capabilities before publication.
- A video view or browser playback event shall not be represented as proof of attention, identity, learning, or prize eligibility. Use a quiz or other defined learning outcome where assessment is needed. Social APIs reviewed expose aggregate or creator-owned metrics, not a reliable named-viewer roster ([time-bound event research](time-bound-event-registration-quizzes-and-prizes.md), [YouTube Analytics dimensions](https://developers.google.com/youtube/analytics/dimensions)).
- Provide captions/transcripts as appropriate and reserve media layout space to reduce shifts. WCAG 2.2 includes prerecorded captions at Level A and live captions at Level AA ([WCAG 2.2](https://www.w3.org/TR/WCAG22/)); layout-shift guidance recommends reserving image/embed dimensions ([web.dev CLS](https://web.dev/articles/optimize-cls)).

### Events, registration, and quizzes

- Each event shall have a published registration window, schedule, timezone, eligibility policy, capacity/closure behavior if applicable, event status, and versioned rules.
- Store authoritative instants as UTC and display a named timezone (recommended for a Nigerian audience: `Africa/Lagos`). Do not use a device clock or browser countdown to enforce access.
- Event state transitions, quiz availability, allowed attempts, submissions, and scoring shall be enforced and recorded by the backend. A client countdown is informational only.
- Quiz questions/answer keys shall not be exposed in public client assets before the authorized assessment flow. Every score shall be traceable to a quiz version and server-accepted submission.
- The published rules shall define attempt count, scoring, tie procedure, correction/appeal channel, outages, rescheduling, cancellation, and result publication before entries open.
- The event lifecycle should include explicit states such as `draft`, `scheduled`, `registration_open`, `registration_closed`, `live`, `quiz_open`, `quiz_closed`, `results_under_review`, `results_published`, and `cancelled`; only valid server-side transitions are allowed.

**Timing decision required:** the recommended interpretation is that the quiz opens when the event actually ends and closes exactly 24 hours later. For a live event, an authorized operator confirms the actual end and the system records the actor/time; communicate schedule changes to registrants. For a replay, publish a fixed replay window with its own close. Earlier notes also raised the alternative interpretation “opens 24 hours after event end”; confirm this before freezing rules. Each entrant should not receive a rolling personal 24-hour period unless YIP explicitly chooses and publishes that policy ([time-bound event research](time-bound-event-registration-quizzes-and-prizes.md)).

### Points, prizes, and engagement

- The backend shall own an auditable points ledger. An award records participant, activity/reason, signed delta, rules version, validation status, timestamp, and reversal linkage. Retries must not duplicate awards; corrections use linked reversal entries rather than silently rewriting history.
- Product analytics is separate from the ledger. Analytics can measure a consent- and policy-approved journey; it shall not decide a point balance, eligibility, rank, or payout. Use a small documented event dictionary and avoid direct identifiers/free-form personal data in analytics properties ([engagement and rewards research](user-engagement-tracking-and-rewards.md)).
- If there is a skill-based quiz prize, publish how demonstrated skill determines rank and tie outcomes. Keep this track separate from any draw.
- If there is a random incentive, define a separate free-entry campaign, eligible-entry list, close time, selection method, witness/review process, winner notification, verification, claim deadline, redraw procedure, and privacy disclosures. Freeze and audit the eligible list before selection. Do not make payment or social-platform engagement a condition of entry.
- YIP shall not require or reward views, likes, follows, comments, shares, gifts, or other platform engagement. Social channels are acquisition and community channels, not sources of authoritative participant eligibility. Re-check platform rules for each promotion.
- **Launch gate:** obtain Nigerian legal/regulatory review of the skill prize and random draw separately, including current FCCPC sales-promotion requirements and any lottery rules; verify the status of the 2026 draft regulations before relying on it. Do not advertise a prize until eligibility, official rules, age handling, approval requirements, and funding/delivery are settled ([FCCPC promotions](https://fccpc.gov.ng/businesses/register-sales-promotion/), [FCCPC 2026 draft notice](https://fccpc.gov.ng/draft-sales-promotion-amended-regulations-2026/), [NLRC Act](https://nlrc.gov.ng/national-lottery-act-2005/)).

### Membership and payments

- **Decision required:** define free features, paid benefits, price/currency, billing interval, cancellation, refunds, failed-payment handling, any grace period, and whether any paid plan affects content access. Prize eligibility must remain independent of payment unless counsel approves a different lawful design; the recommended design is free entry and no improved odds for paid members.
- Paystack secret keys shall remain server-side. The backend initializes transactions from trusted account/product data and verifies successful status and amount before granting value. A browser redirect or client SDK success callback alone is not proof of payment ([Paystack Accept Payments](https://paystack.com/docs/payments/accept-payments/), [Verify Payments](https://paystack.com/docs/payments/verify-payments/)).
- Webhook processing shall verify `x-paystack-signature` against the raw payload using the documented HMAC-SHA512 method, acknowledge promptly, persist event processing, and be idempotent under retries. Reconcile uncertain outcomes with Paystack verification before granting/revoking entitlements ([Paystack Webhooks](https://paystack.com/docs/payments/webhooks/)).
- Paystack documents that its Subscriptions API does not retry failed subscription charges. YIP must therefore define and implement its own customer notification, recovery/grace, cancellation, and access-suspension policy; do not promise automatic retries unless confirmed in the selected integration ([Paystack Subscriptions](https://paystack.com/docs/payments/subscriptions/)).
- If YIP later ships native apps, digital subscriptions/content unlocks may require Apple In-App Purchase or Google Play Billing depending on the exact product, storefront, and current exceptions. Resolve store policy before native checkout design ([Apple App Review Guidelines, payments](https://developer.apple.com/app-store/review/guidelines/#business), [Google Play payments](https://support.google.com/googleplay/android-developer/answer/9858738?hl=en)).

## 4. Recommended architecture and data ownership

### Recommendation: web/PWA first, modular monolith

1. Keep the existing public site static initially; replace/demo-label placeholder forms and avoid collecting real participant data until the backend and policies are ready.
2. When production features are approved, use one web application with clear modules: identity/access, content, events/registration, quizzes, rewards, billing, notifications, and administration.
3. Use a single relational database (PostgreSQL is the recommendation) for transactional records, constraints, event/quiz state, and ledger. Use database transactions and uniqueness/foreign-key constraints for invariants and idempotency ([PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)).
4. Keep external integrations behind server-side adapters: Paystack, email/SMS/WhatsApp where consented, and video/embed providers. Avoid microservices and a second analytics database until an evidenced need exists.
5. Deploy the static marketing site and backend on supported managed hosting with HTTPS, separated development/staging/production data and secrets, automated migrations, monitored jobs/webhooks, and tested backups/restores. Hosting vendor, backend language/framework, and PWA/native boundary remain decisions.

### Conceptual records

`User`, `ConsentOrNoticeRecord`, `Program`, `ContentItem`, `Event`, `Registration`, `QuizVersion`, `QuizAttempt`, `QuizSubmission`, `PointLedgerEntry`, `RewardCampaign`, `EligibleEntrySnapshot`, `PrizeAward`, `PaymentTransaction`, `SubscriptionEntitlement`, `WebhookReceipt`, `SupportCase`, and `AdminAuditEvent`.

Keep identity/contact information separate from public leaderboard aliases and analytics identifiers. Define data owner, purpose, access role, retention, and deletion behavior for each record before implementation. Apply transactional uniqueness to one-time registration, award, entry, and payment-fulfillment invariants.

### Trust boundaries

The browser is an untrusted interface: it may display state and submit answers but cannot set authoritative time, permissions, points, scores, prices, membership, winner selection, or eligibility. The server validates identity, rules version, current event state, provider status, and authorization on every relevant request. Admin changes to event times, quiz rules, results, refunds, or awards require least privilege and an audit record. This follows OWASP guidance to re-derive security-relevant values on the server, enforce workflows as state machines, and make sensitive check-then-act operations atomic ([OWASP Business Logic Security](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)).

## 5. Nonfunctional requirements and acceptance checks

- **Accessibility:** target WCAG 2.2 AA across the complete account, quiz, registration, and payment processes. Test keyboard operation, visible/unobscured focus, contrast, screen-reader names/status, captions, error recovery, reflow, and time-limit treatment. A real-time or essential assessment limit requires careful accessibility review; a 24-hour availability window is not the same as a per-question countdown ([WCAG 2.2](https://www.w3.org/TR/WCAG22/), [WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/)).
- **Performance:** measure Core Web Vitals in field data where feasible; initial targets at the 75th percentile are LCP <= 2.5 seconds, INP <= 200 ms, and CLS <= 0.1, segmented by mobile/desktop ([web.dev Web Vitals](https://web.dev/articles/vitals)). Favor low-data pages and user-initiated video embeds.
- **Security and integrity:** HTTPS; managed secrets; least-privilege access; rate limits for authentication, quiz, reward, and payment operations; server-side validation; backups and restore drills; tamper-evident audit trail; documented incident and support procedures. Test duplicate/replayed requests and concurrency for registration, submissions, award issuance, and payment webhooks.
- **Reliability:** define service availability, recovery time/point objectives, event support coverage, backup retention, and data export/restore criteria before launch. These targets require an owner decision based on budget and event criticality.
- **Content rights and claims:** obtain rights for video, imagery, testimonials, and team photos; confirm rights/terms for embeds. Do not publish unsupported scale claims such as “join thousands” or describe demo capabilities as live services ([social-to-native review](YIP%20Social-to-Native%20Engagement%20Strategy%20Research%20Review.md)).
- **Acceptance criteria:** participants cannot access another user's data; client edits to deadline/score/points/price are ignored; submissions before/at/after deadline follow the published boundary; duplicate requests create one registration/award/fulfillment; invalid or mismatched payments grant no value; event changes have an authorized audit record and notification; points and prize results can be reconciled to source records; data deletion and allowed legal retention are demonstrable.

## 6. Phased delivery

1. **Prototype (current phase):** keep static HTML/CSS/JS; use fictional users, progress, events, and prizes; visibly label demo-only forms, videos, and payments. No real accounts, tracking, paid subscriptions, or prize promises.
2. **Decisions and gates:** resolve age/territory, free-versus-paid scope, event timing, attempt/tie rules, prize mechanics, data map/retention, legal review, provider choice, and operating ownership.
3. **Web pilot foundation:** production identity/access, content publishing, backend event/registration state, support/admin audit, privacy controls, and security/backup foundations.
4. **Learning and rewards:** versioned quizzes, server scoring, append-only points ledger, separate prize tracks, integrity/reconciliation, and focused business-rule/concurrency tests.
5. **Payments and growth:** add Paystack only after membership terms and entitlement policy are approved; add minimal first-party measurement and opt-in notifications after privacy/vendor review.
6. **PWA/native decision:** evaluate first-activity completion, 7/30-day return, learner outcomes, support load, gender/age reach, and operating cost. Build native apps only if the pilot demonstrates a need and store-policy/payment work is funded.

## 7. Decision register

| Decision | Recommended default | Must be decided by |
| --- | --- | --- |
| Launch age and territory | Resolve conflicting project ranges; consider adult-only pilot pending safeguarding/privacy readiness | Product owner + Nigerian counsel |
| Quiz 24-hour window | Starts at confirmed actual event end; closes 24 hours later | Program owner |
| Replay policy | Fixed replay window/cohort, not an implicit personal timer | Program owner |
| Quiz attempts/ties | Publish before registration; skill-based tie rule for skill prize | Learning/program owner + counsel |
| Membership benefits | Clearly separate free content, paid service, and prize eligibility | Product/finance owner |
| Prize tracks | Separate skill prize and free random draw; no social-action requirement | Program owner + counsel/regulator |
| Analytics | Minimal first-party event dictionary; separate from ledger; vendor after privacy review | Product/privacy owner |
| Architecture | Modular monolith, PostgreSQL, responsive PWA first | Technology owner |
| Native app / store payment | Defer pending product evidence and policy analysis | Product/technology owner |
| Operational targets | Approve availability, RPO/RTO, support coverage, and budget | Program/technology owner |

## 8. Related research and primary sources

### Existing YIP research

- [User engagement tracking and rewards](user-engagement-tracking-and-rewards.md)
- [Time-bound event registration, quizzes, and prizes](time-bound-event-registration-quizzes-and-prizes.md)
- [Social-to-native engagement strategy review](YIP%20Social-to-Native%20Engagement%20Strategy%20Research%20Review.md)

### First-party and standards sources

- [Paystack: Accept Payments](https://paystack.com/docs/payments/accept-payments/), [Verify Payments](https://paystack.com/docs/payments/verify-payments/), [Webhooks](https://paystack.com/docs/payments/webhooks/), and [Subscriptions](https://paystack.com/docs/payments/subscriptions/)
- [OWASP Business Logic Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html) and [Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [constraints](https://www.postgresql.org/docs/current/ddl-constraints.html), and [backup/restore](https://www.postgresql.org/docs/current/backup.html)
- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [WAI-ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)
- [Google web.dev Core Web Vitals](https://web.dev/articles/vitals)
- [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) and [Apple account deletion guidance](https://developer.apple.com/support/offering-account-deletion-in-your-app/)
- [Google Play Payments policy](https://support.google.com/googleplay/android-developer/answer/9858738?hl=en) and [Google Play account deletion](https://support.google.com/googleplay/android-developer/answer/13327111?hl=en)
- [NDPC official resources](https://ndpc.gov.ng/resources/), [FCCPC sales-promotion guidance](https://fccpc.gov.ng/businesses/register-sales-promotion/), and [FCCPC 2026 draft notice](https://fccpc.gov.ng/draft-sales-promotion-amended-regulations-2026/)
- [YouTube Analytics dimensions](https://developers.google.com/youtube/analytics/dimensions) and [data model/latency](https://developers.google.com/youtube/analytics/data_model)

*This note is a product/engineering requirements synthesis, not legal advice, an approved budget, or a final vendor decision. Recheck regulator, payment-provider, platform, and app-store policies before production launch.*
