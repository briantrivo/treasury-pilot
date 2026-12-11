"""Data layer: Base Tokenized Stocks API (live B20 reference data) + Yahoo history.

Live signals come from Coinbase's public Tokenized Stocks API (no key):
contract, multiplier, supply, Chainlink NAV price + freshness.
Backtests run on the underlying equities' daily history (Yahoo chart API),
because B20 tokens only exist since 2026; the product labels this honestly.
"""
import json, os, time, urllib.request

TS_API = "https://api.coinbase.com/v1/tokenized-stocks"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d"
CACHE = os.path.join(os.path.dirname(__file__), "..", "fixtures")

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 TreasuryPilot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch_tokenized_stocks(use_cache=True):
    """All B20 tokenized stocks with supply. Returns list of token dicts."""
    path = os.path.join(CACHE, "tokenized_stocks.json")
    if use_cache and os.path.exists(path) and time.time() - os.path.getmtime(path) < 3600:
        return json.load(open(path))
    toks, url = [], TS_API + "?include_zero_supply=false"
    for _ in range(6):
        d = _get(url)
        toks += d.get("tokens", [])
        nt = d.get("next_page_token")
        if not nt: break
        url = TS_API + f"?include_zero_supply=false&page_token={nt}"
    os.makedirs(CACHE, exist_ok=True)
    json.dump(toks, open(path, "w"))
    return toks

def nav_universe():
    """Tokens with a live Chainlink NAV feed -> the agent's tradable universe."""
    return [t for t in fetch_tokenized_stocks() if t.get("nav_price")]

def underlying(symbol_c):
    """B20 symbol -> underlying ticker (NVDAc -> NVDA)."""
    return symbol_c[:-1] if symbol_c.endswith("c") else symbol_c

def fetch_history(ticker, rng="2y", use_cache=True):
    """Daily closes for an underlying equity. Returns [(date_str, close), ...]."""
    path = os.path.join(CACHE, f"hist_{ticker}.json")
    if use_cache and os.path.exists(path) and time.time() - os.path.getmtime(path) < 86400:
        return [tuple(x) for x in json.load(open(path))]
    d = _get(YAHOO.format(sym=ticker, rng=rng))
    r = d["chart"]["result"][0]
    ts, closes = r["timestamp"], r["indicators"]["quote"][0]["close"]
    out = []
    for t, c in zip(ts, closes):
        if c is None: continue
        out.append((time.strftime("%Y-%m-%d", time.gmtime(t)), round(float(c), 4)))
    os.makedirs(CACHE, exist_ok=True)
    json.dump(out, open(path, "w"))
    return out

def nav_freshness_minutes(token, now=None):
    ts = token.get("nav_price_updated_at")
    if not ts: return None
    t = time.mktime(time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
    return round(((now or time.time()) - t) / 60, 1)
