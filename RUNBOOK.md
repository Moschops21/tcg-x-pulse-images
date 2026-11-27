# UK Pokémon TCG Market Pulse — runbook

Builds a **4-image carousel** (1080×1350 PNG) from PulseTCG data and posts it to X via Buffer.
Editions: **Daily Pulse**, **Weekly Pulse**, **Monthly Pulse**.

## Hard rules
- **Never include the owner's personal portfolio, inventory or sales.** Market data only.
- News = UK news plus global news that moves UK prices (grading policy changes such as PSA/CGC/ACE,
  UK retail restocks/discounts, Pokémon Center UK, set releases/reprints, UK shows). Skip US-only promos.
  Check X and websites. Use WebSearch mode "extended" if standard results look thin.
- Keep each image light: one idea per image, short lines. If render.py prints OVERFLOW, cut text.
- Branding: logo.png (the PBSTUK logo) is drawn in every header and large on the cover; the footer always starts with @PBSTUKTrends (render.py adds it). Not financial advice wording stays in the footer.

## The 4 images (ENGLISH PRODUCT ONLY)
Every product on every image must be English (run_market_screen languages ["English"]). No Japanese, Chinese or other languages.
1. **News + what's affecting the market** (top-level `news`, max 3 items): `when`, `source`, `headline` (≤45 chars),
   `impact` (≤60 chars, with a % or £ figure), `tone` up/down/warn/neutral. If there is no real news, use 1–2 items
   explaining the biggest market moves.
2. **Raw cards** (`kind: "board"`, title "Raw", accent "cards"): 8 rising + 8 falling raw English cards
   (excludeGraded true, price {min:10}). Rows: name (≤26 chars), price, change, sales, spark. No grade field.
3. **Graded cards** (`kind: "board"`, title "Graded", accent "cards"): 8 rising + 8 falling graded English cards
   (price {min:20}; screen without excludeGraded and keep only rows where `grading` is not null). Rows: name (≤26 chars), spark,
   grade ("PSA 10", "ACE 9", "CGC 9.5", "BGS 8.5"), price, change, sales.
4. **Sealed product** (`kind: "board"`, title "Sealed", accent "product"): 8 rising + 8 falling English sealed products,
   price {min:5}. EXCLUDE sealed promo cards: drop any row whose name ends in "(Sealed)" or whose set name contains "Promos".
   Rows: name (≤28 chars), price, change, sales, spark.
Sales minimums: 3+ in 7 days (daily), 5+ in 7 days (weekly; graded may drop to 3+ if fewer than 8 qualify),
10+ in 30 days (monthly; graded may drop to 5+). If fewer than 8 qualify, lower the sales minimum one step and note it in the
subtitle, never pad with non-English or sealed promo cards.

**Price line on every row (required).** Each board row needs `"spark"`: the daily values from
get_price_history (period "7d" for DAILY, "30d" for WEEKLY, "90d" for MONTHLY) using the row's productId. That is 48 lookups;
PulseTCG rate-limits, so call at most 8 at a time and, if it answers "busy" or "a lot of lookups", wait about 60 seconds
(e.g. `sleep 60` in Bash) and retry the failed ones. Write each list into data.json as soon as it arrives. render.py prints
`NOSPARK <names>` for any board missing lines; that counts as a failure, so fetch them and render again. render.py adds
"· line = 7 days" / "30 days" / "90 days" to the board subtitles automatically.

Data source (PulseTCG): run_market_screen with game pokemon, languages ["English"], sortBy trend7d (or trend30d monthly), desc for risers and asc for fallers.

## Build
Use `daily/2026-11-27/data.json` as the exact template. Set `edition`, `stem`
(`uk-pokemon-<daily|weekly|monthly>-YYYY-MM-DD`), `date`, `lead_sub`, `news`, `slides`.

```
python3 render.py data.json OUT/      # needs playwright + /usr/bin/google-chrome
```
Every page must print `ok`. Look at all 4 PNGs before posting.

## News check (UK focus, everything that can move prices)
UK news plus global news that moves UK prices; skip US-only promos, deals and events. Run separate WebSearch
queries per area (mode "extended" when thin or breaking) and WebFetch key pages to confirm dates:
1. Grading: PSA, CGC, Beckett, ACE (UK), TAG. Watch for cards or rarities no longer accepted, policy or price
   changes, and pauses. (E.g. on 25 Nov 2026 PSA stopped grading English gold Mega Hyper Rares and PSA slabs rose 20–80%.)
2. Print/quality issues: defects, misprints, recalls, counterfeit warnings.
3. UK supply: Pokémon Center UK drops/delays/restocks; Smyths, Argos, GAME, Tesco, Asda, WHSmith, Zatu,
   Magic Madhouse, Chaos Cards, Amazon UK; reprints; HotUKDeals.
4. Releases and reveals: English and Japanese sets, release dates, pre-releases, UK promos.
5. Demand: UK regionals, EUIC London, Worlds, influencers, tie-ins, record auctions.
6. Market plumbing: eBay UK, Cardmarket, Vinted fees/policy, Royal Mail, UK import VAT, GBP vs USD/JPY.
7. X and forums: use a claim only if an official or reputable source confirms it.
8. Explain movers: for every big mover, search its name AND its rarity/grader/set.
Never quote articles, never invent news.

## Captions (always include £ prices)
X caption = an ANALYTIC REVIEW of the period, not a list (MUST be ≤ 275 characters; count with Python len() and trim):
- Line 1: "UK Pokémon TCG <Edition> · <date>".
- Para 2: the main story and what it did to prices, as cause → effect with numbers and a £ price
  (e.g. "PSA ending English gold Mega grading split the market: slabs +44–80% (MCX ex PSA 9 £340), raw only +3–11%.").
- Para 3: the second theme in one line: what else moved and why (e.g. "30th Anniv promos sliding (Ditto −34%).
  Black Friday dragging new sealed; older packs firming."). Daily = yesterday's news + this week's moves;
  weekly = the week's trend + one thing to watch next week; monthly = the month's trend + the outlook for the new month.
- Last lines: "NFA · Data: PulseTCG" then "#PokemonTCG".
Use short forms to fit (MCX = Mega Charizard X, ETB, PC = Pokémon Center, SIR, IR). Explain, don't just report.
Instagram (if connected): the same lines plus 1–2 more movers with £ prices and 5–8 hashtags.
Alt text for each image lists the items with % and £.

## Posting time
Posts go out at **09:00 UK time**. Call Buffer get_account for the current time and the UTC offset, then create_post
with mode customScheduled and dueAt <today>T09:00:00<offset>. If 09:00 has already passed, use mode shareNow.
After creating, get_post must show status scheduled, sending or sent, not error.

## Publish
1. Copy PNGs + data.json to `<daily|weekly|monthly>/YYYY-MM-DD/`, commit, `git -c push.negotiate=true push`.
2. Prefer commit-pinned image URLs (`https://raw.githubusercontent.com/Moschops21/tcg-x-pulse-images/<commit-sha>/<path>`, sha from `git rev-parse HEAD` after pushing). The `main` URL can serve a cached old copy for ~5 minutes when a file is overwritten.
   Wait until each `https://raw.githubusercontent.com/Moschops21/tcg-x-pulse-images/main/<path>` returns 200.
3. Buffer (organisation "My Organization" 6a2078062febd8f0a195d8f1), X channel PBSTUKTrends `6b0969628541f09ecbc04eaa`:
   create_post, schedulingType automatic, all 4 image URLs in order with alt text, timed as in "Posting time", caption as in "Captions".
4. If an Instagram channel is connected in Buffer, post the same 4 images there too (longer caption allowed).
