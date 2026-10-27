# YIP Social-to-Native Engagement Strategy: Research Review and Recommendation

*Prepared 27 October 2026 for the Youth Impact Project (YIP) technology lead. Scope: should social media be used only to bring participants to the YIP website/app, with engagement, incentives and prizes kept native to YIP? This is product and strategy research, not legal advice.*

## 1. Bottom line

**My view: yes, adopt the model, with three amendments.** Treat social platforms as the *front door* (discovery, trust-building, conversation) and the YIP site/app as the *home* (identity, progress, points, quizzes, prizes). I rate this as the right default for YIP for five reasons covered in section 5: platforms cannot verify who participated, platform rules make engagement-for-reward risky, YIP would be building on rented land, YIP needs first-party data to run a compliant youth programme, and rewarding likes and follows contradicts YIP's own mission of reducing social-media pressure.

The three amendments:

1. **Do not go to zero on social.** The principle should be *no rewards for platform engagement*, not *no social activity*. Keep posting, replying and building community on social; simply never gate points, entries or prizes on likes, follows, views, comments or shares.
2. **Build a bridge so link-outs do not leak.** A website-only model loses people at every hop and has no way to bring them back. Add opt-in re-engagement channels YIP controls (WhatsApp community/broadcast, email or SMS, web push via a progressive web app) and a fast, data-light sign-up.
3. **Resolve the age policy first.** The project documents use four different target ranges (13-25, 16-25, 18-30, 18-29). Nigerian data-protection law treats anyone under 18 as a child, and the largest ad platforms restrict how under-18s can be reached. The social-led acquisition plan only works once YIP decides whether it serves minors, and how.

Confidence in the overall recommendation: **high** for the architecture (it follows from facts in the platforms' own documentation); **medium** for acquisition-cost and conversion assumptions, which YIP can only settle by piloting.

## 2. Scope, method and confidence

**Reviewed:** the two internal research notes you attached (*Time-Bound Event Registration, Quizzes and Prizes*, checked 27 Oct 2026; *User Engagement Tracking and Rewards*, 13 Oct 2026), the project proposal, pitch deck, build specification, MVP timeline and website prompt, and the MSc thesis on social media and youth development in Nigerian universities.

**Fresh research for this review:** DataReportal's Digital 2026 Nigeria report; Nigerian data-protection commentary on the NDPA 2023 and GAID 2025; Nigerian mobile-data tariff reporting; Meta and Google teen-advertising policy reporting; the 2021-22 Nigerian Twitter ban; and the psychology literature on rewards and motivation.

**Not independently re-verified:** the platform-policy statements and API limits cited in the first internal note (YouTube, Meta, TikTok). I treat them as stated by that note. Please re-check them against the live policy pages before launching any prize campaign, because policies change. I also did not re-check whether the FCCPC's draft 2026 sales-promotion regulations have been finalised.

**Confidence labels used below:** *High* means supported by first-party documentation or multiple consistent sources; *Medium* means supported by a single reputable source or sound inference; *Low* means hypothesis to test.

## 3. What the internal research notes already settle

Both notes converge on the same architecture, which strongly supports your direction:

| Topic | Position in the internal notes | My assessment |
| --- | --- | --- |
| Source of truth | YIP's backend ledger decides eligibility, points and rank; analytics only measures | Agree. Essential for any prize. |
| Platform verification | YouTube, Instagram and TikTok APIs expose aggregate, creator-owned metrics, not named viewer lists; YouTube Analytics lags 48-72 hours | Agree. Social cannot prove an identified participant watched. |
| Engagement-for-prizes | Avoid requiring or rewarding views, likes, follows, comments or shares | Agree, and it is the safest cross-platform rule. |
| Two prize tracks | Skill-ranked quiz prize separate from a free random draw | Agree; keep them legally and technically separate. |
| Rollout | Static prototype first, backend ledger before real data, mobile apps later | Agree. A progressive web app should come before native apps. |
| Law and privacy | Get Nigerian counsel to review sales-promotion, lottery and data-protection issues | Agree, with additions in section 7. |

**Gaps I would close:** neither note mentions the NDPC's General Application and Implementation Directive (GAID) 2025; neither addresses the cost of data for Nigerian users; neither tests the *acquisition* side (how people actually get from a social post to a completed registration); and neither considers whether prizes could crowd out the learning motivation YIP wants to build.

## 4. Market context: where YIP's audience is

DataReportal's Digital 2026 report (data from October 2025, so about a year old) gives the following picture for Nigeria.

- Internet users: **109 million, 45.5% of the population**; 54.5% were offline. Median age of the population: **18.1**.
- Social media user identities: **47.8 million (20.0% of the population)**, of whom **67.3% were male**.
- By age, the population is 11.9% aged 13-17, 13.9% aged 18-24 and 14.1% aged 25-34.

| Platform | Reported ad reach (late 2025) | Notes |
| --- | --- | --- |
| TikTok | 47.8 million (18+ only) | Ad tools show 18+ only; ad audience 68.1% male; reach grew 43.4% in 2025 |
| Facebook | 38.0 million | Meta changed its reach reporting, so comparisons with earlier years are unreliable |
| YouTube | 30.5 million | Ad reach; 55.5% male among adults |
| Snapchat | 23.0 million | 13+ platform; 14.9% of the eligible audience |
| Instagram | 10.0 million | Reach fell 6.1% year on year |
| X | 6.95 million | 74% male among adults; volatile figures |

*Caveat:* these are advertising reach estimates, not active-user counts, and platforms revise them. Use them as order-of-magnitude guidance. Source: [DataReportal, Digital 2026: Nigeria](https://datareportal.com/reports/digital-2026-nigeria). Statista, citing the same research partners, reports WhatsApp as the most-used platform among Nigerian internet users aged 16+ in Q3 2024 ([Statista](https://www.statista.com/statistics/1176101/leading-social-media-platforms-nigeria/)).

**Implications for YIP:**

1. **Reach is large but male-skewed.** YIP lists inclusiveness as a core value. A purely social-led funnel will likely over-recruit young men. Track gender mix from day one and use WhatsApp groups, schools and community partners to balance it. *(Medium: inferred from platform audience splits.)*
2. **Data is a real cost for the audience.** In January 2025 the NCC approved a 50% tariff increase, raising the floor price of 1GB from ₦287.50 to ₦431.25, and some operators raised specific bundles more sharply. Average consumption still rose to about 9.86GB per subscriber in May 2025, so people are paying, but they are watching their spend ([BusinessDay](https://stg18326.businessday.ng/?p=995574); [AllAfrica](https://allafrica.com/stories/202502210086.html)). A link-out that lands on a heavy, video-first page costs the visitor real money. Design the landing experience to be light, with video opt-in and a low-data mode. *(High for the tariff facts; Medium for the design implication.)*
3. **Under-18s are poorly reachable through ads** (see section 7), so the 13-17 segment, if YIP serves it, will come mainly through organic content, schools and parents.

## 5. Why "social as front door, YIP as home" is the right default

### 5.1 Verification: only YIP can prove what a participant did

Per the internal note, the YouTube, Instagram and TikTok interfaces reviewed expose aggregate performance for a creator's own content, not a roster of named viewers. A prize or points system needs the opposite: person-level, auditable, time-stamped evidence. Only a YIP account, a server-side quiz and an append-only ledger can provide that. Browser telemetry on YIP's own player is the most you can claim for watching, and the quiz measures demonstrated learning, which is the better outcome anyway. *(High.)*

### 5.2 Platform rules make engagement-for-reward the riskiest design

As summarised in the first internal note, YouTube treats engagement whose sole purpose is financial gain as illegitimate and lists rewards for likes, views or subscribers as manipulation; Meta's Facebook Spam standard prohibits giveaways in exchange for engagement; TikTok prohibits artificial engagement and signal manipulation. The cross-platform safe rule is simple: *never condition entry, points or prizes on any social action*. Keeping the reward mechanic on yip's own domain removes most of this exposure, though promotional copy that mentions a prize still needs a platform-policy review and the required disclaimers (for example, that the platform is not a sponsor). *(Medium-high; relies on the internal note's reading of the policies, which should be re-checked before launch.)*

### 5.3 Dependency risk: you do not own the audience

Three concrete signals that platform-owned audiences are fragile, especially in Nigeria:

- **Access can be switched off.** Nigeria blocked Twitter from 4 June 2021 until 13 January 2022, about seven months; measurement data showed blocking on all eleven networks tested ([Internet Society Pulse](https://pulse.internetsociety.org/en/shutdowns/nigeria-coercive-twitter-ban/)). A programme whose rewards lived on that platform would have been disrupted for seven months.
- **Reported audiences get revised.** Meta's reach tools changed how they report audiences, and DataReportal warns against comparing against earlier years. X's and Reddit's figures show unusually large swings. Platform numbers are not a stable planning base.
- **Rules and algorithms change without notice.** Teen ad targeting is a good example (section 7).

Owning the relationship (an account, a verified contact channel, a record of progress) is the only durable asset. *(High.)*

### 5.4 First-party data is how YIP stays compliant

When participants register on YIP, YIP is the data controller with a direct relationship, a notice, a lawful basis and a deletion route. When engagement lives inside a social platform, YIP has less control over what is collected, cannot easily honour access or deletion requests, and may be pulled into joint-processing questions. The NDPA 2023 and the GAID 2025 (in force from 19 September 2025, replacing the earlier NDPR) are the governing framework ([DLA Piper summary](https://www.dlapiperdataprotection.com/?c=NG&t=law)). Counsel should confirm YIP's obligations, but the architectural direction (collect once, on your own site, minimise) is the privacy-by-design choice. *(Medium-high.)*

### 5.5 Mission coherence, and what motivation research says about rewards

The proposal's central claim is that social-media pressure to display wealth drives risky financial behaviour and poor mental health. Giving prizes for likes, shares and follower counts would reward the same social-comparison behaviour YIP exists to counter. Keeping rewards tied to learning inside YIP is the consistent choice. *(This is reasoning from the proposal's own framing, not an external finding.)*

The research on rewards adds a caution that applies *inside* YIP too. A meta-analysis of 128 experiments found that engagement-contingent, completion-contingent and performance-contingent tangible rewards undermined later free-choice intrinsic motivation (effect sizes of roughly -0.40, -0.36 and -0.28), while unexpected rewards and rewards not tied to the task did not show this effect ([Deci, Koestner and Ryan, 1999](https://pure.ewha.ac.kr/en/publications/a-meta-analytic-review-of-experiments-examining-the-effects-of-ex/); [follow-up, 2001](https://www.selfdeterminationtheory.org/SDT/documents/2001_DeciKoestnerRyan.pdf)). The authors report the undermining was especially strong for school-aged children. The evidence is mixed on self-reported enjoyment and is debated, so treat it as a design caution, not a law. *(Medium.)*

**Design consequence:** use points, levels and certificates as *informational feedback on progress*; keep cash-like prizes as occasional capstones rather than a per-activity payment; avoid making every learning step a transaction. Otherwise YIP risks producing prize-chasers rather than lasting financial literacy.

### 5.6 Trust in a market full of giveaway scams

A programme that targets young people drawn to quick money will be judged against the very schemes it opposes. Prize mechanics that run on a verifiable YIP domain, with published rules, free entry and a transparent draw, look different from "comment and tag three friends to win" posts. *(Low-medium: my inference; worth testing in user interviews.)*

## 6. Where the model can fail, and how to mitigate

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| **Link-out leakage** | Every extra step (post, click, landing page, form) loses people; paid and organic social often send users through in-app browsers | Content-first landing page that loads fast on weak connections; registration in under a minute; test phone-number or email sign-up; measure drop-off at each step |
| **Cold start with no reason to return** | A site without push or messaging cannot bring people back | Offer opt-in WhatsApp community/broadcast, email or SMS, and web push through a progressive web app; verify WhatsApp's business-messaging opt-in rules before relying on them |
| **Reduced organic reach for links** | It is widely reported that platforms favour native content over external links | *Hypothesis, not verified here.* Test it: publish value natively on social (short lessons, stories), and put the link in the profile, pinned comment or reply, rather than in every post |
| **Male-skewed acquisition** | Platform audiences skew male, conflicting with the inclusiveness value | Track gender mix; recruit through schools, women-focused partners and WhatsApp communities |
| **Reaching 13-17 year-olds** | Ad targeting is restricted and consent rules are stricter | Decide the age policy first; consider schools, parents and partners as the channel |
| **Rewards displace learning** | Section 5.5 | Informational points; capstone prizes; monitor completion quality, not only volume |
| **Prize classification** | Skill competitions, free draws and promotions may be regulated differently | Written Nigerian legal review of each track before launch; keep entry free and separate from any paid membership |
| **Paid membership next to prizes** | If paying members get better prize odds, a draw can start to look like a lottery or the type of scheme YIP opposes | Make prize entry free of any payment; avoid any membership tier that changes prize odds, subject to counsel |
| **Platform-policy drift** | Rules change | Re-check policy pages before every campaign; keep the reward logic platform-independent |

## 7. The under-18 question (decide this before building the funnel)

**What the documents say:** the build specification targets 18-30; the proposal targets 16-25; the website prompt and tags use 13-25; the thesis uses the national youth definition of 18-29 and notes the African Youth Charter's 15-35. These cannot all be true at once.

**What the law appears to say** (from law-firm commentary; confirm with counsel): the NDPA 2023 defines a child, by reference to the Child's Rights Act, as anyone under 18; it requires controllers to apply mechanisms to verify age and consent; parental or guardian consent is generally required; and it empowers the NDPC to issue rules for children aged 13 and over who request online services directly ([ALN Nigeria](https://aln.africa/insight/privacy-please-digital-age-of-consent-for-children-series-6/); [DLA Piper](https://www.dlapiperdataprotection.com/?c=NG&t=law)). The first internal note says it could not determine the age threshold; this commentary suggests the answer is 18 for consent purposes, which makes the 13-17 band materially more expensive to serve. *(Medium: secondary sources.)*

**What the platforms do:** since February 2023 Meta limits ad targeting for under-18s to age and location, and Meta stated that its advertising standards prohibit ads about restricted topics such as financial products to under-18s ([Meta announcement](https://about.fb.com/news/2023/01/age-appropriate-ads-for-teens/); [Mediaweek report](https://www.mediaweek.com.au/meta-restricts-advertisers-access-to-teenagers-data-on-its-platforms)). Google blocked ad targeting for under-18s from 2021 ([Search Engine Land](https://searchengineland.com/meta-introduces-new-ad-targeting-limits-for-teens-391259)). TikTok's own advertising tools report audiences for 18+ only (DataReportal). YIP's financial-literacy and investing messaging could be reviewed under restricted financial-content rules even though YIP is educational; test creatives early. *(Medium; the financial-content point is an inference to test.)*

**Recommendation:** define two tracks. **Core (18-25 or 18-30):** social-led acquisition, own-site registration, full rewards. **Under-18 (if served at all):** no paid social, parent or guardian consent flow, school and partner-led entry, no cash prizes, and a data-protection impact assessment before any real data is collected.

## 8. Recommended operating model

### 8.1 Channel roles

| Channel | Role | What to do | What not to do |
| --- | --- | --- | --- |
| **TikTok** | Discovery at scale | Short, useful financial-literacy clips; link to the site from the profile | Do not reward likes, follows, gifts or comments |
| **YouTube** | Long-form credibility and event streams | Host free educational videos; embed on YIP pages; do not make a YouTube view a condition of anything | Do not advertise prizes for watching |
| **WhatsApp** | Community and re-engagement (the bridge) | Opt-in community or broadcast for event reminders and quiz deadlines | Do not add people without consent |
| **Instagram / Facebook** | Credibility, parents and partners, local community groups | Stories, success profiles, event announcements | No giveaways for engagement; no inaccurate tagging |
| **X / LinkedIn** | Partners, funders, employers, press | Impact updates, partnership announcements | Not a participant-reward channel |

The common rule: **social posts explain and invite; the YIP site registers, scores and rewards.**

### 8.2 Reward architecture (all native to YIP)

1. **Progress layer (informational):** points, levels, badges and certificates tied to verified learning activities. Show "120 of 200 points to the next level" and the reason for each award.
2. **Recognition layer:** pseudonymous leaderboards and success stories, shown with consent.
3. **Skill prize:** quiz-ranked, with published scoring and a skill-based tie rule, as in the first internal note.
4. **Random incentive:** a separate, free draw from a frozen entry list, subject to legal review.
5. **Optional referral reward:** points when an invited friend *completes a first learning activity on YIP* (not when they click or follow). Cap it, check for fraud, and exclude minors until counsel advises. Evaluate only after the core model works.

Keep the ledger append-only with idempotency and reversals, exactly as the second internal note recommends.

### 8.3 Measurement and attribution

- Tag every outbound link with campaign parameters (source, medium, campaign) and store them against the registration record on YIP's server, so attribution does not depend on a social platform's pixel. For under-18s, avoid third-party ad pixels until counsel has reviewed them.
- Funnel to track: link click, landing view, registration started, registration completed, first learning activity completed, return within 7 and 30 days, reward claimed.
- Report by channel, gender, age band and device type. Define denominators in writing (for example, first-activity completion rate = completions divided by registrations in a stated window).
- Do not set conversion or cost targets yet; there is no baseline. Set them after two weeks of pilot data.

### 8.4 Web, PWA and app

Start with a responsive site delivered as a **progressive web app** (installable, light, able to send web push). Defer native apps until retention justifies the cost and the Apple and Google disclosure work described in the second internal note.

## 9. Evidence-quality issues in the project documents

These matter because stakeholders and funders will read the proposal and deck.

1. **Statistic wording drifts from its source.** The proposal and deck say over 75% of Nigerian youths spend 3 to 10 hours a day on social media, and the deck says 75%+ are active *daily*. The cited Lagos study, as the same documents describe it, found 75% active on social networking sites with *nearly half* spending 181 to 600 minutes daily. Those are different claims, and the study is a single-city sample. I could not retrieve the original study for this review; please check the wording against it.
2. **Several citations are unverified.** The proposal's references \[4\] and \[5\] (Junior Achievement Nigeria 2026; UNODC Bayelsa) point to home pages, not specific reports, and the source document ends with a note that Copilot may make mistakes. Confirm the 19,000-student figure and the Bayelsa findings against primary reports before presenting them as evidence.
3. **The thesis is weak support for statistics.** It uses purposive sampling of 100 students at two universities, reports respondents aged up to 42 (although the stated sample is undergraduates), and contains internal inconsistencies (for example, the gender text cites 62% and 38% while the table shows 64% and 36%, and the tables refer to N=200 against a sample of 100). Use it for context and the national youth definition, not for numbers.
4. **Homepage copy claims scale that does not exist yet.** "Join thousands of youths already transforming their future" should not appear on a demo or pilot site. This is also a trust issue under advertising and consumer rules.
5. **Registration messaging conflicts.** The homepage layout promises free sign-up and the build spec requires recurring payments. Decide what is free, what is paid, and make sure no prize entry depends on payment.
6. **The NDPA link differs between the two internal notes** (two different NDPC-hosted PDF paths). Verify both resolve, and add the GAID 2025.

## 10. Pilot plan and decision criteria

Run an eight-week pilot with real constraints, using compliant variants only (testing engagement-for-reward would breach the platform rules above).

| Cell | Hypothesis |
| --- | --- |
| A. Social post leads straight to registration | Highest intent, highest drop-off |
| B. Social post leads to a free lesson, registration after the first value moment | Better completion and quality, slower sign-ups |
| C. Social post invites to a WhatsApp community, which links to the site | Better retention and gender balance, slower acquisition |

**Success is judged on:** cost and time per *registered learner who completes a first activity*, seven- and thirty-day return, gender and age mix, quiz completion, support complaints, and reward integrity (duplicates, reversals, disputes). Fix the thresholds after the first two weeks of baseline. Adopt the cell that wins on first-activity completion and return, not on clicks.

## 11. Decisions YIP needs to make

1. Which age range does YIP serve, and is under-18 in scope for the first release?
2. Is the recurring membership independent of prize eligibility? (Recommended: yes.)
3. Which opt-in channel is the bridge: WhatsApp, email, SMS, web push, or a combination?
4. Who confirms, in writing, the legal classification of the skill prize and the free draw, and the status of the FCCPC regulations?
5. Who owns policy re-checks before each campaign?
6. What is the minimum evidence (first-activity completion, return rate) that justifies investing in a native app?

## 12. Sources

**Internal:** YIP time-bound event, quiz and prize research note (27 Oct 2026); YIP user engagement tracking and rewards note (13 Oct 2026); YIP proposal, pitch deck, build specification, MVP timeline, website prompt; Abdulmalik, M.A., MSc thesis, Lead City University (2024).

**External (accessed 27 Oct 2026):**

- [DataReportal: Digital 2026, Nigeria](https://datareportal.com/reports/digital-2026-nigeria)
- [Statista: leading social media platforms in Nigeria](https://www.statista.com/statistics/1176101/leading-social-media-platforms-nigeria/)
- [BusinessDay: data usage and tariff data](https://stg18326.businessday.ng/?p=995574) and [AllAfrica: rising data costs](https://allafrica.com/stories/202502210086.html)
- [Internet Society Pulse: Nigeria Twitter ban](https://pulse.internetsociety.org/en/shutdowns/nigeria-coercive-twitter-ban/)
- [DLA Piper: Data protection in Nigeria](https://www.dlapiperdataprotection.com/?c=NG&t=law)
- [ALN Nigeria: digital age of consent for children](https://aln.africa/insight/privacy-please-digital-age-of-consent-for-children-series-6/)
- [Meta: age-appropriate ads for teens](https://about.fb.com/news/2023/01/age-appropriate-ads-for-teens/) and [Mediaweek coverage](https://www.mediaweek.com.au/meta-restricts-advertisers-access-to-teenagers-data-on-its-platforms)
- [Search Engine Land: Meta and Google teen ad limits](https://searchengineland.com/meta-introduces-new-ad-targeting-limits-for-teens-391259)
- [Deci, Koestner and Ryan (1999), meta-analysis record](https://pure.ewha.ac.kr/en/publications/a-meta-analytic-review-of-experiments-examining-the-effects-of-ex/) and [Deci, Koestner and Ryan (2001)](https://www.selfdeterminationtheory.org/SDT/documents/2001_DeciKoestnerRyan.pdf)

*Limitations: platform reach figures are advertiser estimates; legal points come from secondary commentary and need counsel; conversion and cost assumptions are untested until piloted.*
