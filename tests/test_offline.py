"""Offline tests for TailScope (fixture-driven, no network, no key).

Run:  python tests/test_offline.py
Prints a PASS/FAIL line per check and exits non-zero on any failure.
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tailscope import analysis, cli, render
from tailscope.client import FixtureClient, key_check_line

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "fixtures", "tailscope_fixture.json")

RESULTS = []


def check(name, condition):
    RESULTS.append((name, bool(condition)))
    print("%s %s" % ("PASS" if condition else "FAIL", name))


def main():
    client = FixtureClient(FIXTURE)

    # 1. key diagnostic shape (no key, and a fake-shaped key -- shape only)
    line = key_check_line(None)
    check("key check line: absent key reported as public mode",
          line.startswith("[tailscope] Key check: present=no")
          and "mode=public" in line)
    fake = "CG-" + "x" * 24
    line = key_check_line(fake)
    check("key check line: key shape only, key itself never printed",
          "length=27" in line and "starts_cg=True" in line
          and fake not in line)

    # 2. narrative selection: all 8 tracked narratives found, untracked skipped
    cats = client.categories()
    rows = analysis.select_tracked(cats)
    check("tracked narratives: 8 matched from fixture categories",
          len(rows) == 8)
    check("untracked category (stablecoins) is not selected",
          all(r["id"] != "stablecoins" for r in rows))

    # 3. tolerant matching: missing categories are skipped, not fatal
    subset = [c for c in cats if c["id"] in ("solana-ecosystem", "meme-token")]
    rows2 = analysis.select_tracked(subset)
    check("missing narratives tolerated (subset yields 2 rows)",
          len(rows2) == 2)

    # 4. shares sum to ~100 and ranks are assigned in order
    ranked, total = analysis.compute_shares(rows)
    share_sum = sum(r["share_pct"] for r in ranked)
    check("shares sum to 100% of tracked total",
          abs(share_sum - 100.0) < 0.01 and total > 0)
    check("largest narrative ranked #1 (Solana Ecosystem)",
          ranked[0]["display"] == "Solana Ecosystem" and ranked[0]["rank"] == 1)

    # 5. first run: no previous snapshot -> rotation flagged as API-window only
    deltas, has_prev = analysis.rotation_vs_previous(ranked, None)
    check("no previous snapshot -> has_previous is False",
          has_prev is False and deltas == {})

    # 6. rotation vs a fabricated previous snapshot gives signed deltas
    prev = {"generated_at": "2026-12-02 00:00 UTC",
            "shares": {r["id"]: (r["share_pct"] - 1.5) for r in ranked}}
    deltas, has_prev = analysis.rotation_vs_previous(ranked, prev)
    check("previous snapshot -> deltas computed (+1.50 pp each)",
          has_prev and all(abs(d - 1.5) < 1e-9 for d in deltas.values()))

    # 7. movers and pools parse into flat rows
    gainers, losers = analysis.parse_movers(client.top_gainers_losers())
    check("movers parsed (2 gainers, 2 losers, symbols upper-cased)",
          len(gainers) == 2 and len(losers) == 2
          and gainers[0]["symbol"] == "SG1")
    pools = analysis.parse_pools(client.trending_pools("solana"))
    check("pools parsed with float reserve/volume",
          len(pools) == 2 and isinstance(pools[0]["reserve_usd"], float))

    # 8. global context parsed
    g = analysis.parse_global(client.global_data())
    check("global parsed (BTC dominance 57.42)",
          g["btc_dominance_pct"] == 57.42 and g["total_market_cap_usd"] > 0)

    # 9. end-to-end fixture run in a temp dir: outputs + snapshot appended
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "out")
        data_dir = os.path.join(tmp, "data")
        bundle = cli.run(out_dir=out_dir, data_dir=data_dir, fixture=FIXTURE)
        review = open(os.path.join(out_dir, "review.md"),
                      encoding="utf-8").read()
        dash = open(os.path.join(out_dir, "dashboard.html"),
                    encoding="utf-8").read()
        snaps = analysis.load_snapshots(os.path.join(data_dir,
                                                     "snapshots.json"))
        check("e2e run writes review.md and dashboard.html",
              len(review) > 500 and len(dash) > 500)
        check("outputs labelled SYNTHETIC in fixture mode",
              "SYNTHETIC" in review and "SYNTHETIC" in dash)
        check("outputs carry CoinGecko attribution",
              "Data: CoinGecko API" in review and "Data: CoinGecko API" in dash)
        check("first-run review states rotation basis honestly",
              "first snapshot on record" in review)
        check("snapshot appended after run (1 entry)",
              len(snaps) == 1 and "shares" in snaps[0])

        # 10. second run sees the previous snapshot and reports deltas
        bundle2 = cli.run(out_dir=out_dir, data_dir=data_dir, fixture=FIXTURE)
        review2 = open(os.path.join(out_dir, "review.md"),
                       encoding="utf-8").read()
        check("second run reports share change vs previous snapshot",
              bundle2["has_previous"] and "Share change vs prev" in review2)

    # 11. HTML is self-contained: no external asset references
    bundle = cli.build_bundle(FixtureClient(FIXTURE), synthetic=True)
    page = render.render_html(bundle)
    check("dashboard.html has no external assets (no src=/link href)",
          "src=" not in page and "<link" not in page)

    # 12. markets fallback derives movers in the parse_movers row shape
    markets_payload = [
        {"id": "aaa", "symbol": "aaa", "name": "Coin A",
         "current_price": 1.5, "price_change_percentage_24h": 42.0,
         "total_volume": 1000.0, "market_cap_rank": 50},
        {"id": "bbb", "symbol": "bbb", "name": "Coin B",
         "current_price": 2.5, "price_change_percentage_24h": -17.5,
         "total_volume": 2000.0, "market_cap_rank": 60},
        {"id": "ccc", "symbol": "ccc", "name": "Coin C",
         "current_price": 3.5, "price_change_percentage_24h": None,
         "total_volume": 3000.0, "market_cap_rank": 70},
        {"id": "ddd", "symbol": "ddd", "name": "Coin D",
         "current_price": 4.5, "price_change_percentage_24h": 3.25,
         "total_volume": 4000.0, "market_cap_rank": 80},
    ]
    g2, l2 = analysis.movers_from_markets(markets_payload, limit=2)
    check("markets fallback: gainers sorted desc, null change skipped",
          [r["symbol"] for r in g2] == ["AAA", "DDD"]
          and g2[0]["change_24h_pct"] == 42.0
          and g2[0]["price_usd"] == 1.5)
    check("markets fallback: losers sorted asc",
          [r["symbol"] for r in l2] == ["BBB", "DDD"])

    failed = [n for n, ok in RESULTS if not ok]
    print("\n%d/%d checks passed" % (len(RESULTS) - len(failed),
                                     len(RESULTS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
