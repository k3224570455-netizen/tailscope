# TailScope Weekly Review -- Solana Narrative Rotation

- **Generated:** 2026-12-09 07:06 UTC
- **Data mode: SYNTHETIC fixture (offline sample data, not live)**
- **Attribution:** Data: CoinGecko API (https://www.coingecko.com/en/api)

## Headline

Total crypto market cap is $2987.65B (+1.27% in 24h). BTC dominance sits at 57.42%. The largest tracked Solana narrative by market cap is Solana Ecosystem at $98.23B (42.06% of the tracked total).

> Source: `GET /global`, `GET /coins/categories` (CoinGecko API).

## Narrative rotation (tracked Solana narratives)

This is the first snapshot on record, so rotation is read from the API's own 24h market-cap change windows only -- no share history exists yet, and none is invented.

| Rank | Narrative | Market cap | Share of tracked | Share change vs prev | 24h mcap change | 24h volume |
|---|---|---|---|---|---|---|
| 1 | Solana Ecosystem | $98.23B | 42.06% | n/a | +2.41% | $5.23B |
| 2 | Meme | $52.35B | 22.41% | n/a | -3.92% | $4.12B |
| 3 | Artificial Intelligence | $41.23B | 17.66% | n/a | +5.87% | $3.12B |
| 4 | Liquid Staking | $15.23B | 6.52% | n/a | -0.87% | $412.35M |
| 5 | Real World Assets | $9.12B | 3.91% | n/a | +0.64% | $212.35M |
| 6 | DePIN | $8.12B | 3.48% | n/a | +1.15% | $312.35M |
| 7 | Payments | $6.12B | 2.62% | n/a | -1.23% | $512.35M |
| 8 | Launchpad | $3.12B | 1.34% | n/a | +4.02% | $112.35M |

Tracked total market cap: $233.54B across 8 narratives.

> Source: `GET /coins/categories` (CoinGecko API); share = category market cap / tracked total.

## Top gaining and losing narratives

- **Gaining:** Artificial Intelligence -- market cap +5.87% in 24h (API change window).
- **Gaining:** Launchpad -- market cap +4.02% in 24h (API change window).
- **Gaining:** Solana Ecosystem -- market cap +2.41% in 24h (API change window).
- **Losing:** Meme -- market cap -3.92% in 24h (API change window).
- **Losing:** Payments -- market cap -1.23% in 24h (API change window).
- **Losing:** Liquid Staking -- market cap -0.87% in 24h (API change window).

## Long-tail movers (24h)

Top gainers:

- Synthetic Gainer One (SG1): +84.21%, price $0.12, 24h volume $1.23M
- Synthetic Gainer Two (SG2): +57.90%, price $2.34, 24h volume $2.35M

Top losers:

- Synthetic Loser One (SL1): -42.17%, price $0.05, 24h volume $987.65K
- Synthetic Loser Two (SL2): -31.55%, price $7.89, 24h volume $3.46M

> Source: `GET /coins/top_gainers_losers` (CoinGecko API).

## Solana pool highlights (GeckoTerminal via CoinGecko)

Trending pools on Solana:

- SYNSOL / SOL -- reserve $1.23M, 24h volume $2.35M
- SYNMEME / SOL -- reserve $456.79K, 24h volume $987.65K

Newest pools on Solana:

- SYNNEW / SOL -- reserve $23.46K, 24h volume $34.57K, created 2026-12-09T05:30:00Z

> Source: `GET /onchain/networks/solana/trending_pools`, `GET /onchain/networks/solana/new_pools` (CoinGecko onchain / GeckoTerminal data).

## Methodology and sources

- Narrative set: Solana Ecosystem, Artificial Intelligence, DePIN, Payments, Real World Assets, Meme, Launchpad, Liquid Staking -- matched by id/name against `GET /coins/categories`; narratives absent from the live response are skipped, not estimated.
- Share = category market cap divided by the summed market cap of the tracked narratives present in this run.
- Rotation versus the previous run uses the local snapshot history (`data/snapshots.json`), appended on every run; the first run has no history and says so.
- Market context: `GET /global`. Movers: `GET /coins/top_gainers_losers`. Pools: CoinGecko onchain endpoints for network `solana`.
- This review states data facts only; it is not investment advice.

---
Data: CoinGecko API
