# TailScope — Solana Narrative Rotation Tracker & Weekly Review Generator

TailScope watches how money rotates between the big Solana narratives and
writes the weekly review for you. Give it one command and it pulls live
category, global-market, movers and Solana onchain-pool data from the
CoinGecko API, computes each tracked narrative's share of the tracked
total, compares it with the previous run's snapshot, and produces two
ready-to-read outputs:

- **`out/review.md`** — an auto-written weekly review in Markdown:
  headline, rotation table, top gaining/losing narratives, long-tail
  movers, Solana pool highlights, methodology and sources.
- **`out/dashboard.html`** — the same data as a single self-contained
  HTML page (inline CSS, CSS bar charts, no external assets).

Every figure carries its source endpoint. Missing data is reported as an
explicit gap — TailScope never invents numbers, and share rotation is
only claimed against snapshots it actually recorded.

Built for the **Superteam Earn "Long Tail" hackathon — Analytics, Data &
Media track (CoinGecko data)**. This project was built from 1 Dec for
this hackathon, as a separate, standalone project from any other entry
by the same author: different product (market-narrative analytics and
media generation, not per-token due diligence), different outputs, and
its own codebase.

## Quick start

Requirements: Python 3.10+ (standard library only — zero third-party
dependencies, nothing to pip-install).

```bash
git clone <this-repo-url> tailscope
cd tailscope

# configure your key (see Setup)
cp .env.example .env   # then paste your CoinGecko API key

# live run
python -m tailscope

# offline run on the bundled synthetic fixture (no network, no key)
python -m tailscope --fixture fixtures/tailscope_fixture.json

# run the offline tests
python tests/test_offline.py
```

Options: `--out-dir DIR` (default `out`), `--data-dir DIR` (default
`data`, holds the `snapshots.json` share history appended on every run).

## Setup

1. Get a CoinGecko API key (a free Demo key works in public mode; an
   Analyst/Pro key unlocks the onchain endpoints at full rate limits).
2. Copy `.env.example` to `.env` and set `COINGECKO_API_KEY=<your key>`,
   or export it in your shell. `.env` is git-ignored; never commit a key.
3. Run `python -m tailscope`. On startup it prints a safe key-shape
   diagnostic (presence, length, `CG-` prefix, whitespace — never the
   key itself), then writes `out/review.md` and `out/dashboard.html`.
4. Optional automation: the bundled GitHub Actions workflow
   (`.github/workflows/run-tailscope.yml`) runs the tool manually via
   `workflow_dispatch` using the repository secret `COINGECKO_API_KEY`,
   uploads `out/` as an artifact and commits the outputs back to
   `examples/live/`.

Without a key, TailScope falls back to the public CoinGecko API base;
endpoints that require a key (notably the onchain pool endpoints) then
appear as explicit data gaps in the outputs.

## How CoinGecko API is used

Base URL with a key: `https://pro-api.coingecko.com/api/v3`,
authenticated with the `x-cg-pro-api-key` header. Without a key:
`https://api.coingecko.com/api/v3`. Data: CoinGecko API.

| Endpoint | Used for |
|---|---|
| `GET /coins/categories` | Market cap, 24h volume and 24h market-cap change for every category; the tracked narratives are matched from this response |
| `GET /global` | Market context: total market cap, BTC/ETH/SOL dominance, 24h market-cap change |
| `GET /coins/top_gainers_losers` | Long-tail movers section (top gainers and losers, 24h). If this endpoint is unavailable on the caller's API plan, the section is derived from `GET /coins/markets` (top 250 by market cap ranked by 24h change) and the review states which source was used |
| `GET /onchain/networks/solana/trending_pools` | Trending Solana pools (GeckoTerminal data via CoinGecko onchain) |
| `GET /onchain/networks/solana/new_pools` | Newest Solana pools, with reserve, 24h volume and creation time |

Derived figures (computed locally, methodology stated in every output):
narrative share = category market cap ÷ summed market cap of the tracked
narratives present in the run; share rotation = current share minus the
previous snapshot's share in `data/snapshots.json`.

## How Solana is used

- **Narrative lens:** the tracked category set is Solana-centric —
  Solana Ecosystem itself plus the narratives that drive Solana activity
  (Artificial Intelligence, DePIN, Payments, Real World Assets, Meme,
  Launchpad, Liquid Staking) — matched by id/name against the live
  `/coins/categories` response, so the tracker follows the narratives
  Solana users actually rotate between.
- **Onchain Solana data:** trending and newest pools come from
  CoinGecko's onchain (GeckoTerminal) endpoints pinned to
  `network=solana`, surfacing pool names, reserves, 24h volumes and pool
  creation times for Solana DEXs.
- **SOL context:** SOL dominance from `/global` is reported alongside
  BTC dominance in the market-context section.

## Screenshots

From the live Pro-API run published under `examples/live/`
(GitHub Actions, 2026-12-09 10:54 UTC):

![TailScope overview](docs/overview.png)

![Narrative rotation](docs/rotation.png)

![Long-tail movers and Solana pools](docs/movers.png)

## Repository layout

```
tailscope/            the package (client, analysis, render, cli)
tests/                offline fixture-driven tests
fixtures/             synthetic fixture in CoinGecko API response shape
examples/             sample outputs (fixture + public-API smoke run)
data/                 snapshots.json share history (created on first run)
out/                  generated review.md + dashboard.html
```

## Notes

- Facts only: the review states what the data shows and is not
  investment advice.
- Attribution: Data: CoinGecko API.
