# Verification log — Depeg strategy

Run locally 2026-12-30 with the repository owner's approval to build and run
the engine. Engine commit `0cc833dadc17d5e616a2109f1c7f184541184ab8`,
.NET SDK 10.0.405.

| Check | Outcome |
| --- | --- |
| `dotnet build src/Bytex.Cli` | Succeeded, 0 warnings, 0 errors |
| Node catalog (`documents catalog`) | Verified exact node types/ports used: `data.bars`, `cond.compare`, `cond.any`, `cond.all`, `cond.holdFor`, `act.order`; multi-candle-series definitions with minute/hour/day/week/month aggregation |
| Binance archive availability | USD1USDT 1m/15m/1h/1d/1w/1mo Oct+Nov 2026 all HTTP 200; Dec 2026 monthly files not yet published (404), not used |
| Archive checksums | All 12 `.CHECKSUM` files verified OK with `sha256sum -c` |
| Depeg in data | Nov 1m low 0.94, min close 0.94035; first close < 0.995 at 2026-11-28 06:30 UTC; Oct min 1m close 0.99889, zero closes < 0.995 |
| Instrument fetch | `catalog fetch-instruments` BINANCE returned HTTP 451 (restricted location); supplied `usd1usdt-instrument.json` instead, fee 0.1% stated as assumption |
| Catalog import | 87,840 + 5,856 + 1,464 + 61 + 9 + 2 = 95,232 bars; `catalog check` clean |
| `documents validate --catalog` | Valid, 1 warning (`NO_EXIT`: exit is tiered sell orders in phases, not a `risk.exit` node) |
| Backtest run 1 | 3 orders, 6 fills; sells 2026-11-28 06:30:59 @ 0.99488 and 06:41:59 @ 0.98722; buy-back 9,808.44 USD1 from 17:41:59; ending 9,808.44 USD1 + 89.52115792 USDT; fees 19.71176708 USDT |
| Backtest run 2 (determinism) | `result.json` identical to run 1 except `runStarted`, `runFinished`, `elapsedSeconds` timing fields; all figures identical |
| Duplicate check | GitHub issue search `repo:BYTEX-TRADE/bytex depeg`: 0 results. `stablecoin`: PR #4140 (buying stablecoin dips, opposite direction), issues #6317/#6318 (Kraken fees). No existing depeg-exit guard found in that search; search is lexical, not exhaustive |
| Submission | Nothing submitted, forked, starred or posted. Local pack only, awaiting owner approval |
| Expanded evidence 2026-12-30 | 160 simulation records, 9 stablecoins, 20 windows, 4 timeframes, 5 threshold variants (`evidence/records.csv`); 20 Binance archives SHA-256 verified against `.CHECKSUM` (`evidence/checksums.txt`); DAI/FRAX/USDD/MIM/LUSD/PYUSD/USR/USDR/hyUSD excluded, no Binance archive pair for event months; FRAX 2026 excluded, ticker is now governance token not stablecoin |
| Simulation cross-check | USD1 Nov 2026 simulation guard end 9,905.59 vs engine 9,897.86 valued (0.08% diff, close-fill vs bar-path fill); exit times match |
| Re-validate + rerun 2026-12-30 | `documents validate` valid, 1 `NO_EXIT` warning; engine backtest run twice, identical figures, only timing fields differ |
