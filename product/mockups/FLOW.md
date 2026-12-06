# Terac Studios · Navigation and product journey

**Recommendation.** Put one site header and footer around every track. Inside Product, add a journey cue and one next action that responds to what the expert has just done. Preserve the origin of each drill-in so the expert can return to the same study, filter, application, payment or profile setting.

- [Pass home · 1440 × 900](flow-pass-home.png)
- [Study to screener · 1440 × 900](flow-study-screener.png)
- [Site header and footer · 1440 × 900](flow-site-shell.png)
- [Application result · 390 × 844](flow-result-mobile.png)

## What exists today

The product already has the claim animation, a working pass and passport, a ranked study list, short screeners, an In review tab, balance and receipts. Most navigation swaps the active screen, resets its scroll, and replaces the URL for only a few top-level screens. Study and Passport have fixed back targets. A successful screener updates the study and can earn a stamp, yet its primary action sends the expert back to browse. Cash-out updates the ledger and awards a stamp, with the receipt reached through a separate payment row. These are the places where the user should see the outcome and have a direct way to follow it. [Product source](../../terac-studios-c30/product/index.html)

All work already lists destinations and links to the submission index. Brand and Merch share a similar header, but neither marks the current track or offers adjacent tracks. Motion starts at the canvas. The 3D entry redirects to its renders page, whose header omits the active Renders track. The gallery has a link list and a fixed disclaimer. Product has separate landing and app navigation. [All work](../../terac-studios-c30/index.html) · [Brand](../../terac-studios-c30/brand/index.html) · [Merch](../../terac-studios-c30/merch/index.html) · [Motion](../../terac-studios-c30/motion/index.html) · [3D entry](../../terac-studios-c30/3d/index.html) · [Renders](../../terac-studios-c30/3d/renders.html) · [Submission index](../../terac-studios-c30/gallery.html)

## A · The product journey

### Persistent context

- **Journey cue.** Use **Claim → Find work → Apply → Get paid**. On the public landing, the same sequence lives in “How it works.” From claim onward, keep it visible at the top of the product. Use “Step 1 of 3,” “Step 2 of 3,” or “Step 3 of 3” within Claim and “Question 1 of 3” within Apply. A current phase marks where the user is. A check records an actual milestone. The cue is informational, and the product navigation remains available outside focused input sequences.
- **Current phase.** Claim covers the claim form and confirmation. Find work covers the catalogue and a study preview. Apply covers an active screener, its result and an application in review. Get paid covers Earnings, cash-out and receipts. Home shows the phase of its recommended action. Passport and Profile retain the phase they were opened from, with Find work as the fallback. A finished earlier payout can coexist with a current Find work phase.
- **What a check means.** Claim checks off when the profile is claimed, Find work when the expert starts the screener for the current study, Apply when that application is submitted successfully, and Get paid when that work’s payout settles. A returning expert’s saved application or previous payout stays in its own record when they start a new study. Use an active “Get paid” phase with an “In transit” status after sending a cash-out.
- **Mobile.** Use four short labels with the active label called out in text, as in the result mockup. Keep the app tabs for browsing and reading. During claim and screener questions use Back and Continue, with one sticky action above the safe area if content scrolls.
- **Shared pass identity.** Use **“Avery · 2 of 8 stamps”** as a compact passport link where the full pass is absent. Update it from the same stamp record as the pass face. Keep the full credential on Home and the shareable version in Profile. Announce each new stamp once and show it on the destination screen as well.
- **Shared money state.** Use **“$412.50 available”** or **“$412.50 in transit”** on Home and Earnings, with the same wording and amount wherever a transfer is referenced. Keep the balance out of the screener and the shareable pass. Show one primary action in each context.

### Screen-to-screen map

The arrows below are driven by the named controls or events. The next action is the bold control in each row. Alternatives and Back preserve the current work.

```mermaid
flowchart LR
    L["Landing"] -->|Claim your profile| C1["Claim 1"]
    C1 -->|Continue to availability| C2["Claim 2"]
    C2 -->|Review profile| C3["Claim 3"]
    C3 -->|Claim my profile| C4["CLAIMED confirmation"]
    C4 -->|Go to my pass| H["Pass home"]
    L -->|Browse demo studies| O["Opportunities"]
    L -->|Open demo pass| H
    H -->|Open passport| P["Passport"]
    O -->|Open study| S["Study detail"]
    H -->|Review study| S
    S -->|Start screener| A["Screener"]
    A -->|Submit screener| R["Application result"]
    R -->|View application| I["Pass home · In review"]
    R -->|Find matching studies| O
    I -->|Demo study approved · View earnings| E["Earnings"]
    H -->|View earnings| E
    E -->|Review cash-out| X["Cash-out"]
    X -->|Confirm demo cash-out| E
    E -->|View cash-out receipt| T["Receipt"]
    H -->|Profile tab| F["Profile"]
    F -->|Open passport| P
```

| Screen or state | Trigger → destination | Back / return |
| --- | --- | --- |
| Product landing | **Claim your profile** → Claim 1. “Open demo pass” → returning Avery’s Pass home. “Browse demo studies” → public Opportunities. A sample card → public Study detail. | “All work” → site overview. |
| Claim 1 · Your expertise | **Continue to availability** → Claim 2 when name and at least one expertise are entered. | “Back to product” or “Back to study,” depending on entry. Keep the draft for the tab session. |
| Claim 2 · Your availability | **Review profile** → Claim 3. | “Back to expertise” → Claim 1 with previous selections. |
| Claim 3 · Review your profile | **Claim my profile** → confirmation in the same view. Apply the CLAIMED stamp and issue Stamp 01. | “Back to availability” → Claim 2. |
| Claim confirmed | **Go to my pass** → Pass home. If claim began from a sample, **Return to study** → that study now ready for the next eligibility check. “Download my pass” downloads in place. | “Back to product” may be used to leave the flow. Reopening it resumes the claimed session. |
| Pass home | **Review study** → best eligible unapplied Study detail. If nothing fits, **Browse all studies** → Opportunities. “Open passport” → Passport. “View applications” → Home · In review. “View earnings” → Earnings, or “Review cash-out” → Cash-out when money is available. | “Product overview” → landing. Direct entry resolves to the home default tab. |
| Pass home · In review | **View application** → exact Study detail with its application status. “Browse opportunities” → Opportunities. | Tab changes preserve the last activity position. “Back to pass” returns to Home’s main view. |
| Pass home · History | **View payment** on a completed study → its Receipt when a payment exists. For other completed activity, **View study** → the original work. | Return to the same History row. |
| Passport | **Book onboarding call** → existing booking action, then stay on Passport and reveal the earned seal. Other featured stamps use their own action, such as “Start assessment” or “View earnings.” | “Back to pass” from Home, “Back to profile” from Profile, or restore Sophia if opened from her answer. Direct-link fallback → Pass home. |
| Opportunities | **Open study** on a row → Study detail. “Clear filters” restores the catalogue in place. | “Back to product” when browsing publicly. Signed-in tab is a peer destination and keeps the last filter and scroll. |
| Study detail · Public | **Claim profile to apply** → Claim 1 with the study and return intent attached. | “Back to sample studies” returns to the landing card or the public list, whichever opened it. |
| Study detail · Eligible | **Start screener** → Question 1. If there is a draft, **Resume screener** → last unanswered question. “Save study” stays in place. | “Back to opportunities,” “Back to saved studies,” “Back to pass,” or “Back to application” restores the opening list or card. For an opener sheet, use “Back to Sophia” or “Back to notifications.” |
| Study detail · Missing expertise | **Review expertise** → Profile edit, then **Save and return to study** → same Study detail and updated eligibility. Available studies can still be saved. | “Back to study” leaves the editor and keeps the prior profile. |
| Study detail · Applied or closed | **View application** → exact In review row if already applied. **Find similar studies** → Opportunities with that expertise selected if closed. | Same opener rules as Study detail. |
| Screener · Questions 1–3 | **Continue** → next question. **Submit screener** on Q3 → Result for that study. A passport assessment uses the same question flow and returns to the passport. | Q2 and Q3 have “Previous question.” “Back to study” returns to the same study and saves the draft. Use “Back to passport” for a standalone assessment. |
| Result · Application sent | **View application** → Home · In review with the exact new row in focus. “View stamp” → Passport focused on Stamp 06 when first earned. | “Back to study” → same study, now with application status. |
| Result · Other outcomes | **Find matching studies** → ranked Opportunities after an unsuccessful study screener. **View passport** → Passport after a standalone assessment. | “Back to study” or “Back to passport” preserves the original context. |
| Earnings | **Review cash-out** → Cash-out if the available balance is positive. During transfer, **View cash-out receipt** → named Receipt. Any payment row → Receipt for that item. | “Back to pass” when opened via a balance or stamp. Otherwise Earnings remains a main tab destination. |
| Cash-out sheet | **Confirm demo cash-out** → Earnings with the new transfer row featured. Show the confirmation and Stamp 07 when first earned. | “Cancel” or Esc → exact opener on Home, Passport or Earnings, with restored focus. |
| Receipt | **Back to payments** → original ledger row, **Back to pass** → original balance action, or **Back to notifications** → originating message. Direct links fall back to Earnings and highlight the matching row. | Close and Esc use the same return and restore focus. |
| Profile | **Open passport** → Passport from the overview. When editing, **Save profile** → Profile or **Save and return to study** → the originating study. “Download pass” stays in place. | “Back to study” for a study-origin edit. Otherwise use the app tabs or return to the control that opened Profile. |

### State changes and edge copy

| Event or condition | State change and exact feedback |
| --- | --- |
| First claim | Save the profile, switch UNCLAIMED to CLAIMED, issue **“Stamp 01 · Identity claimed”** and announce **“Profile claimed. Your expert pass is ready.”** Return to a pending study when present. “Open demo pass” is the explicit returning Avery path with seeded history. A new claim starts with the identity stamp and no earned balance. |
| Eligible screener submitted | Store a single application and mark it **“In review.”** Issue **“Stamp 06 · First assessment”** only on the first successful assessment. Show **“Application in review”**, the study title and **“You’ll find this study under In review on your pass.”** An assessment already recorded gets the application confirmation with no new-stamp banner. |
| Standalone assessment | On pass, show **“Assessment complete”** and update the Passport. A standalone assessment leaves the application list as it was. |
| Study approval | Keep the application in review until a separate event. For the demo’s newly claimed journey, offer **“Simulate study approval”** in the In review row. Move the study to History, issue **“Stamp 02 · First study”** if first earned, and add the demo study amount to Available. Confirmation **“Demo study approved. $41.25 is available.”** links to **“View earnings.”** |
| Cash-out confirmed | Create one transfer, move its contributing items to **“In cash-out,”** set the available balance accordingly and mark the transfer **“In transit.”** Issue **“Stamp 07 · First cash-out”** once. This renames the current First payout stamp to match the point when it is awarded. Keep **“Paid out”** for a settled transfer. Show **“Demo cash-out sent”**, the amount, the date window from the transfer, and **“View cash-out receipt.”** |
| Missing required input | Claim **“Enter your name and choose at least one area of expertise.”** Select a screener answer **“Choose one answer to continue.”** Preserve all entered values and focus the relevant field or option group. |
| No matches / filters / saves | **“No studies match your profile yet.”** → **“Browse all studies”** and “Edit expertise.” Filtered empty **“No studies match these filters.”** → **“Clear filters.”** Saved empty **“No saved studies yet.”** → **“Browse studies.”** |
| Missing skill / closed / duplicate | **“This study requires {expertise}.”** → **“Review expertise.”** **“This study has closed.”** → **“Find similar studies.”** After an application exists, repeat submission shows **“You’ve already applied.”** → **“View application.”** |
| Screener draft / no fit / interruption | **“Your progress is saved for this session.”** → **“Resume screener.”** Unsuccessful **“This study isn’t a fit right now.”** → **“Find matching studies.”** Failed submission **“We couldn’t submit your screener. Your answers are saved.”** → **“Try again.”** Keep the outcome free of answer reveals. |
| No applications | **“No applications in review yet.”** → **“Find a study.”** Preserve any saved studies and screening drafts. |
| No available earnings / missing receipt | **“Nothing available to cash out yet.”** → **“Find work”** for a new profile, or **“View payment status”** when earnings are pending/in transit. **“This receipt is unavailable.”** → **“Back to payments.”** |
| Longer text / motion / repeated actions | Wrap name, study and reference text around their controls on small screens. Use one press state during submission, one stamp event per first achievement, and one transfer per confirmation. With reduced motion, reveal the same status and stamp instantly. Their messages and destination links remain available after transient announcements. |

## B · Site shell and track relationships

**Header copy** · “All work” · “Product” · “Brand” · “Merch” · “Motion” · “3D renders” · “Submission index.” Use the official Terac mark and “Studios 01” at the left. The mark and “All work” lead to `/`. Mark the active page with a blue underline and `aria-current="page"`. On mobile keep “All work” visible, show the current track on the “Tracks” disclosure, and put the full set in the disclosure.

**Footer copy** · “Terac Studios 01 · SAURABH C30” and “Design concept · Demo data.” Use a persistent “All work” link and label the two adjacent destinations by name. The site header sits above Product’s own controls. The same footer follows the app content, outside the fixed mobile tab bar and dialogue stack.

| Page | Previous or homeward control | Next control |
| --- | --- | --- |
| All work `/` | “All work” is current. Show the full track index. | “Start with Product” → `/product/`. Keep “Submission index” → `/gallery.html`. |
| Product `/product/` | “Back to All work” → `/`. | “Next track · Brand” → `/brand/`. |
| Brand `/brand/` | “Previous track · Product” → `/product/`. | “Next track · Merch” → `/merch/`. |
| Merch `/merch/` | “Previous track · Brand” → `/brand/`. | “Next track · Motion” → `/motion/`. |
| Motion `/motion/` | “Previous track · Merch” → `/merch/`. | “Next track · 3D renders” → `/3d/`. |
| 3D `/3d/` and `/3d/renders.html` | “Previous track · Motion” → `/motion/`. | “Open submission index” → `/gallery.html`. |
| Submission index `/gallery.html` | “Back to All work” → `/`. | “Revisit Product” → `/product/`. Keep the track links beside their artifacts. |

Keep the rendered 3D page in the same active track as the redirect. Keep the shell out of Motion’s dedicated `?render` export mode so the video frame stays clean. Add the links at the point where content relates directly: **“See Human Signal in motion”** on Brand leads to Motion, **“See the studio renders”** on Merch leads to 3D, and **“Back to the merch drop”** on 3D leads to Merch. These contextual links use the same names as the site tracks.

## Ranked build list

1. **Return paths and continuation first.** Record origin, study/payment ID, selected tab/filter, scroll and focus when opening a child. Make browser Back and the screen Back resolve to that same parent. Preserve the existing screenshot URLs and hash entry points. Use “Back to study,” “Back to saved studies,” “Back to application,” and “Back to payments” where specified above. Direct links get a safe parent and a visible way back. Test Landing → sample → Claim → same Study, Saved → Study → Back, and Earnings → Receipt → Back.
2. **Make successful actions change the next screen.** Render claim confirmation, successful screener and cash-out from the event outcome. Use **“Profile claimed” → “Go to my pass,” “Application in review” → “View application,”** and **“Demo cash-out sent” → “View cash-out receipt.”** Keep the stamp issue and ledger or application mutation together so refresh and repeat clicks show one result. Test fresh claim, existing assessments, repeat confirmation and cancelled cash-out.
3. **Install the product journey cue and next-step card.** Match the mockups’ **“Claim · Find work · Apply · Get paid,” “Your next step,”** and **“Review study.”** Share pass count and balance from one session. Keep one next action on each state from the table and retain ordinary tabs for choosing a different task. Test mobile tabs with sticky footers, keyboard Back, full-length titles and reduced motion.
4. **Install the site shell.** Use the exact header labels and track order above. Add page highlighting and the named footer destinations to all seven routes, including the rendered 3D page, with “All work” always in reach. Test the route aliases and the Motion export URL.
5. **Close the empty and exceptional paths.** Implement the branch copy and actions above, including the demo approval event for the fresh journey. Test a new claim with a zero balance, a study that closes while open, filter and Saved empties, interrupted screening, a fully stamped passport, and a receipt opened by direct link. A complete passport shows **“All 8 stamps earned”** with **“Browse opportunities.”**
