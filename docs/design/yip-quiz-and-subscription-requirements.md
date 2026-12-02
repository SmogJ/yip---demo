# YIP Quiz and Subscription Requirements

**Status:** Draft with confirmed product decisions; remaining rules need product review  
**Updated:** 1 December 2026  
**Related documents:** [Product discovery brief](yip-product-discovery-brief.md), [architecture and delivery plan](../research/yip-python-first-project-plan.md)

## 1. Purpose and scope

Describe the intended participant and administrator experience for configurable quizzes and games, their availability windows, points, and subscription access. This document turns the current product direction into testable requirements while keeping unresolved policies visible.

This is a future-product specification only. The current static site remains a simulated demo; this document does not authorize implementation, real participant records, or payment processing. Legal/privacy decisions remain with stakeholders and are not interpreted here.

## 2. Confirmed product decisions

- The Pilot #1 target audience is ages **18–30** (younger cohorts deferred until post-pilot legal/safeguarding review).
- Live events and recorded learning content may be free or subscription-gated, according to the individual offering.
- Some live events and some recorded videos will be free.
- In Pilot #1, the featured recorded lesson and weekly quiz occurrence are **free** (no subscription or Paystack billing required) so YIP can validate quiz engagement first.
- Post-pilot, one active platform-wide subscription will unlock subscription-gated quizzes/games, even when an associated event or video is free.
- An administrator must be able to set a quiz/game's start time, end time, and points value.
- Quiz windows may be 24-hour, weekly, or specific to an event. Their exact rules may vary.
- Weekly quizzes are separate occurrences; administrators may copy a previous setup as a starting template.
- Quiz windows use explicit start and end times. A 24-hour duration may be offered as a setup preset.
- The confirmed points-award rule is score-proportional: `(participant score ÷ maximum quiz score) × configured maximum points`, rounded down to a whole point.
- The administrator configures the attempt limit per quiz occurrence; the default is one attempt.
- If an occurrence allows multiple attempts, the highest score counts.
- Show the participant's score after submission; reveal correct answers after the quiz window closes.
- The first pilot direction (Pilot #1) is ages **18–30** with one free recorded lesson paired with one **free** weekly quiz occurrence; Paystack billing and platform-wide subscriptions are deferred to post-pilot.
- The first pilot excludes prizes. Prize mechanics are deferred for later stakeholder review.
- The quiz window is configured independently; it does not implicitly begin at either the scheduled or actual event end.

## 3. Domain language

- **Offering:** a live event or piece of recorded learning content, with its own access rule.
- **Quiz/game:** a learning or assessment activity that a participant may attempt during its configured window.
- **Quiz window:** the interval when quiz participation is available, with an explicit opening and closing instant.
- **Points value:** the maximum points available for a quiz. Awarded points equal `(participant score ÷ maximum quiz score) × points value`, rounded down to a whole point.
- **Subscription:** one platform-wide membership that grants access to all quizzes/games. Plan, price, billing interval, and active-status rules are not yet specified.

## 4. Access rules

| Activity | Current direction |
| --- | --- |
| Browse public information | Available without a subscription |
| View a free event or free recorded video | Available without a subscription |
| View a subscription-gated event or content item | Requires the access entitlement selected for that offering |
| Participate in a quiz/game | Requires an active platform-wide subscription, including when its associated offering is free |
| Configure or publish a quiz | Requires an authorized administrator role; exact staff roles remain to be defined |

Viewing an offering and taking its quiz are separate permissions. Access to a free recording does not make the associated quiz free. A platform-wide quiz subscription does not automatically grant access to subscription-gated events or content items; each offering retains its own access rule.

## 5. Administrator setup requirements

An authorized administrator needs to be able to:

1. Create a quiz/game as a draft with a title and participant-facing description.
2. Associate it, optionally, with a live event, recorded content item, or weekly series.
3. Set an explicit start time and end time. The participant-facing schedule must state its timezone.
4. Configure the maximum whole points available for this quiz. Award points using `(participant score ÷ maximum quiz score) × configured maximum points`, rounded down to a whole point; explain this rule before the participant begins.
5. Set the maximum number of attempts for this quiz occurrence. Default to one. If the limit is higher, the highest score counts; state the limit before publication.
6. Define scoring rules before publication. The actual scoring policies remain open; the configuration should not imply a policy that has not been selected.
7. Configure participant feedback where applicable. By default, show the score after submission and reveal correct answers only after the quiz window closes; the reveal policy may need to be adjusted for a quiz that uses an appeal or review period.
8. Preview the participant view, including the subscription requirement, attempt limit, availability window, and points explanation.
9. Publish, close, cancel, or reschedule according to a documented workflow.

Publishing should fail validation if the end time is not after the start time, required quiz rules are missing, or the participant-facing access and points information is incomplete. Once a quiz has accepted submissions, changing its schedule or scoring rules should require an auditable correction process rather than silently changing the conditions for existing attempts.

## 6. Scheduling model

- Store each quiz occurrence with explicit `opens_at` and `closes_at` instants. Use the server clock for enforcement and show a named timezone to participants.
- Offer a 24-hour duration preset as a convenience, while retaining explicit start and end fields.
- Treat each weekly quiz as its own dated occurrence. An administrator may start from a previous quiz/template, but each occurrence gets its own reviewed schedule and rules. This avoids silently changing future windows when a recurring schedule is edited.
- Associate a quiz with an event for context, not to infer the quiz start/end. If the product later needs “opens when this live event actually ends,” add that as an explicit scheduling mode with an authorized event-end confirmation and audit trail.
- Treat the closing instant as exclusive: a submission is accepted only when the server receives it before `closes_at`. Clearly show the timezone and close time in participant-facing copy.

### Schedule examples

- **24-hour quiz:** An administrator chooses a start instant and selects a 24-hour duration; the system displays the computed close instant for review.
- **Weekly quiz:** An administrator creates the next occurrence from a template, checks that week's dates and rules, then publishes it.
- **Event-linked quiz:** An administrator associates it with a live or recorded event and explicitly enters the quiz's own start and end. A free event still has a subscription-gated quiz.

The default display timezone, whether to allow event-relative scheduling, and who can confirm/reschedule an event remain open decisions.

## 7. Participant behavior

- Before a quiz opens, show its opening time, closing time, timezone, subscription requirement, points value, and any finalized attempt/scoring rules.
- While closed, show the next opening time or a clear closed state; do not rely on a client-side countdown for enforcement.
- A participant must have an active platform-wide subscription. If not, explain the requirement and preserve a safe return path after access is granted.
- Check subscription and quiz entitlement on the server when access or an attempt is requested. Whether entitlement must be checked again on submission, and what happens if access changes mid-attempt, remains undecided.
- Accept attempts and submissions only under server-authoritative quiz state and schedule. A browser clock or modified request cannot extend the window.
- Show the score after submission and reveal correct answers only after the quiz window closes. Do not expose answer keys to participants before then.
- Explain the quiz's configured points-award rule before the participant begins.

## 8. Confirmed defaults and remaining proposals

| Decision | Current direction | Status |
| --- | --- | --- |
| Weekly schedule | Each week is a separate occurrence; allow copying a prior setup | Confirmed |
| Quiz window | Explicit start and end times; 24-hour preset is acceptable | Confirmed |
| Event timing | Do not infer the quiz window from scheduled or actual event end | Confirmed |
| Window boundary | Closing instant is exclusive | Proposed; needs product-owner confirmation |
| Points setup | `(participant score ÷ maximum quiz score) × configured maximum points`, rounded down to a whole point | Confirmed |
| Attempt limit | Admin sets a limit per occurrence, default one | Confirmed |
| Multiple-attempt score | Highest score counts | Confirmed |
| Results reveal | Show score after submission; reveal correct answers after the window closes | Confirmed |
| Subscription gate | One active platform-wide subscription unlocks all quizzes/games | Confirmed; active-status and exact eligibility check moment remain open |

The window boundary shown as proposed is not yet a confirmed product decision.

## 9. Important edge cases for requirements and later tests

- A free live event ends later than expected; the quiz still follows its explicitly configured window unless an authorized administrator changes it.
- A free recorded video has a paid quiz; the page distinguishes viewing access from quiz access.
- A weekly quiz is copied from last week's setup; the old date, points policy, answer key, and attempt data must not accidentally carry over as a published occurrence.
- A participant opens a quiz just before closing and submits at or after the exclusive closing instant.
- A participant's subscription becomes inactive after opening a quiz but before submission; behavior depends on the still-open entitlement recheck decision.
- An administrator edits the window after registrations or submissions exist; preserve the original rule version and communicate any approved change.
- A duplicate submission or network retry must not create duplicate attempts or duplicate points.
- A quiz is cancelled or rescheduled; participants see the new status and the change is attributable to an authorized administrator.
- A result is published but answer explanations remain hidden until the configured reveal time.
- Future prize quiz: if prize campaigns are added after the pilot, subscription-gated quiz access must be reconciled with any free-entry requirement before the prize is designed or advertised.

## 10. Decisions still required

Before implementation, select:

1. Subscription plans, price/currency, billing period, renewal, cancellation, refunds, and what counts as active.
2. Whether subscription eligibility must be rechecked at submission; what happens if subscription status changes mid-attempt.
3. Default timezone for administrator entry and participant display; changes to a published schedule.
4. Quiz duration (if any), question types, scoring, partial credit, ties, outage handling, appeals, and rescheduling. The attempt limit defaults to one; the highest score counts when multiple attempts are allowed.
5. Points corrections, expiry, and whether points have any redemption value.
6. If prizes are considered after the pilot, how prize eligibility works independently of subscription-gated quiz participation.
7. Administrator roles, approvals, schedule-edit permissions, participant notifications, and audit requirements.
8. The first pilot lesson topic, quiz type/rules, subscription terms, success thresholds, and stop criteria. The initial format direction is a free recorded lesson paired with one weekly quiz occurrence; prizes are excluded.

## 11. Acceptance criteria for a future implementation

- Each published quiz has a valid explicit window and participant-visible timezone.
- A quiz can be associated with a free offering while still requiring a subscription.
- A participant without a subscription and quiz entitlement cannot begin participation; the server checks this when access/attempt is requested.
- An administrator can set the quiz window and points, preview participant-facing terms, and publish only complete, valid rules.
- The configured points value is presented as the maximum available; participant-facing information explains the score-proportional formula and that fractional points are rounded down.
- An administrator can configure an attempt limit per occurrence; it defaults to one, and participant-facing copy states the limit.
- If multiple attempts are allowed, the participant's highest score is retained.
- A weekly quiz occurrence has its own schedule and rules; editing a template does not silently rewrite an already published occurrence.
- The participant sees the score after submission and cannot see correct answers before the configured window closes.
- Quiz eligibility, window enforcement, attempt limits, scores, and points are server-owned.
- The server rejects attempts/submissions outside the configured window and cannot be made to accept them by changing the browser clock or request data.
- Answer keys remain unavailable until the published reveal state allows them.
- Duplicate requests do not create duplicate attempts or points.
- Any published-rule correction is versioned/auditable and visible to affected participants.

## References in existing YIP research

- [Time-bound event registration, quizzes, and prizes](../research/time-bound-event-registration-quizzes-and-prizes.md)
- [User engagement tracking and rewards](../research/user-engagement-tracking-and-rewards.md)
- [Website and application requirements and architecture](../research/yip-website-application-requirements-and-architecture.md)
- [Product discovery brief](yip-product-discovery-brief.md)
