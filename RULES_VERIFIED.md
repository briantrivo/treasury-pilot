# Base Stocks Maxxing Season — Verified Rules (checked 2026-12-12 01:10 VN)

Sources (primary):
- Quest page: https://www.base.org/stocksmaxxing
- Official Rules: https://www.base.org/stocksmaxxing/rules
- Tokenized Stocks API docs: https://docs.base.org/sdks/tokenized-stocks/overview

## Deadline — CONFIRMED, matches report
- Submission form due **11:59 PM UTC, December 12, 2026** (official FAQ).
- Converted: **Sunday 2026-12-13 06:59 Asia/Ho_Chi_Minh** (verified with `date`).
- Quest Period: Nov 5 – Dec 12, 2026. Build window Nov 13 – Dec 12.

## Cost — $0 CONFIRMED (Rules §5)
- "NO PURCHASE OR PAYMENT NECESSARY TO ENTER OR WIN."
- "No purchase, transaction, wallet funding, token holding, or payment of any kind is required to enter. If deploying to Base or testing a project requires network (gas) fees, Entrants may use a Base testnet. Testnet Submissions will not be judged less favorably because they were built on testnet."
- → Paper-trading / testnet entry is fully compliant at $0.

## Eligibility — Vietnam OK (Rules §4)
- 18+, not resident of OFAC-sanctioned countries. Vietnam is not OFAC-sanctioned. Individual or team ≤5.
- FAQ caveat: "projects that enable trading for US users are not eligible" → our entry is a research + paper-trading agent; it does not enable real trading for anyone. Tokenized stocks themselves are Regulation S (non-US).

## Tracks & prizes
- Three tracks judged separately: Meme and Community Economies; **Agentic Stock Finance**; Programmable Stock Markets.
- Total $100,000+ = $50,000 Base-track prizes + $48,000 partner prizes + $6,000 community build-in-public award (official FAQ).
- Per-track Base pools reported by track sections/press: Agentic Stock Finance ≈ $20,000–21,000 (exact split on Quest Page track section; treat $20k as the Base pool).
- Prizes paid in **USDC on Base**, normally within 30 days after winner verification (Rules §10).

## How to enter (Rules §5) — ALL THREE required
1. Public X post with a **video demo** explaining how it works, tagging **@buildonbase**.
2. Official submission form on the Quest Page (X post link + track(s) + requested info).
3. Any Track Section requirements.
- One submission per track; a project may enter multiple tracks if the Quest Page allows, but can win in only one.

## Submission requirements (Rules §6)
- Built on or meaningfully integrated with Base; fits the track. Original work; pre-existing code allowed if the form describes what was built during the Quest Period. Must comply with securities/commodities/etc. laws; must not claim rights in underlying companies that the asset does not provide.

## Judging
- Sponsor-chosen panel; criteria on Quest Page, weighted equally unless stated (Rules §7).
- Reported weighting (press/registries summarizing the Quest Page): **traction 50% / product quality 25% / public build activity 25%**. Late entry → maximize product quality + build-in-public signals; traction via a public live demo + X thread.

## Winner process (Rules §9)
- Notified by email/X DM; respond within **7 days** with ID/age/residence proof, sanctions screening, W-9/W-8 form, Base wallet address, signed declarations. Prize forfeited if late.

## Data environment (verified live 2026-12-12)
- Public Tokenized Stocks API: `https://api.coinbase.com/v1/tokenized-stocks` — read-only, **no API key**. Returns contract_address, symbol (B20 ticker convention: underlying + lowercase "c"), multiplier, total_supply, paused_features, and for 13 tokens a Chainlink-based `nav_price` + `nav_price_updated_at`.
- Live check: 236 tokens with supply; 13 with NAV (AAPLc, AMZNc, ANTc, CRCLc, GOOGLc, INTCc, METAc, MSFTc, MSTRc, NVDAc, SNDKc, SPCXc, TSLAc).
- Corporate actions endpoint: `/v1/tokenized-stocks/corporate-actions` (multiplier changes for splits/dividends; B20 does not rebase).
- Underlying price history: Yahoo Finance chart API (public) for backtesting the strategy on the underlying equities; the agent's live signals use the B20 NAV feed. Clearly labeled in the product.

## Our entry design vs rules
- Track: Agentic Stock Finance, idea 2.2 "Research-to-portfolio agents" (+ 2.1 treasury loop: the agent sells research via MCP/x402-ready pricing and paper-invests its surplus).
- No real trading, no wallet funding, no US-user trading enablement. Paper portfolio only, with an honest disclaimer everywhere.
