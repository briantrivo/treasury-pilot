# Submission draft — Base Stocks Maxxing, Agentic Stock Finance

## Form fields (paste-ready)
- Project name: TreasuryPilot
- Track: Agentic Stock Finance
- One-liner: An autonomous agent that researches Base B20 tokenized stocks with transparent, evidence-cited rules, refuses unsafe trades, and manages a paper treasury — hireable by other agents over MCP.
- What was built during the Quest Period: everything — data layer on the public Tokenized Stocks API, deterministic strategy core (momentum + volatility cap + B20 NAV-premium gate), paper broker with full audit log, backtest engine, MCP server (5 tools, x402-ready pricing), public dashboard, demo video, 10 passing tests.
- Project URL: <GitHub Pages URL after publish>
- Repo: <GitHub repo URL after publish>
- X post: <link after posting>

## Description (form long text)
TreasuryPilot is a research-to-portfolio agent for Base B20 tokenized stocks.
It ingests Coinbase's public Tokenized Stocks API (236 B20 tokens; 13 with a
live Chainlink NAV feed), scores each token with transparent rules — 60d/20d
momentum, a 60% volatility cap, and a B20-native NAV-premium gate that refuses
buys trading more than 2% above NAV, stale NAV feeds, and paused tokens — then
manages a paper portfolio under hard risk caps (max 5 positions, 25% each,
−12% stop-loss, +25% take-profit trim, 10% cash floor, no leverage). Every
decision, including every refusal, is written to an audit log with its cited
evidence. The deterministic core decides; language models only explain.

Other agents can hire TreasuryPilot over MCP (analyze_stock, propose_trade,
execute_paper_trade, get_positions, get_performance). Research is priced per
call in an x402-ready design, so the agent earns USDC revenue into its
treasury and paper-invests the surplus under the same rules — the
earn → reserve → stock treasury loop.

Evidence: backtest on real underlying-equity history (2025-09-02 →
2026-12-11) returned +31.5% with −24.1% max drawdown versus +116.2% / −62.8%
for equal-weight buy & hold — the agent trades upside for survival, which is
what a treasury agent is for. Live on 2026-12-12 it analyzed all 13 NAV
tokens, found only METAc passing every gate (score 100, NAV premium −0.01%),
and executed an audited paper fill. Paper trading only; not financial advice;
no real orders, no custody, no trading enablement for any user.

## X post draft (attach demo_video.mp4, tag @buildonbase)
Meet TreasuryPilot 🤖📈

An autonomous agent for @base B20 tokenized stocks:
• Reads the public Tokenized Stocks API + Chainlink NAV feeds
• Transparent rules: momentum + vol cap + NAV-premium gate
• Refuses stale feeds, paused tokens & >2% NAV premiums — with reasons
• Paper-trades under hard risk caps; every decision audit-logged
• Hireable by other agents over MCP (x402-ready)

Backtest: +31.5% with −24% max drawdown vs −63% for buy & hold.
It trades upside for survival — that's what a treasury agent is for.

Paper only. Not financial advice. Built for Stocks Maxxing Season.
@buildonbase

#Base #B20 #AgenticFinance
