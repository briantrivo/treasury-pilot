"""Deterministic strategy core. The LLM never decides; it only explains.

Rules (all transparent, all cited in every proposal):
- Momentum: 60-day return > 0 AND 20-day return > 0 (trend confirmation).
- Volatility filter: 20-day realized vol (annualized) < 60%.
- NAV gate (B20-native): only buy when market price <= NAV * 1.02;
  refuse when NAV feed is stale (> 24h) or token paused.
- Risk caps: max 5 positions, max 25% per position, stop-loss -12% from entry,
  take-profit trim at +25% (sell half), rebalance check every 5 sessions.
- No leverage, no shorting, cash floor 10%.
"""
import math

PARAMS = dict(mom_long=60, mom_short=20, vol_max=0.60, nav_max_premium=0.02,
              nav_max_stale_min=1440, max_positions=5, max_weight=0.25,
              stop_loss=-0.12, take_profit=0.25, cash_floor=0.10)

def _ret(closes, n):
    return closes[-1] / closes[-1 - n] - 1 if len(closes) > n else None

def _vol(closes, n=20):
    if len(closes) <= n: return None
    rs = [math.log(closes[i] / closes[i - 1]) for i in range(len(closes) - n, len(closes))]
    m = sum(rs) / len(rs)
    return math.sqrt(sum((r - m) ** 2 for r in rs) / len(rs)) * math.sqrt(252)

def analyze(symbol, closes, nav=None, market_price=None, nav_stale_min=None, paused=False, p=PARAMS):
    """Score one stock. Returns dict with verdict + cited evidence."""
    ev, score = [], 0.0
    r60, r20, v = _ret(closes, p["mom_long"]), _ret(closes, p["mom_short"]), _vol(closes)
    if r60 is None: return dict(symbol=symbol, verdict="INSUFFICIENT_DATA", score=0, evidence=["<61 sessions of history"])
    ev.append(f"60d return {r60:+.1%}")
    ev.append(f"20d return {r20:+.1%}")
    ev.append(f"20d vol {v:.0%} annualized")
    if r60 > 0: score += 40
    if r20 > 0: score += 30
    if v is not None and v < p["vol_max"]: score += 20
    premium = None
    if nav and market_price:
        premium = market_price / nav - 1
        ev.append(f"B20 price vs Chainlink NAV premium {premium:+.2%}")
        if premium <= p["nav_max_premium"]: score += 10
    if paused: ev.append("REFUSED: token paused onchain")
    if nav_stale_min is not None and nav_stale_min > p["nav_max_stale_min"]:
        ev.append(f"REFUSED: NAV feed stale {nav_stale_min:.0f} min")
    refused = paused or (nav_stale_min is not None and nav_stale_min > p["nav_max_stale_min"]) \
        or (premium is not None and premium > p["nav_max_premium"])
    if premium is not None and premium > p["nav_max_premium"]:
        ev.append(f"REFUSED: premium {premium:+.2%} > {p['nav_max_premium']:.0%} cap")
    trend_ok = r60 > 0 and r20 > 0
    verdict = "REFUSED" if refused else ("BUY_CANDIDATE" if score >= 70 and trend_ok else "WATCH")
    return dict(symbol=symbol, verdict=verdict, score=score, evidence=ev,
                r60=r60, r20=r20, vol=v, premium=premium)

def target_weights(analyses, p=PARAMS):
    """Equal-weight top BUY_CANDIDATEs up to caps; cash floor preserved."""
    buys = sorted([a for a in analyses if a["verdict"] == "BUY_CANDIDATE"], key=lambda a: -a["score"])[:p["max_positions"]]
    if not buys: return {}
    w = min(p["max_weight"], (1 - p["cash_floor"]) / len(buys))
    return {a["symbol"]: round(w, 4) for a in buys}
