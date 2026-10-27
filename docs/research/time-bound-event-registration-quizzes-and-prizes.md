# YIP Time-Bound Event Registration, Quizzes, and Prizes

**Research checked:** 27 October 2026  
**Scope:** Technical/product strategies for event registration windows, post-event quiz access, a skill-ranked grand prize, and a separate random registration incentive on YIP's website and social channels. This is research, not legal advice.

## Executive Summary

YIP can implement the experience, but the reliable eligibility boundary should live on YIP's own backend. Treat YouTube, Instagram, and TikTok as promotion and viewing channels, not as the authoritative source of registered participant identities or proof that a named participant watched. The published APIs reviewed expose creator-owned video information and aggregate analytics, and YouTube Analytics data is generally delayed 48-72 hours, which does not work as a reliable real-time, individual eligibility check ([YouTube Analytics dimensions](https://developers.google.com/youtube/analytics/dimensions), [data model and latency](https://developers.google.com/youtube/analytics/data_model), [TikTok List Videos](https://developers.tiktok.com/doc/tiktok-api-v2-video-list/), [TikTok Query Videos](https://developers.tiktok.com/doc/tiktok-api-v2-video-query/), [Instagram Media Insights](https://developers.facebook.com/docs/instagram-api/reference/ig-media/insights/)).

Use two distinct award tracks:

1. **Skill prize:** Participants complete an event-content quiz/activity on YIP. The published scoring rules determine the winner(s).
2. **Random incentive:** A separate, free, YIP-site entry is randomly selected from a frozen eligible-entry list. Do not make entry conditional on likes, follows, views, comments, shares, or other platform engagement.

YouTube explicitly prohibits incentivizing views and says engagement whose sole purpose is financial gain is illegitimate. Meta's Facebook Spam standard expressly prohibits monetary-value exchanges and giveaways for engagement. TikTok's current integrity policy prohibits artificial engagement/manipulation but does not, in the materials reviewed, resolve every ordinary promotion mechanic. The safest cross-platform rule is not to reward or require social-platform engagement ([YouTube Fake Engagement](https://support.google.com/youtube/answer/3399767?hl=en), [YouTube Spam](https://support.google.com/youtube/answer/2801973?hl=en), [Meta Spam standard](https://transparency.meta.com/policies/community-standards/spam/), [TikTok Integrity and Authenticity](https://www.tiktok.com/community-guidelines/en/integrity-authenticity/)).

Because YIP's audience includes people aged 13-25 and a prize may be awarded by chance, obtain Nigerian legal/regulatory review before advertising a prize campaign. FCCPC publishes sales-promotion registration guidance; its 2026 amended regulations notice is explicitly a draft whose comment deadline was 20 October 2026. Confirm whether a final regulation has since been issued and whether this campaign needs registration/approval. Do not assume a free draw is exempt or that a skill competition has the same legal status as a random draw ([FCCPC Register Sales Promotion](https://fccpc.gov.ng/businesses/register-sales-promotion/), [FCCPC 2026 draft notice](https://fccpc.gov.ng/draft-sales-promotion-amended-regulations-2026/), [NLRC National Lottery Act 2005](https://nlrc.gov.ng/national-lottery-act-2005/)).

## 1. Recommended Event Model

### Use a fixed event/cohort schedule

Avoid a deadline that starts separately for every registrant or depends on a person's claimed watch time. Create one YIP event instance with explicit timestamps and an access policy. For a live event, an authorized YIP operator confirms the actual event end. For an uploaded replay, schedule a replay window with a defined end. Then calculate the quiz close as the applicable event end plus exactly 24 hours.

RFC 5545 defines a calendar event start as inclusive and its end as non-inclusive, and explains that a local time with no time-zone reference is a “floating” time that can be interpreted differently by different users. Store authoritative deadlines as UTC instants; also store the named time zone used for human display (for YIP's Nigerian audience, likely `Africa/Lagos`) and show it on the event page. RFC 3339 is a standard Internet timestamp format and recommends UTC for interoperability ([RFC 5545: date-time and time zones](https://www.rfc-editor.org/rfc/rfc5545#section-3.3.5), [RFC 5545: event start/end](https://www.rfc-editor.org/rfc/rfc5545#section-3.6.1), [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339)).

Suggested event fields:

| Field | Purpose |
| --- | --- |
| `event_id`, `event_version` | Stable identity and versioned changes to a campaign |
| `format` | `live`, `recorded`, or an explicitly defined replay cohort |
| `registration_opens_at`, `registration_closes_at` | Fixed registration window |
| `scheduled_start_at`, `scheduled_end_at` | Published schedule |
| `actual_end_at`, `end_confirmed_by`, `end_confirmed_at` | Auditable actual end for a live event or host-confirmed replay end |
| `quiz_opens_at`, `quiz_closes_at` | Server-enforced assessment window; normally close = confirmed event end + 24 hours |
| `eligibility_rules_version`, `quiz_version`, `prize_rules_version` | Preserve which published rules governed each entrant/result |
| `status` | Explicit lifecycle state, e.g. `draft`, `scheduled`, `registration_open`, `registration_closed`, `live`, `quiz_open`, `quiz_closed`, `results_under_review`, `results_published`, `cancelled` |

These fields and states are product recommendations. RFC 5545 supports the underlying distinction between an event start/end and timezone-aware schedule representation; it does not prescribe YIP's application model.

### Define the access and change rules before launch

- Only authenticated YIP accounts with an accepted registration for that event can access the quiz.
- The backend checks the deadline on every quiz start and answer/submit request. A browser countdown is informational only; it is not enforcement.
- If an event overruns, YIP staff explicitly confirm the actual end and the resulting quiz-close time. Record who changed it and communicate the updated time to registered participants.
- A late live joiner who registered before the announced close uses the same event deadline; do not silently give each person 24 hours after their own registration.
- A recorded event has a published replay window and end time. If YIP wants repeated chances, create a separately named replay/cohort with its own registration and quiz cutoffs instead of extending the original event invisibly.
- Include a documented cancellation, platform outage, reschedule, and tie/appeal policy. If the event timing changes, notify participants using the contact channels they agreed to receive.

## 2. Separate Skill Competition from Random Incentive

### A. Quiz-based grand prize

Define the prize as a **skill-based ranking** only if the rules actually use demonstrated knowledge or skill as the selection mechanism. Publish before registration closes:

- Who is eligible, territory/age restrictions, registration and quiz deadlines, and how the event end is determined.
- Number of permitted attempts, scoring method, time limit (if any), whether questions are randomized, and whether the highest or latest attempt counts.
- The ranking rule and a skill-based tie procedure. A random tie-break introduces chance into the award; do not add one without explicitly describing it and seeking legal review.
- Disqualification criteria, review/appeal contact, winner verification, notification, claim deadline, prize delivery, and what happens if a winner is ineligible or unresponsive.

A defensible technical design has the client render questions and submit answers, while the backend decides access, timing, attempt eligibility, score, and rank. OWASP recommends server-side workflow/state enforcement, rejecting repeated completed steps, re-deriving security-relevant data server-side, feature-level rate limits, and atomic handling of check-then-act operations. For YIP, keep answer keys out of public client code; record quiz version, question IDs, submission time, attempts, score calculation, and any administrative correction; test concurrent submissions and boundary timestamps ([OWASP Business Logic Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)).

Use speed as a tie-break only if speed is an announced learning objective. Otherwise rank on score and choose a pre-published skill-based tie rule, such as a designated tie-break question or shared award if feasible.

### B. Random registration incentive

Treat the draw as a different campaign, not as part of the quiz leaderboard. Publish its own eligible-entry definition, one-entry/deduplication rule, entry start/end, prize, selection date, winner count, redraw rule, claim deadline, age/residency rules, and whether a participant can also win the quiz prize.

A recommended flow:

1. Close registration and complete eligibility review.
2. Freeze and sort a pseudonymous list of eligible YIP entry IDs. Preserve the list, timestamp, rules version, and a hash/commitment to the frozen snapshot.
3. Have an authorized operator and independent witness review the final entry count and selection process.
4. Select winner indices server-side using a cryptographically secure, unbiased random integer API. For a Node.js backend, `crypto.randomInt(0, entryCount)` produces a number in the half-open range and explicitly avoids modulo bias ([Node.js `crypto.randomInt`](https://nodejs.org/api/crypto.html#cryptorandomintmin-max-callback)).
5. Save the list snapshot/hash, algorithm/version, selected index, timestamp, operator/witness, and notification/claim outcome. Notify winners privately; disclose only what the rules and privacy notice permit.

A hash of the list and an audit log help detect after-the-fact alterations; neither prevents a dishonest operator from changing the list or repeating a draw before publication. For material prizes, consider an independent witness and pre-commitment to the list and process. A public randomness beacon can add external auditability, but is optional and brings operational complexity. NIST's Beacon 2.0 page currently says pulses issued since 3 September 2026 reference an incorrect certificate; do not rely on those pulses unless verification is resolved. NIST also warns not to use beacon outputs as secret cryptographic keys ([NIST Randomness Beacon 2.0 Beta](https://csrc.nist.gov/projects/interoperable-randomness-beacons/beacon-20)).

### Keep the entry action on YIP, not the social network

The user may register on YIP after seeing a social post or following a link from a social platform. A random incentive should be based on the qualifying YIP registration record, not a required platform follow, like, comment, view, share, or hashtag. This makes entry auditable by YIP, avoids claiming viewer verification that the platforms do not provide, and is the safer response to the policies described below.

## 3. What Social APIs Can and Cannot Verify

| Platform | Official-source capability found | Consequence for YIP |
| --- | --- | --- |
| YouTube | Analytics reports aggregate metrics by dimensions such as date, video, geography, traffic source, and audience-retention position. Data processing typically adds 48-72 hours of latency. These reports do not provide a named viewer roster. [Dimensions](https://developers.google.com/youtube/analytics/dimensions), [metrics](https://developers.google.com/youtube/analytics/metrics), [data model/latency](https://developers.google.com/youtube/analytics/data_model) | Cannot use YouTube Analytics to determine which YIP account watched before a real-time 24-hour deadline. It is suitable for channel-level evaluation, not person-level prize eligibility. |
| Instagram | Media Insights returns metrics such as views, reach, average Reel watch time, likes, shares, and interactions; the API documents them as metrics/aggregated values. Access requires eligible account types and permissions, and metric delays/limitations apply. [Media Insights](https://developers.facebook.com/docs/instagram-api/reference/ig-media/insights/), [IG Media](https://developers.facebook.com/docs/instagram-api/reference/ig-media/) | Use for aggregate performance analysis, not to assert an identified YIP participant watched. A comment or account interaction is a different signal and is not proof of video viewing. |
| TikTok | The Display API lists an authorized account's public videos; query fields include aggregate `view_count`, `like_count`, `comment_count`, and `share_count`. The published endpoints reviewed do not supply a list of named viewers. [List Videos](https://developers.tiktok.com/doc/tiktok-api-v2-video-list/), [Query Videos](https://developers.tiktok.com/doc/tiktok-api-v2-video-query/) | Do not treat video counts as attendance proof or attempt to match viewers to YIP registrants. |

The YIP site could host/record its own player events, but browser telemetry proves at most that a client reported playback progress. It cannot prove attention, identity beyond the logged-in account, or that a person learned the content. Use the quiz to measure demonstrated knowledge, and describe this accurately rather than calling it verified social viewing.

## 4. Platform Contest and Engagement Rules

### YouTube

YouTube's Fake Engagement policy says engagement is legitimate when the primary intent is authentic interaction; it calls engagement illegitimate when its sole purpose is financial gain, and says content that solely exists to incentivize engagement (views, likes, comments, etc.) is prohibited. Its Spam policy specifically identifies offering rewards in exchange for likes, views, or subscribers as engagement manipulation. A YIP prize dependent on watching a YouTube event may therefore create material policy risk even when the educational event is genuine. Do not condition an entry or points on YouTube views/likes/subscriptions; have platform policy counsel review any event copy that advertises a prize around YouTube content ([Fake Engagement policy](https://support.google.com/youtube/answer/3399767?hl=en), [Spam policy](https://support.google.com/youtube/answer/2801973?hl=en)).

For any contest run on or using YouTube, its official guidelines require free entry, compliance with applicable law, official rules, privacy notice, no metric manipulation, and a disclaimer that YouTube is not associated with or a sponsor of the contest. They also warn to check local lottery laws ([YouTube Contest Policies](https://support.google.com/youtube/answer/1620498?hl=en)).

### Meta / Instagram

Meta's Facebook Spam standard prohibits exchanging things of monetary value for engagement and gives giveaways in exchange for engagement as an example. Apply that standard to Facebook activity; do not overstate it as a complete interpretation of Instagram's separate rules. Instagram's Promotion Guidelines separately put lawful operation, official rules, eligibility, and regulatory compliance on the promoter, require a release of Instagram and a statement that the promotion is not associated with Instagram, and prohibit inaccurate tagging ([Meta Spam standard](https://transparency.meta.com/policies/community-standards/spam/), [Instagram Promotion Guidelines](https://www.facebook.com/help/179379842258600)). Do not ask participants to inaccurately tag themselves or others.

### TikTok

TikTok's current Integrity and Authenticity guidelines prohibit deceptive behavior, artificial engagement, and techniques that manipulate recommendation signals; they warn of content/account restrictions. The official materials reviewed do not conclusively answer whether a given off-platform YIP promotion that mentions TikTok content is allowed. Avoid requiring or paying for TikTok likes, follows, views, comments, shares, or gifts, and confirm the exact campaign with TikTok policy guidance before launch ([TikTok Integrity and Authenticity](https://www.tiktok.com/community-guidelines/en/integrity-authenticity/)).

## 5. Nigeria: Legal and Privacy Review Before Prizes

This research cannot determine whether YIP's proposed awards are legally a sales promotion, lottery, prize competition, or another category. The skill quiz and chance-based draw must be reviewed separately; separation makes the mechanics and rules clearer but does not itself exempt either campaign from regulation.

- FCCPC's official sales-promotion page says its guidelines further the Sales Promotion Registration Regulations 2005 and provide guidance on seeking and securing approval. This warrants asking FCCPC and Nigerian counsel whether the specific educational-event promotions are within scope ([FCCPC Register Sales Promotion](https://fccpc.gov.ng/businesses/register-sales-promotion/)).
- FCCPC's 30 September 2026 page labels the 2026 amended sales-promotion regulations **Draft** and says comments were due 20 October 2026. That date has passed as of this research date. Check for a final instrument or new notice instead of treating the draft as operative law ([FCCPC draft notice](https://fccpc.gov.ng/draft-sales-promotion-amended-regulations-2026/)).
- The National Lottery Regulatory Commission publishes the National Lottery Act 2005. The official-source text could not be extracted in this research pass, so no conclusion is drawn here about the Act's definition, scope, exemptions, or state/federal jurisdiction. Ask Nigerian counsel and the relevant regulators for a written classification before announcing a chance draw ([NLRC: National Lottery Act 2005](https://nlrc.gov.ng/national-lottery-act-2005/)).
- YIP's stated audience includes ages 13-25. Before collecting real registration, quiz, winner, or contact records, review the Nigeria Data Protection Act 2023, including the provision on children's personal data, with Nigerian counsel. Confirm age handling, guardian/consent requirements, notice, access/deletion processes, and retention. The NDPC's official resources list the Act; this note does not interpret it or assert a legal age threshold for the proposed processing ([NDPC Resources](https://ndpc.gov.ng/resources/), [NDPA 2023, NDPC-hosted PDF](https://ndpc.gov.ng/Files/Nigeria_Data_Protection_Act_2023.pdf)).

Keep the public leaderboard pseudonymous, collect only information needed to administer the event/prize, store prize contact details separately with restricted access, and publish a retention/deletion policy. These are privacy-by-design recommendations; counsel must map them to the Act and any regulator guidance.

## 6. Phased Implementation

1. **Static prototype:** Keep the existing front-end-only demo nonbinding. Use fake events, accounts, ranks, and prizes; mark the state as a demo. Do not use real participant data or promise a live prize through the prototype. The current [README](../../README.md) describes the project as front-end-only with demo-only forms.
2. **Policy decisions:** Decide eligible ages/territories, registration and replay rules, quiz attempt/tie rules, each prize's mechanics, and whether any action is required beyond a YIP-site registration. Obtain written Nigerian legal/regulatory review of each prize track and review platform copy before advertising.
3. **Backend event service:** Add event/campaign records, explicit lifecycle state, registration records, per-event access authorization, UTC schedule and named display zone, actual-end confirmation/audit trail, and server-side expiry. Use atomic checks when registration or attempts close and when a one-time entry is claimed.
4. **Assessment service:** Store quiz versions and answer keys server-side; validate participant/event eligibility, server time, allowed attempt count, and score. Define tie handling in advance. Test boundary times, duplicate requests, concurrent submissions, replays, event cancellations, and administrator corrections.
5. **Prize administration:** Keep skill ranking and draw entry tables/processes separate. Freeze the random-entry list after eligibility review; select and log winners with a server CSPRNG, operator/witness audit, private notification, verification, and clear unclaimed-prize procedure.
6. **Measurement and operations:** Track on-site registration, quiz starts/submissions/completion, and claims with a minimal event dictionary, but treat the ledger as authoritative. Reconcile results, handle disputes, and review abuse indicators without publishing personal data.
7. **Platform rollout:** Social channels promote the YIP page; avoid engagement-gated entry. Review API permissions, current platform policies, account type requirements, and notice/privacy requirements before integrating social APIs.

## Decision Checklist

- Is registration open before, during, or after the live event, and at what published instant does it close?
- Does the 24-hour quiz clock start at scheduled end or an operator-confirmed actual end? How is a change announced and logged?
- Does a replay have its own window/cohort or share the live-event deadline?
- Is external-platform viewing an eligibility requirement? The recommendation is no; the reviewed APIs cannot prove named viewership, and incentive rules make it risky.
- How many quiz attempts are allowed, and what happens when scores tie?
- Is the random draw completely separate from skill scoring? Can a person win both prizes?
- Which ages/territories can enter, and what guardian/privacy process applies?
- Has counsel/regulator confirmed the sales-promotion/lottery classification, approvals, and official rules before public launch?

## Primary Sources

- [RFC 5545: Internet Calendaring and Scheduling Core Object Specification, DATE-TIME and VEVENT](https://www.rfc-editor.org/rfc/rfc5545#section-3.3.5)
- [RFC 3339: Date and Time on the Internet: Timestamps](https://www.rfc-editor.org/rfc/rfc3339)
- [OWASP Business Logic Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)
- [Node.js `crypto.randomInt`](https://nodejs.org/api/crypto.html#cryptorandomintmin-max-callback)
- [NIST Interoperable Randomness Beacons, including current certificate notice](https://csrc.nist.gov/projects/interoperable-randomness-beacons/beacon-20)
- [YouTube Analytics API: Dimensions](https://developers.google.com/youtube/analytics/dimensions)
- [YouTube Analytics API: Metrics](https://developers.google.com/youtube/analytics/metrics)
- [YouTube Analytics API: Data Model and Latency](https://developers.google.com/youtube/analytics/data_model)
- [YouTube Fake Engagement Policy](https://support.google.com/youtube/answer/3399767?hl=en)
- [YouTube Spam Policy](https://support.google.com/youtube/answer/2801973?hl=en)
- [YouTube Contest Policies and Guidelines](https://support.google.com/youtube/answer/1620498?hl=en)
- [Instagram Media Insights API](https://developers.facebook.com/docs/instagram-api/reference/ig-media/insights/)
- [Instagram Graph API: IG Media](https://developers.facebook.com/docs/instagram-api/reference/ig-media/)
- [Instagram Promotion Guidelines](https://www.facebook.com/help/179379842258600)
- [Meta Community Standard: Spam](https://transparency.meta.com/policies/community-standards/spam/)
- [TikTok Display API: List Videos](https://developers.tiktok.com/doc/tiktok-api-v2-video-list/)
- [TikTok Display API: Query Videos](https://developers.tiktok.com/doc/tiktok-api-v2-video-query/)
- [TikTok Community Guidelines: Integrity and Authenticity](https://www.tiktok.com/community-guidelines/en/integrity-authenticity/)
- [FCCPC: Register Sales Promotion](https://fccpc.gov.ng/businesses/register-sales-promotion/)
- [FCCPC: Draft Sales Promotion (Amended) Regulations 2026](https://fccpc.gov.ng/draft-sales-promotion-amended-regulations-2026/)
- [National Lottery Regulatory Commission: National Lottery Act 2005](https://nlrc.gov.ng/national-lottery-act-2005/)
- [Nigeria Data Protection Commission: Resources](https://ndpc.gov.ng/resources/)
- [Nigeria Data Protection Act 2023, NDPC-hosted PDF](https://ndpc.gov.ng/Files/Nigeria_Data_Protection_Act_2023.pdf)
