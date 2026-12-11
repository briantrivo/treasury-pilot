"""Backtest + live paper session.

Backtest: daily bars of the underlying equities for the B20 NAV universe
(public names only), strategy evaluated every 5 sessions, exits checked daily.
Benchmark: equal-weight buy & hold of the same universe from day one.
Live session: today's analyses from the Tokenized Stocks API + latest closes.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent import data, strategy
from agent.paper import PaperBroker

PUBLIC = ["AAPL","AMZN","CRCL","GOOGL","INTC","META","MSFT","MSTR","NVDA","SNDK","TSLA"]
PRIVATE = {"ANTc","SPCXc"}  # no public underlying history (SPCX on Yahoo is an unrelated ETF)

def load_universe_histories():
    hist = {}
    for t in PUBLIC:
        h = data.fetch_history(t, rng="2y")
        if len(h) > 120: hist[t] = h
    return hist

def backtest(hist, start_cash=10000.0):
    dates = sorted(set.intersection(*[set(d for d, _ in h) for h in hist.values()]))
    px = {t: dict(h) for t, h in hist.items()}
    closes = {t: [px[t][d] for d in dates] for t in hist}
    broker = PaperBroker(start_cash)
    bench_qty = {t: (start_cash / len(hist)) / closes[t][60] for t in hist}
    curve, bench_curve, decisions = [], [], []
    P = strategy.PARAMS
    for i in range(60, len(dates)):
        prices = {t: closes[t][i] for t in hist}
        broker.check_exits(prices, P)
        if (i - 60) % 5 == 0:
            analyses = [strategy.analyze(t, closes[t][:i+1]) for t in hist]
            targets = strategy.target_weights(analyses, P)
            eq = broker.equity(prices)
            for sym in list(broker.positions):
                if sym not in targets:
                    broker.sell(sym, 1.0, prices[sym], "REBALANCE_EXIT", ["dropped from target set"])
            for sym, w in targets.items():
                cur = broker.positions.get(sym, {"qty": 0})["qty"] * prices[sym]
                want = w * eq
                if want - cur > 0.02 * eq:
                    a = next(x for x in analyses if x["symbol"] == sym)
                    broker.buy(sym, want - cur, prices[sym], "MOMENTUM_ENTRY", a["evidence"])
            decisions.append(dict(date=dates[i], targets=targets,
                analyses=[{k: a[k] for k in ("symbol","verdict","score")} for a in analyses]))
        curve.append((dates[i], round(broker.equity(prices), 2)))
        bench_curve.append((dates[i], round(sum(bench_qty[t] * closes[t][i] for t in hist), 2)))
    def stats(c):
        peak, mdd = c[0][1], 0.0
        for _, v in c:
            peak = max(peak, v); mdd = min(mdd, v / peak - 1)
        return dict(final=c[-1][1], total_return=round(c[-1][1] / start_cash - 1, 4), max_drawdown=round(mdd, 4))
    return dict(dates=[dates[60], dates[-1]], strategy=stats(curve), benchmark=stats(bench_curve),
                curve=curve, bench_curve=bench_curve, trades=broker.log, decisions=decisions,
                final_snapshot=broker.snapshot({t: closes[t][-1] for t in hist}))

def live_session():
    toks = data.nav_universe()
    out = []
    for t in toks:
        und = data.underlying(t["symbol"])
        stale = data.nav_freshness_minutes(t)
        paused = bool(t.get("paused_features"))
        if t["symbol"] in PRIVATE:
            closes, mkt = [], None
        else:
            try:
                h = data.fetch_history(und, rng="1y")
                closes = [c for _, c in h]
                mkt = closes[-1]
            except Exception:
                closes, mkt = [], None
        if closes:
            a = strategy.analyze(t["symbol"], closes, nav=t["nav_price"], market_price=mkt,
                                 nav_stale_min=stale, paused=paused)
        else:
            a = dict(symbol=t["symbol"], verdict="NAV_WATCH", score=0,
                     evidence=[f"NAV ${t['nav_price']} (Chainlink), private underlying — NAV monitoring only"])
        a.update(name=t["name"], nav=t["nav_price"], nav_stale_min=stale,
                 contract=t.get("contract_address"), supply=t.get("total_supply"),
                 multiplier=t.get("multiplier"), market_price=mkt)
        out.append(a)
    return out

if __name__ == "__main__":
    hist = load_universe_histories()
    print("universe:", sorted(hist))
    bt = backtest(hist)
    print(json.dumps({k: bt[k] for k in ("dates","strategy","benchmark")}, indent=1))
    print("trades:", len(bt["trades"]))
    live = live_session()
    for a in sorted(live, key=lambda x: -x["score"]):
        print(a["symbol"], a["verdict"], a["score"], "|", "; ".join(a["evidence"][:3]))
    json.dump(dict(backtest=bt, live=live), open("evidence/run.json", "w"), indent=1)
    print("saved evidence/run.json")
