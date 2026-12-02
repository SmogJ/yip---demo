# YIP Product Discovery Brief

**Status:** Working product direction for discovery; not an implementation specification  
**Updated:** 1 December 2026  
**Related plan:** [Python-first architecture and delivery plan](../research/yip-python-first-project-plan.md)

## Purpose

Help young people access practical financial-literacy and entrepreneurship learning through live events, recorded content, and quizzes or games. Allow administrators to configure quiz schedules and associated points without hard-coding every experience to one event format.

The existing website remains a static, clearly simulated prototype. This brief records product decisions for future discovery; it does not authorize implementation, real participant data, or live payments.

## Audience and roles

- **Participants (Pilot #1):** ages **18–30**.
- **Administrators:** staff who manage content, events, and quiz/game setup.
- **Support and operations staff:** roles and responsibilities remain to be defined.

Limiting Pilot #1 to ages **18–30** defers under-18 guardian-consent engineering and legal/safeguarding overhead until after the core learning loop is validated. Broader youth expansion (e.g., 15–17) remains subject to Nigerian counsel review.

## Agreed product direction

1. **Access varies by offering.** Each event or content item can be free or subscription-gated. Some live events and some recorded videos will be free.
2. **One platform-wide subscription unlocks all quizzes/games.** It is separate from the per-offering access rules for live events and recorded content.
3. **Administrators configure quizzes/games.** Setup must include an explicit opening time, closing time, and maximum points value. Points are awarded proportionally to score. Quiz windows may be 24-hour, weekly, or specific to an event.
4. **Do not infer quiz timing from event timing.** A quiz window is configured directly. It does not automatically start from scheduled or actual event end unless a future product rule explicitly defines that behavior.
5. **Weekly quizzes are separate occurrences.** Admins may copy a prior setup, but each week's dates/rules are its own occurrence.
6. **Score and answers have different reveal timing.** Show the score after submission; reveal correct answers after the quiz window closes.
7. **Attempts are configurable per quiz occurrence.** The default is one attempt.
8. **Highest score counts.** If the administrator allows more than one attempt, the highest score is retained.
9. **First pilot direction (Pilot #1):** ages **18–30**, one free recorded lesson paired with one **free** weekly quiz occurrence. Paid subscriptions and Paystack billing are deferred to a post-pilot phase so Pilot #1 can ship quickly and validate learning/quiz completion first.
10. **No prizes in the first pilot.** Prize mechanics are deferred for later stakeholder review.
11. **Current site remains demo-only.** Registration, subscription, quiz, points, and payment interactions stay simulated in the static prototype.

## Candidate participant journey

1. A visitor browses public information and available learning content.
2. The visitor finds a live event or recorded video and sees whether that offering is free or subscription-gated.
3. The participant opens a quiz/game associated with an event, a weekly series, or another learning activity.
4. The quiz page shows its availability window and explains that an active platform-wide subscription is required to participate.
5. The participant subscribes through the future account and payment flow, if not already eligible, then returns to the quiz while its window is open.
6. The system accepts a submission only within the configured window and applies the quiz's published rules.
7. The participant sees the score after submission; correct answers remain hidden until the quiz window closes.

Steps 5–7 describe the intended future flow, not current site behavior. Subscription terms, attempt/scoring details, points-award options, entitlement rechecks, and correction/appeal rules remain open.

## Administrator quiz setup: product requirements

An authorized administrator should be able to create and configure a quiz/game with:

- A title and description.
- An optional relationship to a live event, recorded content item, or weekly series. A weekly series is made up of separate quiz occurrences.
- An explicit start and end date/time.
- A configured maximum points value. Awarded points equal `(participant score ÷ maximum quiz score) × configured maximum points`, rounded down to a whole point.
- An attempt limit for each quiz occurrence, defaulting to one; retain the highest score if multiple attempts are allowed.
- A draft/published state and a way to review the participant-facing details before publishing.
- Score visible after submission and correct answers revealed after the quiz window closes.

An active platform-wide subscription unlocks all quizzes/games. This access is separate from whether an associated live event or recorded video is free or subscription-gated.

The administrative interface should make the configured time window and maximum points value clear to participants before they begin, including that points are awarded proportionally to score. Changes to a published quiz's window or rules need an explicit policy and participant communication approach before implementation.

## Discovery hypotheses and measures

These are hypotheses to validate, not approved success targets:

- Free live events and selected free videos help new participants discover YIP.
- A regular weekly quiz may encourage repeat learning.
- A clear subscription requirement before quiz entry reduces surprise and support requests.
- Admin-configurable schedules allow YIP to run different event formats without changing application code.

Potential measures for a future, privacy-reviewed pilot:

- Visits to a lesson or event followed by quiz-page views.
- Subscription conversion among participants who choose to enter a quiz.
- Quiz starts and completions within each published window.
- Return participation in a later weekly quiz.
- Schedule-related support requests, disputed submissions, and points corrections.

Do not treat video playback as proof of attention or learning. Do not use social likes, follows, views, comments, or shares as quiz eligibility or reward evidence. No analytics vendor, tracking scope, or numerical success threshold is selected.

## Open product decisions

Resolve these during product review before implementation. The companion [quiz and subscription requirements](yip-quiz-and-subscription-requirements.md) offers proposed defaults, not approved policy:

1. **Offering access matrix:** which event/content types are free, paid, or available through a subscription; whether access can vary per item.
2. **Subscription definition:** one platform-wide subscription covers all quizzes/games. Available plans, price/currency, billing interval, active-status definition, renewal/cancellation/refund behavior, and whether entitlement must be rechecked at submission or when access changes mid-attempt remain open.
3. **Time handling:** authoritative timezone for administrator entry and participant display; how daylight/offset changes and last-minute schedule edits are handled.
4. **Quiz rules:** question format, scoring, partial credit, ties, outages, late submissions, appeals, and rescheduling. The admin-configurable attempt limit defaults to one; highest score counts when multiple attempts are allowed.
5. **Points:** the configured points value is the maximum available; awards equal `(participant score ÷ maximum quiz score) × configured maximum points`, rounded down to a whole point. Corrections, expiry, and whether points have any redemption value remain open.
6. **Prizes:** excluded from the first pilot. Any later prize campaign requires a separate stakeholder decision on its mechanics and how it relates to subscription-gated quizzes.
7. **Administration:** staff roles, who may publish or change schedules/points, review/approval requirements, and how changes are audited and communicated.
8. **First pilot scope:** the selected direction is one free recorded lesson plus one weekly quiz occurrence. Still define the specific learning topic, subscription terms, success/stop criteria, and operating owners.

## Out of scope for this brief

- Production account, payment, subscription, quiz, scoring, points-ledger, or prize implementation.
- Selecting a payment provider, hosting provider, analytics vendor, or backend framework.
- A legal conclusion on age, consent, data handling, or prize-promotion requirements.
- Changes to the current static-site application.

Stakeholders may update the deferred legal/privacy and promotion matters. Record their feedback and revise this brief if it changes the product scope or participant journey.
