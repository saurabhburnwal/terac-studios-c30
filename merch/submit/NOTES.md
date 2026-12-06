# SAURABH · C30 · Merch (Apparel) · Terac Drop 01 — CLAIMED

## A01 · Drop board
On terac.com every expert ID starts stamped UNCLAIMED. Drop 01 is about the moment that changes, so the whole drop is built as an expert passport you fill with stamps.
Every piece is a stamp shape (seal, rubber stamp, postage, certificate) and carries a TR- serial, like the ID it came from. The line: "Everyone is an expert in something. Now it's on record."
The system is strict on purpose: Terac Blue 072 C, Ink and the natural base colour, the official mark unchanged, Geist only, 3 inks max per piece.
With more time: design the UNCLAIMED mailer it ships in, number the run TR-0001 → TR-9999 for real, and tie each serial to the owner's claimed profile.

## A02 · Hoodie
The hoodie is the certificate you wear: CLAIMED on your chest, the seal on your back, and your serial down your sleeve.
Front: an 80 × 28 mm CLAIMED stamp lockup in Terac Blue embroidery on the left chest (above the 50 mm rule), the same stamp as the cap. Back: a 280 × 360 mm print of the CLAIMED seal with "Everyone is an expert in something.", set 260 mm below the collar so it clears the hood. Left sleeve: "VERIFIED EXPERT · TR-0001", 320 × 30 mm.
Ecru fleece with 2 spot inks (Terac Blue 072 C + Ink). The ecru knocks out of the blue, so the mark never sits on low contrast.
Production-ready: the vendor tech pack (SAURABH_C30_A02_techpack.pdf) gives Pantone standards, every placement in mm from garment landmarks, size-run grading of the prints, packaging, QC and strike-off steps.
With more time: print each hoodie's real serial on its sleeve, test the blue ink on fleece against 072 C, and photograph it on people instead of the flat illustration.

## A03 · Sticker pack
9 stickers in 3 spot inks (Terac Blue, Cream, Ink) on white kiss-cut vinyl. Each one is a stamp you earn: CLAIMED seal, HUMAN IN THE LOOP, PAID FOR KNOWING, GROUND TRUTH, TIER 1, plus the UNCLAIMED → CLAIMED joke.
"Approved by 420K+ experts" and the "You?" ID card point straight back to the claim-your-profile flow. The STUDIOS 01 entry stamp is the collectible for today's event.
With more time: hand them out in stages (one per study, tier or event) instead of as one sheet, and add a holo or metallic variant for the CLAIMED seal.

## A04 · Tote and cap
The tote is the passport itself: the front has 6 stamp slots, 3 stamped and 3 left blank as "YOUR NEXT STAMP". The back reads "Everyone is an expert in something." 2 spot inks on natural canvas, and the bare canvas is the light colour.
The cap carries the first stamp you get, CLAIMED, as a 70 mm-wide Blue embroidered lockup (above the 50 mm rule), with the TR-0001 serial on the back.
Production-ready: the vendor tech pack (SAURABH_C30_A04_techpack.pdf) specs both prints and both embroideries in mm, with Pantone standards, QC and strike-off steps.
With more time: make the blank slots usable for real, with iron-on stamp patches given per milestone, and test thread and ink on real canvas against 072 C.

## A05 · Wildcard swag: GROUND TRUTH edition
The GROUND TRUTH sticker, grown into a black tote and cap. Ground truth is what AI gets checked against, and it always comes from a person, which is exactly the work Terac's experts do.
Tote: black 12 oz canvas, 2 spot inks (Cream + Terac Blue, printed over a cream underbase so 072 C stays true on black). Front: the seal, 300 mm across. Back: "Ground truth is a person." Cap: black 6-panel with a 60 mm woven seal patch (woven, not embroidered, so the 3 mm lines stay sharp) and HUMAN-LABELLED + TR-0001 on the back in cream thread.
It sits outside the core drop on purpose: same kit (exact Terac Blue, the official mark unaltered, Geist only), flipped onto black.
Production-ready: the vendor tech pack (SAURABH_C30_A05_techpack.pdf) covers the underbase, mesh, woven patch and QC.
With more time: make it earned, not sold. Give it only to experts whose labels become gold-standard data, and test the woven patch next to a Pantone 072 C chip.

## B03 · Blog cover system: Human Signal
One field, three signals, one title slot. Each cover is a grid of grey dots (the 420K+ expert network) with the experts that matter lit in Terac Blue. The shape of the signal tells you the category: Emerge (the mark) for research, Converge for studies, Pulse for product.
The title always sits on the left half in Geist SemiBold, and the lockup is 88 px from the edge. Every format ships with an empty template: blog 1920 × 1080, Open Graph 1200 × 630 and a 1080 × 1080 social square. Anyone on the team can make a new cover without a designer.
With more time: build it as a Figma component with a signal-shape variant and a seed for the scatter, so each post gets a unique field, and add the 1080 × 1350 feed and 1080 × 1920 story sizes.

## B06 · Graphic style kit: "Every dot is an expert."
The rules behind B03. Grey dots are the field, and Terac Blue dots are the signal. It sets the grid pitch (24 px at 1920, 16 px on social), dot sizes, the four signal shapes, a 4-colour palette with Blue locked to signal only, and the Geist type scale (SemiBold titles, Medium body, Bold tracked labels, no Geist Mono).
The NEVER list keeps it on brand: no other colours for signal dots, no blue on Ink, no effects on the mark, no stretched dots, and one signal shape per layout.
With more time: generate the shapes from real study data (each dot an actual matched expert) and test the kit on slides and in the product UI.

## M03 · Human Signal: logo reveal + loader
14 s, 1920 × 1080, 30 fps. Scattered blue dots, every expert, gather into the Terac mark, then turn solid in a 240 ms beat. The mark hands off to the wordmark, and the film closes on the lockup in Terac Blue. Captions are in Geist SemiBold, 60 px, sentence case.
The same dot logic becomes a product loader: a dot-matrix mark with a wave passing through every 240 ms (inside the 200–320 ms UI rule). It scales from a 24 px inline loader to a 160 px loader, plus a loading state for a button.
With more time: export the loader as Lottie/Rive for the product, add a 1080 × 1920 vertical cut, and add sound design timed to the 240 ms beat.

## P09 · Mobile pass: /me/home at 390
The 390 home screen was a stacked list: a greeting, a balance, then three to-do lists that all looked the same. I turned it into the expert ID card from terac.com, stamped CLAIMED, so the first thing an expert sees is who they are and what they can cash out.
There is one primary action (Cash out $412.50, the only brand/400 button). "Finish setting up" becomes a passport of stamps, so progress is visible (2 of 8). The tabs are a sticky segmented control with counts, a bottom tab bar replaces the desktop sidebar, and Sophia is a labelled button in the top bar that never covers content. It's a live, clickable prototype: Cash out opens a bottom sheet with amount, fee and arrival time, and the onboarding call earns a stamp in 320 ms. Geist only, 44 px tap targets, 2 px brand/400 focus ring, 240 ms UI motion, demo expert and demo numbers.
With more time: test it with 5 real experts, design the empty state (no balance yet) and the 1440 desktop version of the same pass, and make the passport stamps tappable to show how each one was earned.
