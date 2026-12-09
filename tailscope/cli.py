"""TailScope CLI: gather -> analyse -> render -> write outputs.

Usage:
    python -m tailscope [--out-dir out] [--data-dir data]
    python -m tailscope --fixture fixtures/tailscope_fixture.json

Outputs: <out-dir>/review.md and <out-dir>/dashboard.html.
Each run also appends a share snapshot to <data-dir>/snapshots.json so
the next run can report true share rotation; the first run states that
rotation is based on the API change windows only.
"""

from __future__ import annotations

import argparse
import datetime
import os
import sys

from . import analysis, render
from .client import ApiError, CoinGeckoClient, FixtureClient, key_check_line, load_api_key


def _utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%d %H:%M UTC")


def gather(client):
    """Fetch every section; failures become explicit gaps, not zeroes."""
    gaps = []
    sections = {}

    def fetch(name, fn, label):
        try:
            sections[name] = fn()
        except ApiError as exc:
            sections[name] = None
            gaps.append("%s unavailable (%s)" % (label, exc))

    fetch("categories", client.categories, "GET /coins/categories")
    fetch("global", client.global_data, "GET /global")
    fetch("movers", client.top_gainers_losers,
          "GET /coins/top_gainers_losers")
    fetch("trending", lambda: client.trending_pools("solana"),
          "GET /onchain/networks/solana/trending_pools")
    fetch("new", lambda: client.new_pools("solana"),
          "GET /onchain/networks/solana/new_pools")
    return sections, gaps


def build_bundle(client, synthetic=False):
    sections, gaps = gather(client)
    rows = analysis.select_tracked(sections.get("categories"))
    if not rows:
        gaps.append("No tracked narratives matched the categories response")
    rows, tracked_total = analysis.compute_shares(rows)
    gainers, losers = analysis.parse_movers(sections.get("movers"))
    movers_source = "GET /coins/top_gainers_losers"
    if not gainers and not losers and hasattr(client, "markets"):
        # The dedicated movers endpoint is not available on every API
        # plan (the hackathon Analyst key gets HTTP 400); derive the
        # section from /coins/markets instead of shipping it empty.
        try:
            gainers, losers = analysis.movers_from_markets(client.markets())
            if gainers or losers:
                movers_source = ("GET /coins/markets (derived; "
                                 "/coins/top_gainers_losers unavailable "
                                 "on this API plan)")
                gaps = [g for g in gaps
                        if not g.startswith("GET /coins/top_gainers_losers")]
        except ApiError:
            pass
    bundle = {
        "generated_at": _utc_now(),
        "mode": client.mode,
        "synthetic": synthetic,
        "global": analysis.parse_global(sections.get("global")),
        "rows": rows,
        "tracked_total": tracked_total,
        "deltas": {},
        "has_previous": False,
        "previous_at": None,
        "gainers": gainers,
        "losers": losers,
        "movers_source": movers_source,
        "trending_pools": analysis.parse_pools(sections.get("trending")),
        "new_pools": analysis.parse_pools(sections.get("new")),
        "gaps": gaps,
    }
    return bundle


def run(out_dir="out", data_dir="data", fixture=None):
    if fixture:
        client = FixtureClient(fixture)
        synthetic = True
        print(key_check_line(load_api_key()))
        print("[tailscope] Running offline with fixture: %s" % fixture)
    else:
        api_key = load_api_key()
        print(key_check_line(api_key))
        client = CoinGeckoClient(api_key=api_key)
        synthetic = False

    bundle = build_bundle(client, synthetic=synthetic)

    # rotation vs previous snapshot (loaded BEFORE appending this run)
    snapshot_path = os.path.join(data_dir, "snapshots.json")
    snapshots = analysis.load_snapshots(snapshot_path)
    previous = snapshots[-1] if snapshots else None
    deltas, has_previous = analysis.rotation_vs_previous(
        bundle["rows"], previous)
    bundle["deltas"] = deltas
    bundle["has_previous"] = has_previous
    bundle["previous_at"] = previous.get("generated_at") if previous else None

    os.makedirs(out_dir, exist_ok=True)
    review_path = os.path.join(out_dir, "review.md")
    dashboard_path = os.path.join(out_dir, "dashboard.html")
    with open(review_path, "w", encoding="utf-8") as fh:
        fh.write(render.render_markdown(bundle))
    with open(dashboard_path, "w", encoding="utf-8") as fh:
        fh.write(render.render_html(bundle))

    if bundle["rows"]:
        analysis.append_snapshot(
            snapshot_path,
            analysis.snapshot_entry(bundle["generated_at"], bundle["rows"]))

    print("[tailscope] Wrote %s" % review_path)
    print("[tailscope] Wrote %s" % dashboard_path)
    print("[tailscope] Tracked narratives: %d; gaps: %d"
          % (len(bundle["rows"]), len(bundle["gaps"])))
    return bundle


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="tailscope",
        description="Solana Narrative Rotation Tracker & Weekly Review "
                    "Generator (CoinGecko API).")
    parser.add_argument("--out-dir", default="out",
                        help="output directory for review.md/dashboard.html")
    parser.add_argument("--data-dir", default="data",
                        help="directory holding snapshots.json history")
    parser.add_argument("--fixture", default=None,
                        help="offline fixture JSON file (no network/key)")
    args = parser.parse_args(argv)
    run(out_dir=args.out_dir, data_dir=args.data_dir, fixture=args.fixture)
    return 0


if __name__ == "__main__":
    sys.exit(main())
