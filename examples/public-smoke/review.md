# TailScope Weekly Review -- Solana Narrative Rotation

- **Generated:** 2026-12-09 07:06 UTC
- **Data mode: CoinGecko public API**
- **Attribution:** Data: CoinGecko API (https://www.coingecko.com/en/api)

## Headline

Total crypto market cap is $1752.89B (-1.67% in 24h). BTC dominance sits at 54.58%. The largest tracked Solana narrative by market cap is Real World Assets at $68.71B (44.81% of the tracked total).

> Source: `GET /global`, `GET /coins/categories` (CoinGecko API).

## Narrative rotation (tracked Solana narratives)

This is the first snapshot on record, so rotation is read from the API's own 24h market-cap change windows only -- no share history exists yet, and none is invented.

| Rank | Narrative | Market cap | Share of tracked | Share change vs prev | 24h mcap change | 24h volume |
|---|---|---|---|---|---|---|
| 1 | Real World Assets | $68.71B | 44.81% | n/a | +72.95% | $2.22B |
| 2 | Launchpad | $43.42B | 28.32% | n/a | -1.34% | $3.58B |
| 3 | Meme | $17.53B | 11.43% | n/a | -0.96% | $1.25B |
| 4 | Artificial Intelligence | $15.07B | 9.83% | n/a | -3.28% | $1.42B |
| 5 | DePIN | $6.31B | 4.12% | n/a | -1.53% | $325.16M |
| 6 | Payments | $1.41B | 0.92% | n/a | +2.39% | $67.68M |
| 7 | Liquid Staking | $879.48M | 0.57% | n/a | -1.07% | $237.73M |
| 8 | Solana Ecosystem | n/a | n/a | n/a | n/a | n/a |

Tracked total market cap: $153.32B across 8 narratives.

> Source: `GET /coins/categories` (CoinGecko API); share = category market cap / tracked total.

## Top gaining and losing narratives

- **Gaining:** Real World Assets -- market cap +72.95% in 24h (API change window).
- **Gaining:** Payments -- market cap +2.39% in 24h (API change window).
- **Losing:** Artificial Intelligence -- market cap -3.28% in 24h (API change window).
- **Losing:** DePIN -- market cap -1.53% in 24h (API change window).
- **Losing:** Launchpad -- market cap -1.34% in 24h (API change window).

## Long-tail movers (24h)

Top gainers:


Top losers:


> Source: `GET /coins/top_gainers_losers` (CoinGecko API).

## Solana pool highlights (GeckoTerminal via CoinGecko)

Trending pools on Solana:


Newest pools on Solana:


> Source: `GET /onchain/networks/solana/trending_pools`, `GET /onchain/networks/solana/new_pools` (CoinGecko onchain / GeckoTerminal data).

## Data gaps

- GET /coins/top_gainers_losers unavailable (HTTP 401 on /coins/top_gainers_losers)
- GET /onchain/networks/solana/trending_pools unavailable (HTTP 401 on /onchain/networks/solana/trending_pools)
- GET /onchain/networks/solana/new_pools unavailable (HTTP 401 on /onchain/networks/solana/new_pools)

## Methodology and sources

- Narrative set: Solana Ecosystem, Artificial Intelligence, DePIN, Payments, Real World Assets, Meme, Launchpad, Liquid Staking -- matched by id/name against `GET /coins/categories`; narratives absent from the live response are skipped, not estimated.
- Share = category market cap divided by the summed market cap of the tracked narratives present in this run.
- Rotation versus the previous run uses the local snapshot history (`data/snapshots.json`), appended on every run; the first run has no history and says so.
- Market context: `GET /global`. Movers: `GET /coins/top_gainers_losers`. Pools: CoinGecko onchain endpoints for network `solana`.
- This review states data facts only; it is not investment advice.

---
Data: CoinGecko API
