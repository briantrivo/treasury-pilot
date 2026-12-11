"""TreasuryPilot MCP server (stdio JSON-RPC). Tools for agent-to-agent use.

Pricing is x402-ready (per-call USDC on Base): analyze_stock $0.01,
propose_trade $0.05 — the agent earns research revenue into its treasury,
then paper-invests the surplus under the same transparent rules.
Paper trading only. No real orders, no custody, not financial advice.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent import data, strategy
from agent.paper import PaperBroker

STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidence", "paper_state.json")

def load_broker():
    b = PaperBroker()
    if os.path.exists(STATE):
        s = json.load(open(STATE))
        b.cash, b.positions, b.log = s["cash"], s["positions"], s["log"]
    return b

def save_broker(b):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(dict(cash=b.cash, positions=b.positions, log=b.log), open(STATE, "w"))

def prices_now():
    out = {}
    for t in data.nav_universe():
        und = data.underlying(t["symbol"])
        if t["symbol"] in ("ANTc", "SPCXc"): continue
        try: out[t["symbol"]] = data.fetch_history(und, rng="1y")[-1][1]
        except Exception: pass
    return out

TOOLS = [
 dict(name="get_positions", description="Current paper portfolio: cash, equity, positions with P&L.", inputSchema=dict(type="object", properties={})),
 dict(name="analyze_stock", description="Analyze one B20 tokenized stock (e.g. NVDAc): momentum, volatility, NAV premium, verdict with cited evidence. x402 price $0.01.", inputSchema=dict(type="object", properties=dict(symbol=dict(type="string")), required=["symbol"])),
 dict(name="propose_trade", description="Propose today's paper trades from the transparent strategy rules, each with evidence. x402 price $0.05.", inputSchema=dict(type="object", properties={})),
 dict(name="execute_paper_trade", description="Execute a proposed paper trade (simulated fill, 5bps slippage). Never a real order.", inputSchema=dict(type="object", properties=dict(symbol=dict(type="string"), side=dict(type="string", enum=["buy","sell"]), notional_usd=dict(type="number")), required=["symbol","side","notional_usd"])),
 dict(name="get_performance", description="Paper performance: equity, P&L, trade count, audit-log tail.", inputSchema=dict(type="object", properties={})),
]

def call(name, args):
    b = load_broker()
    if name == "get_positions":
        return b.snapshot(prices_now())
    if name == "analyze_stock":
        raw = args["symbol"].strip()
        tok = next((t for t in data.nav_universe() if t["symbol"].lower() in (raw.lower(), raw.lower() + "c")), None)
        sym = tok["symbol"] if tok else raw
        if not tok: return dict(error=f"{sym} not in NAV universe")
        h = data.fetch_history(data.underlying(sym), rng="1y")
        a = strategy.analyze(sym, [c for _, c in h], nav=tok["nav_price"], market_price=h[-1][1],
                             nav_stale_min=data.nav_freshness_minutes(tok), paused=bool(tok.get("paused_features")))
        a.update(name=tok["name"], nav=tok["nav_price"], contract=tok.get("contract_address"))
        return a
    if name == "propose_trade":
        from agent.engine import live_session
        live = live_session()
        targets = strategy.target_weights(live)
        return dict(targets=targets, analyses=[{k: a.get(k) for k in ("symbol","verdict","score","evidence")} for a in live])
    if name == "execute_paper_trade":
        raw = args["symbol"].strip()
        sym = next((k for k in prices_now() if k.lower() in (raw.lower(), raw.lower() + "c")), raw)
        px = prices_now().get(sym)
        if not px: return dict(error="no price")
        if args["side"] == "buy":
            r = b.buy(sym, float(args["notional_usd"]), px, "MCP_EXECUTE", ["paper fill via MCP tool"])
        else:
            cur = b.positions.get(sym, {"qty": 0})["qty"] * px
            r = b.sell(sym, min(1.0, float(args["notional_usd"]) / cur) if cur else 0, px, "MCP_EXECUTE", ["paper fill via MCP tool"])
        save_broker(b)
        return r or dict(error="nothing executed")
    if name == "get_performance":
        s = b.snapshot(prices_now())
        s.update(trades=len(b.log), audit_tail=b.log[-5:])
        return s
    return dict(error="unknown tool")

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        req = json.loads(line)
        m, rid = req.get("method"), req.get("id")
        if m == "initialize":
            res = dict(protocolVersion="2024-11-05", capabilities=dict(tools={}),
                       serverInfo=dict(name="treasurypilot", version="1.0.0"))
        elif m == "tools/list":
            res = dict(tools=TOOLS)
        elif m == "tools/call":
            out = call(req["params"]["name"], req["params"].get("arguments", {}))
            res = dict(content=[dict(type="text", text=json.dumps(out, indent=1))])
        elif m == "notifications/initialized":
            continue
        else:
            res = dict(error=f"unsupported method {m}")
        print(json.dumps(dict(jsonrpc="2.0", id=rid, result=res)), flush=True)

if __name__ == "__main__":
    main()
