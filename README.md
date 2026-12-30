# Depeg strategy

Stablecoin depeg guard strategy for the BYTEX trading engine, built for the
BYTEX Community strategy track.

Entry pack: `examples/community/Agozie180-depeg-strategy/`
(strategy.json, backtest.json, result.json, README, evidence, audit).

Multi-timeframe: 1m fast exit trigger, 15m/1h confirmation,
24h/7d/1M peg-regime context. Below $0.995 sells half, below $0.990
sells the rest, re-entry only after peg recovery holds.

Evidence: 160 measured records across 9 stablecoins plus a BYTEX engine
backtest on real Binance USD1/USDT data. See the entry README and
`evidence/summary.md` for figures, limits and reproduction commands.
No profit or capital guarantee is claimed.
