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
2. **Card movers** (`kind: "movers"`): top 3 rising and top 3 falling cards.
   Filters: £10+, 3+ sales in 7d (daily); 5+ sales in 7d (weekly); 10+ sales in 30d (monthly). Each row: name, grade
   (Raw NM / PSA 10 / ACE 10 / CGC…), detail (set + number), price, change %, sales, spark = 30-day daily prices
   from get_price_history (90-day for monthly).
3. **Sealed movers** (`kind: "split"`): 2 rising, 2 falling sealed products with 3+ sales.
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

## Publish
1. Copy PNGs + data.json to `<daily|weekly|monthly>/YYYY-MM-DD/`, commit, `git -c push.negotiate=true push`.
2. Wait until each `https://raw.githubusercontent.com/Moschops21/tcg-x-pulse-images/main/<path>` returns 200.
3. Buffer (organisation "My Organization" 6a2078062febd8f0a195d8f1), X channel PBSTUKTrends `6b0969628541f09ecbc04eaa`:
   create_post with all 4 image URLs in order, mode shareNow. Caption ≤ 280 chars: hook from the top news/move,
   2–3 key numbers, hashtags #PokemonTCG #PokemonUK #TCGMarket.
4. If an Instagram channel is connected in Buffer, post the same 4 images there too (longer caption allowed).
