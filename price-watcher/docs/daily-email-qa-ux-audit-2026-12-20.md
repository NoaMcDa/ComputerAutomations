# Daily deals email: QA and UX audit, 2026-12-20

Scope: the combined daily email ("דוח יומי") built by `build_daily_payload` in
`price-watcher/src/price_watcher/email_sender.py`, on `main` @ `a158dfd`.
This follows the audit of 2026-11-12 (`daily-email-qa-ux-audit.md`); section 5
lists what happened to that backlog.

Per the constraint, nothing here touches the sending schedule, frequency or
dispatch timing.

> **Re-check, 2027-01-02:** no code change; `main` is still at `a158dfd` and
> its 1,319 tests pass. No new findings and no ticket changes. No email was
> attached to this run either. Reproduced again today with one-item feeds
> through `_scan_chain`: BUG-18, BUG-19, BUG-20, BUG-34, BUG-35, BUG-36, BUG-39
> and BUG-50. The larger fixture still gives 111,702 bytes (BUG-02) and a page
> 482 px wide on a 360 px screen (BUG-28). Other findings were not re-run.
>
> **Re-check, 2027-01-01:** no code change; `main` is still at `a158dfd` and
> its 1,319 tests pass. This run checked the turn of the year. Three findings
> added, Q62 to Q64 (section 2.10), with tickets BUG-61 and BUG-62; BUG-20 and
> BUG-26 gained criteria. All three are confirmed with invented inputs.
> Feed-file selection across the year boundary works.
> Reproduced again today: Q1, Q2, Q3, Q20 (484 px wide on a 375 px screen) and
> Q23 (111,702 bytes, over Gmail's ~102 KB), the last two with the larger
> fixture in `docs/audit-fixture`. Other findings were not re-run.
>
> **Re-check, 2026-12-29:** no code change; `main` is still at `a158dfd` and
> its 1,319 tests pass. The earlier audit runs were saved on separate branches,
> and this file had lost some of their findings. They were checked again today
> and merged here as Q47 to Q61 (section 2.9), with 14 tickets: BUG-50 to
> BUG-60 and UX-13 to UX-15. BUG-22, BUG-48 and BUG-49 gained criteria. The London-only email
> (`feat/london-email`) is now covered. The render script those runs used is
> back in `docs/audit-fixture`.
> Two corrections. BUG-18 goes from P0 to P1: a comment in `supermarkets.py`
> records that weighed items were per kg in real files from five chains, so
> the 10x error is possible in the code but not known to happen. The 9 px
> overflow left unexplained in Q20 comes from the creatine card (BUG-53).
> Reproduced again today: Q1, Q2, Q3. Other findings were not re-run.
>
> **Re-check, 2026-12-28:** no code change; `main` is still at `a158dfd` and
> its 1,319 tests pass. This run audited the two open branches that change this
> email: `feat/butchers` (#65, 1,329 tests pass) and `feat/vanilla` (#66, 1,323
> pass). Eight findings, Q39 to Q46 in section 2.8, with tickets BUG-43 to
> BUG-49 and UX-12. They should be fixed before those branches merge. The
> findings on `main` were not re-run today.
>
> **Re-check, 2026-12-27:** no code change; `main` is still at `a158dfd` and
> its 1,319 `price-watcher` tests pass. Four findings added, Q35 to Q38, with
> tickets BUG-39 to BUG-42. Q38 was in an earlier audit branch and had been
> left out of this file. All four are confirmed with invented inputs; how often
> real data triggers Q35 and Q36 is to verify. UX-04 is corrected: the saved
> meat state holds only the rows shown, so it cannot tell which deals are new.
> Reproduced again today: Q1, Q2, Q3, Q30 and Q32 (first case). Other findings,
> including size and phone layout, were not re-run.
>
> **Re-check, 2026-12-26:** no code change; `main` is still at `a158dfd`.
> Three new findings, Q32 to Q34, with tickets BUG-36, BUG-37 and BUG-38. All
> three are confirmed in the parser with invented feed rows; how often real
> feeds trigger them is to verify. Reproduced again today: Q1, Q2, Q3, Q15,
> Q16, Q30, Q31 and the "2 ב110" case of Q7. Other findings, including size and
> phone layout, were not re-run.
>
> **Re-check, 2026-12-25:** no code change; `main` is still at `a158dfd`.
> Two new findings, Q30 and Q31, with tickets BUG-34 and BUG-35: coupon-only
> and minimum-basket deals can be shown as open prices. Both are confirmed in
> the parser; whether the scanned chains publish such rows is to verify.
> Reproduced again today: Q1, Q2, Q3, Q4, Q15, Q16 and the "2 ב110" case of Q7.
> Size and phone layout were measured again with a second, larger invented
> fixture (`docs/audit-fixture` on branch `ccr-9ce5ad42-zj728w`): 111,702 bytes
> with 145 meat rows and 52 vacation rows, which is over Gmail's ~102 KB limit,
> and a page 484 px wide on a 375 px screen. Other findings were not re-run.
>
> **Re-check, 2026-12-24:** no code change. `main` is still at `a158dfd`
> (2026-11-14). The parser findings Q1–Q9, Q12, Q15 and Q16 were re-run through
> `_scan_store` and `_finalize_report` and all reproduce. The site-promo,
> vacation, layout and size findings were not re-run.
>
> **Correction: BUG-18 was wrong as written.** It asked to multiply by 10
> whenever `UnitOfMeasure` is "100 גרם". That is right only when `ItemPrice` is
> itself per 100 g. When `ItemPrice` is per kg and only `UnitOfMeasurePrice` is
> per 100 g (149.90 and 14.99), today's output is already correct, and the old
> fix would show a price ten times too high. The ticket now covers both cases.

## How this audit was done, and its limits

- **No email was attached to the audit request**, and none is stored in the
  repository. The audit is of the code that generates the email.
- **No live data.** The sandbox blocks every source (supermarket price portals,
  iHerb, EA, all eight travel sites, the watched shops). A live run produced
  only the "everything failed" email; that email is audited in 2.6.
- **Populated email: feed-shaped fixtures through the real code.** Meat rows
  were written as PriceFull/PromoFull XML (35 items, 8 stores, 5 chains) and
  parsed by `_scan_store` and `_finalize_report`. Vacation deals went through
  `_classify` and `_continent_groups`. Creatine and site promos came from the
  captured pages in `tests/fixtures`. Sims packs were built by hand (21 on sale).
- The fixture uses the condition tags named in the request (`מוג 3`, `ע.מלאי`,
  `ת.קצר`, `ס.בודדים`, `2 ב110`, `מעל 99 ש״ח`). How often each phrasing occurs
  in the real feeds is not known from here.
- Findings are marked **Confirmed** (reproduced in the parser or measured in
  the rendered page) or **To verify** (needs a real feed or a real mail client).
- Measurements: Chromium, 800 px and 375 px viewports. Not checked in Gmail,
  Outlook or Apple Mail.
- Not audited: the optional Facebook Marketplace section (off by default).
- `feat/london-email` is covered in 2.9 with invented data; its live Google
  Flights search was not run.
- `feat/butchers` and `feat/vanilla` are covered in 2.8 only, with invented
  inputs. They were not rendered on a phone or run against the real shops.

## 1. Executive summary

**Verdict: the email is more accurate than a month ago, but it is still a
reference dump, and the meat section still shows some wrong or missing prices.**

The November blockers on pricing are fixed: multi-buy deals are priced per
unit, everything is ranked per kg, cheese and payment-method "discounts" are
gone. What remains:

1. **A price ten times too low could top a table** (not seen in real files). A weighed item whose
   `ItemPrice` is per 100 g is labelled and ranked as a per-kg price. Goose liver at ₪44.90 per
   100 g is shown as "₪44.90 לק״ג" (BUG-18).
2. **Real deals are dropped and shown as "מחיר רגיל".** A quantity limit such
   as "מוגבל ל 2 ק"ג ב 19.90" is read as "2 for ₪19.90", judged inconsistent,
   and discarded (BUG-19).
3. **Deals that are not valid today are shown.** Validity dates are never
   compared with today: promotions that ended on 18/12 and 19/12, and one that
   starts on 27/12, were all rendered on 20/12 (BUG-20).
4. **Likely still clipped by Gmail.** 79 KB with 95 meat rows, 174 KB with 290.
   Each meat row costs about 0.4 KB, so roughly 115 or more meat rows cross
   Gmail's ~102 KB limit once the vacation tables are full (BUG-02).
5. **The vacation table breaks phones.** At 375 px the six-column packages
   table forces the page to 489 px wide, and one deal row is up to 397 px tall
   (BUG-28).
6. **Low signal.** 95 meat rows of which many are regular prices, 21 Sims rows
   repeated daily, 26 vacation rows, about 18 phone screens in total. Nothing
   says what is new or worth acting on today (UX-01, UX-04, UX-10).

What works: `₪` and `$` stay attached to their numbers in RTL, each section has
a failure state and failures reach the subject line, per-kg ranking is
explained in the email, and deal rows carry an end date and branch names.

## 2. QA and bug findings

### 2.1 Pricing and calculation

| # | Finding | Evidence | Status |
|---|---|---|---|
| Q1 | Weighed item priced per 100 g is treated as per kg. `_unit_kg` returns `None` on purpose, but `MeatPromo.kg_per_unit` then falls back to 1 kg for any weighed item. | `כבד אווז טרי במשקל`, `UnitOfMeasure` "100 גרם", 49.90 → 44.90: rendered "₪44.90 לק״ג, −10%", first in its table. Real price ₪449/kg if `ItemPrice` is per 100 g, as in this fixture (`UnitOfMeasurePrice` equals `ItemPrice`). | Confirmed in the parser. Whether feeds carry such rows: to verify |
| Q2 | Quantity-limit text is parsed as a multi-buy deal by `_DESC_DEAL_RE`. The "stated" unit price then contradicts the feed price, so the deal is dropped and the item is listed at its regular price. | `שוקיים עוף טרי מוגבל ל 2 ק"ג ב 19.90 לק"ג` → stated ₪9.95, deal dropped, row shows "₪29.90 · מחיר רגיל". Same for `מוג 3 ב 29.90` and `עד 3 קג ב29.90`. | Confirmed in the parser. Frequency in real feeds: to verify |
| Q3 | Promotion validity is not checked. `PromotionStartDate` is never read; the end date is displayed but not compared with today. | On 20/12 the email showed "עד 18/12" (2 rows), "עד 19/12" (1 row), and a deal starting 27/12 as live (4 rows). | Confirmed in the parser. Whether feeds carry such rows: to verify |
| Q4 | One promotion over several cuts collapses to one row. The dedupe key is (chain, description, price per kg); the first item's name and category win. | `מגשי עוף טרי 3 ב 100` on כרעיים, חזה and כנפיים trays → one row "כרעיים עוף טרי מגש"; the other two cuts appear nowhere. | Confirmed |
| Q5 | A category table can contain no deal. The top 5 by price per kg mixes deals with regular prices, so cheaper regular items push the deal out. | 5 regular rows at ₪25.90–29.90 and one deal at ₪49.90: table "חזה / פילה עוף" shows 5 rows, 0 deals, under the heading "מבצעי בשר". | Confirmed |
| Q6 | The same item of one chain fills several rows when branches differ by a shekel. | `אסאדו בקר טרי עם עצם`: שופרסל on rows 1, 2 and 3 (₪39.95, ₪40.45, ₪40.95), one branch each. | Confirmed |
| Q7 | Conditional prices look like plain prices. For weighed items the multi-buy line is suppressed; "1+1" and spend thresholds have no marker at all. | `אנטריקוט בקר טרי` "2 ב110" → "₪55.00, −63%" with no "2 ק״ג" condition. `אסאדו 1+1` → "₪39.95". `כנפיים עוף 9.90 לקג בקניה מעל 99 ש"ח` → "₪9.90". The condition survives only as raw text under the item name. | Confirmed |
| Q8 | The multi-buy total is printed with the feed's raw decimals. | `DiscountedPrice` 60.0000 → "מבצע 3 ב-₪60.0000". | Confirmed in code. Whether a feed sends 4 decimals: to verify |
| Q9 | End date has no year and no sanity bound. | A promotion ending 2031-12-31 renders "עד 31/12". | Confirmed |
| Q10 | A ₪-priced vacation deal sits in a `$` table, is always sorted last, and is skipped by the price badges. | `רודוס` ₪2,980 per couple is row 13 of 13 in Europe; "₪596 ללילה" under twelve `$` values. | Confirmed |
| Q11 | `DiscountRate` outside 0–100 is ignored silently (possible hundredths-of-percent feeds). | Carried over from November (Q6 there). | To verify against a real feed |
| Q30 | A coupon-only deal is shown as an open price when the coupon flag is nested. The parser reads `AdditionalIsCoupon` only as a direct child of `<Promotion>`. | `אנטריקוט בקר טרי` 149.90 → 99.90 with the flag set to 1: dropped when the flag is a direct child, shown as "₪99.90" when it sits inside `<AdditionalRestrictions>`. | Confirmed in the parser. Which scanned chains nest the flag: to verify |
| Q31 | A structured minimum purchase is ignored. No minimum-purchase or minimum-basket field is read anywhere in the code. | The same item with `<MinPurchaseAmnt>99</MinPurchaseAmnt>` renders "₪99.90" with no condition. | Confirmed in the parser. Field name and use per chain: to verify |
| Q32 | When two promotions on one item share the same text, only the first in the file is used, even if it is unusable or dearer. The (item, text) pair is marked as seen before the price is checked. | `אנטריקוט בקר טרי` 149.90 with two "מבצע בקר" promotions. First one priced 0, second 99.90: shown as "מחיר רגיל" at ₪149.90. First 129.90, second 99.90: shown at ₪129.90. With the order swapped, both show ₪99.90. | Confirmed in the parser. Frequency in real feeds: to verify |
| Q33 | A deal merged across branches shows one branch's regular price and discount for all of them. | The same item at ₪99.90 in two branches, regular price 149.90 in one and 109.90 in the other: one row for both, "−33%". The discount in the second branch is 9%. | Confirmed in the parser. Frequency in real feeds: to verify |
| Q34 | A structured quantity limit is ignored. `MaxQty` is not read anywhere in the code. | `<MaxQty>1</MaxQty>` on the ₪99.90 deal: no limit is stored on the row, so none can be shown. | Confirmed in the parser. Field name and use per chain: to verify |
| Q35 | A pack weight in the promotion text is read as a multi-buy quantity, and the deal is dropped. Same check as Q2, different trigger. | `כנפיים עוף קפוא 5 ק"ג`, 120 → 100, text "כנפיים עוף קפוא 5 ק"ג ב 100": read as 5 for ₪100 (₪20 each), so the row shows "₪24.00 לק״ג · מחיר רגיל" instead of ₪20.00. Same for `מארז 2 ק"ג ב-49.90`. With the text "מבצע כנפיים" the 2 kg deal is kept. | Confirmed in the parser. Frequency in real feeds: to verify |
| Q36 | The creatine top 5 mixes currencies and prints them all as ₪. `pick_cheapest` keeps the main currency; the list does not, and it uses the winner's symbol. | A $6.90 item among ₪ items: the card says "הזול ביותר: ₪21.50", and row 1 below it says "₪6.90". | Confirmed with invented products. Whether iHerb returns mixed currencies: to verify |
| Q37 | The subject counts chains that have no meat deal. It uses `chains_scanned`, which includes chains listed under "רשתות ללא מבצעים". | Three chains scanned, one with a deal: "מבצעי בשר ב-3 רשתות". | Confirmed |
| Q38 | Packages are sorted by price per person, but the first price column is per night. | Rows read $200, $155, $128, $220 per night (totals $600, $620, $640, $660) under "מהזול ליקר". | Confirmed |

### 2.2 Parsing artifacts

| # | Finding | Evidence | Status |
|---|---|---|---|
| Q12 | Raw condition tags are printed as they arrive, in the item name and in the note under it. | `חזה עוף טרי מותג 13 מוג 3` / `חזה עוף מבצע 13 ע.מלאי`; `כרעיים עוף קפוא ס.בודדים`; `… ת.קצר`; `2 ב110`. | Confirmed |
| Q13 | The note repeats the item name. HTML hides it only on an exact match; the plain-text part never hides it. | HTML: `בשר טחון בקר טרי` / `טחון בקר טרי`. Text: `לשון בקר קפואה` on two consecutive lines, every row. | Confirmed |
| Q14 | Text is cut mid-word with no ellipsis. | Item name `[:60]`; promo note `[:60]`; "מה כלול" lines `[:80]` ("…לפי זמינו"); creatine name `[:70]` ("…Unflavored, 1 " loses the weight); flight details `[:90]`; site promo `[:300]` ("…ללא מוצרי הום, משקפי"). | Confirmed |
| Q15 | The most common name for beef bones is filtered out as soup. | `_is_meat_product("עצמות בקר למרק קפוא")` is False; `עצמות בקר` is True. Bones were added in #64. | Confirmed |
| Q16 | Fresh turkey schnitzel is excluded although the turkey-breast rule lists "שניצל". | `_is_meat_product("שניצל הודו טרי")` is False. | Confirmed. Intent to verify |
| Q17 | Site promo text takes in the neighbouring banner. | MyProtein: "Home & Pick up Point Extra 10% on first order \| Code: NEWMYP Premium quality, best price App Exclusive". | Confirmed |
| Q18 | Conditional and dated site promos are presented like site-wide ones. | `NEWMYP` is first-order only; `SINGLES20` text says "בתוקף עד 11.11". Both render as a red "N% הנחה" with a code. | Confirmed |
| Q19 | The subject always says "עד N%", including for a flat discount, and picks the largest number on any site. | "עד 30% הנחה ב-MyProtein" for "30% OFF EVERYTHING". | Confirmed |

### 2.3 Layout and rendering

| # | Finding | Evidence | Status |
|---|---|---|---|
| Q20 | Vacation tables overflow a phone. | 375 px viewport: page width 489 px with the packages table, 427 px with only the flights table. Columns 19/105/93/67/59/66 px. With both vacation tables removed the page is 384 px, still 9 px over; the source was not isolated. | Confirmed |
| Q21 | "מה כלול" is unreadable at phone width. | 67 px column, one or two words per line; rows average 126 px, the tallest is 397 px. | Confirmed |
| Q22 | Total length. | 375 px: 14,428 px (about 18 screens). Meat starts at 2,235 px, vacations at 9,082 px. 800 px: 11,595 px. | Confirmed |
| Q23 | Size against Gmail's limit. | 79,047 bytes with 95 meat rows and 26 vacation rows. 174,245 bytes with 290 meat rows and 51 vacation rows. About 0.4 KB per meat row; other sections 41–54 KB. | Confirmed (measured). Real row count: to verify |
| Q24 | All table styling depends on a `<style>` block. Clients that strip it show unstyled rows and a plain link instead of the deal button. | `_MEAT_CSS`, `_VAC_CSS` in `<head>`. | Confirmed in code. Client behaviour: to verify |
| Q25 | English text in an RTL block is reordered. | "30% OFF EVERYTHING" renders as "OFF EVERYTHING 30%". The condition `<div>` has no `dir="auto"`. | Confirmed |
| Q26 | "No deals" is styled as an error, and the chain is listed twice. | `רשתות ללא מבצעים: סטופ מרקט` in red `#991b1b`; the same chain is in the "רשתות" line. | Confirmed |
| Q27 | Sims table wraps and repeats. | 375 px: "50% הנחה" breaks onto two lines in every row; every name starts "The Sims 4"; prices are `$` in a `₪` email with no note. | Confirmed |
| Q28 | No date, no preheader, no dark-mode declaration. | Header is "דוח יומי" only; no hidden preview text; no `color-scheme` meta. | Confirmed |
| Q29 | Plain-text part is a second full dump. | 614 lines, 38.7 KB; `₪` and numbers inside RTL lines without direction marks. | Confirmed |

### 2.4 Curation numbers from the fixture

| Section | Rows shown | Share of a 375 px email |
|---|---|---|
| Site promos | 4 cards | 0–850 px |
| Creatine | 1 card + top 5 | 850–1,250 px |
| Sims 4 | 21 rows, unchanged from the day before | 1,250–2,235 px |
| Meat | 95 rows in 19 tables | 2,235–9,082 px (47%) |
| Vacations | 16 packages + 10 flights | 9,082–14,428 px (37%) |

### 2.5 Badges and notes in the vacation section

- With two deals in a continent, one row collects three badges
  ("החבילה הכי זולה · הכי משתלם · הכי קצר"). Confirmed.
- "הכי קצר" goes to the first of many 3-night deals. Confirmed.
- The summary card carries a block of method notes (windows per continent,
  price definitions) before the first deal; the legend repeats in both cards.

### 2.6 The failure email (real run, 2026-12-20)

Subject: `דוח יומי: סריקה נכשלה: קריאטין, סימס 4, בשר, חופשות`.

- Technical text reaches the reader: `שגיאה: ProxyError` for ten chains, and
  `Chromium לא מותקן (יש להריץ: playwright install chromium)`.
- Twelve chains are listed one by one with the same reason.

### 2.7 Already tracked elsewhere (not re-ticketed)

| Issue | Topic |
|---|---|
| #19 | Sims 4: only the first 50 packs are scanned |
| #50 | Meat scan area and top 5 per category |
| #65 | Online butchers in the meat tables (open PR) |

### 2.8 Open branches that change this email (2026-12-28)

| # | Branch | Finding | Evidence | Status |
|---|---|---|---|---|
| Q39 | butchers | A packaged item from האחים אהרון can be priced as if it were 1 kg. `scan_aharon` looks for "/ ק"ג" anywhere on the product page, including related products, and that overrides the weight in the name. | `טחון בקר טרי 500 גרם`, on sale at ₪50, on a page that also lists `אנטריקוט ₪180 / ק"ג`: ₪50.00 per kg. Correct: ₪100.00. | Confirmed in the parser. Whether real pages list such prices: to verify |
| Q40 | butchers | Delivery prices do not mention the minimum order or the delivery fee. | מיטמן rows show "משלוח עד הבית" only. The code's own comment records a ₪400 minimum and a ₪50 fee for Herzliya (14/11). | Confirmed |
| Q41 | vanilla | A change of currency is reported as a price drop. The saved state holds the number without its currency. | Saved at 22 (₪), now $6: "ירד מ-$22", and the subject says "ירידת מחיר בוניל ב-iHerb ($6)". | Confirmed. Whether iHerb switches currency: to verify |
| Q42 | vanilla | When one of the two searches fails, the section looks complete. | Extract search returns nothing, paste search works: status "ok", extract missing, "אין שינוי מחיר מאתמול". | Confirmed |
| Q43 | vanilla | If the vanilla scan crashes, the section disappears without a word. | With no vanilla report the subject is "דוח יומי: אין חדש היום" and the header line still lists "וניל". | Confirmed |
| Q44 | vanilla | The subject quotes the cheapest dropped item, not the biggest drop, and has no minimum change. | One item 20.10 → 20, another 100 → 50: the subject says "(₪20)". | Confirmed |
| Q45 | vanilla | The filter lets supplements and sweeteners through as vanilla extract. | `ashwagandha-root-extract-vanilla-60-chewables` and `monk-fruit-extract-vanilla-50-ml` both classify as "תמצית וניל". | Confirmed with invented slugs. Presence in real results: to verify |
| Q46 | vanilla | The vanilla list has no row limit and is printed in full on days with no change. | 40 products give 40 rows and 19,263 bytes, about a fifth of Gmail's ~102 KB. | Confirmed. Real product count: to verify |

`feat/butchers` also adds multi-kg deals such as `4 ק''ג ב50 ש''ח`, shown as
"₪12.50 לק״ג" with the condition only as raw text. BUG-25 covers this, and its
tests should include a butcher row.

#66 targets the default branch, which has no application code, so GitHub shows
90 commits and 151 changed files. The vanilla change itself is one commit and
5 files against `main`.

### 2.9 Findings recovered from earlier audit branches (2026-12-29)

Checked again today with invented inputs, except where the status says otherwise.

| # | Where | Finding | Evidence | Status |
|---|---|---|---|---|
| Q47 | main | "Buy N or more at X" is divided by N. | `בקניית 2 קג ומעלה שוקיים 19.90`, `DiscountedPrice` 19.90, `MinQty` 2, regular 25.90: shown as ₪9.95, −62%. Correct: ₪19.90, −23%. | Confirmed in the parser. Whether feeds publish it this way: to verify |
| Q48 | main | A "1+1" deal with no price fields is listed at its regular price. | `אסאדו 1+1`, `MinQty` 2 only: "₪79.90 · מחיר רגיל". | Confirmed in the parser. Frequency: to verify |
| Q49 | main | A members-only deal with club id 0 is shown as open to everyone. | `כבד עוף ב 14.90 לחברי מועדון`: shown at ₪14.90, no mark. | Confirmed in the parser. Meaning of id 0 per chain: to verify |
| Q50 | main | The creatine card is wider than a phone. | With the vacation tables hidden the page is 385 px at both 360 and 375 px; hiding the creatine block brings it to the screen width. | Confirmed |
| Q51 | main | Small text and small links. | At 360 px, 791 of 1,676 text elements are under 12 px (smallest 10 px) and 83 of 85 links are under 44 px high. | Confirmed |
| Q52 | main | Number and wording slips: flight prices have no thousands separator, counts of one are plural, and the vacation total is not the number shown. | "$1184 לאדם" beside "$2,670"; "1 מבצעים"; "126 דילים" above 52 rows. | Confirmed |
| Q53 | main | Every meat row repeats its full branch list, even when the deal runs in all branches. | Four lines per row at phone width on 38 rows. | Confirmed on 2026-12-19, not re-run |
| Q54 | butchers | Butchers are counted as supermarket chains, and מיט פוינט is listed in red as having no deals on every successful run. | `scan_meatpoint` never sets a sale price, so `scan_and_report` always files it under `chains_empty`. | Confirmed in code |
| Q55 | vanilla | A price per fluid ounce is read as the product price and marked as a sale. | `₪45.30 (₪22.65/fl oz)` → ₪22.65, "on sale". Same with `אונקיית נוזל`. | Confirmed in the parser. Whether iHerb shows this unit: to verify |
| Q56 | vanilla | Vanilla paste priced per ml loses its unit price and sorts last. | A 118 ml paste at ₪118 per 100 ml gets no "ל-100" line. | Confirmed |
| Q57 | london | The cheapest direct flight has no dates, and repeats the line above when it is the cheapest overall. | "הטיסה הישירה הזולה ביותר: $198, Wizz Air · ישירה · לוטון · בלי טרולי." | Confirmed |
| Q58 | london | A site that failed is also named as checked. | "אין כרגע דילים… טרווליסט" and "לא נבדקו היום: טרווליסט" in one email. | Confirmed |
| Q59 | london | Site deals print currency codes and are sorted by the bare number. | "USD 689" for 689.50; ILS 1290 is listed after it, although it is cheaper. | Confirmed |
| Q60 | london | Date spans are wrong outside the default settings. | 29/4 to 2/5 → "29-2.4"; one date → "1-1.5"; 4 nights only → "5-5 ימים". | Confirmed |
| Q61 | london | On a phone the trip table is mostly wrapped detail, and flight times are missing. | At 360 px most of the 12 rows are 136 px tall. A 16-hour two-stop flight looks like a 5.5-hour direct one. | Confirmed |

### 2.10 Dates and feed age (2027-01-01)

| # | Finding | Evidence | Status |
|---|---|---|---|
| Q62 | After New Year, an expired deal looks like one that runs all year. | On 1 January, a deal that ended 2026-12-31 and one ending 2027-12-31 both show "עד 31/12". | Confirmed in the parser. Frequency in real feeds: to verify |
| Q63 | An end date that is not in `YYYY-MM-DD` form is cut to a fragment, and compared as text when branches are merged. | `2026/12/31` shows "עד 2026/"; `20261231` shows "עד 20261". By text order, `02/01/2027` counts as earlier than `31/12/2026`. | Confirmed (merge order: confirmed in code). Whether a scanned chain uses such a format: to verify |
| Q64 | A promotions file up to 7 days old is used with no warning, and can be paired with today's price file. | On 1 January, `PromoFull…-20261225` and `PriceFull…-20270101` are both selected for one store. Neither the HTML nor the text part mentions file dates. | Confirmed in the file selection. How often chains lag: to verify |

## 3. UX and content curation critique

**The email still answers "what did the scan find" and leaves "what should I
do today" to the reader.** Recommendations, in order of value:

1. **Open with "היום שווה לדעת", at most five lines.** One line each: what,
   where, price per unit, why it qualifies (new today, lowest seen, ends
   tomorrow). Candidates: new meat deals against `supermarkets-state.json`,
   a creatine price change, newly discounted Sims packs, the cheapest package
   with luggage. Everything below is reference.
2. **Meat: deals only, one row per chain per cut.** Merge branches of a chain
   into one row with a price range. Show the cheapest regular price as one
   grey benchmark line under the table ("הזול ביותר לא במבצע: ₪61.90, רמי
   לוי") instead of four regular-price rows.
3. **Group cuts into five blocks** (עוף, הודו, בקר, כבש, קפואים) with a
   two-level heading, instead of 19 to 58 equal tables and a paragraph listing
   their names.
4. **Replace raw tags with badges, and put conditions beside the price.**

   | Raw | Badge |
   |---|---|
   | `מוג 3` | מוגבל ל-3 |
   | `ע.מלאי` | עד גמר המלאי |
   | `ת.קצר` | תוקף קצר |
   | `ס.בודדים` | בסניפים נבחרים |
   | `מעל 99 ש״ח` | בקנייה מעל ₪99 |
   | `2 ב110` (weighed) | בקניית 2 ק״ג |
   | `1+1` | 1+1 |

5. **Collapse what did not change.** Sims with no change: one line
   ("21 חבילות במבצע, ללא שינוי"). Creatine with no change: one line with the
   price. Show the full tables only on the day something changes.
6. **Vacations on a phone: one card per deal**, destination and dates on the
   first line, price per night and total on the second, inclusions as one
   comma-separated line.
7. **Move method notes to a footer.** Ranking rules, departure windows and
   price definitions belong at the end, one line each.
8. **Bridge the four themes with one summary strip** under the header: one
   chip per section with its status ("בשר: 12 חדשים", "סימס: ללא שינוי",
   "חופשות: מ-$530 לזוג"). Order sections by what changed today.

## 4. Backlog

Suggested order: BUG-19, BUG-02, BUG-20, BUG-50, BUG-18, BUG-28, BUG-34, BUG-35, BUG-36,
BUG-39, then BUG-43 and BUG-44 (before #65 merges), BUG-56 (before #66 merges), then BUG-21, BUG-22, UX-01, UX-10, BUG-62, then the rest. IDs continue the November numbering; a reused ID
marks a ticket carried over.

---

**Issue Key / ID:** BUG-18
**Title:** Weighed items priced per 100 g are shown and ranked as per-kg prices
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** `_unit_kg` returns `None` for a weighed item whose `UnitOfMeasure` is not 1 kg, but `MeatPromo.kg_per_unit` falls back to `Decimal(1)` whenever `is_weighted` is true. `כבד אווז טרי במשקל` (49.90 → 44.90 per 100 g) renders "₪44.90 לק״ג, −10%" and ranks first.
The same fallback happens to be correct when `ItemPrice` is per kg and only `UnitOfMeasurePrice` is per 100 g, so `UnitOfMeasure` alone cannot decide.
**Expected Behavior:** The basis of `ItemPrice` is worked out by comparing it with `UnitOfMeasurePrice`. A per-100 g price is converted to per kg, a per-kg price is left alone, and an undecidable one is counted as "בלי מחיר לק״ג".
**Acceptance Criteria (AC):**
- Weighed, "100 גרם", `ItemPrice` 49.90 and `UnitOfMeasurePrice` 49.90, promo price 44.90: shows ₪449.00 per kg.
- Weighed, "100 גרם", `ItemPrice` 149.90 and `UnitOfMeasurePrice` 14.99, promo price 99.90: still shows ₪99.90 per kg.
- Weighed, "100 גרם", `UnitOfMeasurePrice` missing or matching neither ratio: `price_per_kg is None`, and a deal is counted in `unpriced_by_category`.
- A weighed item with `UnitOfMeasure` "קילוגרם" or "יחידה" (Osher Ad) is unchanged.
- A test covers all four cases.
- Before the fix ships, weighed "100 גרם" rows in one real PriceFull file per chain are checked to see which basis is used.

---

**Issue Key / ID:** BUG-19
**Title:** Quantity limits in the promotion text are read as multi-buy deals, and the deal is dropped
**Type:** Parser Refactor
**Priority:** P0 - Blocker
**Context & Current Behavior:** `_DESC_DEAL_RE` matches any "N [unit] ב X". `שוקיים עוף טרי מוגבל ל 2 ק"ג ב 19.90 לק"ג` yields a stated price of ₪9.95, which contradicts the feed's ₪19.90, so `_extract_meat_promos` discards the deal. The item then appears as "₪29.90 · מחיר רגיל". Same for `מוג 3 ב 29.90` and `עד 3 קג ב29.90`.
**Expected Behavior:** A number that follows a limit word (מוגבל, מוג, עד, מקס) or a price followed by "לק״ג" is not a multi-buy. The deal is kept at the feed price and the limit becomes a badge.
**Acceptance Criteria (AC):**
- `_desc_unit_price` returns `None` for the three strings above.
- It still returns 55 for `2 ב110` and 13.33 for `3 ק ג ב 40`.
- The שוקיים fixture row renders ₪19.90 with a "מוגבל ל-2 ק״ג" marker.
- Every row dropped by the "stated price" check is logged with its description.

---

**Issue Key / ID:** BUG-20
**Title:** Promotions outside their validity dates are shown as today's deals
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** `_extract_meat_promos` reads the end date for display only and never reads `PromotionStartDate`. On 20/12 the fixture email showed rows marked "עד 18/12" and "עד 19/12", and a promotion starting 27/12.
**Expected Behavior:** Only promotions valid on the scan date are listed.
**Acceptance Criteria (AC):**
- A promotion whose end date is before today is not rendered. On 1 January 2027, one that ended 2026-12-31 is dropped.
- The check runs before branches are merged, so an expired branch is not listed and does not set the row's end date.
- A promotion whose start date is after today is not rendered.
- A promotion with no dates, or unparsable dates, is kept.
- The number of rows removed for each reason is logged.

---

**Issue Key / ID:** BUG-02 (carried over)
**Title:** Daily email can exceed Gmail's size limit and be clipped
**Type:** Bug Fix
**Priority:** P0 - Blocker
**Context & Current Behavior:** Styles moved to a `<style>` block, which cut the per-row cost to about 0.4 KB. The fixture email is 79,047 bytes with 95 meat rows and 174,245 bytes with 290. With full vacation tables (about 54 KB for the other sections), about 115 meat rows reach 102 KB. No size check exists.
**Expected Behavior:** The HTML part stays under 100 KB on every run.
**Acceptance Criteria (AC):**
- `build_daily_payload` measures the HTML and, above 95 KB, trims the lowest-ranked rows per table until it fits, with a "עוד N" note.
- A test builds 60 categories × 5 rows plus full vacation tables and asserts the result is under 100,000 bytes.
- The size of each sent email is logged.
- One real send is opened in Gmail web and the Gmail app with no "View entire message" link.

---

**Issue Key / ID:** BUG-28
**Title:** Vacation tables overflow the screen on phones
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** At 375 px the six-column packages table forces the page to 489 px (flights table alone: 427 px). "מה כלול" gets 67 px, so text wraps at one or two words per line and a row reaches 397 px.
**Expected Behavior:** No horizontal scroll at 360 px. Each deal reads in at most four short lines.
**Acceptance Criteria (AC):**
- At 360 px and 375 px `document.documentElement.scrollWidth` equals the viewport width.
- A package is laid out as a card: destination and dates; price per night and total; inclusions on one comma-separated line; the deal button.
- No deal block is taller than 160 px at 375 px with the audit fixture.
- The layout works without media queries.

---

**Issue Key / ID:** BUG-21
**Title:** A promotion that covers several cuts is reduced to one row
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** `_finalize_report` dedupes deals by (chain, promotion description, price per kg). `מגשי עוף טרי 3 ב 100` on כרעיים, חזה and כנפיים trays keeps only "כרעיים עוף טרי מגש"; the other two cuts are lost.
**Expected Behavior:** Brand variants of one cut merge; different cuts stay separate.
**Acceptance Criteria (AC):**
- The dedupe key includes the category.
- The three-tray fixture yields one row in each of כרעיים עוף, חזה / פילה עוף and כנפיים עוף.
- Two brands of one cut under one promotion still yield one row.

---

**Issue Key / ID:** BUG-22
**Title:** Category tables can show no deal at all, and repeat one chain per branch
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** The top 5 by price per kg mixes deals with regular-price items. Five regular rows at ₪25.90–29.90 hide a ₪49.90 deal, so the table has 0 deals under the heading "מבצעי בשר". Separately, `אסאדו בקר טרי עם עצם` puts שופרסל on rows 1–3, one branch each, a shekel apart.
**Expected Behavior:** Every table shown contains at least its best deal, and a chain appears once per item.
**Acceptance Criteria (AC):**
- A table never renders with zero deal rows.
- Two promotions on one item in one branch give one row at the lower price. Today `פילה מדומה בקר טרי מס 6` at ₪72.90 and, through a 10% department promotion, ₪77.31 fills two rows.
- Rows of one chain and one item merge into one row with a price range ("₪39.95–40.95") and the branch list.
- The header states the split, for example "3 מבצעים · 2 במחיר רגיל".

---

**Issue Key / ID:** BUG-25
**Title:** Conditional prices are displayed as plain prices
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** For weighed items the multi-buy line is suppressed (`multi` requires `not weighted`), so `אנטריקוט בקר טרי` "2 ב110" shows "₪55.00, −63%" with no quantity. `אסאדו 1+1` shows "₪39.95". `כנפיים עוף 9.90 לקג בקניה מעל 99 ש"ח` shows "₪9.90".
**Expected Behavior:** Any price that needs a minimum quantity, a second unit or a spend threshold carries the condition next to the price.
**Acceptance Criteria (AC):**
- A weighed multi-buy shows "בקניית 2 ק״ג".
- A "1+1" or `DiscountRate`-only promotion with `MinQty` above 1 shows the required quantity.
- A description containing "מעל N ש״ח" or "בקניה מעל N" shows "בקנייה מעל ₪N".
- A conditional row cannot be the highlighted first row unless every row in the table is conditional.

---

**Issue Key / ID:** BUG-34
**Title:** Coupon-only deals are shown as open prices when the coupon flag is nested
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** `_extract_meat_promos` builds `promo_fields` from the direct leaf children of `<Promotion>`, so `AdditionalIsCoupon` inside `<AdditionalRestrictions>` is never seen. `אנטריקוט בקר טרי` (149.90 → 99.90, coupon flag 1) is correctly dropped in the flat layout and shown as "₪99.90" in the nested one.
**Expected Behavior:** A coupon-only promotion is excluded in every feed layout.
**Acceptance Criteria (AC):**
- The flag is found at any depth inside `<Promotion>`, whatever the tag case.
- The example is dropped in both layouts, and the item is listed at its regular price.
- With the flag set to 0 in either layout, the deal is kept.
- One real PromoFull file per scanned chain is checked, and the layout it uses is noted in the test fixtures.

---

**Issue Key / ID:** BUG-35
**Title:** Minimum-purchase conditions published as feed fields are ignored
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** No minimum-purchase field is read. `אנטריקוט בקר טרי` with `<MinPurchaseAmnt>99</MinPurchaseAmnt>` renders "₪99.90" with no condition. BUG-25 covers only thresholds written in the description text.
**Expected Behavior:** A deal that needs a minimum basket shows it beside the price, whichever way the feed states it.
**Acceptance Criteria (AC):**
- The field names in use are listed from one real PromoFull file per scanned chain before the fix.
- A value above 0 shows "בקנייה מעל ₪99"; a missing or zero value shows nothing.
- When both the field and the description state a threshold, one badge is shown.
- A deal with a threshold follows the BUG-25 rule on the highlighted first row.

---

**Issue Key / ID:** BUG-36
**Title:** A second promotion with the same text is ignored, hiding the real or better deal
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** `_extract_meat_promos` adds `(code, desc)` to `seen` before it checks the price, so the first promotion in the file wins. `אנטריקוט בקר טרי` (149.90) with two promotions called "מבצע בקר": if the first is priced 0 and the second 99.90, the item is listed as "מחיר רגיל"; if the first is 129.90, the row shows ₪129.90 instead of ₪99.90.
**Expected Behavior:** Unusable promotions never block usable ones, and the cheapest usable promotion for an item and text is shown, whatever the file order.
**Acceptance Criteria (AC):**
- Prices 0 then 99.90, and 99.90 then 0, both give one row at ₪99.90.
- Prices 129.90 then 99.90, and the reverse, both give one row at ₪99.90.
- A cheaper promotion that carries a condition (BUG-25, BUG-35) does not replace an unconditional one; both are kept.
- An identical promotion repeated in the file still gives one row.

---

**Issue Key / ID:** BUG-37
**Title:** Discount percentage from one branch is shown for every branch
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `_finalize_report` merges by chain, promotion text and promo price per kg, and keeps the first branch's regular price. `אנטריקוט בקר טרי` at ₪99.90 in two branches, regular 149.90 and 109.90, becomes one row marked "−33%"; in the second branch the discount is 9%.
**Expected Behavior:** The row never claims a larger discount than every listed branch gives.
**Acceptance Criteria (AC):**
- When regular prices differ, the row uses the lowest regular price, or shows a range ("9%–33%").
- The result does not depend on the order in which branches are scanned.
- When all branches share a regular price, the output is unchanged.

---

**Issue Key / ID:** BUG-38
**Title:** Quantity limits published as a feed field are not shown
**Type:** Parser Refactor
**Priority:** P2 - Medium
**Context & Current Behavior:** `MaxQty` is never read. The ₪99.90 deal with `<MaxQty>1</MaxQty>` is stored with no limit. BUG-03 and BUG-19 cover only limits written in the text ("מוג 3").
**Expected Behavior:** A limit shows as the same badge, whether it comes from the field or the text.
**Acceptance Criteria (AC):**
- The field name and its "no limit" values are checked in one real PromoFull file per scanned chain before the fix.
- A limit of 3 shows "מוגבל ל-3"; missing, zero or "no limit" values show nothing.
- When the field and the text state the same limit, one badge is shown.

---

**Issue Key / ID:** BUG-39
**Title:** A pack weight in the promotion text is read as a multi-buy, and the deal is dropped
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** `_DESC_DEAL_RE` reads "5 ק"ג ב 100" as five units for ₪100. For the packaged item `כנפיים עוף קפוא 5 ק"ג` (120 → 100) that states ₪20 per unit against the feed's ₪100, so `_extract_meat_promos` drops the deal and the item is listed as "₪24.00 לק״ג · מחיר רגיל". `מארז 2 ק"ג ב-49.90` on a 2 kg pack fails the same way. BUG-19 covers limit words only and would not fix this.
**Expected Behavior:** For a packaged item, a quantity in kg that equals the pack weight is the pack, not a number of units.
**Acceptance Criteria (AC):**
- The 5 kg example shows a deal at ₪20.00 per kg, regular ₪24.00.
- `מארז 2 ק"ג ב-49.90` on a 2 kg pack at 69.90 shows a deal at ₪24.95 per kg.
- A weighed item with "2 ק"ג ב 100" is still read as ₪50 per kg.
- A contradiction that is not explained by the pack weight is still dropped, as `test_only_consistent_meat_promos_are_kept` requires.

---

**Issue Key / ID:** BUG-40
**Title:** Creatine top 5 prints prices in other currencies as shekels
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `scan_and_report` sorts all powders by the bare number, and `_creatine_section_html` and `_creatine_section_text` print every row with the cheapest product's symbol. A $6.90 item appears as "₪6.90" in row 1, under a card that says the cheapest is ₪21.50.
**Expected Behavior:** The list holds only products in the currency of the card, so row 1 is always the product on the card.
**Acceptance Criteria (AC):**
- With three ILS products and one USD product, the USD one is not listed.
- Row 1 and the card show the same product and price.
- The HTML and text parts follow the same rule.

---

**Issue Key / ID:** BUG-41
**Title:** The subject counts chains that have no meat deal
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** `build_daily_payload` uses `len(sm.chains_scanned)`, which includes chains with only regular prices. With one chain on sale out of three scanned, the subject says "מבצעי בשר ב-3 רשתות".
**Expected Behavior:** The number in the subject is the number of chains with a deal in the email.
**Acceptance Criteria (AC):**
- Three chains scanned, one with a deal shown: the subject says "מבצעי בשר ברשת אחת".
- With no deals, the subject has no meat phrase.

---

**Issue Key / ID:** BUG-42
**Title:** Packages are sorted by a price that is not the first price shown
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** `_rank` sorts by price per person, and the first price column is "מחיר ללילה". Four couples' packages read $200, $155, $128, $220 per night, so the table looks unsorted under "מהזול ליקר".
**Expected Behavior:** The sort key is the most prominent price, and the caption names it.
**Acceptance Criteria (AC):**
- Either rows are sorted by price per night, or "מחיר החבילה" comes first and is the larger figure.
- The caption states the choice, for example "ממוין לפי מחיר החבילה".
- A test with 3, 4 and 5 night packages checks the order of the prominent price.

---

**Issue Key / ID:** BUG-43
**Title:** A packaged butcher item can be ranked as if it weighed 1 kg (`feat/butchers`)
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** `scan_aharon` searches the whole product page for `_PER_KG_PAGE_RE`. `טחון בקר טרי 500 גרם` at ₪50, on a page whose related products show `אנטריקוט ₪180 / ק"ג`, is listed at ₪50.00 per kg instead of ₪100.00.
**Expected Behavior:** The unit is read from the product's own price block, and never overrides a pack weight that contradicts it.
**Acceptance Criteria (AC):**
- The example shows ₪100.00 per kg.
- An item whose own price block says "/ ק"ג" is still priced per kg.
- With no unit in the price block and no weight in the name, the item has no per-kg price and is not ranked.
- The test uses one saved real product page that has related products.

---

**Issue Key / ID:** BUG-44
**Title:** Delivery prices hide the minimum order and the delivery fee (`feat/butchers`)
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** Butcher rows show only "משלוח עד הבית". For מיטמן the code comment records a ₪400 minimum and a ₪50 fee in Herzliya (14/11), and neither reaches the reader.
**Expected Behavior:** The cost of getting a delivery price is visible where the price is.
**Acceptance Criteria (AC):**
- Each butcher shown has one line with its minimum order and fee, for example "מיטמן: מינימום ₪400, משלוח ₪50".
- מיטמן's values are read from the shop's `all_cities` data for the scanned city, not hard-coded.
- When the values are unknown, the line says "תנאי משלוח: לבדוק באתר".
- The line appears in both the HTML and text parts.

---

**Issue Key / ID:** BUG-45
**Title:** A currency change is reported as a vanilla price drop (`feat/vanilla`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `persist` saves only the number. A product saved at 22 in shekels and now $6 shows "ירד מ-$22", and the subject announces a drop.
**Expected Behavior:** Prices are compared only within one currency.
**Acceptance Criteria (AC):**
- The state stores the currency with each price.
- A product whose currency changed has no "ירד" or "עלה" label and does not reach the subject.
- A state file in the old format loads without an error.

---

**Issue Key / ID:** BUG-46
**Title:** A half-failed vanilla scan looks complete (`feat/vanilla`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `scan_and_report` reports a failure only when both searches return nothing. With the extract search failing, the section shows paste only and says "אין שינוי מחיר מאתמול".
**Expected Behavior:** The reader can tell which half is missing.
**Acceptance Criteria (AC):**
- With one search failing, the section shows the other half and one line such as "חיפוש תמצית וניל נכשל".
- "אין שינוי מחיר" is not printed when a search failed.
- A partial failure is marked in the subject the way other failures are.

---

**Issue Key / ID:** BUG-47
**Title:** A crash in the vanilla scan is silent (`feat/vanilla`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** On an exception `report.vanilla` stays `None`. The section is left out, the subject says "אין חדש היום", and the header line still lists "וניל".
**Expected Behavior:** A crash is shown like any other failed scan.
**Acceptance Criteria (AC):**
- When `vanilla.scan_and_report` raises, the email has the vanilla heading with a failure box.
- The subject includes "סריקה נכשלה: וניל".

---

**Issue Key / ID:** BUG-48
**Title:** The vanilla subject line quotes the wrong item (`feat/vanilla`)
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** `headline` picks the lowest price among dropped items. With drops of 20.10 → 20 and 100 → 50, the subject quotes ₪20.
**Expected Behavior:** The subject quotes the largest percentage drop, and ignores trivial ones.
**Acceptance Criteria (AC):**
- The example quotes the item that fell from ₪100 to ₪50.
- A drop under 3% does not reach the subject.
- A move under 3% has no "ירד" or "עלה" label either: 39.30 → 39.60 is marked as a rise today. The stored price is not updated by it, so slow drift still adds up.

---

**Issue Key / ID:** BUG-49
**Title:** Supplements pass the vanilla filter (`feat/vanilla`)
**Type:** Parser Refactor
**Priority:** P2 - Medium
**Context & Current Behavior:** `_WANTED_RE` accepts any slug with "vanilla" and "extract" in any order. `ashwagandha-root-extract-vanilla-60-chewables` and `monk-fruit-extract-vanilla-50-ml` are listed as "תמצית וניל".
**Expected Behavior:** Only vanilla extract, flavoring and bean paste are listed.
**Acceptance Criteria (AC):**
- Both examples are rejected.
- Exclusions match whole slug words. `lorann-oils-pure-vanilla-extract`, `madagascar-pure-vanilla-extract-steam-distilled` and `olive-nation-vanilla-bean-paste-boil-proof` are kept; today "oil" and "tea" inside other words reject all three.
- `pure-vanilla-extract`, `vanilla-bean-paste` and `vanilla-flavoring` slugs still pass, as in `test_classify_keeps_extract_and_paste_only`.
- The filter is run over one saved real search page, and rejected and accepted names are reviewed.

---

**Issue Key / ID:** UX-12
**Title:** Limit the vanilla section (`feat/vanilla`)
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** Every product found is printed, every day. Forty products take 40 rows and 19,263 bytes, which also worsens BUG-02.
**Expected Behavior:** A short list, and one line when nothing changed.
**Acceptance Criteria (AC):**
- At most five extracts and three pastes, cheapest per 100 first, with "עוד N" when more were found.
- With no price change, the section is one line per kind: the cheapest product and its price per 100.
- A product whose price dropped is listed even when it is outside the limit.

---

**Issue Key / ID:** BUG-03 (carried over)
**Title:** Raw feed condition tags and duplicated names are printed under each item
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** Still as in November: `חזה עוף טרי מותג 13 מוג 3` / `חזה עוף מבצע 13 ע.מלאי`, `כרעיים עוף קפוא ס.בודדים`, `… ת.קצר`. The note repeats the name unless it is identical (`בשר טחון בקר טרי` / `טחון בקר טרי`); the plain-text part repeats it always.
**Expected Behavior:** Tags are removed from names and notes and returned as structured conditions. A note is shown only when it adds information.
**Acceptance Criteria (AC):**
- A function maps `מוג N`, `ע.מלאי`, `ת.קצר`, `ס.בודדים` to condition values and strips them from the text.
- None of those tokens appears in the HTML or text output of the audit fixture.
- A note whose words are all contained in the item name is not printed, in both parts.
- Unknown abbreviations are logged once per run.

---

**Issue Key / ID:** BUG-23
**Title:** "עצמות בקר למרק" is filtered out; turkey schnitzel rule is unreachable
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `_is_meat_product("עצמות בקר למרק קפוא")` is False (the soup exclusion wins), though bones were added in #64. `שניצל הודו טרי` is False although the turkey-breast rule lists "שניצל".
**Expected Behavior:** Bones named "למרק" are kept. The schnitzel rule is either reachable for fresh, uncoated schnitzel or removed.
**Acceptance Criteria (AC):**
- `עצמות בקר למרק`, `עצמות למרק קפוא` and `עצמות מח למרק` pass the filter and land in "עצמות בקר / מח עצם".
- `מרק עוף`, `אבקת מרק בטעם בקר` are still excluded.
- A decision on fresh schnitzel is recorded in `classifier_cases.json` with cases for both species.

---

**Issue Key / ID:** BUG-09 (carried over)
**Title:** Text is cut mid-word with no ellipsis
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** Hard slices: item name 60, promo note 60, "מה כלול" 80 ("…לפי זמינו"), creatine name 70 ("…Unflavored, 1 "), flight details 90, site promo 300 ("…משקפי").
**Expected Behavior:** Text is shortened at a word boundary with "…", and a pack weight or size at the end of a name is kept.
**Acceptance Criteria (AC):**
- One helper does all shortening; no `[:N]` slices on display text remain in `email_sender.py`.
- Output never ends inside a word.
- The creatine name keeps its "(454 g)" or "1 ק"ג" suffix.

---

**Issue Key / ID:** BUG-26
**Title:** End dates have no year and no sanity bound
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** `end_date_display[:5]` prints "עד 31/12" for a promotion ending 2031-12-31.
**Expected Behavior:** An end date more than 60 days away is not shown. A deal ending today or tomorrow is marked.
**Acceptance Criteria (AC):**
- End date over 60 days ahead: no date in the row.
- On 1 January 2027, an end date of 2027-12-31 is not shown as "עד 31/12".
- End date today: "מסתיים היום". Tomorrow: "מסתיים מחר".

---

**Issue Key / ID:** BUG-27
**Title:** Multi-buy total is printed with the feed's raw decimals
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** `bundle_price` is interpolated as received: "מבצע 3 ב-₪60.0000". Per-kg prices are quantized to two places.
**Expected Behavior:** Whole amounts show no decimals, others two.
**Acceptance Criteria (AC):**
- 60.0000 → "₪60"; 89.9 → "₪89.90".
- The same formatter is used for `deal_text` in the text part.

---

**Issue Key / ID:** BUG-29
**Title:** Failure messages show exception names and developer instructions
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** From the real run of 2026-12-20: "אושר עד (שגיאה: ProxyError), דור אלון (שגיאה: ProxyError) …" for ten chains, and "הדפדפן החלופי לא זמין: Chromium לא מותקן (יש להריץ: playwright install chromium)".
**Expected Behavior:** The email gives a short Hebrew reason and groups chains that share it. Technical detail goes to the log.
**Acceptance Criteria (AC):**
- No exception class name or shell command appears in the email.
- Chains with the same reason are grouped: "10 רשתות: שגיאת רשת".
- When every chain fails for one reason, the section shows one line.

---

**Issue Key / ID:** BUG-14 (carried over, narrowed)
**Title:** "No meat deals today" is styled as an error and the chain is listed twice
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** "רשתות ללא מבצעים: סטופ מרקט (אין היום מבצעי בשר)" is red `#991b1b`, the same colour as "רשתות שנכשלו", and the chain is also in the "רשתות" line.
**Expected Behavior:** Failed chains are red. Chains with no deals are grey and listed once.
**Acceptance Criteria (AC):**
- "רשתות ללא מבצעים" uses the muted colour.
- A chain appears in exactly one of: scanned with deals, no deals, failed.

---

**Issue Key / ID:** BUG-30
**Title:** English promo text is reordered inside RTL blocks
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** The site-promo condition `<div>` inherits RTL. "30% OFF EVERYTHING" renders as "OFF EVERYTHING 30%".
**Expected Behavior:** Each condition line takes its direction from its own first strong character.
**Acceptance Criteria (AC):**
- The condition element has `dir="auto"`.
- "30% OFF EVERYTHING" and "EXTRA 11% על כל האתר" both read correctly in a 375 px render.
- The plain-text part wraps LTR runs in direction marks.

---

**Issue Key / ID:** BUG-31
**Title:** Conditional and expired site promos are shown, and headlined, as site-wide discounts
**Type:** Parser Refactor
**Priority:** P2 - Medium
**Context & Current Behavior:** `NEWMYP` ("on first order") renders like a general code. `SINGLES20` carries "בתוקף עד 11.11" in its own text. The MyProtein condition includes the next banner ("Premium quality, best price App Exclusive"). The subject always says "עד N%", here "עד 30% הנחה ב-MyProtein" for a flat 30%.
**Expected Behavior:** Offers limited to first orders, the app or a past date are labelled or dropped, and do not reach the subject.
**Acceptance Criteria (AC):**
- An offer whose text contains "first order", "הזמנה ראשונה", "app", "באפליקציה" gets a condition label and is excluded from the subject.
- An offer whose text states an end date before today is dropped.
- A condition never contains text from a segment that has neither the code nor the percentage.
- The subject says "עד" only when the source text does.

---

**Issue Key / ID:** BUG-32
**Title:** Vacation deals in different currencies share one table
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `_rank` sorts non-USD deals last and `_deal_badges` skips them. `רודוס` at ₪2,980 per couple is row 13 of 13 under twelve `$` rows, shown as "₪596 ללילה".
**Expected Behavior:** Deals are comparable in one currency, or clearly separated.
**Acceptance Criteria (AC):**
- Either prices are converted with a configured rate and the original is shown in small print, or non-USD deals sit under their own sub-heading.
- No table mixes two currency symbols in one price column.

---

**Issue Key / ID:** BUG-33
**Title:** Vacation badges are awarded in groups too small for them to mean anything
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** Asia with two deals: one row gets "החבילה הכי זולה · הכי משתלם · הכי קצר". "הכי קצר" goes to the first of several 3-night deals.
**Expected Behavior:** Badges appear only where they separate deals.
**Acceptance Criteria (AC):**
- No badges in a group of fewer than four deals.
- "הכי קצר" and "הכי ארוך" are not awarded on a tie.
- A row carries at most two badges.

---

**Issue Key / ID:** BUG-16 (carried over)
**Title:** Plain-text part repeats the full dump
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** 614 lines and 38.7 KB in the fixture; 1,520 lines at full scale. Prices sit in RTL lines with no direction marks.
**Expected Behavior:** The text part is a summary: the highlights and one line per section.
**Acceptance Criteria (AC):**
- The text part is under 80 lines with the audit fixture.
- Prices are wrapped in LRM marks.

---

**Issue Key / ID:** BUG-17 (carried over)
**Title:** No dark-mode declaration
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** Light colours are hard-coded and there is no `color-scheme` meta, so clients may invert parts of the email.
**Expected Behavior:** The email declares the schemes it supports.
**Acceptance Criteria (AC):**
- `<meta name="color-scheme" content="light">` and the matching CSS property are present.
- The email is checked in Gmail and Apple Mail dark mode; headers and buttons stay readable.

---

**Issue Key / ID:** UX-01 (carried over)
**Title:** Add a "היום שווה לדעת" highlights block at the top
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** The email opens with site promos and reaches the first meat price at 2,235 px on a phone. Nothing marks what is new or exceptional.
**Expected Behavior:** At most five one-line highlights across all sections, each with item, place, unit price and reason.
**Acceptance Criteria (AC):**
- The block is the first content under the header and has 1 to 5 lines.
- Each line names its reason: "חדש היום", "הכי זול ב-30 יום", "מסתיים מחר", "ירד מ-₪X".
- No highlight is conditional (see BUG-25) or from a failed section.
- With nothing to highlight, the block reads "אין חדש היום" and the sections follow collapsed.

---

**Issue Key / ID:** UX-10
**Title:** Meat tables: deals only, with one regular-price benchmark line
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** Of 95 meat rows in the fixture, a large share are "מחיר רגיל" rows (for example "טחון בקר": 1 deal, 4 regular prices). The section is titled "מבצעי בשר".
**Expected Behavior:** Tables list deals. The cheapest regular price is one grey line under the table, shown only when it beats the best deal or is within 10% of it.
**Acceptance Criteria (AC):**
- Table rows are deals only, at most `PW_TOP_PER_CATEGORY`.
- Benchmark line format: "הזול ביותר לא במבצע: ₪61.90 לק״ג, רמי לוי הרצליה".
- Meat row count for the audit fixture drops below 60.

---

**Issue Key / ID:** UX-11
**Title:** Group meat cuts into five blocks and drop the category index
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** 19 tables in the fixture (58 at full scale), all with the same weight, preceded by a paragraph listing every category name. Fresh and frozen versions of a cut are separate, distant tables.
**Expected Behavior:** Five blocks (עוף, הודו, בקר, כבש ואחרים, קפואים) with cut sub-headings inside.
**Acceptance Criteria (AC):**
- Each block has one heading; cuts inside it use a lighter sub-heading.
- The "קטגוריות: …" paragraph is removed.
- Decorative icons are limited to one per block.

---

**Issue Key / ID:** UX-03 (carried over)
**Title:** Show promotion conditions as badges
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** Depends on BUG-03 and BUG-25. Conditions are raw text today.
**Expected Behavior:** A fixed badge vocabulary, as in the table in section 3.
**Acceptance Criteria (AC):**
- Each condition from BUG-03 and BUG-25 renders as a badge beside the price.
- Badges use one style and at most two appear per row; further ones collapse to "+N".
- The text part prints the same labels in brackets.

---

**Issue Key / ID:** UX-04 (carried over)
**Title:** Collapse sections that did not change; mark what is new
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** Sims 4 prints all 21 discounted packs every day (about 985 px on a phone) under "כל המבצעים הנוכחיים". Creatine prints its card and top 5 beside "ללא שינוי מאז הסריקה הקודמת". Meat deals are never compared with `supermarkets-state.json`, which is written every day. That file cannot be used as it is: `persist` saves only the rows shown (5 of 8 deals in a test), so a deal that moves up into the top 5 would look new.
**Expected Behavior:** Unchanged sections are one line. New items are marked.
**Acceptance Criteria (AC):**
- Sims with no new, ended or changed discount: "21 חבילות במבצע, ללא שינוי" and a store link.
- Creatine with no change: one line with product and price per 100 g.
- A meat deal absent from yesterday's state carries "חדש".
- The state saves every deal found, not only those shown; a deal that was sixth yesterday and is fifth today is not marked "חדש".
- Sims rows drop the "The Sims 4" prefix, and the section notes that prices are in US dollars.

---

**Issue Key / ID:** UX-05 (carried over)
**Title:** Shorter subject, preheader text and a date in the header
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** The fixture subject is 135 characters: "דוח יומי: עד 30% הנחה ב-MyProtein · 21 חבילות סימס 4 במבצע · מבצעי בשר ב-5 רשתות (הרצליה, רמת השרון) · חבילות לזוג מ-$530 · טיסות מ-$49". A phone shows about 40. The header has no date and there is no preheader.
**Expected Behavior:** The subject carries the top highlight; the preheader carries the next two.
**Acceptance Criteria (AC):**
- Subject is at most 60 characters and starts with the first highlight from UX-01.
- A hidden preheader of 80–110 characters follows `<body>`.
- The header shows the date as "יום ראשון, 20/12".
- A failed section still appears in the subject.

---

**Issue Key / ID:** UX-06 (carried over)
**Title:** Summary strip, and method notes moved to a footer
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** Five unrelated topics run in a fixed order with the two longest last. The meat and vacation summary cards each carry a block of scope, ranking and price-definition notes before the first deal. The badge legend repeats in both vacation cards.
**Expected Behavior:** One status chip per section under the header; sections ordered by what changed; notes at the end.
**Acceptance Criteria (AC):**
- A strip under the header has one chip per section with a count or status.
- Sections with changes come first; failed sections come last.
- Each section's summary card is at most two lines; ranking rules, windows and price definitions are in one footer block.
- The badge legend appears once.

---

---

**Issue Key / ID:** BUG-50
**Title:** "Buy N or more at X" is divided by N, showing about half the real price
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** `_per_unit_promo_price` always divides `DiscountedPrice` by `MinQty`. `בקניית 2 קג ומעלה שוקיים 19.90` (19.90, `MinQty` 2, regular 25.90) shows ₪9.95, −62%.
**Expected Behavior:** When the text states a unit price equal to `DiscountedPrice`, that price is used as is and the quantity is shown as a condition.
**Acceptance Criteria (AC):**
- The example shows ₪19.90, −23%, with "בקניית 2 ק״ג ומעלה".
- `2 קג ב 40` with `DiscountedPrice` 40 and `MinQty` 2 still shows ₪20.00.
- Real PromoFull files are searched for this wording, and the count is recorded in the ticket.

---

**Issue Key / ID:** BUG-51
**Title:** "1+1" deals without price fields are listed at the regular price
**Type:** Parser Refactor
**Priority:** P2 - Medium
**Context & Current Behavior:** `אסאדו 1+1` on ₪79.90 with only `MinQty` 2 shows "₪79.90 · מחיר רגיל". The deal is lost with no log line.
**Expected Behavior:** "N+M" in the text is read as a multi-buy: regular × N / (N+M).
**Acceptance Criteria (AC):**
- The example shows ₪39.95, −50%, with a "1+1" badge.
- "2+1" on ₪30.00 shows ₪20.00, −33%.
- A meat promotion dropped for having no usable price is logged.

---

**Issue Key / ID:** BUG-52
**Title:** Members-only deals with club id 0 look open to everyone
**Type:** Parser Refactor
**Priority:** P2 - Medium
**Context & Current Behavior:** `כבד עוף ב 14.90 לחברי מועדון` with `ClubID` 0 shows ₪14.90 with no mark.
**Expected Behavior:** A price that needs a club membership says so.
**Acceptance Criteria (AC):**
- Text containing "לחברי מועדון" gives a "מועדון" badge, and the row cannot be the highlighted first row.
- The meaning of club id 0 is checked in one real file per chain.

---

**Issue Key / ID:** BUG-53
**Title:** Creatine card overflows a phone screen
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** With the vacation tables hidden the page is still 385 px wide at 360 and 375 px. The creatine block is the cause. BUG-28 alone will not remove the sideways scroll.
**Expected Behavior:** The card fits a 360 px screen.
**Acceptance Criteria (AC):**
- With the vacation tables hidden, `scrollWidth` is 360 at 360 px.
- Product names wrap; prices stay on one line.

---

**Issue Key / ID:** BUG-54
**Title:** Number and wording slips in counts and flight prices
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** "$1184 לאדם" beside "$2,670"; "1 מבצעים"; "126 דילים" above 52 rows.
**Expected Behavior:** One money format, correct singulars, and a headline count that matches the rows.
**Acceptance Criteria (AC):**
- 1184 shows "$1,184" in the HTML, the text part and the subject.
- A count of one reads "מבצע אחד" or "מוצר אחד".
- The vacation card says "52 דילים מוצגים מתוך 126".

---

**Issue Key / ID:** UX-13
**Title:** Raise small text and link sizes
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** At 360 px, 791 of 1,676 text elements are under 12 px (smallest 10 px), and 83 of 85 links are under 44 px high. The vacation deal button is 22 px high.
**Expected Behavior:** Text is readable and links can be tapped without zooming.
**Acceptance Criteria (AC):**
- No text is under 12 px; prices and item names are at least 14 px.
- Deal buttons are at least 44 px high at 360 px.
- The email stays within the BUG-02 size limit.

---

**Issue Key / ID:** UX-14
**Title:** Name branches only when the deal is not chain-wide
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** Every meat row prints its branch list, four lines at phone width, even when the deal is in every scanned branch (measured 2026-12-19).
**Expected Behavior:** The branch list appears only when it limits where the shopper can go.
**Acceptance Criteria (AC):**
- A deal in every scanned branch of the chain shows "כל הסניפים שנסרקו".
- Otherwise at most two branches, then "ועוד N".

---

**Issue Key / ID:** BUG-55
**Title:** Butchers are counted as chains, and מיט פוינט is reported in red daily (`feat/butchers`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `scan_meatpoint` never sets a sale price, so the shop is always in "רשתות ללא מבצעים", and the butchers are included in the chain count of the subject.
**Expected Behavior:** Supermarkets and butchers are counted apart, and a source without sale prices is not reported as a problem.
**Acceptance Criteria (AC):**
- The summary shows two counts, for example "7 רשתות · 3 קצביות במשלוח"; the subject counts supermarkets only.
- מיט פוינט is not in the "ללא מבצעים" line after a successful scan.
- A butcher whose scan fails is still in the failure line.

---

**Issue Key / ID:** BUG-56
**Title:** Price per fluid ounce is read as the product price (`feat/vanilla`)
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** `_PER_UNIT_RE` in `creatine.py` does not know `fl oz`. `₪45.30 (₪22.65/fl oz)` becomes ₪22.65 with a sale badge.
**Expected Behavior:** An amount inside the per-unit brackets is never the product price.
**Acceptance Criteria (AC):**
- The example gives ₪45.30, not on sale, ₪76.59 per 100 ml. Same for `אונקיית נוזל`.
- A bracketed unit the parser does not know is ignored.
- The existing creatine tests pass.

---

**Issue Key / ID:** BUG-57
**Title:** Vanilla paste priced per ml has no unit price (`feat/vanilla`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `to_items` accepts only per-100 g for paste. A 118 ml paste loses its ₪118 per 100 ml and sorts last.
**Expected Behavior:** A paste keeps whichever unit price iHerb gives, labelled with its unit.
**Acceptance Criteria (AC):**
- The example shows "₪118 ל-100 מ"ל".
- Pastes are ranked within one unit, and the label matches the figure.

---

**Issue Key / ID:** BUG-58
**Title:** Cheapest direct flight line has no dates and can repeat the line above (`feat/london-email`)
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** `build_payload` keeps the dates of the cheapest flight only. The direct line gives a price, airline and airport, and the reader must search 12 rows for the date.
**Expected Behavior:** The direct line has its dates, and is left out when the cheapest flight is itself direct.
**Acceptance Criteria (AC):**
- Direct flight on another date: the line includes "שבת 1.5 עד רביעי 5.5".
- Cheapest overall is direct: one line only.
- The text part matches.

---

**Issue Key / ID:** BUG-59
**Title:** A failed site is named as checked (`feat/london-email`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** The "אין כרגע דילים" sentence is a fixed list of eight sites. With טרווליסט failed, the email says both that it had no deals and that it was not checked.
**Expected Behavior:** The sentence names only sites that answered.
**Acceptance Criteria (AC):**
- A failed site appears only in "לא נבדקו היום".
- With all sites failed, the email does not claim there are no deals.
- Names come from `vacations._SOURCES`.

---

**Issue Key / ID:** BUG-60
**Title:** Money and date formats in the London email (`feat/london-email`)
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** "USD 689" for 689.50, "ILS 1290" sorted after it by bare number. Spans read "29-2.4", "1-1.5" and "5-5 ימים" outside the default settings.
**Expected Behavior:** The same money format as the flights above, and correct spans.
**Acceptance Criteria (AC):**
- 689.50 USD shows "$690"; 1290 ILS shows "₪1,290".
- Deals are sorted within one currency.
- 29/4 to 2/5 shows "29.4-2.5"; one date shows "1.5"; four nights only shows "5 ימים".

---

**Issue Key / ID:** UX-15
**Title:** Replace the London trip table with a price grid and show flight times (`feat/london-email`)
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** Five columns on a phone make most rows 136 px tall, one word per line. Departure time and duration are collected but never shown.
**Expected Behavior:** One row per departure date, one column per trip length, with flight details written once for the three cheapest.
**Acceptance Criteria (AC):**
- At 360 px the price section is at most 500 px tall with the audit fixture.
- Details show 24-hour departure time and total duration.
- Every combination still links to its search.

---

**Issue Key / ID:** BUG-61
**Title:** End dates in other formats are cut to fragments and compared as text
**Type:** Parser Refactor
**Priority:** P3 - Low
**Context & Current Behavior:** `end_date_display` parses only `YYYY-MM-DD`; anything else is returned raw and cut to five characters. `2026/12/31` shows "עד 2026/" and `20261231` shows "עד 20261". `_finalize_report` compares end dates as strings, so `02/01/2027` counts as earlier than `31/12/2026`.
**Expected Behavior:** Dates are parsed once, when the feed is read, and handled as dates from then on.
**Acceptance Criteria (AC):**
- `2026-12-31`, `31/12/2026`, `2026/12/31` and `20261231`, with or without a time, all give the same date.
- An unreadable date shows no date in the email and is logged.
- A deal ending 31/12/2026 in one branch and 02/01/2027 in another keeps 31/12/2026 as the earlier date.

---

**Issue Key / ID:** BUG-62
**Title:** Week-old promotion files are presented as today's deals
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `_latest_by_store` accepts any file up to `_MAX_FEED_AGE_DAYS` (7) old, and picks price and promotion files separately. On 1 January a 25 December `PromoFull` is paired with a 1 January `PriceFull`, and the email does not say so.
**Expected Behavior:** The reader can tell when a chain's prices are not from today.
**Acceptance Criteria (AC):**
- When a chain's price or promotion file is more than one day old, the meat section shows one line, for example "שופרסל: מחירים מ-25/12".
- Price and promotion files more than one day apart are logged with both dates.
- With files from today or yesterday, nothing is added.
- The line appears in both the HTML and text parts.

## 5. Status of the 2026-11-12 backlog

| ID | Topic | Status on `a158dfd` |
|---|---|---|
| BUG-01 | Bundle total shown as unit price | Fixed. "2 ב110" on ₪149.90 → ₪55.00, −63%. Residual: BUG-25 |
| BUG-02 | Gmail clipping | Reduced, not closed. Carried over |
| BUG-03 | Raw condition tags | Open. Carried over |
| BUG-04 | No unit, mixed units | Fixed (per-kg ranking, pack size shown). Residual: BUG-18 |
| BUG-05 | "1+1" and rate-only promos | Fixed when a rate is given (₪39.95, −50%). Residual: BUG-25, BUG-51 |
| BUG-06 | Payment-method and legal credits | Fixed (`תו זהב` row dropped) |
| BUG-07 | Feed field scale and location | Promotion-level fields are read. Rate scale still to verify (Q11) |
| BUG-08 | Substring misfiling | Fixed for all November cases |
| BUG-09 | Mid-word cuts | Open. Carried over |
| BUG-10 | Price and percent formatting | Fixed. Residual: BUG-27 |
| BUG-11 | Page source in site promos | No fragments in the captured pages. Residual: BUG-31 |
| BUG-12 | "Up to N%" as flat | Fixed in the parser. Subject wording: BUG-31 |
| BUG-13 | Meat table on phones | Fixed (three columns, fits 375 px). Vacations: BUG-28 |
| BUG-14 | Failed chains invisible | Fixed. Residual styling carried over |
| BUG-15 | Inconsistent failure states | Mostly fixed. Residual: BUG-29 |
| BUG-16 | Plain-text part | Open. Carried over |
| BUG-17 | Dark mode | Open. Carried over |
| UX-01 | Highlights block | Open. Carried over |
| UX-02 | Meat by cut | Done (tables per cut). Follow-ups: UX-10, UX-11 |
| UX-03 | Condition badges | Open. Carried over |
| UX-04 | Collapse unchanged sections | Open. Carried over |
| UX-05 | Subject, preheader, date | Open. Carried over |
| UX-06 | Summary strip | Open. Carried over |
| UX-07 | End date and branch | Done. Follow-up: BUG-26 |
| UX-08 | "הכי משתלם" on merit | Done for meat (badge removed). Vacations: BUG-33 |
| UX-09 | Per-row category line and icons | Done. Icons: UX-11 |
