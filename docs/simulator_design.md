# Simulator design notes (Week 1)

## Units
- Prices are **integer ticks**; quantities are **integer shares**; cash is integer ticks x shares.
  No floating point in matching or accounting.

## Matching rules
- **Price priority**: better prices match first (highest bid, lowest ask).
- **Time priority**: at the same price, the earlier order matches first.
- A trade happens at the **resting (maker) order's** price.
- **Limit orders** match immediately if they cross, and any remainder rests in the book.
- **Market orders** are immediate-or-cancel: unfilled remainder is discarded and never rests.
- **Cancels** only work on the caller's own resting orders; other requests are ignored.

## Time
Discrete steps. In each step every agent acts once, in a **random but seeded** order, and sees
the book as it is at that moment (agents act one after another, not simultaneously).

## Randomness
One seed per run. `numpy.random.SeedSequence(seed)` spawns an independent random stream for the
market (acting order) and one for each agent, so changing one agent never changes another's
random numbers. Same seed gives an identical day (tested).

## Simplifications (state these in the README)
- One asset, no fees, no latency, no margin: cash and inventory may go negative.
- Self-trades allowed.
- The Week 1 market has only noise traders, so the price is close to a random walk. It does
  **not** yet show fat tails or volatility clustering (that is the Week 2 realism check).

## What the tests guarantee
- Matching follows price-time priority and trades at the maker price.
- Cancelled or filled orders never trade again.
- Cash and shares are conserved across every trade (also rebuilt independently from the trade log).
- The book is never crossed (best bid is always below best ask).
- The same seed reproduces the same day; different seeds differ.
- Agents cannot cancel each other's orders.
- A noise-only market has no systematic drift (regression test for a real bug found in Week 1).

## Bug log
- **Week 1: downward price drift.** The reference price was floored with `//` and prices were
  truncated, which biased every order downward by about half a tick. The price fell from 1000 to
  about 720 over 5000 steps. Found by looking at the plot. Fixed with an exact midpoint and random
  rounding, and covered by `test_noise_only_market_has_no_systematic_price_drift`.
