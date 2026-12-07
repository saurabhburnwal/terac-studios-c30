# Terac / CLAIMED — product design audit

**Purpose:** Design direction for refining the existing product prototype, not a replacement design. The visual concepts are illustrative recreations of the earlier review, not screenshots of the live site. Example names, amounts, match percentages and achievements are illustrative; do not introduce them as real data. The earlier review was limited to page content and structure, not a live interaction or usability test. Verify the current implementation before acting.

## Overall direction

CLAIMED should feel like a professional identity and membership experience rather than another paid research marketplace. Preserve Terac's existing editorial streetwear-inspired typography, cobalt/cream palette, artwork and character. The expert passport should have a purpose beyond onboarding decoration. Avoid generic SaaS cards, excessive gamification, unnecessary gradients and interactions that obscure important information.

## 01 — Claim your expert profile
Reference: `01-onboarding.png`

- Make the claiming moment memorable: show the pass changing from unclaimed to personalized as the expert enters their details.
- Consider a physical stamp animation on completion; optional sound or haptics only with appropriate user controls. Keep reduced-motion support.
- Show onboarding progress, selectable expertise, years of experience, and optional specialization. Avoid needless form fields.
- Offer a downloadable expert pass if appropriate; avoid exposing private profile data.
- Acceptance: clear, usable onboarding that feels meaningful even without animation.

## 02 — Home dashboard
Reference: `02-dashboard.png`

- Avoid leading new users solely toward withdrawal; balance relevant work, professional identity and earnings. Returning users should still be able to cash out quickly.
- Give the expert pass and meaningful next milestone prominent placement, with a personalized greeting and next action.
- Surface the most relevant opportunities and explain why they match. Show the study duration, compensation and a direct action.
- Replace ambiguous status labels (e.g. “Your turn” and “Waiting”) with clear descriptions of actions required and applications under review, if those labels remain in the prototype.
- Design empty, loading, error and first-time states; use the actual product data rather than the sample values in the mockup.

## 03 — Expert passport
Reference: `03-passport.png`

- Make it a record of meaningful professional achievements, not merely a collection mechanic.
- Explore a physical passport-inspired presentation: pages, individually designed stamps, issuance dates, locked/unlocked states, transparent criteria, next milestone.
- Example milestones: identity claimed, first contribution, domain specialist, trusted voice, research veteran, global contributor, expert authority, distinguished expert. These are concepts only; adopt only those with credible criteria and compatible product semantics.
- Consider an optional page turn or stamp reveal; provide equally usable static and keyboard-accessible alternatives.
- Explore a connection to the physical Expert Kit, subject to actual campaign scope. Avoid promising merchandise or verified expertise that the product cannot provide.

## 04 — Opportunities
Reference: `04-opportunities.png`

- Explain match scores using actual evidence: relevant expertise, domain, availability. If no real scoring system exists, avoid pretending it does.
- Show compensation, estimated total earnings, expected duration, screening effort, deadline and format where known.
- Where permitted, show research organization and substantiated verification details.
- Explore saved opportunities, clear eligibility information, application tracking and explicit next steps. Do not reveal confidential screening criteria.
- Handle unavailable, expired, no-match and application-in-progress states.

## 05 — Screening
Reference: `05-screening.png`

- Consider one question per screen, a progress indicator and estimated remaining time for short screening flows.
- Support previous/next navigation, keyboard use, clear selected states, validation and saving progress where feasible.
- Explain why responses are collected, especially sensitive information, and how they are used.
- Make unsuccessful screening outcomes respectful and useful; suggest relevant alternatives without leaking confidential eligibility rules.
- Do not encourage users to game screeners.

## 06 — Ask Sophia
Reference: `06-sophia.png`

- Make Sophia a context-aware expert concierge rather than a generic chatbot.
- Suggest useful questions about relevant studies, match reasons, passport progress and payment status, grounded in actual available user data.
- Help with incomplete profiles and upcoming commitments. Clarify when data or actions are simulated or unavailable.
- Never invent study availability, payment information or answers that manipulate screening eligibility.
- Test loading, failed responses, and safe fallback states; avoid adding excessive notifications or unsolicited suggestions.

## 07 — Earnings
Reference: `07-earnings.png`

- Preserve straightforward cash-out access; prioritize clarity over animation.
- Distinguish pending, approved, available and already paid funds. Keep totals and transaction history consistent.
- Consider receipts, downloadable transaction history, processing status, and estimated arrival dates if supported.
- Use actual earnings data for charts; the sample six-week distribution is illustrative only.
- Clearly label any simulated payment flow, avoid claiming an actual transfer, and show useful confirmation/error states.

## 08 — Profile

- Develop it as a professional identity: experience, expertise, languages, preferences, participation history, notification preferences and privacy settings as appropriate.
- Only claim expertise verification where it exists. For a public shareable pass, exclude earnings and confidential study details.
- Keep editing and settings simple and accessible.

## 09 — Merchandise and campaign integration

Consider presenting the hoodie, cap, tote and physical passport as an Expert Kit. This gives the physical campaign a reason to exist inside the digital identity journey. A preview in the passport or a milestone-related concept could link the two experiences. Do not imply an actual reward program unless it is in scope. Preserve original artwork; use realistic product mockups rather than crude procedural apparel renders.

## Interaction and polish priorities

| Area | Candidate detail | Priority |
|---|---|---|
| Claim | Stamp and pass personalization | High |
| Passport | Meaningful achievements and stamp reveal | High |
| Opportunities | Explainable recommendations and status | High |
| Screener | Progress and accessible transitions | High |
| Sophia | Contextual guidance | High |
| Profile | Downloadable pass and privacy | High |
| Earnings | Clear payment state and receipts | High |
| Navigation | Subtle active indicator | Medium |
| Pass | Restrained pointer-driven holographic effect | Optional |
| Kit | Physical/digital identity connection | Optional |

Use short, restrained transitions (roughly 150–300 ms for ordinary actions); reserve longer sequences for exceptional moments. Support prefers-reduced-motion. Verify mobile/desktop layouts, keyboard focus, contrast, touch targets, form errors and back navigation. Review dead buttons, inconsistent typography, spacing, disabled controls, empty states and loading behavior. Inspect real browser screenshots and interactions rather than treating a successful build as proof of good design.

## Implementation priorities

1. Strengthen claiming and passport as the central narrative.
2. Make dashboard and opportunities actionable and transparent.
3. Improve screening and Sophia with contextual, accessible interactions.
4. Improve payment and profile clarity.
5. Connect physical campaign assets if appropriate.
6. Perform responsive and interaction QA across the entire journey.

Use the mockups as information hierarchy references only. Claude should adapt or reject ideas based on the current site, original brief, working functionality and visual language. Do not implement every idea merely because it is listed.
