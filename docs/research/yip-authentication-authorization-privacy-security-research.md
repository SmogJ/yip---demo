# YIP Authentication, Authorization, Privacy, and Security Research

**Status:** Research synthesis and proposed baseline; not approved legal advice or a final security specification
**Prepared:** 30 November 2026
**Scope:** Participant and administrator account protection, privacy, security operations, and future native-app implications

## 1. Executive conclusion

The current YIP repository is a static front-end demo. It has no production authentication, authorization, database, account lifecycle, or trustworthy payment handling. The existing registration and contact forms must remain clearly demo-only until a trusted backend and privacy/compliance controls are implemented.

For the future product:

- Authentication establishes the identity of the caller.
- Authorization decides whether that identity may perform an action or access a resource.
- The server, database, and external providers remain the trust boundary. The browser cannot be trusted to enforce roles, ages, eligibility, deadlines, scores, points, prices, or membership.
- Participant accounts and administrator accounts should use separate flows, roles, sessions, recovery procedures, and monitoring.
- Data collection should be purpose-limited, private by default, and accompanied by usable access, correction, export, deletion, objection, and retention procedures.
- Nigerian legal requirements and the precise impact of NDPA 2023 and the GAID require review of the official texts by Nigerian counsel. This note does not infer a child-consent threshold or a specific minor-processing rule.

This research follows the existing [YIP requirements and architecture](yip-website-application-requirements-and-architecture.md), which recommends a responsive web/PWA and modular monolith first rather than prematurely adopting microservices or native apps.

## 2. Threat model and trust boundaries

### Protected users and assets

- Participant identity, verified contact details, profile data, registrations, quiz attempts, scores, points, prize claims, support records, and membership/payment status.
- Staff identities, role assignments, administrative sessions, participant exports, event and quiz configuration, awards, refunds, and audit records.
- Payment references and transaction state. YIP should not store card numbers or other payment credentials.
- Secrets, database credentials, signing keys, recovery tokens, session records, backups, and infrastructure configuration.

### Principal threats

- Account takeover through password reuse, phishing, credential stuffing, stolen sessions, or weak recovery.
- Horizontal privilege escalation, in which one participant reads or changes another participant's records.
- Vertical privilege escalation, in which a participant reaches administrator functionality or a support user exceeds assigned permissions.
- Manipulation of browser-submitted identifiers, roles, prices, eligibility flags, deadlines, quiz answers, score totals, or point balances.
- Replay or duplicate fulfillment of Paystack callbacks and repeated quiz, award, or registration submissions.
- Excessive collection or public exposure of participant data, especially data about vulnerable or underage users.
- Social engineering against support and administrator recovery workflows.
- Insider misuse, excessive exports, undeclared retention, or tampering with audit records.
- Loss or compromise of vendor secrets and signing keys.

### Trust boundary rule

The browser is an untrusted presentation and input layer. Every protected request must derive identity and permissions on the server and re-check the current resource state. The server should validate event state, quiz version, event deadline, account ownership, membership state, payment verification, and prize eligibility. A hidden form field or disabled button is not an authorization control.

## 3. Participant authentication

### Account and sign-in baseline

- Prefer email or an approved federated identity for account login, plus email verification before the address is used for account recovery or official notices.
- Use cryptographically secure framework-provided password storage and authentication. New systems should prefer maintained implementations that support Argon2id or another documented, tuned modern password hash.
- Apply length and blocklist checks without composition rules or forced periodic password changes. Permit paste and a reasonable maximum length. Follow framework and OWASP guidance for password and Unicode handling.
- Use generic errors for login, registration, and recovery flows. Do not reveal whether an account exists, and avoid timing differences that enable account enumeration.
- Apply account-, IP-, and device-aware rate limits while avoiding permanent account lockout or abuse of lockout as denial of service.
- Offer passkeys or WebAuthn for phishing-resistant sign-in where feasible. TOTP is a useful second factor. SMS should not be the preferred factor for PII or financial risk; if used temporarily, document the residual risk and migration plan.
- Offer optional MFA for participants and require it for privileged accounts.

OWASP recommends phishing-resistant MFA for high-value accounts and warns that SMS/voice are restricted authenticators in some high-assurance contexts. [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [OWASP Multifactor Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html), and [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) provide implementation guidance.

### Account recovery

- Use a short-lived, single-use recovery link or code sent to the verified account channel.
- Never use security questions as an authenticator or recovery answer.
- A recovery action should invalidate sessions and require MFA or another approved factor for high-risk changes.
- Notify the account owner through an out-of-band channel when email, password, recovery, or MFA factors change.
- Support staff should not be able to reveal or silently reset credentials based only on a name or claimed identity. Recovery through support requires documented identity verification and should be logged.
- Provide multiple enrolled factors or recovery codes where practical so that losing one factor does not guarantee account takeover or permanent lockout.

### Session baseline

Use HTTPS for the complete session, not only login. For cookie sessions:

- Use `Secure`, `HttpOnly`, and an explicit `SameSite` policy. Prefer `__Host-` prefixes where the deployment does not share subdomains.
- Store authoritative session state server-side where practical.
- Rotate the session identifier after login and privilege changes.
- Implement server-side idle and absolute expiry. Browser close is not a reliable logout mechanism.
- Flush/invalidate sessions on logout and allow users to review and terminate active sessions.
- Require reauthentication for password or email changes, MFA changes, payment details, prize claims, and account deletion.
- Do not store session or refresh tokens in `localStorage` or `sessionStorage`.
- Use HSTS and appropriate cache-control rules for sensitive responses.

OWASP's [Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and Django's [session and security documentation](https://docs.djangoproject.com/en/6.0/topics/http/sessions/) support these controls. Django 6.0 is one possible implementation example, not an architecture decision.

## 4. Participant authorization

### Default design

The participant authorization model should be private-by-default and deny-by-default.

Examples:

- A participant may read and update only their own profile, subject to field rules.
- A participant may retrieve only their own registrations, attempts, submissions, results, points ledger entries, payment state, and support cases.
- A participant may submit a quiz only if the server confirms registration eligibility, attempt limits, quiz state, and published deadline.
- A participant may claim a prize only if server-side eligibility and identity/prize rules are satisfied.
- Public profiles and leaderboards should not expose private names or detailed participation unless YIP documents and approves the feature.

### Object-level checks

Every detail or update request must check the relationship between the authenticated subject and the target object. Do not rely on unpredictable IDs as a substitute for authorization. List endpoints must filter records at query time and detail endpoints must check the retrieved object.

For API implementations, framework permission classes or middleware should be supplemented by object-level checks and filtered querysets. The Django REST Framework documentation distinguishes view-level authentication and permissions from object-level checks and explicitly warns that list views require separate queryset filtering. [DRF permissions](https://www.django-rest-framework.org/api-guide/permissions/) provides the implementation pattern.

OWASP's [Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) recommends least privilege, deny-by-default behavior, authorization checks on every request, and automated authorization regression tests.

## 5. Administrator authentication and administration

### Separate account model

- Give administrators dedicated staff identities, not shared accounts or participant accounts.
- Do not expose admin login to the public participant surface where a separate staff domain or connection is practical.
- Require MFA for every administrative session and for sensitive account recovery.
- Use phishing-resistant WebAuthn/passkeys or TOTP instead of SMS/voice for privileged accounts.
- End or reauthenticate sessions after role changes, device loss, password reset, or suspected compromise.
- Keep privileged sessions shorter and more strictly monitored than ordinary sessions.

### Recommended role model

Start with narrow roles rather than broad administrator and superuser labels:

| Role | Permitted examples | Typical restrictions |
| --- | --- | --- |
| Participant | Own account, approved events, own submissions/results, own payments/support | No participant record search, no role or content administration |
| Content administrator | Create and publish approved content within assigned programs | No quiz answer keys, awards, refunds, or user-role changes |
| Event administrator | Manage event lifecycle, registration windows, approved quiz/event rules | No general participant exports or payment settlement |
| Support administrator | View limited participant/support context and resolve approved cases | No password reset without verified recovery, role change, awards, or exports beyond purpose |
| Finance administrator | Review payments, reconcile refunds, manage approved entitlements | No quiz key changes or broad content publication |
| Prize administrator | Manage a defined prize campaign and frozen eligible-entry snapshot | No unrelated participant data or role administration |
| System operator | Deploy, monitor, rotate secrets, and manage backups | No routine business-record administration without a separate application role |

Roles should be stored and checked by the server. If using framework `is_staff` or `is_superuser` fields, treat them as coarse indicators and use explicit, reviewable permissions for business actions.

### Sensitive administrator actions

Require approval or extra confirmation for:

- Changing roles or MFA recovery controls.
- Replacing quiz versions, answer keys, deadlines, or result records.
- Adjusting points or memberships.
- Publishing or revoking prize results.
- Performing refunds or creating entitlements.
- Exporting participant lists or support histories.
- Enabling impersonation or break-glass access.

Prefer support views or scoped data exports over broad impersonation. If impersonation is necessary, require a reason, elevate authentication, and record start/end time and all resulting actions.

## 6. CSRF, injection, and browser security

### CSRF

All state-changing browser requests should use the framework's CSRF protection or an equivalent well-maintained implementation. Do not use GET for mutations. Use `SameSite` as defense in depth, not a substitute for CSRF controls.

- Prefer server-generated synchronizer tokens for session-based browser applications.
- Use signed double-submit cookies only when a framework-backed stateful token is not feasible and bind the token to the authenticated session.
- Validate Origin/Referer and Fetch Metadata where feasible, as additional signals.
- Explicitly exempt and independently secure payment webhooks, because they are server-to-server callbacks rather than browser actions.
- Test AJAX and same-origin navigation flows for client-side CSRF, open redirect, and manipulated URL fragments.

OWASP's [CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) and Django's [CSRF documentation](https://docs.djangoproject.com/en/6.0/howto/csrf/) cover framework-neutral and Django-specific implementation details.

### Other browser security controls

- Sanitize all input and encode all output according to context.
- Use parameterized database queries and avoid raw SQL with user-controlled fragments.
- Add a restrictive Content Security Policy. Avoid inline scripts and unsafe-eval unless formally justified.
- Set relevant security headers, including HSTS, frame restrictions, a restrictive referrer policy, and secure cookie settings.
- Disable directory indexing and never serve uploads or logs from public paths.
- Serve uploaded or third-party content from an isolated origin with restricted file types and MIME handling.
- Limit request and upload sizes at the application, web server, and reverse proxy.

Django and OWASP both identify XSS, SQL injection, clickjacking, host-header validation, TLS, CSP, and user-upload handling as implementation concerns. [Django Security](https://docs.djangoproject.com/en/6.0/topics/security/) provides framework-specific configuration guidance.

## 7. Privacy and data lifecycle

### Data minimization

Before collection, define the purpose, data owner, lawful/approved basis, access role, retention period, deletion process, and processor for every field or record.

Prefer:

- Username/display name instead of legal name until required.
- Age band or approved age-handling flow instead of full birth date unless a defined purpose needs it.
- Separate aliases for public leaderboards or activity.
- Restricted payment references instead of card or bank credentials.
- No marketing analytics until a clear, purposeful consent/opt-out design is implemented.

W3C's [Privacy Principles](https://www.w3.org/TR/privacy-principles/) recommend purpose limitation, data minimization, visible and accessible rights, and extra protection for vulnerable people. These are design principles, not a substitute for Nigerian legal advice.

### Participant rights

Provide usable flows for:

- Access and export of personal data.
- Correction of inaccurate profile information.
- Deletion or account closure.
- Objecting to optional processing and withdrawing optional consent.
- Reviewing privacy and notification preferences.
- Restricting or challenging automated decisions that materially affect a person, if and when YIP introduces them.

Do not make essential service access conditional on optional tracking or marketing consent.

Account deletion should remove associated account and personal data that YIP is not authorized or required to retain. Clearly disclose any reviewed exceptions, the type of retained record, and the retention duration. Apple and Google require account deletion paths for apps that support account creation; this does not itself change the current static site's status.

### Nigerian legal review

The official NDPC [resources page](https://ndpc.gov.ng/resources/) identifies the Nigeria Data Protection Act 2023 and links to NDPC compliance resources. NDPC's own summary identifies data-subject rights, including access and correction-related topics, but exact applicability, exceptions, deadlines, and breach reporting requirements should be checked against the current official Act and GAID.

The official GAID PDF is available at [NDPC/GAID 2025](https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf), but the PDF text could not be extracted as machine-readable text for this research. It was also not possible to verify the exact child-consent, guardian-consent, child age threshold, or specific GAID child-processing provisions here.

Before production launch, Nigerian counsel should confirm:

- YIP's controller/processor role and any NDPC registration, DPO, annual audit, or impact-assessment duties.
- The approved launch age range and whether minors or vulnerable participants are included.
- Any guardian, parental, or representative consent requirements and the point at which consent must be obtained and recorded.
- Lawful bases and notices for each purpose, including account operation, events, quizzes, prizes, payments, support, security, analytics, and marketing.
- Cross-border transfer restrictions and processor obligations.
- Retention and deletion requirements, including audit, payment, prize, and dispute records.
- Breach classification, assessment, notification triggers, and deadlines.
- Prize and competition requirements where a campaign is offered.

## 8. Data inventory and retention model

Maintain a record of processing that includes:

| Record | Example purpose | Example access | Retention decision |
| --- | --- | --- | --- |
| User account and verified contact | Identity, login, recovery, notices | Self; narrow support; system administration | Reviewed purpose and dispute/takedown needs |
| Consent and notice receipts | Demonstrate notice/choice/version | Privacy and support roles | Retain while required for audit/legal purpose |
| Event registration | Eligibility and attendance | Participant; event/support roles | Campaign and safeguarding/legal period |
| Quiz attempt/submission | Assessment, scoring, dispute | Participant; quiz/program roles | Rules version and challenge period |
| Points ledger | Earned/reversed reward history | Participant; reward/support roles | Product policy plus reviewed legal period |
| Prize campaign snapshot | Winner eligibility and audit | Prize/finance roles | Campaign result, dispute, and tax/legal period |
| Payment/entitlement records | Reconciliation and membership | Participant; finance/support roles | Payment/legal/accounting period |
| Webhook receipts | Payment verification and reconciliation | System/finance roles | Retry and dispute reconciliation period |
| Admin audit events | Accountability and incident investigation | Security/audit roles | Reviewed security period |
| Support cases | Service and dispute resolution | Support and authorized management | Support/legal period |
| Analytics events | Approved service improvement | Limited product/privacy roles | Short and purpose-specific |

Retain backups containing personal data according to a documented backup window and deletion procedure. A deletion request should not leave personal data in application views or exports, but may permit minimal, appropriately protected legal/security records where counsel approves.

## 9. Payment security and entitlements

YIP should initialize and verify Paystack transactions on the server:

1. Create the transaction only after the server validates the account, plan, amount, currency, and purpose.
2. Keep secret keys server-side and never expose them in HTML or JavaScript.
3. Use the returned transaction reference and verify it against Paystack's server API.
4. Before granting membership or another entitlement, confirm transaction success and match the expected reference, amount, and currency.
5. Do not treat a browser redirect or client callback as proof of payment.
6. Reconcile pending, failed, reversed, refunded, or duplicated outcomes before changing entitlements.

### Webhooks

Paystack's current documentation supports raw-body signature verification. A legacy `x-paystack-signature` is an HMAC-SHA512 of the raw body with the secret key. New webhook signing uses `Paystack-Signature` with a timestamp and one or more `v1` signatures; the timestamp window is 300 seconds and any matching active signature should be accepted. Raw body parsing must occur before JSON parsing or reserialization.

The handler should:

- Reject missing or invalid signatures with a generic `401`.
- Limit public retries and process events asynchronously after a prompt `200` acknowledgement.
- Persist event IDs and processing state, and ignore repeated/resend deliveries.
- Make database writes and entitlement changes idempotent.
- Verify current payment state with Paystack when events are stale or ambiguous.
- Retain only event identifiers and reconciliation fields in logs.
- Keep signing secrets in a secret manager and rotate/revoke immediately after compromise.
- Do not log full request bodies, authorization headers, signature values, or card data.

Paystack documents retries and redeliveries and verifies that resending is not idempotent, so the YIP handler must durably deduplicate. The official sources are [Paystack Verify Payments](https://paystack.com/docs/payments/verify-payments/) and [Paystack Webhooks](https://paystack.com/docs/payments/webhooks/). OWASP's [Webhook Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Webhook_Security_Cheat_Sheet.html) and [payment gateway integration guide](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) provide the broader threat model.

## 10. Administrative auditing and logging

Log security and administration events as structured, append-only records where practical:

- Authentication success/failure, account lockout, recovery, MFA setup/change, and session termination.
- Authorization denial, especially repeated cross-account or vertical escalation attempts.
- Admin role changes and elevated-session activation.
- Event, quiz, points, prize, membership, and payment-state changes.
- Participant search and data exports.
- Webhook signature failures, replay/deduplication, refund, and reconciliation results.
- Secret rotation, deployment, backup, restore, and configuration changes.

Each security log entry should include a timestamp, service, event type, authenticated user or system identity, target record/type, request correlation ID, source address where approved, action, result, and reason code. Do not log passwords, OTPs, session IDs, recovery links, secret keys, signature headers, full request bodies, or unnecessary PII.

Use separate permissions and storage for operational logs and business audit records. Protect logs from modification and deletion, synchronize clocks, monitor for logging outages, restrict log reads, and set reviewed retention. OWASP's [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) recommends consistent structured events and explicitly warns against logging secrets and sensitive personal data.

## 11. Incident and recovery operations

YIP should maintain and test:

- A named incident owner and support/escalation path.
- Account and session revocation procedures.
- Secret, signing-key, and webhook-secret rotation procedures.
- Database and service credential rotation.
- Role and permission emergency procedures.
- Backup integrity checks and restore drills.
- Breach impact analysis, affected-record identification, and counsel/regulatory notification assessment.
- Participant communication templates that minimize unnecessary PII.
- Post-incident review and corrective-action tracking.

For an active account takeover:

1. Freeze or revoke the affected session and recovery actions.
2. Require reauthentication and MFA before restoring access.
3. Review login, role, recovery, payment, award, and data-export history.
4. Notify the participant through a verified channel.
5. Preserve relevant audit records within approved retention controls.
6. Assess whether the incident was isolated or indicates broader credential, vendor, or application compromise.

NDPC breach obligations and notification timing must be confirmed with Nigerian counsel against the Act and GAID; this note does not assume a fixed reporting deadline or threshold.

## 12. Accessibility and account usability

Participant and administrator account flows should meet WCAG 2.2 AA as part of a complete process.

Important checks include:

- Standard, labeled form fields and input purpose markup.
- Keyboard operation and visible, unobscured focus.
- Text alternatives and status announcements for sign-in, recovery, deletion, and payment actions.
- No CAPTCHA-only cognitive authentication. WCAG 2.2's Accessible Authentication success criteria require an alternative or assistance for cognitive function tests.
- Confirmation and correction opportunities for financial or test submissions.
- Clear and accessible session timeout warnings; preserve data or allow reauthentication without loss where practicable.
- Password manager support and paste compatibility.
- No successful action confirmation that relies only on color or motion.

The W3C [WCAG 2.2](https://www.w3.org/TR/WCAG22/) recommendation includes privacy and security considerations for timeouts and accessible authentication. Security controls must not intentionally introduce a cognitive barrier for disabled users.

## 13. Security testing and acceptance gates

Automated and manual tests should cover:

### Authentication

- Invalid or missing credentials return the same generic response.
- Password, OTP, MFA, and recovery secrets are neither returned nor logged.
- Rate limits block automated login and recovery abuse without enabling lockout denial of service.
- Login rotates sessions and invalidates prior sessions according to policy.
- Logout invalidates the server-side session.
- MFA factor changes require reauthentication and notify the account owner.

### Authorization

- Anonymous users cannot reach protected endpoints or static resources.
- Participant A cannot retrieve or mutate participant B's objects.
- List, detail, create, update, and delete actions enforce permissions.
- Guessed IDs, stale roles, direct API calls, and manipulated hidden fields cannot elevate access.
- Support, event, prize, finance, and system roles cannot exceed the permission matrix.
- Sensitive exports and admin impersonation produce audit records.

### Browser and server security

- CSRF protection blocks forged unsafe-method requests.
- State changes require server-side authorization and do not occur via GET.
- SQL, template, HTML, URL, and file-upload injection tests fail safely.
- Security headers and CSP behave as configured.
- Upload size/type/MIME controls work for direct and proxied traffic.

### Payments and events

- Browser callbacks, altered amounts, altered currencies, and unverified references cannot grant value.
- Invalid, stale, or replayed webhooks are rejected or safely deduplicated.
- Duplicate registration, quiz submission, award, webhook, and refund requests do not duplicate effects.
- Quiz and reward deadlines are enforced from server timestamps, not browser clocks.
- Reconciliation catches missing, out-of-order, reversed, or refunded payments.

### Privacy and operations

- Data export and deletion cover application records and approved backups/vendors.
- Optional consent can be withdrawn without loss of essential functionality.
- Secret and backup access are least-privilege and audited.
- Restore, incident, and key-rotation drills complete successfully.
- Retention jobs delete or anonymize records only after approved review periods.

OWASP ASVS 5.0.0 is a useful optional verification baseline, published 30 May 2025. It should be selected and scoped with YIP's actual implementation and risk profile rather than treated as an automatic compliance certification. [OWASP ASVS](https://asvs.owasp.org/).

## 14. Framework-neutral implementation checklist

Before storing real participant data:

- [ ] Chosen framework and authentication library are maintained and documented.
- [ ] Public routes and private routes have an explicit permission matrix.
- [ ] Participant object ownership is checked on every detail and list query.
- [ ] Admin roles are separated and narrow; privileged MFA is mandatory.
- [ ] Server-side session expiry, rotation, logout, and reauthentication are implemented.
- [ ] CSRF, CSP, secure cookies, HSTS, and output encoding are configured.
- [ ] Password recovery and MFA recovery cannot bypass MFA and are logged/monitored.
- [ ] A privacy notice, rights request flow, and retention/deletion schedule are approved.
- [ ] A data inventory identifies processors, purposes, access roles, and transfers.
- [ ] Nigerian counsel has reviewed the target age model and NDPA/GAID obligations.
- [ ] Paystack initialization, verification, webhook verification, deduplication, and reconciliation are implemented.
- [ ] No payment card data or Paystack secret key is stored in YIP application data.
- [ ] Audit logging excludes secrets and unnecessary PII and has protected storage.
- [ ] Incident, secret rotation, restore, and account-takeover runbooks are tested.
- [ ] Authorization, replay, duplicate, and privacy deletion tests are automated.
- [ ] App-store and native payment implications are assessed before building an account-based app.

## 15. Future native-app implications

A future Apple or Google app can have stronger account-deletion and privacy requirements than the current static site.

### Apple

Apple's App Review Guidelines require:

- Appropriate security and data handling, including secure transmission.
- An easily accessible privacy policy and account data retention/deletion disclosure.
- In-app initiation of account deletion for apps that support account creation.
- Moderation, reporting, blocking, and published contact methods for user-generated content.
- Compliance with In-App Purchase rules for digital content or features unlocked by payment, subject to exceptions.
- Age-appropriate data and advertising practices, and caution about minors.

The current Apple sources are [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) and [offering account deletion](https://developer.apple.com/support/offering-account-deletion-in-your-app/).

### Google Play

Google Play requires apps that enable account creation to provide:

- An in-app account deletion path and an external web deletion resource.
- A clear account/data deletion workflow, not just freezing or deactivation.
- Accurate privacy-policy and Data safety disclosures, including SDK and third-party data handling.
- Clear data retention/deletion explanations for any permitted exceptions.
- Affirmative consent and prominent disclosure where sensitive data collection may exceed normal user expectations.

The current Google sources are [User Data policy](https://support.google.com/googleplay/android-developer/answer/13316080?hl=en) and [account deletion requirements](https://support.google.com/googleplay/android-developer/answer/13327111?hl=en).

These are future-distribution requirements and should not be mistaken for controls that already exist in the static YIP demo.

## 16. Primary sources

### Security and authorization

- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP Multifactor Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html)
- [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [OWASP Webhook Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Webhook_Security_Cheat_Sheet.html)
- [OWASP Third-Party Payment Gateway Integration Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html)
- [OWASP Application Security Verification Standard](https://asvs.owasp.org/)

### Privacy and accessibility

- [W3C Privacy Principles](https://www.w3.org/TR/privacy-principles/)
- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/)
- [NDPC official resources](https://ndpc.gov.ng/resources/)
- [Nigeria Data Protection Act 2023 official resource](https://ndpc.gov.ng/wp-content/uploads/2025/01/NDPA-2023.pdf)
- [General Application and Implementation Directive PDF](https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf)
- [NDPC 2026 duty-of-care update](https://ndpc.gov.ng/wacc-2026-ndpc-reaffirms-duty-of-care-for-data-controllers-outlines-next-steps-for-digital-trust/)

### Framework, payment, and platform sources

- [Django authentication](https://docs.djangoproject.com/en/6.0/topics/auth/)
- [Django session framework](https://docs.djangoproject.com/en/6.0/topics/http/sessions/)
- [Django CSRF protection](https://docs.djangoproject.com/en/6.0/howto/csrf/)
- [Django security overview](https://docs.djangoproject.com/en/6.0/topics/security/)
- [Django REST Framework authentication](https://www.django-rest-framework.org/api-guide/authentication/)
- [Django REST Framework permissions](https://www.django-rest-framework.org/api-guide/permissions/)
- [Django REST Framework testing](https://www.django-rest-framework.org/api-guide/testing/)
- [Paystack Verify Payments](https://paystack.com/docs/payments/verify-payments/)
- [Paystack Webhooks](https://paystack.com/docs/payments/webhooks/)
- [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Apple account deletion guidance](https://developer.apple.com/support/offering-account-deletion-in-your-app/)
- [Google Play User Data policy](https://support.google.com/googleplay/android-developer/answer/13316080?hl=en)
- [Google Play account deletion requirements](https://support.google.com/googleplay/android-developer/answer/13327111?hl=en)

*This note is engineering and privacy research, not legal advice, an approved architecture decision, or evidence of production compliance. Recheck official legal texts and platform policies before collecting real participant data or handling live payments.*
