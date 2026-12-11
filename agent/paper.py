"""Paper broker with a full audit log. No real orders ever leave this process."""
import json, time

class PaperBroker:
    def __init__(self, cash=10000.0, slippage_bps=5):
        self.cash, self.positions, self.log = cash, {}, []  # sym -> {qty, entry}
        self.slip = slippage_bps / 10000
        self.start_cash = cash

    def equity(self, prices):
        return self.cash + sum(p["qty"] * prices[s] for s, p in self.positions.items() if s in prices)

    def _record(self, action, sym, qty, price, reason, evidence):
        e = dict(ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), action=action,
                 symbol=sym, qty=round(qty, 6), price=round(price, 4),
                 reason=reason, evidence=evidence, cash_after=round(self.cash, 2))
        self.log.append(e); return e

    def buy(self, sym, notional, price, reason, evidence):
        px = price * (1 + self.slip)
        qty = min(notional, self.cash) / px
        if qty <= 0: return None
        self.cash -= qty * px
        p = self.positions.get(sym, {"qty": 0.0, "entry": px})
        p["entry"] = (p["entry"] * p["qty"] + px * qty) / (p["qty"] + qty) if p["qty"] else px
        p["qty"] += qty; self.positions[sym] = p
        return self._record("BUY", sym, qty, px, reason, evidence)

    def sell(self, sym, fraction, price, reason, evidence):
        p = self.positions.get(sym)
        if not p or p["qty"] <= 0: return None
        px = price * (1 - self.slip)
        qty = p["qty"] * fraction
        self.cash += qty * px; p["qty"] -= qty
        if p["qty"] < 1e-9: del self.positions[sym]
        return self._record("SELL", sym, qty, px, reason, evidence)

    def check_exits(self, prices, p):
        """Stop-loss / take-profit enforcement. Returns log entries."""
        out = []
        for sym in list(self.positions):
            if sym not in prices: continue
            chg = prices[sym] / self.positions[sym]["entry"] - 1
            if chg <= p["stop_loss"]:
                out.append(self.sell(sym, 1.0, prices[sym], "STOP_LOSS", [f"position {chg:+.1%} <= {p['stop_loss']:.0%}"]))
            elif chg >= p["take_profit"]:
                out.append(self.sell(sym, 0.5, prices[sym], "TAKE_PROFIT_TRIM", [f"position {chg:+.1%} >= {p['take_profit']:.0%}"]))
        return [o for o in out if o]

    def snapshot(self, prices):
        eq = self.equity(prices)
        return dict(cash=round(self.cash, 2), equity=round(eq, 2),
                    pnl_pct=round(eq / self.start_cash - 1, 4),
                    positions=[dict(symbol=s, qty=round(p["qty"], 4), entry=round(p["entry"], 2),
                                    price=prices.get(s), pnl_pct=round(prices[s] / p["entry"] - 1, 4) if s in prices else None)
                               for s, p in sorted(self.positions.items())])
