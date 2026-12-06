# Terac product screen review

Reviewed the local prototype in headless Chrome at **390 × 844** and **1440 × 900** with the preview dock hidden. The review includes all three claim steps, the claimed state, the eligible and missing-expertise study, an unanswered and answered screener question, both screener outcomes, earnings before and after cash-out, and both the initial and answered Sophia sheet. Notifications were opened from Home using the bell. [Local prototype](../index.html) · [Submitted Product PDF](../../submissions/SAURABH_C30_Product/SAURABH_C30_Product.pdf)

The pin’s most useful ideas here are a quiet cream ground, a legible focal object, a small chip with a specific meaning, and one clearly dominant action. Keep the app sidebar on desktop and the tabs on mobile. Use Geist throughout the signed-in screens, exact Terac Blue `#0A06F7`, Ink `#111111`, Cream `#F7F6F2`, and Board `#E7E6E1`. Use the official Terac mark and label Avery, study rates, matches and payments as demo data where people encounter them. [Pin critique](NOTES.md) · [Official mark](../../merch/brand/logo.svg)

## Mockup priority

1. **Study detail.** The mobile missing-expertise state hides the action that resolves the blocker. [Study detail mockup](screen-study-detail.png)
2. **Earnings.** A payout shown as in transit has source payments labelled paid out. [Earnings mockup](screen-earnings.png)
3. **Ask Sophia.** One answer expands the sheet nearly to the viewport edges and buries the response in a second scroll region. [Sophia mockup](screen-sophia.png)

## Claim · 1 of 3 · Expert profile

**Verdict:** The live pass is memorable at both widths, but the form takes too long to signal what the next step requires.

1. **The preview leads the form on mobile.** The full unclaimed pass comes before the title and name field. Put the title and a readable “Step 1 of 3” first, then use a compact pass preview on mobile. Keep the side-by-side live preview on desktop.
2. **Expertise selection rules are implicit.** The eight pill labels show no instruction about choosing one or several. Add “Choose at least one” beside the fieldset label and preserve its selected state when users go back.
3. **The pre-claim stamp already crosses out “UN.”** The same visual cue should carry the moment of claiming. Show a plain neutral UNCLAIMED stamp here and reserve the blue CLAIMED strike for confirmation.

## Claim · 2 of 3 · Experience and time

**Verdict:** The two questions are clear, but the mobile page nearly spends its whole first view reaching Continue.

1. **The repeated pass pushes the controls down.** At 390 px the Continue button starts at y=742 and the Back button extends past the viewport. Collapse the preview to its serial and status, and move Back beside the step label so both directions stay accessible.
2. **The availability labels mix time and employment status.** “A few hours,” “10–20 hours,” and “Full time” are hard to compare. Use consistent weekly-hour labels and keep the explanatory line only where it helps someone choose.
3. **Progress is conveyed only by filled segments.** Name this “Step 2 of 3 · Experience and availability,” and position the label and bar consistently across desktop and mobile so the desktop form doesn’t appear to jump between steps.

## Claim · 3 of 3 · Review and confirmation

**Verdict:** The review is concise, but the post-claim screen still reads like a question.

1. **Success retains “Ready to claim?” on both widths.** After claiming, change the heading to “Your profile is claimed,” persist the claimed state in text, and keep “Go to my pass” as the primary action.
2. **The mobile stamp still reads visually as “UNCLAIMED” after the band turns blue.** Keep the submitted strike animation, then settle on a clean CLAIMED impression with the crossed-out prefix removed.
3. **“Back” is vague before claiming, and download competes after.** Use “Edit details” alongside the review. After success, place “Download my pass” immediately below the main action as a quieter 44 px control.

## Home · Expert pass

**Verdict:** The pass is the strongest object in the product, with room to make its next action and the study easier to find.

1. **The blue next-stamp label looks like its own action but opens the generic passport view.** Make it a dedicated link to the next stamp section within Passport, with the full pass still reachable by an explicit “Open passport” control.
2. **The mobile cash-out action sits below the recommended study and lands behind the bottom bar on first view.** Tighten the gap after the pass and the study metadata. Surface a slim balance and cash-out row immediately after the pass on mobile and retain the desktop balance beneath the pass.
3. **The passport previews all eight stamps before To do and In review.** Show the two earned seals and the next stamp in a compact preview. Keep the full numbered record in Passport and place the home activity tabs closer to the recommendation.

## Passport

**Verdict:** Numbered seals give the screen a role of its own, but the record needs clearer states and dates.

1. **The next stamp is repeated as the feature card and again in the grid.** Keep “Book the call” on one elevated card and leave stamp No. 03 in the numbered record with its status and a clear link to the featured action.
2. **The seeded issue dates read backwards.** Identity claimed displays 6 Dec while first study displays 29 Oct. Seed a coherent demo timeline with at least one claim date preceding the dependent stamps and keep the issue dates visible.
3. **Locked items use faint dashes, muted labels and active chevrons together.** Make criteria and “Not yet earned” legible with Ink, and reserve chevrons for rows that open a real action. Preserve the PDF’s two-column desktop record and single-column mobile list.

## Opportunities

**Verdict:** Rates and titles are quick to scan, but ranking signals compete with actual eligibility.

1. **“Add UX research” and similar chips look tappable in their own right.** Use “Requires UX research” as a status and carry the profile action into Study detail. Show an explicit state for applied studies as well.
2. **Dots, exact match percentages and badge labels compete on every study.** Keep the compact dot meter as the scan cue and label the estimate once in the list header. Keep exact demo percentages in detail and reserve a chip for meaningful status.
3. **Time and hourly rate don’t show likely earnings at a glance.** Add a compact estimated-total line alongside duration using the same calculation as Study detail. Let long titles wrap so rate and status remain stable in both layouts.

## Study detail

**Verdict:** The desktop eligible view mostly works. The mobile blocked view puts the remedy behind the disabled primary action.

1. **At 390 px, “Add to profile” overlaps the sticky “Add expertise to apply” row on first view.** Bring the specific missing skill next to the study facts and make “Review expertise” the single primary sticky action. It should open the expertise editor and return to the same study.
2. **Fit and requirements read as duplicate checklists, even when a required skill is missing.** Put the requirement and upcoming screener in the decision area, with reasons and the demo match below. Keep the desktop “Before you start” decision card beside the brief.
3. **The eligible CTA wraps on desktop and the bookmark has no visible label.** Use “Start screener” with “3 questions · about 2 min” close to it, keep the bookmark beside it at 44 px on mobile, and label “Save study” on desktop.

## Screener · Question

**Verdict:** The choice states are clear, but the question looks like chat when it needs to read as the task.

1. **The question is set in a small Sophia bubble.** Promote it to the screen’s main heading inside the focused question column. Keep the radio options as stable, full-width targets with visible selection and focus.
2. **The progress bar changes when an answer is selected, before the next question.** Use explicit three-step progress that updates on advance, with “Question 1 of 3” and the time estimate in a single header.
3. **Keyboard shortcuts show on the touch view, and the disabled Continue gives no instruction.** Keep shortcuts in the desktop helper, and use “Choose one answer to continue” beside the options until an answer is selected. Keep the privacy line readable on both widths.

## Screener · Result

**Verdict:** The seal fits the CLAIMED language. The next action and outcome wording need to match the state.

1. **“You’re in the pool” is less clear than “Application under review.”** Keep the seal and use a plain-language heading, the study name, and a primary “View application” action to the In review tab. Keep matching studies available as a secondary path.
2. **The unsuccessful state encourages trying again later.** The PDF treats this outcome as a path to other studies. Keep “See studies that fit you” primary, remove retry language, and avoid revealing answers or scores.
3. **The screen still offers “Leave screener” after completion.** Replace it with a study or pass breadcrumb and style “Back to my pass” as a genuinely secondary action, especially beside the desktop CTA.

## Earnings

**Verdict:** The balance, payment history and chart are useful, but the in-transit state misstates what happened and hides receipts on mobile.

1. **After cash-out, the contributing study rows say “Paid out” while the transfer says “In transit” and Paid out remains $250.00.** Track the source rows as “In cash-out” and use “Paid out” only when settled. Put the $412.50 and its expected arrival together in the transfer status; give $0.00 its own “Available to cash out” label.
2. **On mobile, all payments, receipts and CSV export are below the chart.** Put the ledger directly under the balance and status cards. Keep balance and ledger side by side on desktop and place the chart below the balance.
3. **Truncated mobile titles and small status pills make ledger rows hard to identify.** Allow two-line titles, pair the status with the date, label the dataset at the screen heading, and give each receipt row a visible disclosure affordance. Keep the cash-out row distinct from its component study payments.

## Cash-out sheet

**Verdict:** The amount, masked destination and expected date are present; the amount and consequence could be easier to confirm together.

1. **The amount repeats in the title and “You get,” while a generic duration precedes the actual date.** Use “Review cash-out,” with the net amount and exact window as the two strongest lines. Keep the masked bank and fee in the detail rows.
2. **The demo disclosure reads like fine print next to an otherwise real payment action.** Put a short “Demo transfer” tag in the header and “No money moves” beside the confirmation area. Use “Confirm demo cash-out” for the blue action.
3. **Desktop Cancel stretches across the modal beneath a small primary button.** Use a right-aligned action group with a quiet Cancel and a blue Confirm on desktop. Keep the stacked 48 px controls and bottom-sheet treatment on mobile.

## Receipt

**Verdict:** The sheet has the data needed for a receipt, but it reads like a generic key-value list.

1. **The amount and study title are buried in small, equally weighted rows.** Lead with the amount and study name, then show status, date and reference as detail. Preserve sign and status for a bank transfer receipt.
2. **“Available” repeats in Status and Detail.** Use one status and a labelled date field. Put a visible “Demo receipt” label next to the title so the context survives a screenshot.
3. **Close is only at the foot of the sheet and reference value is easy to miss.** Add a labelled 44 px header close control and place the tabular reference on its own line with enough width to scan.

## Ask Sophia

**Verdict:** The recommendation has an actionable answer, but one reply turns the sheet into a nearly full-height dialog at both widths.

1. **On the answered state the 390 px sheet is 817 px high, the desktop modal is 825 px high, and the start of the conversation is clipped in the inner scroll.** Keep a stable header and footer with one scroll region, let the latest answer take the first visible slot, and give Close a 44 px header target.
2. **The answer bundles the study, fit explanation and pay in one paragraph.** Use the study title, one plain-language reason, duration and rate chips, and one blue “View study” control. Keep the demo provenance visible near the heading.
3. **The four-row prompt list still includes the question that was just asked.** Keep the other three questions as compact rows beneath the answer. Use the four suggestions in the initial view and restore focus to the initiating control when the sheet closes.

## Notifications

**Verdict:** The three events lead to relevant places, but the inbox has weak time and read-state cues.

1. **All rows show the same unread dot even after the bell clears.** Apply a read state per notification and use a quieter treatment for read events. Derive cash-out messages from the live demo status instead of offering “$0.00 is available” after withdrawal.
2. **The rows lead with long sentences and expose no event timestamp.** Use a short type label, study or amount as the main line, then the time or status as supporting text. Preserve the match, review and payout destinations.
3. **The whole sheet uses one close control at the bottom.** Place a labelled 44 px close control in the header and group the messages in a simple ruled list so long study titles have room to wrap on mobile.

## Profile

**Verdict:** Privacy copy is useful, but the preview undersells the shareable pass and the page hides important actions on mobile.

1. **The preview lacks the CLAIMED stamp and numbered seals that appear on the downloaded file.** Use the same credential template in both places, including the stamp, serial and numbered seal states. Keep the existing privacy boundary around earnings and studies.
2. **Expertise, experience and availability look like static settings rows.** Add a quiet “Edit” affordance or chevron on each editable row, and mark Passport as a separate destination.
3. **The mobile download button meets the tab bar, and “Replay the claim flow” sits alongside it on desktop.** Put Download immediately under the preview with a comfortable bottom inset. Move Replay to the prototype controls and use the desktop width to put the pass beside profile settings.
