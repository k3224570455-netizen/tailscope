"""Renderers for TailScope: Markdown weekly review + self-contained HTML.

Every figure in both outputs traces to a CoinGecko endpoint; the source
of each section is noted inline. Both outputs carry a generation
timestamp and a "Data: CoinGecko API" attribution line. Fixture runs are
labelled SYNTHETIC in both outputs.
"""

from __future__ import annotations

import html


# ----------------------------------------------------------------------
# formatting helpers
# ----------------------------------------------------------------------

def fmt_usd(value):
    if value is None:
        return "n/a"
    if abs(value) >= 1_000_000_000:
        return "$%.2fB" % (value / 1_000_000_000)
    if abs(value) >= 1_000_000:
        return "$%.2fM" % (value / 1_000_000)
    if abs(value) >= 1_000:
        return "$%.2fK" % (value / 1_000)
    return "$%.2f" % value


def fmt_pct(value, signed=True):
    if value is None:
        return "n/a"
    if signed:
        return "%+.2f%%" % value
    return "%.2f%%" % value


def fmt_pp(value):
    if value is None:
        return "n/a"
    return "%+.2f pp" % value


def _mode_line(bundle):
    if bundle["synthetic"]:
        return "Data mode: SYNTHETIC fixture (offline sample data, not live)"
    return "Data mode: CoinGecko %s API" % bundle["mode"]


# ----------------------------------------------------------------------
# Markdown
# ----------------------------------------------------------------------

def render_markdown(bundle):
    rows = bundle["rows"]
    g = bundle["global"]
    lines = []
    lines.append("# TailScope Weekly Review -- Solana Narrative Rotation")
    lines.append("")
    lines.append("- **Generated:** %s" % bundle["generated_at"])
    lines.append("- **%s**" % _mode_line(bundle))
    lines.append("- **Attribution:** Data: CoinGecko API "
                 "(https://www.coingecko.com/en/api)")
    lines.append("")

    # headline
    lines.append("## Headline")
    lines.append("")
    bits = []
    if g.get("total_market_cap_usd") is not None:
        bits.append("Total crypto market cap is %s (%s in 24h)"
                    % (fmt_usd(g["total_market_cap_usd"]),
                       fmt_pct(g.get("change_24h_pct"))))
    if g.get("btc_dominance_pct") is not None:
        bits.append("BTC dominance sits at %.2f%%" % g["btc_dominance_pct"])
    if rows:
        top = rows[0]
        bits.append("The largest tracked Solana narrative by market cap is "
                    "%s at %s (%.2f%% of the tracked total)"
                    % (top["display"], fmt_usd(top["market_cap"]),
                       top["share_pct"] or 0))
    lines.append(". ".join(bits) + "." if bits else
                 "No market data was available for this run.")
    lines.append("")
    lines.append("> Source: `GET /global`, `GET /coins/categories` "
                 "(CoinGecko API).")
    lines.append("")

    # rotation table
    lines.append("## Narrative rotation (tracked Solana narratives)")
    lines.append("")
    if bundle["has_previous"]:
        lines.append("Share changes compare with the previous snapshot "
                     "from %s." % bundle["previous_at"])
    else:
        lines.append("This is the first snapshot on record, so rotation is "
                     "read from the API's own 24h market-cap change windows "
                     "only -- no share history exists yet, and none is "
                     "invented.")
    lines.append("")
    lines.append("| Rank | Narrative | Market cap | Share of tracked | "
                 "Share change vs prev | 24h mcap change | 24h volume |")
    lines.append("|---|---|---|---|---|---|---|")
    for row in rows:
        delta = bundle["deltas"].get(row["id"])
        lines.append("| %d | %s | %s | %s | %s | %s | %s |" % (
            row["rank"], row["display"], fmt_usd(row["market_cap"]),
            fmt_pct(row["share_pct"], signed=False), fmt_pp(delta),
            fmt_pct(row.get("change_24h")), fmt_usd(row.get("volume_24h"))))
    lines.append("")
    lines.append("Tracked total market cap: %s across %d narratives."
                 % (fmt_usd(bundle["tracked_total"]), len(rows)))
    lines.append("")
    lines.append("> Source: `GET /coins/categories` (CoinGecko API); share "
                 "= category market cap / tracked total.")
    lines.append("")

    # gaining / losing narratives
    lines.append("## Top gaining and losing narratives")
    lines.append("")
    if bundle["has_previous"] and bundle["deltas"]:
        ranked = sorted(bundle["deltas"].items(), key=lambda kv: kv[1])
        by_id = {r["id"]: r for r in rows}
        lines.append("By share change versus the previous snapshot:")
        lines.append("")
        for cid, d in ranked[-3:][::-1]:
            lines.append("- **Gaining:** %s %s of tracked share."
                         % (by_id[cid]["display"], fmt_pp(d)))
        for cid, d in ranked[:3]:
            lines.append("- **Losing:** %s %s of tracked share."
                         % (by_id[cid]["display"], fmt_pp(d)))
    else:
        by_change = sorted(
            [r for r in rows if r.get("change_24h") is not None],
            key=lambda r: r["change_24h"])
        gainers = [r for r in by_change if r["change_24h"] > 0][-3:][::-1]
        losers = [r for r in by_change if r["change_24h"] < 0][:3]
        for row in gainers:
            lines.append("- **Gaining:** %s -- market cap %s in 24h "
                         "(API change window)."
                         % (row["display"], fmt_pct(row["change_24h"])))
        if not gainers:
            lines.append("- **Gaining:** none -- no tracked narrative grew "
                         "in the API's 24h window.")
        for row in losers:
            lines.append("- **Losing:** %s -- market cap %s in 24h "
                         "(API change window)."
                         % (row["display"], fmt_pct(row["change_24h"])))
        if not losers:
            lines.append("- **Losing:** none -- no tracked narrative fell "
                         "in the API's 24h window.")
    lines.append("")

    # movers
    lines.append("## Long-tail movers (24h)")
    lines.append("")
    lines.append("Top gainers:")
    lines.append("")
    for m in bundle["gainers"]:
        lines.append("- %s (%s): %s, price %s, 24h volume %s"
                     % (m["name"], m["symbol"], fmt_pct(m["change_24h_pct"]),
                        fmt_usd(m["price_usd"]), fmt_usd(m["volume_24h_usd"])))
    lines.append("")
    lines.append("Top losers:")
    lines.append("")
    for m in bundle["losers"]:
        lines.append("- %s (%s): %s, price %s, 24h volume %s"
                     % (m["name"], m["symbol"], fmt_pct(m["change_24h_pct"]),
                        fmt_usd(m["price_usd"]), fmt_usd(m["volume_24h_usd"])))
    lines.append("")
    lines.append("> Source: `%s` (CoinGecko API)."
                 % bundle.get("movers_source", "GET /coins/top_gainers_losers"))
    lines.append("")

    # pools
    lines.append("## Solana pool highlights (GeckoTerminal via CoinGecko)")
    lines.append("")
    lines.append("Trending pools on Solana:")
    lines.append("")
    for p in bundle["trending_pools"]:
        lines.append("- %s -- reserve %s, 24h volume %s"
                     % (p["name"], fmt_usd(p["reserve_usd"]),
                        fmt_usd(p["volume_24h_usd"])))
    lines.append("")
    lines.append("Newest pools on Solana:")
    lines.append("")
    for p in bundle["new_pools"]:
        lines.append("- %s -- reserve %s, 24h volume %s, created %s"
                     % (p["name"], fmt_usd(p["reserve_usd"]),
                        fmt_usd(p["volume_24h_usd"]), p["created_at"] or "n/a"))
    lines.append("")
    lines.append("> Source: `GET /onchain/networks/solana/trending_pools`, "
                 "`GET /onchain/networks/solana/new_pools` (CoinGecko "
                 "onchain / GeckoTerminal data).")
    lines.append("")

    # gaps + methodology
    if bundle["gaps"]:
        lines.append("## Data gaps")
        lines.append("")
        for gap in bundle["gaps"]:
            lines.append("- %s" % gap)
        lines.append("")
    lines.append("## Methodology and sources")
    lines.append("")
    lines.append("- Narrative set: Solana Ecosystem, Artificial "
                 "Intelligence, DePIN, Payments, Real World Assets, Meme, "
                 "Launchpad, Liquid Staking -- matched by id/name against "
                 "`GET /coins/categories`; narratives absent from the live "
                 "response are skipped, not estimated.")
    lines.append("- Share = category market cap divided by the summed "
                 "market cap of the tracked narratives present in this run.")
    lines.append("- Rotation versus the previous run uses the local "
                 "snapshot history (`data/snapshots.json`), appended on "
                 "every run; the first run has no history and says so.")
    lines.append("- Market context: `GET /global`. Movers: "
                 "`%s`. Pools: CoinGecko "
                 "onchain endpoints for network `solana`."
                 % bundle.get("movers_source",
                              "GET /coins/top_gainers_losers"))
    lines.append("- This review states data facts only; it is not "
                 "investment advice.")
    lines.append("")
    lines.append("---")
    lines.append("Data: CoinGecko API")
    lines.append("")
    return "\n".join(lines)


# ----------------------------------------------------------------------
# HTML (single file, inline CSS, CSS bar charts)
# ----------------------------------------------------------------------

_CSS = """
body{font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
background:#0d1117;color:#e6edf3;margin:0;padding:24px}
main{max-width:960px;margin:0 auto}
h1{font-size:26px;margin-bottom:4px}h2{font-size:19px;margin-top:32px;
border-bottom:1px solid #30363d;padding-bottom:6px}
.meta{color:#8b949e;font-size:13px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14px}
th,td{border:1px solid #30363d;padding:6px 8px;text-align:left}
th{background:#161b22}
.bar{height:10px;background:#1f6feb;border-radius:3px;min-width:2px}
.bar-wrap{background:#21262d;border-radius:3px;width:160px}
.pos{color:#3fb950}.neg{color:#f85149}
.card{background:#161b22;border:1px solid #30363d;border-radius:8px;
padding:12px 16px;margin:12px 0}
footer{color:#8b949e;font-size:12px;margin-top:36px}
"""


def _esc(value):
    return html.escape("" if value is None else str(value))


def render_html(bundle):
    rows = bundle["rows"]
    g = bundle["global"]
    max_share = max((r["share_pct"] or 0) for r in rows) if rows else 0
    out = []
    out.append("<!DOCTYPE html><html lang=\"en\"><head><meta charset="
               "\"utf-8\"><meta name=\"viewport\" content=\"width=device-"
               "width, initial-scale=1\"><title>TailScope -- Solana "
               "Narrative Rotation</title><style>%s</style></head><body>"
               "<main>" % _CSS)
    out.append("<h1>TailScope -- Solana Narrative Rotation</h1>")
    out.append("<p class=\"meta\">Generated: %s &middot; %s &middot; "
               "Data: CoinGecko API</p>"
               % (_esc(bundle["generated_at"]), _esc(_mode_line(bundle))))
    if bundle["synthetic"]:
        out.append("<div class=\"card\"><strong>SYNTHETIC fixture data"
                   "</strong> -- offline sample, not live market data.</div>")

    out.append("<h2>Market context</h2><div class=\"card\">")
    out.append("Total market cap: <strong>%s</strong> (%s 24h) &middot; "
               "BTC dominance: <strong>%s</strong> &middot; SOL dominance: "
               "<strong>%s</strong>"
               % (fmt_usd(g.get("total_market_cap_usd")),
                  fmt_pct(g.get("change_24h_pct")),
                  fmt_pct(g.get("btc_dominance_pct"), signed=False),
                  fmt_pct(g.get("sol_dominance_pct"), signed=False)))
    out.append("</div>")

    out.append("<h2>Narrative rotation</h2>")
    if bundle["has_previous"]:
        out.append("<p class=\"meta\">Share change versus previous "
                   "snapshot (%s).</p>" % _esc(bundle["previous_at"]))
    else:
        out.append("<p class=\"meta\">First snapshot on record: rotation "
                   "read from the API's 24h change windows only.</p>")
    out.append("<table><tr><th>Rank</th><th>Narrative</th><th>Market "
               "cap</th><th>Share</th><th></th><th>Share change</th>"
               "<th>24h mcap change</th><th>24h volume</th></tr>")
    for row in rows:
        width = 0
        if max_share and row["share_pct"]:
            width = row["share_pct"] / max_share * 100
        delta = bundle["deltas"].get(row["id"])
        cls = ""
        if delta is not None:
            cls = "pos" if delta >= 0 else "neg"
        chg_cls = "pos" if (row.get("change_24h") or 0) >= 0 else "neg"
        out.append(
            "<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td>"
            "<td><div class=\"bar-wrap\"><div class=\"bar\" "
            "style=\"width:%.1f%%\"></div></div></td>"
            "<td class=\"%s\">%s</td><td class=\"%s\">%s</td><td>%s</td></tr>"
            % (row["rank"], _esc(row["display"]), fmt_usd(row["market_cap"]),
               fmt_pct(row["share_pct"], signed=False), width, cls,
               fmt_pp(delta), chg_cls, fmt_pct(row.get("change_24h")),
               fmt_usd(row.get("volume_24h"))))
    out.append("</table>")
    out.append("<p class=\"meta\">Tracked total: %s across %d narratives. "
               "Source: GET /coins/categories (CoinGecko API).</p>"
               % (fmt_usd(bundle["tracked_total"]), len(rows)))

    def mover_table(title, movers):
        out.append("<h2>%s</h2><table><tr><th>Token</th><th>Price</th>"
                   "<th>24h change</th><th>24h volume</th></tr>" % title)
        for m in movers:
            cls = "pos" if (m["change_24h_pct"] or 0) >= 0 else "neg"
            out.append("<tr><td>%s (%s)</td><td>%s</td>"
                       "<td class=\"%s\">%s</td><td>%s</td></tr>"
                       % (_esc(m["name"]), _esc(m["symbol"]),
                          fmt_usd(m["price_usd"]), cls,
                          fmt_pct(m["change_24h_pct"]),
                          fmt_usd(m["volume_24h_usd"])))
        out.append("</table>")

    mover_table("Long-tail top gainers (24h)", bundle["gainers"])
    mover_table("Long-tail top losers (24h)", bundle["losers"])
    out.append("<p class=\"meta\">Source: %s "
               "(CoinGecko API).</p>"
               % bundle.get("movers_source",
                            "GET /coins/top_gainers_losers"))

    def pool_table(title, pools, show_created):
        out.append("<h2>%s</h2><table><tr><th>Pool</th><th>Reserve</th>"
                   "<th>24h volume</th>%s</tr>"
                   % (title, "<th>Created</th>" if show_created else ""))
        for p in pools:
            extra = "<td>%s</td>" % _esc(p["created_at"]) if show_created else ""
            out.append("<tr><td>%s</td><td>%s</td><td>%s</td>%s</tr>"
                       % (_esc(p["name"]), fmt_usd(p["reserve_usd"]),
                          fmt_usd(p["volume_24h_usd"]), extra))
        out.append("</table>")

    pool_table("Solana trending pools", bundle["trending_pools"], False)
    pool_table("Solana newest pools", bundle["new_pools"], True)
    out.append("<p class=\"meta\">Source: GET /onchain/networks/solana/"
               "trending_pools and /onchain/networks/solana/new_pools "
               "(CoinGecko onchain / GeckoTerminal).</p>")

    if bundle["gaps"]:
        out.append("<h2>Data gaps</h2><ul>")
        for gap in bundle["gaps"]:
            out.append("<li>%s</li>" % _esc(gap))
        out.append("</ul>")

    out.append("<footer>TailScope -- generated %s. Data: CoinGecko API. "
               "Facts only, not investment advice.</footer>"
               % _esc(bundle["generated_at"]))
    out.append("</main></body></html>")
    return "\n".join(out)
