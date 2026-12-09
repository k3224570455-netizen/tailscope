# TailScope Weekly Review -- Solana Narrative Rotation

- **Generated:** 2026-12-09 10:49 UTC
- **Data mode: CoinGecko pro API**
- **Attribution:** Data: CoinGecko API (https://www.coingecko.com/en/api)

## Headline

Total crypto market cap is $1749.37B (-1.50% in 24h). BTC dominance sits at 55.79%. The largest tracked Solana narrative by market cap is Real World Assets at $69.01B (44.67% of the tracked total).

> Source: `GET /global`, `GET /coins/categories` (CoinGecko API).

## Narrative rotation (tracked Solana narratives)

This is the first snapshot on record, so rotation is read from the API's own 24h market-cap change windows only -- no share history exists yet, and none is invented.

| Rank | Narrative | Market cap | Share of tracked | Share change vs prev | 24h mcap change | 24h volume |
|---|---|---|---|---|---|---|
| 1 | Real World Assets | $69.01B | 44.67% | n/a | +73.47% | $2.22B |
| 2 | Launchpad | $44.02B | 28.49% | n/a | -0.26% | $3.90B |
| 3 | Meme | $17.70B | 11.45% | n/a | -0.55% | $1.18B |
| 4 | Artificial Intelligence | $15.13B | 9.79% | n/a | -3.59% | $1.46B |
| 5 | DePIN | $6.36B | 4.12% | n/a | -1.19% | $341.14M |
| 6 | Payments | $1.39B | 0.90% | n/a | +0.00% | $69.35M |
| 7 | Liquid Staking | $888.40M | 0.58% | n/a | -0.66% | $231.06M |
| 8 | Solana Ecosystem | n/a | n/a | n/a | n/a | n/a |

Tracked total market cap: $154.50B across 8 narratives.

> Source: `GET /coins/categories` (CoinGecko API); share = category market cap / tracked total.

## Top gaining and losing narratives

- **Gaining:** Real World Assets -- market cap +73.47% in 24h (API change window).
- **Gaining:** Payments -- market cap +0.00% in 24h (API change window).
- **Losing:** Artificial Intelligence -- market cap -3.59% in 24h (API change window).
- **Losing:** DePIN -- market cap -1.19% in 24h (API change window).
- **Losing:** Liquid Staking -- market cap -0.66% in 24h (API change window).

## Long-tail movers (24h)

Top gainers:


Top losers:


> Source: `GET /coins/top_gainers_losers` (CoinGecko API).

## Solana pool highlights (GeckoTerminal via CoinGecko)

Trending pools on Solana:

- LIANG / SOL -- reserve $34.13K, 24h volume $879.93K
- CLAUDIA / SOL -- reserve $569.15K, 24h volume $1.42M
- RUMORS / SOL -- reserve $17.65K, 24h volume $2.97M
- QI / SOL -- reserve $81.68K, 24h volume $129.49K
- BITCAT / SOL -- reserve $31.83K, 24h volume $1.46M
- Poppy / SOL -- reserve $18.31K, 24h volume $495.24K
- FUNNY / SOL -- reserve $39.87K, 24h volume $42.48K
- mihao / SOL -- reserve $212.28K, 24h volume $332.88K

Newest pools on Solana:

- Injeolmi / SOL -- reserve $1.49K, 24h volume $736.03, created 2026-12-09T10:48:40Z
- Block / SOL -- reserve $324.44, 24h volume $174.68, created 2026-12-09T10:48:39Z
- MAYHEM / SOL -- reserve $2.01K, 24h volume $264.38, created 2026-12-09T10:48:38Z
- JOSE / SOL -- reserve $13.63K, 24h volume $6.05K, created 2026-12-09T10:48:32Z
- JOSE / SOL -- reserve $0.09, 24h volume $0.05, created 2026-12-09T10:48:32Z
- JOSE / SOL -- reserve $0.00, 24h volume $0.03, created 2026-12-09T10:48:32Z
- YECK / SOL -- reserve $57.43, 24h volume $363.34, created 2026-12-09T10:48:30Z
- HDG / SOL -- reserve $1.44K, 24h volume $220.67, created 2026-12-09T10:48:28Z

> Source: `GET /onchain/networks/solana/trending_pools`, `GET /onchain/networks/solana/new_pools` (CoinGecko onchain / GeckoTerminal data).

## Data gaps

- GET /coins/top_gainers_losers unavailable (HTTP 400 on /coins/top_gainers_losers)

## Methodology and sources

- Narrative set: Solana Ecosystem, Artificial Intelligence, DePIN, Payments, Real World Assets, Meme, Launchpad, Liquid Staking -- matched by id/name against `GET /coins/categories`; narratives absent from the live response are skipped, not estimated.
- Share = category market cap divided by the summed market cap of the tracked narratives present in this run.
- Rotation versus the previous run uses the local snapshot history (`data/snapshots.json`), appended on every run; the first run has no history and says so.
- Market context: `GET /global`. Movers: `GET /coins/top_gainers_losers`. Pools: CoinGecko onchain endpoints for network `solana`.
- This review states data facts only; it is not investment advice.

---
Data: CoinGecko API
