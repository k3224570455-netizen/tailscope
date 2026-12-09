"""Analysis layer for TailScope.

Pure functions over raw CoinGecko payloads: narrative selection, share
computation, rotation versus the previous snapshot, mover/pool parsing,
and snapshot persistence. Nothing here invents data -- missing inputs
surface as gaps.
"""

from __future__ import annotations

import json
import os

# Tracked Solana-relevant narratives. Each entry: display name + tokens
# matched (case-insensitively) against the category id and name returned
# by /coins/categories. Matching is deliberately tolerant: if a category
# is absent from the live response it is simply skipped.
TRACKED_NARRATIVES = [
    ("Solana Ecosystem", ["solana-ecosystem", "solana ecosystem"]),
    ("Artificial Intelligence", ["artificial-intelligence", "artificial intelligence", "ai"]),
    ("DePIN", ["depin", "decentralized physical infrastructure"]),
    ("Payments", ["payment"]),
    ("Real World Assets", ["real-world-assets", "real world assets", "rwa"]),
    ("Meme", ["meme"]),
    ("Launchpad", ["launchpad"]),
    ("Liquid Staking", ["liquid-staking", "liquid staking"]),
]


def _matches(category, tokens):
    cid = (category.get("id") or "").lower()
    name = (category.get("name") or "").lower()
    for token in tokens:
        token = token.lower()
        if token == cid or token == name:
            return True
        # word-ish containment for longer tokens; bare "ai" only as id/name
        if len(token) > 2 and (token in cid or token in name):
            return True
    return False


def select_tracked(categories_payload):
    """Pick the tracked narratives out of a /coins/categories response."""
    rows = []
    if not isinstance(categories_payload, list):
        return rows
    used_ids = set()
    for display, tokens in TRACKED_NARRATIVES:
        for cat in categories_payload:
            cid = cat.get("id")
            if cid in used_ids:
                continue
            if _matches(cat, tokens):
                used_ids.add(cid)
                rows.append({
                    "display": display,
                    "id": cid,
                    "name": cat.get("name"),
                    "market_cap": cat.get("market_cap"),
                    "volume_24h": cat.get("volume_24h"),
                    "change_24h": cat.get("market_cap_change_24h"),
                })
                break
    return rows


def compute_shares(rows):
    """Add each row's share of the tracked total market cap (percent)."""
    total = sum(r["market_cap"] for r in rows if r.get("market_cap"))
    for row in rows:
        if total and row.get("market_cap"):
            row["share_pct"] = row["market_cap"] / total * 100.0
        else:
            row["share_pct"] = None
    ranked = sorted(
        rows,
        key=lambda r: (r["share_pct"] is not None, r["share_pct"] or 0),
        reverse=True,
    )
    for i, row in enumerate(ranked, start=1):
        row["rank"] = i
    return ranked, total


def load_snapshots(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def append_snapshot(path, entry):
    snapshots = load_snapshots(path)
    snapshots.append(entry)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(snapshots, fh, indent=2)
    return snapshots


def snapshot_entry(generated_at, rows):
    return {
        "generated_at": generated_at,
        "shares": {r["id"]: r["share_pct"] for r in rows},
        "market_caps": {r["id"]: r["market_cap"] for r in rows},
    }


def rotation_vs_previous(rows, previous_entry):
    """Compare current shares with the previous snapshot entry.

    Returns (deltas, has_previous). deltas maps category id ->
    share-point change. When there is no usable previous snapshot,
    has_previous is False and callers must present rotation as based on
    the API change windows only.
    """
    if not previous_entry or "shares" not in previous_entry:
        return {}, False
    prev = previous_entry["shares"]
    deltas = {}
    for row in rows:
        if row["id"] in prev and row["share_pct"] is not None and prev[row["id"]] is not None:
            deltas[row["id"]] = row["share_pct"] - prev[row["id"]]
    return deltas, bool(deltas)


def parse_global(global_payload):
    data = (global_payload or {}).get("data") or {}
    total_mc = (data.get("total_market_cap") or {}).get("usd")
    dominance = data.get("market_cap_percentage") or {}
    return {
        "total_market_cap_usd": total_mc,
        "btc_dominance_pct": dominance.get("btc"),
        "eth_dominance_pct": dominance.get("eth"),
        "sol_dominance_pct": dominance.get("sol"),
        "change_24h_pct": data.get("market_cap_change_percentage_24h_usd"),
        "active_cryptocurrencies": data.get("active_cryptocurrencies"),
    }


def parse_movers(payload, limit=10):
    """Parse /coins/top_gainers_losers into (gainers, losers) row lists."""
    def conv(item):
        return {
            "id": item.get("id"),
            "symbol": (item.get("symbol") or "").upper(),
            "name": item.get("name"),
            "price_usd": item.get("usd"),
            "change_24h_pct": item.get("usd_24h_change"),
            "volume_24h_usd": item.get("usd_24h_vol"),
            "market_cap_rank": item.get("market_cap_rank"),
        }
    payload = payload or {}
    gainers = [conv(x) for x in (payload.get("top_gainers") or [])][:limit]
    losers = [conv(x) for x in (payload.get("top_losers") or [])][:limit]
    return gainers, losers


def movers_from_markets(payload, limit=10):
    """Derive (gainers, losers) from a /coins/markets response.

    Fallback for when /coins/top_gainers_losers is unavailable on the
    caller's API plan: rank the top coins by market cap by their 24h
    price change. Rows keep the same shape as parse_movers output.
    """
    rows = []
    for item in payload or []:
        change = item.get("price_change_percentage_24h")
        if change is None:
            continue
        rows.append({
            "id": item.get("id"),
            "symbol": (item.get("symbol") or "").upper(),
            "name": item.get("name"),
            "price_usd": item.get("current_price"),
            "change_24h_pct": change,
            "volume_24h_usd": item.get("total_volume"),
            "market_cap_rank": item.get("market_cap_rank"),
        })
    gainers = sorted(rows, key=lambda r: r["change_24h_pct"],
                     reverse=True)[:limit]
    losers = sorted(rows, key=lambda r: r["change_24h_pct"])[:limit]
    return gainers, losers


def parse_pools(payload, limit=8):
    """Parse a GeckoTerminal JSON:API pools payload into flat rows."""
    rows = []
    for item in (payload or {}).get("data") or []:
        attrs = item.get("attributes") or {}
        volume = attrs.get("volume_usd") or {}
        rows.append({
            "name": attrs.get("name"),
            "address": attrs.get("address"),
            "reserve_usd": _to_float(attrs.get("reserve_in_usd")),
            "volume_24h_usd": _to_float(volume.get("h24")),
            "created_at": attrs.get("pool_created_at"),
            "price_change_24h_pct": _to_float(
                (attrs.get("price_change_percentage") or {}).get("h24")),
        })
        if len(rows) >= limit:
            break
    return rows


def _to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
