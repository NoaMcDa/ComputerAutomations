# Daily deals email: QA and UX audit

Date: 2026-12-12, re-checked 2026-12-13, 2026-12-14 and 2026-12-15. Scope: the combined daily email ("דוח יומי") built by
`build_daily_payload` in `price-watcher/src/price_watcher/email_sender.py`,
on `main` @ `a158dfd`. This replaces the audit of 2026-11-12 (`34164d0`);
section 5 lists what happened to each ticket from that audit.

## Re-check 2026-12-15

**Verdict: nothing has changed since 2026-12-12, so the audit stands as
written. All 21 tickets in section 4 are open (14 BUG, 7 UX).**

- `main` is still at `a158dfd`, #65 at `6ad918c`, #66 at `93c768f` and
  `feat/london-email` at `46b0680`. No issue or pull request was updated
  after 2026-11-22.
- Nothing was rendered or measured again today, and no email was attached to
  this run. All figures below are from the 2026-12-12 run on fixture data.
- Nothing here touches the sending schedule or frequency.

## Re-check 2026-12-14

**Verdict: nothing has changed since 2026-12-12, so the audit stands as
written. All 21 tickets in section 4 are open (14 BUG, 7 UX).**

- `main` is still at `a158dfd` (#64, 2026-11-14). #65 is still open at
  `6ad918c` and #66 at `93c768f`. `feat/london-email` is still at `46b0680`
  with no pull request. The last push to any code branch was on 2026-12-04,
  and no issue or pull request was updated after 2026-11-22.
- Nothing was rendered or measured again today, because the code is
  identical. All figures below are from the 2026-12-12 run.
- No email was attached to this run either. The audit is still based on
  fixture data put through the real parsers and renderer, not on a real sent
  email. Whether the sandbox can reach the data sources was not re-tested
  today.
- Nothing here touches the sending schedule or frequency.

## Re-check 2026-12-13

**Verdict: nothing has changed since 2026-12-12, so the audit stands as
written. All 21 tickets in section 4 are open (14 BUG, 7 UX).**

- `main` is still at `a158dfd` (#64, 2026-11-14). #65 is still open at
  `6ad918c` and #66 at `93c768f`. `feat/london-email` is still at `46b0680`
  with no pull request. The last push to any code branch was on 2026-12-04,
  and no issue or pull request was updated after 2026-11-22.
- Nothing was rendered or measured again today, because the code is
  identical. All figures below are from the 2026-12-12 run.
- No email was attached to this run either, and the sandbox still blocks
  every data source (checked today: the two price-feed hosts, Carrefour,
  iHerb and EA all refused). The audit is still based on fixture data put
  through the real parsers and renderer, not on a real sent email.
- Nothing here touches the sending schedule or frequency.

## How this audit was done, and its limits

- **No email was attached to the audit request.** The email was rebuilt from
  the code.
- **No live data.** The sandbox's network policy blocks every source (price
  feeds, iHerb, EA, the shop home pages, the travel sites). The email was
  rendered from fixture data pushed through the real parsers and the real
  renderer: two supermarket chains (41 items, 41 promotions, 8 stores), one
  failed chain, 7 vacation sites plus one failed, 26 Sims packs, 5 creatine
  products, 5 shops. Item names and promotion texts copy the style of the real
  feeds, including the tags named in the request (`מוג 3`, `ע.מלאי`, `ת.קצר`,
  `ס.בודדים`, `2 ב110`, `מעל 99 ש"ח`).
- Findings are marked **Confirmed** (seen in the rendered fixture email or
  measured in Chromium at 375 px and 900 px) or **To verify** (read from the
  code; needs a real feed).
- The fixture email: 78,439 bytes of HTML, 541 lines of plain text, 38 meat
  rows in 21 tables, 54 vacation rows.
- Nothing here touches the sending schedule or frequency.

## 1. Executive summary

**Verdict: the email is now accurate about price per kg, but it still shows
deals the reader cannot get, and it is too long to scan.**

Since November the meat section was rebuilt: one table per cut, ranked by
price per kg, multi-buy prices divided correctly, non-deals filtered, failed
chains named. Those were the worst defects and they are fixed. What remains:

1. **Deals that are not available are ranked first.** A promotion that ended
   two days ago is listed. A promotion that starts in nine days is listed. A
   price that needs a ₪99 or ₪200 basket ranks first in its table and gets the
   green "cheapest" row, and in one case the condition appears nowhere.
2. **Gmail clips the email on a normal-size day.** At 100 meat rows the HTML is
   102,591 bytes, at Gmail's limit of about 102 KB. The vacation section is
   last, so it is the part hidden.
3. **The vacation tables do not fit a phone.** At 375 px the page is 467 px
   wide. The email is right-to-left, so the columns pushed off-screen are the
   prices.
4. **The subject line is 174 characters.** Phones show about 40.
5. **Raw feed text is still printed.** `מוג 3`, `ע.מלאי ת.קצר`, `ס.בודדים` and
   `2 ב110 מוג 3` appear as they arrive, next to an item name they repeat.
6. **Nothing says what matters today.** There is no highlights block. Sims 4
   and creatine print their full lists when nothing changed. On a phone the
   email is 14,613 px long (about 18 screens); meat starts 2,855 px down and
   vacations 7,322 px down.

## 2. QA and bug findings

### 2.1 Data integrity and pricing

| # | Finding | Evidence from the fixture email | Status |
|---|---|---|---|
| Q1 | Expired promotions are listed. No date is compared with today anywhere in `supermarkets.py`. | `שוקיים עוף טרי` ₪19.90, "בתוקף עד 10/12/2026", in an email dated 12/12. It is row 1 of its table. | Confirmed |
| Q2 | Promotions that have not started are listed. `PromotionStartDate` is never read. | `צלעות כבש טרי` ₪129.90, −24%, starts in 9 days ("החל מ-1.1"). | Confirmed |
| Q3 | Minimum-basket conditions are not read (`MinPurchaseAmnt`). The conditional price is ranked as a plain price. | `חזה עוף טרי` ₪19.90 with "בקניה מעל 99 ש"ח" is row 1 of חזה / פילה עוף. `עוף טרי שלם` ₪9.90 needs a ₪200 basket; its description is "עוף שלם", so the condition is not shown at all. | Confirmed |
| Q4 | Per-customer limits are not read (`MaxQty`). They appear only when the chain typed them into the text. | `מוג 3`, `מוג 2 ק"ג` | Confirmed |
| Q5 | Weighed multi-buy deals hide the quantity. `deal_text` is built only for packaged items (`multi = not weighted and …`). | `אנטריקוט בקר טרי` ₪55.00 per kg, −63%: you must buy 2 kg for ₪110. `אסאדו 1+1` shows ₪39.95, −50%. `כרעיים עוף` ₪13.33 needs 3 kg. The only hint is the raw description. | Confirmed |
| Q6 | Vacation deals not priced in dollars are sorted after every dollar deal (`_rank`), so they are cut once a continent has enough dollar deals. | A ₪299 package to Rome was dropped; 15 dollar packages from $716 were shown. | Confirmed |
| Q7 | `DiscountRate` above 100 is ignored. Some chains may publish hundredths of a percent (2310 = 23.10%); a rate-only promotion would then be dropped with no trace. | `_per_unit_promo_price`: `0 < discount_rate < 100` | To verify against a real feed |
| Q8 | A promotion marked for club id `0` passes as a public deal even when its text says "לחברי מועדון". | `כבד עוף ב 14.90 לחברי מועדון` listed with no club mark | To verify (what club id 0 means per chain) |
| Q9 | Multi-buy totals print the feed's raw number, so decimals vary. | "מבצע 2 ב-₪50" next to ₪65.80 | Confirmed |

### 2.2 Parsing artifacts

| # | Finding | Evidence | Status |
|---|---|---|---|
| Q10 | Condition tags are printed raw in the name and the note line. | `חזה עוף טרי מוג 3` / `חזה עוף טרי ע.מלאי ת.קצר`; `אנטריקוט טרי 2 ב110 מוג 3`; `גרון הודו קפוא ס.בודדים` | Confirmed |
| Q11 | The note line repeats the item name. HTML hides it only when the two strings are identical; the text part never hides it. | HTML: `בשר בקר טחון טרי` / `בשר בקר טחון טרי ס.בודדים`. Text: `כנפיים עוף טרי` printed twice. | Confirmed |
| Q12 | `ס.בודדים` ("selected branches") is printed beside a branch list that names every scanned branch. | `גרון הודו קפוא ס.בודדים` · 4 of 4 branches | Confirmed |
| Q13 | Text is cut mid-word with no ellipsis: `item_name[:60]`, `desc[:60]`, text part `[:50]` and `[:90]`, creatine `[:70]`, site promo `[:300]` / `[:200]`. | `…ארוז בואקום משק עו`; `Unflavored, 17.9 o`; `1.32 lb (60`; `…ללא מוצרי הום, משקפי` | Confirmed |
| Q14 | Singular forms are wrong in the text part and the ranking note. | "(1 מוצרים)", "1 מבצעים לא נכללו בדירוג" | Confirmed |
| Q15 | English promo text inside the right-to-left card is reordered, and repeats the percentage and code shown above it. | "30% הנחה" then "OFF EVERYTHING 30%"; "EXTRA 5% OFF \| USE CODE: APP5" under a `APP5` chip | Confirmed |

### 2.3 Layout and rendering

| # | Finding | Evidence | Status |
|---|---|---|---|
| Q16 | HTML reaches Gmail's clipping limit. No test guards the size. | 20 cuts × 5 rows: 102,591 bytes. 30 × 5: 124,617. 40 × 5: 147,068. Vacations at 54 rows take 33,507 bytes; Sims 12,123. | Confirmed (sizes measured; the limit is Gmail's documented ~102 KB) |
| Q17 | Vacation tables have six columns and overflow at phone width. | 375 px viewport: page width 467 px. Columns 19/105/93/48/59/62 px. "מה כלול" is 48 px wide, one word per line, with bullets on empty lines; rows are about 165 px tall. | Confirmed |
| Q18 | Without the vacation tables the page still overflows by 8 px. | 383 px at 375 px | Confirmed |
| Q19 | Every meat row repeats the full branch list. | "הרצליה מרכז · מורשה (רמת השרון) · סניף ים (הרצליה) ועוד 1" on all 38 rows; 4 lines each at phone width. Average row 78 px. | Confirmed |
| Q20 | Subject line length. | 174 characters: `דוח יומי: עד 30% הנחה ב-MyProtein · 2 חבילות סימס 4 חדשות במבצע, עד 50% הנחה · מבצעי בשר ב-2 רשתות (הרצליה, רמת השרון) · חבילות לזוג מ-$716 · טיסות מ-$99 · סריקה נכשלה: אתרים` | Confirmed |
| Q21 | The subject says "עד 30%" for a flat 30% discount. | `headline.append(f"עד {best_promo.discount_pct}% …")` | Confirmed |
| Q22 | No date in the body, no preheader, no `color-scheme` declaration. | Header is "דוח יומי" only | Confirmed |
| Q23 | Plain-text part is a full copy of the dump with no direction marks. | 541 lines | Confirmed |
| Q24 | Packs new on sale are listed twice in the Sims section. | `The Sims 4: Seasons` under "חדש במבצע" and again under "כל המבצעים הנוכחיים (22)" | Confirmed |

### 2.4 Outside the email, noticed during the audit

- The test suite contacts the live travel sites: 8 hosts were requested during
  `pytest`. The 1,319 tests pass, but they should not depend on the network.
- Issue #50 is still open although the README describes its scope (Herzliya
  and Ramat HaSharon, Bareket, top 5 per category) as done. Issue #19 is open
  too: a code comment says the Sims links were fixed and checked on 11/11; the
  50-pack limit remains.

## 3. UX and content curation critique

**The meat section now answers "what is the cheapest per kg for each cut". The
email as a whole still does not answer "what should I look at today".**

1. **Open with "היום שווה לדעת".** At most five lines across all topics: what,
   where, price with unit, and why it is there (new today, ends tomorrow,
   lowest seen). Everything below is reference. Meat state is already saved
   daily (`supermarkets-state.json`) and never read, so "new today" is cheap to
   add.
2. **Only list what the reader can buy at that price.** Expired and future
   promotions go. A price with a basket minimum, a quantity or a customer limit
   carries a badge next to the price, and cannot take the green "cheapest" row
   from an unconditional price.
3. **Replace raw tags with a fixed badge vocabulary.**

   | Raw | Badge |
   |---|---|
   | `מוג 3`, `MaxQty` | מוגבל ל-3 |
   | `ע.מלאי` | עד גמר המלאי |
   | `ת.קצר` | תוקף קצר |
   | `ס.בודדים` | בסניפים נבחרים |
   | `מעל 99 ש"ח`, `MinPurchaseAmnt` | בקנייה מעל ₪99 |
   | `2 ב110`, weighed | 2 ק״ג ב-₪110 |
   | `1+1` | 1+1 |

4. **Cut the repeated lines.** When a deal is in every scanned branch of the
   chain, say "כל הסניפים" (or nothing). Drop the note line when it adds no
   information beyond the name and the badges. This removes 3 to 5 lines per
   row on a phone.
5. **Collapse what did not change.** Sims 4 with no change: one line. Creatine
   with no change: one line with the price. Today both print full lists (22
   packs; 5 products) every day.
6. **Give vacations a phone layout.** Two lines per deal instead of six
   columns: destination, dates and price on the first; site, luggage and the
   link on the second. "מה כלול" repeats "טיסה · מלון" on every package and can
   shrink to the exceptions.
7. **Bridge the five topics.** Shops, a supplement, game packs, butchery and
   holidays share one page with five visual styles. A status strip under the
   header (one chip per topic: "2 חדשים", "ללא שינוי", "נכשל") and one card
   style would make it one product. Sections with changes go first.
8. **A subject that names one thing.** The best single item and its price, in
   50 characters; the rest moves to a preheader.

## 4. Backlog

Order of work: BUG-18, BUG-19, BUG-02, BUG-21, UX-05, then the rest. Keys
continue the November numbering; tickets carried over keep their key.

---

**Issue Key / ID:** BUG-18
**Title:** Expired and not-yet-started promotions are listed as today's deals
**Type:** Bug Fix
**Priority:** P0 - Blocker
**Context & Current Behavior:** `_extract_meat_promos` stores `PromotionEndDate` for display only and never reads `PromotionStartDate`. In the fixture email dated 12/12, `שוקיים עוף טרי` ₪19.90 is row 1 of its table with "עד 10/12", and `צלעות כבש טרי` ₪129.90 (−24%) starts in 9 days.
**Expected Behavior:** A promotion is listed only when today is between its start and end, inclusive.
**Acceptance Criteria (AC):**
- Start and end are read in both feed layouts (`PromotionStartDate` / `PromotionStartDateTime`, `PromotionEndDate` / `PromotionEndDateTime`).
- A promotion that ended yesterday or starts tomorrow is absent from the email; one that ends today is present.
- A promotion with no dates is kept.
- The item of a dropped promotion still competes at its regular price.
- The scan log counts promotions dropped as expired and as not started, per chain.

---

**Issue Key / ID:** BUG-19
**Title:** Basket minimums and customer limits are not read, so conditional prices rank as plain prices
**Type:** Parser Refactor
**Priority:** P0 - Blocker
**Context & Current Behavior:** `MinPurchaseAmnt` and `MaxQty` are never read. `חזה עוף טרי` ₪19.90 "בקניה מעל 99 ש"ח" is row 1 of its table with the green row. `עוף טרי שלם` ₪9.90 needs a ₪200 basket and its description is only "עוף שלם", so the email shows no condition at all.
**Expected Behavior:** Each deal carries structured conditions, taken from the feed fields first and from the text second. A conditional price is labelled next to the price.
**Acceptance Criteria (AC):**
- `MeatPromo` has `min_basket` and `max_qty`, filled from `MinPurchaseAmnt` and `MaxQty` on the promotion or the item.
- Both fixture rows show "בקנייה מעל ₪99" / "בקנייה מעל ₪200" beside the price, in the HTML and the text part.
- A row with a basket minimum never gets the highlighted first-row style while an unconditional row exists in the table.
- Unit tests cover: field only, text only, both, neither.

---

**Issue Key / ID:** BUG-02 (reopened)
**Title:** Daily email reaches Gmail's size limit and is clipped
**Type:** Bug Fix
**Priority:** P0 - Blocker
**Context & Current Behavior:** Moving the meat styles to a `<style>` block helped, but vacations were added since (33,507 bytes for 54 rows). Measured: 100 meat rows give 102,591 bytes; 150 rows 124,617; 200 rows 147,068. No test checks the size. Vacations are last, so they are what Gmail hides.
**Expected Behavior:** The HTML part stays under 90 KB on the largest day the settings allow.
**Acceptance Criteria (AC):**
- A test builds the payload with the maximum rows (all categories × `PW_TOP_PER_CATEGORY`, 70 vacation rows, 50 Sims packs) and asserts under 90,000 UTF-8 bytes.
- When content would exceed the budget, the lowest-ranked rows are cut and one line says how many.
- Sims and vacation rows use classes from a `<style>` block, as the meat rows do.

---

**Issue Key / ID:** BUG-20
**Title:** Weighed multi-buy deals show a per-kg price without the quantity you must buy
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** `multi` requires `not weighted`, so `deal_text` is empty for weighed items. `אנטריקוט בקר טרי` shows ₪55.00 and −63% (real deal: 2 kg for ₪110). `אסאדו 1+1` shows ₪39.95, −50%. `כרעיים עוף` shows ₪13.33 (3 kg for ₪40).
**Expected Behavior:** Every deal with `MinQty` above 1 states the quantity and total under the price, with the unit.
**Acceptance Criteria (AC):**
- Weighed: "2 ק״ג ב-₪110.00". Packaged: "2 ב-₪50.00". Same price as regular with `MinQty` 2: "1+1".
- The three fixture rows show their rule in the HTML and the text part.
- Totals always print two decimals.

---

**Issue Key / ID:** BUG-21
**Title:** Vacation tables overflow on phones and hide the price columns
**Type:** Bug Fix
**Priority:** P1 - High
**Context & Current Behavior:** The packages and flights tables have six columns. At 375 px the page is 467 px wide; in a right-to-left page the hidden part is the left side, which holds "מחיר ללילה" and "מחיר החבילה". "מה כלול" is 48 px wide and wraps one word per line; rows are about 165 px tall. Without these tables the page still overflows by 8 px.
**Expected Behavior:** No sideways scroll at 375 px. Each deal is a two-line block on narrow screens.
**Acceptance Criteria (AC):**
- At 375 px, `scrollWidth == clientWidth` for the whole email.
- A vacation row is at most 90 px tall with a 30-character hotel name.
- Price is visible without scrolling in every row.
- "מה כלול" lists only what differs from the default (flight + hotel); luggage keeps its own short line.
- Checked in Gmail (Android, iOS) and Apple Mail.

---

**Issue Key / ID:** BUG-03 (carried over)
**Title:** Raw feed condition tags are printed in item names and notes
**Type:** Parser Refactor
**Priority:** P1 - High
**Context & Current Behavior:** No code handles the tags. Rendered today: `חזה עוף טרי מוג 3`, `חזה עוף טרי ע.מלאי ת.קצר`, `בשר בקר טחון טרי ס.בודדים`, `אנטריקוט טרי 2 ב110 מוג 3`, `אנטריקוט מיושן 25% הנחה מוג 2 ק"ג`.
**Expected Behavior:** A normaliser strips known tags from display text and returns them as structured conditions that feed the badges of UX-03.
**Acceptance Criteria (AC):**
- `parse_conditions(text) -> (clean_text, conditions)` with a table-driven tag list.
- None of `מוג N`, `ע.מלאי`, `ת.קצר`, `ס.בודדים`, `N ב-M` appears in a rendered name or note.
- Variants are tested: `ע. מלאי`, `מוג' 3`, `מוגבל ל-4 ק"ג ללקוח`, `2 ב 110`, `2ב110`.
- Unknown trailing tokens are logged so the list can grow.

---

**Issue Key / ID:** BUG-22
**Title:** Vacation deals not priced in dollars are sorted last and dropped
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** `_rank` sorts by `(currency != "USD", price)`. A ₪299 package to Rome was cut while 15 dollar packages from $716 were shown. Nothing in the email says deals were left out for their currency.
**Expected Behavior:** Deals in ₪, € and £ are compared with dollar deals at a stated rate, and keep their own currency on display.
**Acceptance Criteria (AC):**
- Ranking uses a dollar value from a configured or fetched rate; the rate and its date appear in the section note.
- The ₪299 fixture package ranks first in Europe.
- If no rate is available, the email states how many deals were left out and why.

---

**Issue Key / ID:** BUG-23
**Title:** The note line repeats the item name
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** HTML hides the promotion text only when it equals the name exactly, so `בשר בקר טחון טרי` is followed by `בשר בקר טחון טרי ס.בודדים`. The text part has no check: `כנפיים עוף טרי` and `לשון בקר קפואה` are printed twice.
**Expected Behavior:** The note shows only what the name and badges do not already say.
**Acceptance Criteria (AC):**
- After BUG-03 cleaning, a note whose words are all in the item name is not rendered, in HTML and in text.
- A note with new information (`מבצע סוף שבוע`) is kept, without the repeated name.

---

**Issue Key / ID:** BUG-09 (carried over)
**Title:** Text is cut mid-word with no ellipsis
**Type:** Bug Fix
**Priority:** P2 - Medium
**Context & Current Behavior:** Slices at `[:60]`, `[:50]`, `[:90]`, `[:70]`, `[:300]`, `[:200]`. Rendered: `…ארוז בואקום משק עו`, `Unflavored, 17.9 o`, `1.32 lb (60`, `…ללא מוצרי הום, משקפי`.
**Expected Behavior:** Truncation ends at a word boundary with "…".
**Acceptance Criteria (AC):**
- One shared helper is used at every call site; `_truncate` already exists in `email_sender.py` and can be extended.
- Strings at or under the limit are unchanged.
- No rendered string ends inside a word or an open bracket.

---

**Issue Key / ID:** BUG-24
**Title:** Shop promo detail line is misordered and repeats the headline
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** The detail `<div>` has no direction, so "30% OFF EVERYTHING" renders as "OFF EVERYTHING 30%". The line also repeats what the card already shows: "EXTRA 5% OFF | USE CODE: APP5" under "5% הנחה" and an `APP5` chip. The subject prints "עד 30%" for a flat discount.
**Expected Behavior:** The detail line reads in its own direction and adds only conditions.
**Acceptance Criteria (AC):**
- The detail element has `dir="auto"`.
- A detail that contains nothing beyond the percentage and code is not rendered.
- The subject uses "עד" only when the promotion is tiered.

---

**Issue Key / ID:** BUG-25
**Title:** Wrong singular forms in counts
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** "(1 מוצרים)" in the text part; "1 מבצעים לא נכללו בדירוג" in the ranking note. The HTML table header already handles it ("מוצר אחד").
**Expected Behavior:** Counts of one use the singular.
**Acceptance Criteria (AC):**
- One helper formats item and deal counts; "מוצר אחד", "מבצע אחד".
- Used in the text part and in `_ranking_note`.

---

**Issue Key / ID:** BUG-07 (carried over, narrowed)
**Title:** Confirm the scale of `DiscountRate` and the meaning of club id 0 per chain
**Type:** Parser Refactor
**Priority:** P2 - Medium
**Context & Current Behavior:** Price fields are now read from the promotion or the item. Two points are still unverified: a rate above 100 is ignored, so a rate-only promotion published as 2310 would vanish; and club id `0` is treated as "everyone" although `כבד עוף ב 14.90 לחברי מועדון` passes with it.
**Expected Behavior:** Both rules are confirmed on one saved PromoFull file per chain.
**Acceptance Criteria (AC):**
- One sample file per chain is in the test data.
- Rates above 100 are converted per the confirmed scale, or counted in the log.
- Club deals show a "מועדון" badge or are excluded, per chain rule.

---

**Issue Key / ID:** BUG-16 (carried over)
**Title:** Plain-text part repeats the full dump with no direction marks
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** 541 lines in the fixture. Lines such as `מחיר רגיל ₪59.90 לק״ג · הנחה 33%` have no direction marks.
**Expected Behavior:** The text part carries the highlights and one summary line per section.
**Acceptance Criteria (AC):**
- Under 80 lines on a full-size day.
- Every price is wrapped in U+200E.

---

**Issue Key / ID:** BUG-17 (carried over)
**Title:** No dark-mode declaration
**Type:** Bug Fix
**Priority:** P3 - Low
**Context & Current Behavior:** Colours are fixed for a light theme and there is no `color-scheme` meta. Not checked in real clients.
**Expected Behavior:** The email declares its schemes and stays legible in both.
**Acceptance Criteria (AC):**
- `<meta name="color-scheme" content="light dark">` and `supported-color-schemes` are present.
- Gmail and Apple Mail dark-mode screenshots show body text at 4.5:1 or better.

---

**Issue Key / ID:** UX-01 (carried over)
**Title:** Add a "היום שווה לדעת" highlights block at the top
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** The email opens with shop cards, creatine and 22 Sims rows. On a phone the first meat deal is 2,855 px down and the first vacation deal 7,322 px down.
**Expected Behavior:** At most five one-line highlights across all topics, first thing after the header.
**Acceptance Criteria (AC):**
- 1 to 5 items; each states what, where, price with unit and a reason ("חדש היום", "מסתיים מחר", "הנמוך ביותר שנצפה").
- Only unconditional, currently valid deals qualify (BUG-18, BUG-19).
- Selection rules are documented and tested.
- With nothing to show the block reads "אין חדש היום".

---

**Issue Key / ID:** UX-03 (carried over)
**Title:** Show promotion conditions as badges
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** Conditions exist only as raw text in a grey note. A conditional price looks like any other. Depends on BUG-03 and BUG-19.
**Expected Behavior:** Small badges beside the price from a fixed list: מוגבל ל-N, עד גמר המלאי, תוקף קצר, בסניפים נבחרים, בקנייה מעל ₪N, מועדון, 1+1.
**Acceptance Criteria (AC):**
- Badges come from structured conditions, never from free text.
- At most 3 per row; the rest collapse to "+N".
- Badge styles live in the `<style>` block (size budget of BUG-02).

---

**Issue Key / ID:** UX-04 (carried over)
**Title:** Collapse sections that did not change; mark what is new
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** Creatine prints its box and top five with "ללא שינוי מאז הסריקה הקודמת". Sims prints all 22 packs on sale, and the 2 new ones twice. Meat rows have no "new" mark although `supermarkets-state.json` is written daily and never read.
**Expected Behavior:** Unchanged sections are one line. Changed items are listed once and marked.
**Acceptance Criteria (AC):**
- Sims with no change: "22 חבילות במבצע · ללא שינוי". Otherwise only new, ended and changed packs; no pack appears twice.
- Creatine with no change: one line with the price per 100 g and the link.
- Meat deals absent from yesterday's state carry "חדש".
- A first run with no state shows the full view without marks.

---

**Issue Key / ID:** UX-05 (carried over, raised)
**Title:** Shorter subject, a preheader, and the date in the header
**Type:** UX Enhancement
**Priority:** P1 - High
**Context & Current Behavior:** The fixture subject is 174 characters and joins six clauses with " · ". The header says "דוח יומי" with no date. There is no preheader.
**Expected Behavior:** The subject names the best single item; the preheader carries the next two; the header shows the date.
**Acceptance Criteria (AC):**
- Subject is at most 50 characters and names one deal with its price. A failed section adds at most "· תקלה ב-N סריקות".
- A hidden preheader of 60 to 90 characters.
- The header shows weekday and date in Hebrew.
- A test asserts the length with every section populated.

---

**Issue Key / ID:** UX-10
**Title:** Stop repeating the branch list on every meat row
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** All 38 rows carry "הרצליה מרכז · מורשה (רמת השרון) · סניף ים (הרצליה) ועוד 1", four lines at phone width. `ס.בודדים` is printed beside a list of every branch.
**Expected Behavior:** Branches are named only when the deal is not chain-wide.
**Acceptance Criteria (AC):**
- A deal found in every scanned branch of its chain shows no branch list (or "כל הסניפים").
- Otherwise up to 2 branches, then "ועוד N".
- Average meat row height at 375 px is 56 px or less (78 px now).

---

**Issue Key / ID:** UX-08 (carried over)
**Title:** Give the highlighted row on merit
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** The first row of each table is green. In the fixture it goes to a basket-minimum price, to an expired deal and to "2 kg for ₪110". A table with one row is highlighted too.
**Expected Behavior:** The highlight marks the cheapest price a shopper can get without conditions.
**Acceptance Criteria (AC):**
- Rows with a basket minimum, club or quantity condition cannot be highlighted while an unconditional row exists.
- No highlight in a single-row table.

---

**Issue Key / ID:** UX-06 (carried over)
**Title:** Status strip and one card style for all topics
**Type:** UX Enhancement
**Priority:** P2 - Medium
**Context & Current Behavior:** Five topics follow in a fixed order, each with its own look: grey cards, a green box, three coloured boxes, dark-headed tables, a badge legend. The subtitle lists the topics with no status. A failed chain or travel site is reported only inside its section.
**Expected Behavior:** A strip of chips under the header, one per topic with its status, then sections in one style, changed ones first.
**Acceptance Criteria (AC):**
- Each chip shows topic and status ("2 חדשים", "ללא שינוי", "נכשל חלקית").
- Partial failures (one chain, one travel site) show in the chip.
- All sections share heading, card and muted-line styles.

## 5. Status of the November tickets

| Key | Topic | Status on `a158dfd` |
|---|---|---|
| BUG-01 | Multi-buy total shown as unit price | Fixed. Remainder is BUG-20. |
| BUG-02 | Gmail clipping | Reopened above. |
| BUG-03 | Raw condition tags | Open, carried over. |
| BUG-04 | Prices without a unit | Fixed: all tables rank and show price per kg. |
| BUG-05 | "1+1" and rate-only promotions | Fixed for the price; the label is BUG-20. |
| BUG-06 | Payment-method discounts and legal credits | Fixed by a deny-list. |
| BUG-07 | Field location and scale | Location fixed; scale carried over. |
| BUG-08 | Substring matching of cuts | Fixed: whole-word rules, 77 cut labels, classifier tests. |
| BUG-09 | Mid-word truncation | Open, carried over. |
| BUG-10 | Price and percent formatting | Fixed except multi-buy totals (BUG-20). |
| BUG-11 | Page-source fragments in shop promos | Fixed in the fixture pages. |
| BUG-12 | "Up to N%" as flat | Partly: detection exists; the subject is BUG-24. |
| BUG-13 | Meat table on phones | Fixed for meat (three columns). Vacations are BUG-21. |
| BUG-14 | Scan coverage and failed chains | Fixed. |
| BUG-15 | Inconsistent empty and failed states | Mostly fixed; folded into UX-06. |
| BUG-16, BUG-17 | Text part; dark mode | Open, carried over. |
| UX-01, UX-03, UX-04, UX-05, UX-06, UX-08 | Highlights, badges, collapsing, subject, strip, highlight on merit | Open, carried over. |
| UX-02 | Meat by cut | Done. |
| UX-07 | End date and branches | Done; the noise it added is UX-10. |
| UX-09 | Per-row category line | Done. |
