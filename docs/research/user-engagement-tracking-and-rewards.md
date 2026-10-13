# User Engagement Tracking and Rewards for YIP

**Research date:** 13 October 2026  
**Scope:** Strategies for measuring engagement and awarding progress or prizes in a future YIP web application, SaaS product, or mobile app. This is product and technical research, not legal advice.

## Executive Summary

Build two related but separate systems:

1. **An application-owned activity and points ledger** that determines whether an activity was completed and what points were earned. It must be authoritative, auditable, and protected from client-side tampering.
2. **A product analytics stream** that measures journeys and outcomes, such as starting or completing an activity, returning to learn, or claiming an available reward. Analytics helps the team improve the product; it must not decide a participant's balance or prize eligibility.

Begin with a small, documented set of meaningful events and outcome metrics. Avoid tracking every tap. Keep identifiers pseudonymous, event properties allow-listed, and participant-facing reward rules understandable. Since YIP may serve people aged 13-25, resolve age-specific privacy and consent requirements with Nigerian counsel before collecting real participant analytics or running prize promotions. Native app-store policies are an additional set of requirements if YIP later ships iOS or Android apps.

## 1. Measure Meaningful Progress

### Define the journey first

Use the participant journey to decide what to measure. A useful initial funnel is:

`enrollment -> activity started -> activity completed -> points awarded -> reward eligibility reached -> reward claimed`

For each step, document what qualifies, how it is recorded, and the reporting time window. Google Analytics funnel explorations support ordered steps, open or closed entry, and time limits; the funnel configuration changes who is counted, so choose it to answer a specific question rather than treating a report as a universal definition ([Google Analytics: Funnel exploration](https://support.google.com/analytics/answer/9327974?hl=en)). Cohort exploration compares groups over time by inclusion and return conditions ([Google Analytics: Cohort exploration](https://support.google.com/analytics/answer/9670133?hl=en)).

### Start with a small outcome set

Suggested YIP measures:

| Measure | Example definition to decide and document |
| --- | --- |
| First meaningful activity | Participants completing their first qualifying learning or mentorship activity within a defined period after enrollment |
| Activity completion rate | Qualifying completions divided by participants who started that activity, within a stated time window |
| Repeat learning | Participants with at least one qualifying completion in a later week or month after their first completion |
| Reward conversion | Eligible participants who claim a reward divided by all participants who became eligible |
| Learning progress | Completed curriculum activities or demonstrated learning outcomes, not raw page views |
| Reward integrity | Duplicate, reversed, disputed, or manually reviewed awards as a share of all awards |

These are recommendations, not vendor-defined metrics. In particular, Google Analytics defines an “active user” according to its own engagement/event criteria; that is not equivalent to learning, completion, or real-world impact ([Google Analytics: Understand user metrics](https://support.google.com/analytics/answer/12253918?hl=en)). Define YIP's own outcome metrics and denominators, and report vendor metrics only with their definitions.

### Proposed event dictionary

Use a versioned event dictionary and consistent names across web and mobile. Proposed YIP-specific events are examples, not prescribed Google event names:

| Event | Trigger | Useful non-identifying properties |
| --- | --- | --- |
| `activity_started` | Participant begins a defined activity | `activity_id`, `activity_type`, `program_id`, `rules_version` |
| `activity_completed` | Completion criteria have been verified | `activity_id`, `activity_type`, `completion_method`, `rules_version` |
| `points_awarded` | The application ledger commits an award | `reason_code`, `points_delta`, `rules_version` |
| `reward_eligibility_reached` | A published eligibility threshold is reached | `reward_id`, `rules_version` |
| `reward_claimed` | A reward claim is accepted | `reward_id`, `claim_method`, `rules_version` |
| `points_reversed` | An award is reversed after review | `reason_code`, `points_delta`, `rules_version` |

Prefer relevant predefined analytics events when a vendor provides them. Google Analytics recommends events such as `tutorial_begin`, `tutorial_complete`, `earn_virtual_currency`, and `spend_virtual_currency`; use the vendor's required parameters for those events and create custom events only when predefined events do not fit ([Google Analytics: Recommended events](https://support.google.com/analytics/answer/9267735?hl=en), [About events](https://support.google.com/analytics/answer/9322688?hl=en)). Event names above should be mapped consistently if YIP adopts an analytics SDK.

Keep parameters typed, minimal, and allow-listed. Do not put names, emails, phone numbers, free-form messages, passwords, or sensitive details in analytics properties. Google explicitly identifies direct identifiers such as email addresses, phone numbers, full names, and usernames as PII under its policies, while also warning that its PII definition is not the same as privacy-law definitions ([Google Analytics: Understanding PII](https://support.google.com/analytics/answer/7686480?hl=en)).

## 2. Make Progress and Rewards Trustworthy

### The ledger is the source of truth

Do not award points solely because browser JavaScript says that a button was clicked or a lesson was opened. For real rewards, have the backend validate the activity and write an award transaction. Use an append-only transaction model, for example:

- `award_id`, participant's internal account key, activity/reward ID, signed point delta, reason code, rules version, validation status, creation time, and any reversal reference.
- An idempotency key so retries cannot create duplicate awards.
- Reversals as new, linked ledger entries rather than silently editing history.
- A derived balance and progress view that participants can inspect, with a route to report an error.

This ledger design is an engineering recommendation; the analytics documentation does not prescribe it. Analytics events can be emitted after the authoritative ledger transaction commits. Reconcile analytics counts against the ledger periodically; never use the analytics provider as the payout or prize-selection database.

### Publish rules and make progress accessible

Before an activity begins, explain eligible activities, point values and caps, verification requirements, campaign dates/time zone, reward quantity, selection method, claim deadline, expiry, reversals, and a support or appeal route. Store the rules version with each award and eligibility decision. Make the progress display numerically explicit, such as “120 of 200 points to the next reward,” and do not imply a guaranteed prize when a draw or limited inventory is involved.

For accessibility, use a progress indicator for task completion rather than a meter. W3C's ARIA Authoring Practices state that a meter represents a value within a range and should not represent task progress; a progressbar is the relevant semantic for progress ([W3C WAI-ARIA APG: Meter Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/meter/)). Prefer native HTML `<progress>` where appropriate, provide a visible text label and current value, and ensure updates can be understood without color alone.

### Reduce abuse without punishing legitimate participants

Use server-side validation, rate limits, idempotency, and review of unusual award patterns. If YIP uses Firebase, App Check can attest that requests come from an authorized app/device, but Firebase explicitly says App Check prevents some, not all, abuse ([Firebase: App Check](https://firebase.google.com/docs/app-check)). Android Play Integrity can provide the backend with a signal about whether a sensitive request came from an unmodified app installed by Google Play on a genuine device; it is a signal for the backend to evaluate, not proof that a participant completed an educational activity ([Android Developers: Play Integrity API](https://developer.android.com/google/play/integrity)). These mechanisms are relevant only if the chosen stack and threat model justify them.

Favor rewards for meaningful learning, mentorship, or verified contribution over streaks that pressure daily use or actions that require sharing contacts, location, or social posts. Do not reward App Store ratings or reviews. Apple prohibits manipulating ratings and reviews while separately allowing incentives for some actions within an app; this is a store policy, not a universal statement about every jurisdiction ([Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)).

If a reward is awarded by a draw, raffle, or contest, get local legal review before launch. Apple requires app-sponsored sweepstakes/contest rules in the app and treats lotteries as a regulated category under its store rules. Those are App Store requirements, not Nigerian legal advice ([Apple App Review Guidelines, section 5.3](https://developer.apple.com/app-store/review/guidelines/#sweepstakes-contests-or-charitable-donations)).

## 3. Privacy and Youth Participants

YIP's stated audience includes ages 13-25, so do not assume all participants fall into the same legal or platform age category. Before production tracking, work with Nigerian counsel to determine applicable requirements for children and young people, the appropriate notice/consent and age-handling flow, YIP's data-protection role, and any rules triggered by prizes. The Nigeria Data Protection Commission lists the Nigeria Data Protection Act, 2023 in its official resources ([NDPC Resources](https://ndpc.gov.ng/resources/), [NDPA 2023 text hosted by NDPC](https://ndpc.gov.ng/wp-content/uploads/2025/01/NDPA-2023.pdf)). This note does not interpret the Act or determine the legal age threshold for YIP's particular processing.

Use the least identifying analytics approach that answers the product question. Google Analytics' User-ID is optional; Google says it must not contain information a third party can use to identify someone, such as an email address, and recommends its generated pseudonymous ID when same-device analysis is sufficient ([Firebase Analytics: Set a user ID](https://firebase.google.com/docs/analytics/userid)). If cross-device analysis is necessary, consider an opaque internal participant key only after notice, lawful-basis, vendor, and retention reviews. Keep the identity-to-account mapping inside YIP's application, not in analytics event fields.

Write down what each SDK collects, why it is needed, who receives it, and when it is deleted. Test the actual SDK behavior, including defaults, on each platform. App-store requirements are separate from Nigerian law:

- **Apple:** App Review requires an accessible privacy policy and disclosure of collection, use, retention/deletion, third-party sharing, and consent practices; it also calls for data minimization and account deletion when accounts can be created. Apple distinguishes App Tracking Transparency cross-company tracking from all first-party analytics ([Apple App Review Guidelines, sections 5.1.1-5.1.4](https://developer.apple.com/app-store/review/guidelines/)). Apple requires accurate privacy details for data practices of the app and integrated third-party partners ([Apple: App privacy details](https://developer.apple.com/app-store/app-privacy-details/)). Its Kids Category and children-related rules require particular care; age-targeting and eligibility need review before choosing any third-party SDK.
- **Google Play:** Published apps must submit Data safety information, including relevant collection or sharing by third-party SDKs ([Google Play: Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en)). If an app targets children, the Families policy adds audience, data, SDK, and monetization requirements; mixed child/adult audiences also require careful age/audience handling ([Google Play Families Policies](https://support.google.com/googleplay/android-developer/answer/9893335?hl=en)). Google Play itself advises developers to consult legal counsel because the meaning and obligations around children vary by jurisdiction.

Web-only YIP does not need to satisfy mobile app-store submission forms, but Nigerian privacy obligations and the chosen analytics provider's terms still need review.

## 4. Recommended Rollout

1. **Prototype:** Keep the current static site demo-only. Create fictional activities, point values, and sample dashboard states; label simulated progress clearly and do not use real participant data.
2. **Before production data:** Agree on the participant age policy and legal review; inventory data/SDK flows; choose analytics vendor; write participant notices, retention/deletion policy, and versioned reward rules.
3. **Web pilot:** Implement a backend-owned activity validation and points ledger first. Add a minimal analytics event layer after consent/policy decisions. Test events in vendor debug tooling and use a documented development property.
4. **Evaluate:** Review first-activity completion, repeat learning, reward claims, disputes, reversals, and privacy requests. Compare analytics with ledger records and change the flow based on evidence, not total clicks alone.
5. **Mobile later:** Reuse the event dictionary and backend ledger; audit each mobile SDK and its data practices; complete Apple/Google disclosures and age/audience review before store submission. Add device/app integrity signals only where abuse risk warrants their operational cost.

## Sources

All sources below are first-party platform, standards, or regulator materials. Product recommendations in this note are labeled as recommendations and are not claims that a cited vendor requires YIP to follow a specific architecture.

- [Google Analytics: Recommended events](https://support.google.com/analytics/answer/9267735?hl=en)
- [Google Analytics: About events](https://support.google.com/analytics/answer/9322688?hl=en)
- [Google Analytics: Funnel exploration](https://support.google.com/analytics/answer/9327974?hl=en)
- [Google Analytics: Cohort exploration](https://support.google.com/analytics/answer/9670133?hl=en)
- [Google Analytics: Understand user metrics](https://support.google.com/analytics/answer/12253918?hl=en)
- [Google Analytics: Understanding PII in Google's contracts and policies](https://support.google.com/analytics/answer/7686480?hl=en)
- [Firebase Analytics: Set a user ID](https://firebase.google.com/docs/analytics/userid)
- [Firebase: App Check](https://firebase.google.com/docs/app-check)
- [Android Developers: Play Integrity API](https://developer.android.com/google/play/integrity)
- [W3C WAI-ARIA Authoring Practices: Meter Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/meter/)
- [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Apple: App privacy details on the App Store](https://developer.apple.com/app-store/app-privacy-details/)
- [Google Play: Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en)
- [Google Play Families Policies](https://support.google.com/googleplay/android-developer/answer/9893335?hl=en)
- [Nigeria Data Protection Commission: Resources](https://ndpc.gov.ng/resources/)
- [Nigeria Data Protection Act, 2023 (NDPC-hosted PDF)](https://ndpc.gov.ng/wp-content/uploads/2025/01/NDPA-2023.pdf)
