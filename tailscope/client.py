"""CoinGecko API client for TailScope (Python standard library only).

Reads the API key from the COINGECKO_API_KEY environment variable or a
local .env file. The key is never printed; only a shape diagnostic
(length / prefix / whitespace) is emitted, mirroring the convention used
by other CoinGecko tooling.

With a key, requests go to the Pro API base with the
``x-cg-pro-api-key`` header. Without one, the client falls back to the
public API base (lower rate limits, some endpoints unavailable -- those
become explicit data gaps, never fabricated numbers).
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

PRO_BASE = "https://pro-api.coingecko.com/api/v3"
PUBLIC_BASE = "https://api.coingecko.com/api/v3"
USER_AGENT = "tailscope/0.1 (+https://superteam.fun/earn/hackathon/long-tail)"


class ApiError(Exception):
    """Raised when an endpoint cannot be retrieved after retries."""


def load_api_key(env_path_candidates=None):
    """Return the COINGECKO_API_KEY from env or a .env file, else None."""
    key = os.environ.get("COINGECKO_API_KEY")
    if key:
        return key.strip()
    candidates = env_path_candidates or []
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = list(candidates) + [
        os.path.join(os.getcwd(), ".env"),
        os.path.join(os.path.dirname(here), ".env"),
    ]
    for path in candidates:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line.startswith("COINGECKO_API_KEY="):
                        value = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if value:
                            return value
        except OSError:
            continue
    return None


def key_check_line(api_key):
    """Safe diagnostic: shape only, never the key itself."""
    if api_key:
        return (
            "[tailscope] Key check: present=yes length=%d starts_cg=%s "
            "has_whitespace=%s mode=pro"
            % (
                len(api_key),
                str(api_key.startswith("CG-")),
                str(any(c.isspace() for c in api_key)),
            )
        )
    return (
        "[tailscope] Key check: present=no length=0 starts_cg=False "
        "has_whitespace=False mode=public"
    )


class CoinGeckoClient:
    """Throttled, retrying CoinGecko REST client (stdlib urllib)."""

    def __init__(self, api_key=None, throttle_seconds=1.2, max_retries=3,
                 timeout=30):
        self.api_key = api_key
        self.base = PRO_BASE if api_key else PUBLIC_BASE
        self.mode = "pro" if api_key else "public"
        self.throttle_seconds = throttle_seconds
        self.max_retries = max_retries
        self.timeout = timeout
        self._last_request_at = 0.0

    # -- low level ------------------------------------------------------
    def _throttle(self):
        wait = self.throttle_seconds - (time.time() - self._last_request_at)
        if wait > 0:
            time.sleep(wait)

    def get(self, path, params=None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        if self.api_key:
            headers["x-cg-pro-api-key"] = self.api_key
        last_error = None
        for attempt in range(self.max_retries):
            self._throttle()
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    self._last_request_at = time.time()
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:  # noqa: PERF203
                self._last_request_at = time.time()
                last_error = ApiError("HTTP %d on %s" % (exc.code, path))
                if exc.code in (429, 500, 502, 503, 504) and attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt * 2)
                    continue
                raise last_error
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                self._last_request_at = time.time()
                last_error = ApiError("%s on %s" % (type(exc).__name__, path))
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt * 2)
                    continue
                raise last_error
        raise last_error  # pragma: no cover

    # -- endpoints used by TailScope ------------------------------------
    def categories(self):
        """GET /coins/categories -- all categories with market data."""
        return self.get("/coins/categories")

    def global_data(self):
        """GET /global -- total market cap, BTC dominance, 24h change."""
        return self.get("/global")

    def top_gainers_losers(self, duration="24h"):
        """GET /coins/top_gainers_losers -- long-tail movers."""
        return self.get("/coins/top_gainers_losers", {"duration": duration})

    def markets(self, per_page=250):
        """GET /coins/markets -- fallback source for the movers section."""
        return self.get("/coins/markets", {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": per_page,
            "page": 1,
            "price_change_percentage": "24h",
            "sparkline": "false",
        })

    def trending_pools(self, network="solana"):
        """GET /onchain/networks/{network}/trending_pools."""
        return self.get("/onchain/networks/%s/trending_pools" % network,
                        {"include": "base_token"})

    def new_pools(self, network="solana"):
        """GET /onchain/networks/{network}/new_pools."""
        return self.get("/onchain/networks/%s/new_pools" % network,
                        {"include": "base_token"})


class FixtureClient:
    """Offline client backed by a recorded/synthetic fixture file.

    The fixture maps logical sections to raw API-shaped payloads:
    categories, global, top_gainers_losers, trending_pools, new_pools.
    """

    mode = "fixture"

    def __init__(self, fixture_path):
        with open(fixture_path, "r", encoding="utf-8") as fh:
            self._data = json.load(fh)

    def _section(self, name):
        if name not in self._data:
            raise ApiError("fixture missing section: %s" % name)
        return self._data[name]

    def categories(self):
        return self._section("categories")

    def global_data(self):
        return self._section("global")

    def top_gainers_losers(self, duration="24h"):
        return self._section("top_gainers_losers")

    def trending_pools(self, network="solana"):
        return self._section("trending_pools")

    def new_pools(self, network="solana"):
        return self._section("new_pools")
