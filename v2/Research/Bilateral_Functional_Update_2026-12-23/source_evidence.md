# Bilateral controls and quiet status lighting — source evidence

**2026-12-23 · Manufacturer-text research · No CAD or hardware acceptance**

Companion: [revision proposal](revision_proposal.md). This adds three product references to the [earlier premium-detail research](../Premium_Detail_Update_2026-12-23/source_evidence.md), without replacing it. AW720M, Viper Ultimate and Aerox 3 Wireless are functional/detail precedents, **not three newly launched 2026 mice**. No current price, popularity ranking, independent performance comparison or physical finish inspection is established here. The earlier selected 2026 announcements remain in the [2026 addendum](../modern_design_2026_addendum.md).

## Evidence boundary

- Five direct requests produced four usable documents and one support-page placeholder. HTTP success is not substantive-source success. Original responses, extracted text and fetch receipts are retained in [sources](sources/).
- Only short, whitespace-normalized quotations are used below. Manufacturer specifications and instructions are not independent product tests, nor evidence that our mouse implements them.
- PDF page numbers below are **1-based PDF pages**. Extracted diagram labels are identified as such. Page-6 PNGs were generated and an image-read was attempted, but no visual diagram/appearance approval is claimed; the findings rely on text.
- Neither failed research delegation supplied usable evidence. Search excerpts, forum posts and third-party review snippets are not admitted as product facts in this update. No launch date is inferred from a URL, copyright or current listing.

## D1 — Alienware AW720M user guide

Official URL: <https://dl.dell.com/content/manual70491684-alienware-tri-mode-wireless-gaming-mouse-aw720m-user-guide.pdf?language=en-us>

Local: [PDF](sources/D1_aw720m.pdf), [text](sources/D1_aw720m.txt), [fetch receipt](sources/fetch_receipts.json). Retrieved 2026-12-23, HTTP 200, **46 pages**. The earlier Dell support-page 403 is not this successfully retrieved PDF. Exact guide revision/publication date is not established here.

1. **Bilateral-control reference, with a diagram-text limit.** Page 6's text layer names “Left Side” and “Right Side”, repeats the `9 10 / 10 9` callouts, and defines “9. Forward button” and “10. Backward button”. This supports treating its left/right overview as a bilateral-control reference. It is not a measured silhouette, switch-force comparison or independent proof of equal reach. Do not derive cap dimensions or handedness settings from those labels.
2. **DPI stages and feedback.** Page 7: “DPI setting is indicated by the DPI indicator color.” The five listed stages are **800 / 1200 (default) / 1600 / 2400 / 3200**, with AWCC customization. These are Dell's values, not replacements for our existing five-stage policy or proof that our sensor reaches its requested CPI.
3. **Distinct transports.** Pages 9–10 describe “Wireless mode (2.4GHz)”; pages 11–12 describe “Wireless mode (Bluetooth)”. Page 13 explicitly labels “Wired mode” and says “The battery starts charging automatically in wired mode.” Its instructions connect the mouse's USB-C port directly to a desktop/laptop USB port. This is stronger evidence of the documented wired/charging distinction than a connector photo alone.
4. **Magnetic charging is a separate case.** Pages 16–17 describe charging under “Wireless mode”, using the magnetic dongle/extender. Page 8 says to turn on the power switch when using magnetic charging. Do not label every powered cable or magnetic connection USB HID, or inherit Dell's switch behavior into V2.
5. **Transient status rather than permanent decoration.** Page 17: charging indication lasts **12 seconds**, then “it reverts to the user default lighting.” This is a product-specific behavior, not a recommended V2 timeout or charging circuit.
6. **Configuration parity is not transport parity.** Page 22 lists LIGHTING, KEY BINDS and SETTING tabs that “cannot be configured using Bluetooth mode”. This concerns AWCC configuration, not a claim that normal Bluetooth mouse input fails.

**Design consequence:** retain four physical flank controls and genuine USB data while charging, but test them independently. Separate operating transport, external power and configuration availability in the proposed user behavior. A charging accessory/dock is not added.

## R2 — Razer Viper Ultimate product page

Official URL: <https://www.razer.com/ap-en/gaming-mice/razer-viper-ultimate>

Local: [HTML](sources/R2_viper_product.html), [text](sources/R2_viper_product.txt), [fetch receipt](sources/R2_fetch_receipt.json). Retrieved 2026-12-23, HTTP 200. Locators: **74G LIGHTWEIGHT DESIGN**, **8 PROGRAMMABLE BUTTONS**, and the form-factor/DPI FAQs.

- The FAQ says “The Razer Viper Ultimate features an improved ambidextrous design.” The page separately lists “8 PROGRAMMABLE BUTTONS”. **Those two statements alone do not establish the number or independent HID identities of its side buttons.** This captured page is not used as the sole proof of two controls per flank; D1 and the earlier Corsair manual provide the stronger bilateral references.
- The DPI FAQ explicitly places its cycle button “at the bottom of the mouse”. Its listed factory stages are **400 / 800 (default) / 1600 / 2400 / 3200**. V2 deliberately does **not** copy the underside placement or substitute these stage values for its own policy.
- The page mixes other Viper comparison cards into the extracted text. Adjacent dimensions, weights and wired polling statements are not assigned to Viper Ultimate. No Bluetooth or three-transport conclusion is drawn from this capture.

**Design consequence:** an “ambidextrous” label and a total button count are insufficient functional acceptance. Keep the user's **top** DPI requirement even where a commercial reference makes a different tradeoff.

### R1 — Razer support retrieval was unusable

Requested <https://mysupport.razer.com/app/answers/detail/a_id/3750>. The retained [receipt](sources/fetch_receipts.json) records HTTP 200 after a pre-page-check redirect, but the [extracted body](sources/R1_viper_support.txt) contains only `Oracle B2C Service`. `ok:true` in that receipt describes retrieval/extraction, **not usable mouse evidence**. No feature, wiring, manual or Bluetooth claim is sourced from R1. No repeated challenge bypass was attempted.

## S1 / S2 — SteelSeries Aerox 3 Wireless

**S1 official guide:** <https://downloads.steelseriescdn.com/guides/MO_aerox_3_wl_pig_web.pdf>

Local: [PDF](sources/S1_aerox_guide.pdf), [text](sources/S1_aerox_guide.txt), [fetch receipt](sources/fetch_receipts.json). Retrieved 2026-12-23, HTTP 200, **44 pages**. The guide's precise hardware revision/date is not established; its compatibility text is not a current OS-support promise.

- Page 6 lists “CPI Button”, “Side Button 1” and “Side Button 2”. It does not establish a second pair on the opposite flank. No bilateral-function claim is made for this mouse from the retrieved guide.
- Pages 5/7 explicitly name a **Data/Charging Cable**. Page 8 separately documents 2.4 GHz and Bluetooth setup. This update does not treat a USB-C port or cable name alone as proof of every USB-data/charging state.
- Page 8's Bluetooth setup says to hold the CPI button while switching into Bluetooth mode. This is a deliberately gated pairing action in that product, not permission for an ordinary V2 top-DPI press to change transport or accidentally enter pairing.
- Page 9 says “When charging, the lighting will flash green for 10 seconds, before resuming default lighting.” This is another explicit transient-status precedent; its timeout and battery-runtime cues are not transferred to V2.

**S2 official product page:** <https://steelseries.com/gaming-mice/aerox-3-2022>

Local: [HTML](sources/S2_aerox_product.html), [text](sources/S2_aerox_product.txt), [fetch receipt](sources/fetch_receipts.json). Retrieved 2026-12-23, HTTP 200. Locators: **Radiant RGB Design**, **USB Type-C Connectivity**, **Wireless Versatility**.

- The page documents “3 zones of RGB” and customization through SteelSeries Engine. Three light zones are not three strips, a particular LED count, or proof of a powered rear halo in V2.
- It explicitly names 2.4 GHz and Bluetooth. The product page's perforated-shell, thin-PCB, mass, protection and endurance claims are **not** adopted as our material, wall, sealing or battery specification.
- The page and generic guide are kept as separate documents; their shared family name does not prove every revision-specific behavior is identical.

**Design consequence:** retain our opaque shell and existing three-path light intention; borrow the idea of short, interruptible status feedback rather than the perforations, lighting intensity, pairing gesture or advertised runtime.

## Source-integrity qualification

Original fetch receipts are not rewritten. Their `raw_sha256` fields bind the downloaded binary/HTML response bytes. For four multiline extracts, the recorded `text_sha256` hashes the **logical LF text before Windows text-mode writing**; the saved files use CRLF and therefore have different byte hashes. R1 has no line endings and matches both ways.

The companion [source_checks_02.json](source_checks_02.json) records both actual saved-file identities and the explicit LF-normalized comparison. The retained [first check](source_checks.json) has one failed quotation check: the checker joined the two-column heading into `PAIRING VIA BLUETOOTH`, but the PDF text interleaves the other column between those words. The successor checks the actual separate heading fragments and CPI-hold instruction; no source text or product claim is changed. This normalization is **only an extraction-receipt interpretation**, not a topology normalization, evidence rewrite or acceptance waiver. New artifact inventories bind the actual bytes of every retained source, including the unusable placeholder and both PNGs.

Research is complete for this bounded pass. It does not resolve V2 wall/guide failures, real mechanisms, antenna allocation, a powered rear-halo feed, routed electronics, embedded builds, any working transport or physical qualification.
