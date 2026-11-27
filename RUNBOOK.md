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

## The 4 images
1. **Cover + news** (`news`, max 3 items): `when`, `source`, `headline` (≤45 chars), `impact` (≤60 chars), `tone` up/down/warn/neutral.
   If there is no real news, use 1–2 items summarising the biggest market moves instead.
2. **Card movers** (`kind: "board"`): **8 rising and 8 falling** single cards, raw AND graded mixed (include both
   wherever the data allows). Filters: £10+, 3+ sales in 7d (daily); 5+ sales in 7d (weekly); 10+ sales in 30d (monthly).
   Use run_market_screen (productType cards, price {min:10}, volume7d/volume30d min, sortBy trend7d/trend30d, desc and asc).
   Each row: name (≤22 chars), grade ("Raw NM", "PSA 10", "ACE 10", "CGC 9.5"...), price, change, sales. No sparklines.
3. **Sealed movers** (`kind: "board"`): **8 rising and 8 falling** sealed products, £5+ with the same sales minimums.
   Each row: name (≤26 chars), price, change, sales (no grade).
4. **Market read** (`kind: "watch"`): 4 items, tags from DON'T CHASE / WATCH / BUY-WATCH / HOLD / CAREFUL / SELL-WATCH,
   one-line `why` (≤55 chars). Ground each in the data or news above.

Data sources (PulseTCG): get_published_report slugs `price-movements-7d-cards-gainers`, `-fallers`,
`price-movements-7d-sealed-gainers`, `-fallers`, `momentum`, `best-sellers`; run_market_screen for 30d windows;
get_price_history for sparklines.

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
X (under 270 characters): "UK Pokémon TCG <Edition> · <date>", a blank line, the top story with a % and a £ price
(e.g. "Mega Charizard X ex PSA 9 +80% to £340"), a blank line, one sealed or faller line with % and £,
a blank line, "Not financial advice. Data: PulseTCG.", then #PokemonTCG #PokemonUK #TCGMarket.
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
