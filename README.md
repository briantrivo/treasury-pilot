# TreasuryPilot — Agentic Stock Finance on Base

An autonomous **research-to-portfolio agent** for Base B20 tokenized stocks.
It reads Coinbase's public Tokenized Stocks API, scores every NAV-fed B20
token with transparent rules, refuses trades that break its safety rails, and
manages a **paper portfolio** whose every decision cites its evidence.
Other agents can hire it over MCP; research is priced per call (x402-ready),
so the agent earns its own treasury and paper-invests the surplus.

> **Paper trading only. Not financial advice.** TreasuryPilot never places real
> orders, never custodies funds, and does not enable trading for anyone.
> B20 tokenized stocks are issued under Regulation S and are not offered to
> U.S. persons. Backtest results are hypothetical and do not predict future
> performance.

## Why this is B20-native (not a generic stock bot)
- **NAV-premium gate:** every buy checks the B20 market price against the
  token's Chainlink NAV feed from the Tokenized Stocks API and refuses
  premiums above 2% — a signal that only exists for tokenized stocks.
- **Feed-freshness refusal:** stale NAV (>24h) or paused tokens are refused
  automatically, with the reason in the audit log.
- **Corporate-action aware:** multipliers and corporate actions come from the
  same API (B20 does not rebase; splits/dividends move the multiplier).

## Strategy (deterministic core; the LLM only explains)
- Momentum: 60d return > 0 AND 20d return > 0.
- Volatility filter: 20d realized vol < 60% annualized.
- NAV gate: premium ≤ 2%, feed fresh, token not paused.
- Risk caps: max 5 positions, max 25% each, 10% cash floor, stop-loss −12%,
  take-profit trim +25%, rebalance every 5 sessions. No leverage, no shorting.

## Evidence (real runs, reproducible)
- Backtest on underlying-equity daily history for the 11 public names in the
  B20 NAV universe, 2025-09-02 → 2026-12-11, $10,000 start, 5bps slippage:
  **agent +31.5%, max drawdown −24.1%** vs equal-weight buy & hold
  **+116.2%, max drawdown −62.8%**. The agent deliberately trades upside for
  survival — a treasury that cannot die. (B20 tokens launched in 2026, so
  history comes from the underlyings; live signals use the real B20 NAV feed.
  Sensitivity: raising the vol cap to 90% gives +39.4% / −25.8% DD.)
- Live session (2026-12-12): 13 NAV tokens analyzed; only METAc passed every
  gate (score 100, NAV premium −0.01%). Paper fill executed via MCP:
  BUY 2.6288 METAc @ $684.72. Full audit log in `evidence/`.

## Run it
```bash
python3 agent/engine.py          # backtest + live session -> evidence/run.json
python3 -m unittest discover -s tests   # 10 tests
python3 mcp_server.py            # MCP stdio server (5 tools)
python3 -m http.server -d site   # dashboard at localhost:8000
```
No API keys required. Python 3.10+ standard library only.

## MCP tools
| Tool | What it does | x402 price |
|---|---|---|
| `analyze_stock` | Momentum/vol/NAV-premium verdict with cited evidence | $0.01 |
| `propose_trade` | Today's target portfolio + all analyses | $0.05 |
| `execute_paper_trade` | Simulated fill (5bps slippage), audit-logged | free |
| `get_positions` / `get_performance` | Portfolio, P&L, audit tail | free |

## Architecture
`agent/data.py` Tokenized Stocks API + history · `agent/strategy.py` rules ·
`agent/paper.py` paper broker + audit log · `agent/engine.py` backtest/live ·
`mcp_server.py` agent interface · `site/` public dashboard.

Built during Base Stocks Maxxing Season (Nov 13 – Dec 12, 2026) for the
Agentic Stock Finance track (research-to-portfolio agents, idea 2.2; treasury
loop, idea 2.1). MIT license.
