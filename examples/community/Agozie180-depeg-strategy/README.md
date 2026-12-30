# Depeg strategy

**A stablecoin depeg guard for the BYTEX trading engine.**
**BYTEX Community strategy track entry by Agozie180.**

> Stablecoins are where people park capital they cannot afford to lose:
> salary, trading capital, business money, prize money. They trust the $1
> peg and stop watching the chart. Depeg strategy watches it for them,
> every minute, across six timeframes, and exits early in tiers when the
> market price breaks away from $1 — before a bad hour becomes a total
> loss. It is insurance, not a profit strategy, and this README measures
> both what the insurance costs and what it saves.

| | |
| --- | --- |
| **Strategy name** | Depeg strategy |
| **Type** | BYTEX strategy document (JSON, schema v2), no C# required |
| **Market in backtest** | USD1/USDT spot, Binance |
| **Starting balance** | 10,000 USD1, 0 USDT (a holder, not a trader opening a position) |
| **Timeframes** | 1m, 15m, 1h, 24h (1d), 7d (1w), 1M (1mo) |
| **Exit tiers** | Sell half below $0.995, sell the rest below $0.990 |
| **Re-entry** | Only after peg recovery holds across all timeframes |
| **Evidence** | 1 BYTEX engine backtest + 160 measured records, 9 stablecoins |
| **Headline result** | UST collapse: saved 7,449 USDT of 10,000. Recovering depegs: median cost 94.31 USDT per 10,000 vs holding |

---

## 1. The problem

A dollar stablecoin is supposed to trade at $1. In practice, repeatedly,
it does not:

- **USD1** (Trump-family World Liberty Financial) fell to **$0.94 on
  Binance on 28 Nov 2026**, on a weekend, and recovered the same day.
  Only eligible BitGo customers could redeem directly at $1; everyone
  else faced the market price.
- **USDC** fell to about **$0.87 in March 2023** during the Silicon
  Valley Bank failure.
- **FDUSD** fell to about **$0.87 in April 2025**. **USDe** printed about
  **$0.65 on Binance in October 2025**. **TUSD** fell to about **$0.97 in
  January 2024**.
- **UST** collapsed in May 2022 and never recovered. Holders who waited
  lost almost everything.

Three facts make this a community problem, not a trader problem:

1. **Holders are not watching.** The whole point of a stablecoin is that
   you do not have to watch it. Depegs happen at night, on weekends,
   during bank failures and liquidation cascades.
2. **Humans are slow, depegs are fast.** USD1 went from $1 to $0.94 in
   about an hour. By the time a holder sees a headline, the exit price
   is already gone.
3. **Redemption at $1 is not available to everyone.** For USD1, direct
   redemption was limited to eligible issuer customers. Retail holders
   only have the market. A market exit rule is the protection they can
   actually use.

## 2. The solution

Depeg strategy is a guard that sits on a stablecoin holding and converts
it to a more liquid stablecoin (USDT in the backtest) early, in tiers,
when the peg breaks — then buys back only after the peg has demonstrably
recovered.

It does **not** try to profit from a depeg. It does **not** guarantee
exit at par. It trades a small, measured insurance premium in depegs
that recover for protection against the depeg that does not.

Deviation is measured against the $1 peg:

```
depeg_bps = (1 - price) x 10,000
$0.995 = 50 bps below peg      $0.990 = 100 bps below peg
```

All comparisons use candle closes, so a single wick does not trigger an
exit.

### How it works

```
                 HOLDING 10,000 stablecoin
                          |
        1m close < $0.995 ? ---- no ----> keep holding, keep watching
                          | yes
                 SELL HALF (5,000)  ->  REDUCED
                          |
        close < $0.990 ? ------- no ----> keep watching
                          | yes
                 SELL THE REST      ->  EXITED (holding USDT)
                          |
        peg recovered on 1m (60 bars >= $0.999)
        + 15m/1h >= $0.999 + 1d/1w/1M >= $0.998 ?
                          | yes
                 BUY BACK with 99% of USDT  ->  HOLDING
```

Exit is fast and tiered. Re-entry is deliberately slow. That asymmetry
is the strategy: getting out early matters more than getting back in
early, and re-entering into a still-broken peg is how holders lose twice.

### Multi-timeframe design

Normal exchange timeframes, each with a defined job. The fastest
timeframe is the trigger; slower timeframes never delay an exit.

| Timeframe | Role | Rule |
| --- | --- | --- |
| **1m** | Fast exit trigger | Close < $0.995 sells half. Close < $0.990 sells the rest. |
| **15m** | Confirmation / backup | Same $0.995 / $0.990 tiers if the 1m feed gaps. |
| **1h** | Confirmation / backup | Same $0.995 / $0.990 tiers. |
| **24h (1d)** | Peg-regime context | Daily close < $0.995: regime broken, exit the rest. Daily close >= $0.998 required to re-enter. |
| **7d (1w)** | Peg-regime context | Weekly close < $0.995 exits the rest. Weekly close >= $0.998 required to re-enter. |
| **1M (1mo)** | Peg-regime context | Monthly close < $0.995 exits the rest. Monthly close >= $0.998 required to re-enter. |

Phases: `holding -> reduced -> exited -> holding`. If price gaps
straight through both tiers in one bar, both sell orders fire and the
full holding exits at the gapped price — the tiers help when price
travels through them, they cannot invent a price that never traded.

**Re-entry (all must hold):** 1m close >= $0.999 for 60 consecutive
bars, 15m close >= $0.999, 1h close >= $0.999, and the latest 1d, 1w
and 1M closes all >= $0.998. Then buy back with 99% of free USDT.

**Sizing and risk:** fixed tiers sized to the 10,000 starting balance
(5,000 + 5,000); scale the quantities to the amount actually held. One
instrument, no leverage, no shorting, market orders only. The validator
reports one `NO_EXIT` warning because the exit is expressed as tiered
sell orders in phases, not a `risk.exit` node attached to an opened
position — the starting balance is held, not opened by the strategy.
The warning is expected and explained here rather than hidden.

## 3. Why the community would use this

1. **It protects parked capital, not trading capital.** Salary, savings,
   business float, hackathon prizes — money held in stablecoins
   precisely because it must not move.
2. **It is awake when the holder is not.** 1-minute monitoring, tiered
   exit, no headline needed.
3. **The cost is measured, not marketed.** Across five clean depeg
   events, the median cost versus holding was 94.31 USDT per 10,000.
   In the one collapse, it saved 7,449 USDT. A user can decide with
   real numbers whether the insurance is worth it.
4. **Rules are simple and checkable.** Two price tiers, one re-entry
   rule, no prediction, no signal seller, no black box. Anyone can
   rerun the backtest and the 160-record evidence pack.
5. **It uses BYTEX as intended.** One JSON document, same behaviour in
   backtest, sandbox and live, portable across the venues BYTEX
   supports. Retargeting to another stablecoin pair is an instrument
   edit plus resizing the tiers.

Who should **not** use it: holders who can redeem directly with the
issuer at $1, and holders who fully trust their stablecoin and would
rather carry collapse risk than pay the insurance premium in recovering
depegs. Both are legitimate choices; the evidence below lets each
holder make it with open eyes.

## 4. Evidence

### 4.1 BYTEX engine backtest (the submitted result)

Real Binance archive data, USD1/USDT spot, October–November 2026,
all six timeframes. October is the normal period; November contains
the 28 Nov depeg to $0.94.

- **October (normal): zero trades.** Minimum 1m close 0.99889, never
  below the $0.995 tier. False-exit cost in this window: zero.
- **28 Nov 2026:** sold 5,000 USD1 at **0.99488** (06:30:59 UTC, 1m
  close broke 50 bps), sold 5,000 at **0.98722** (06:41:59 UTC, 100 bps
  tier), bought back 9,808.44 USD1 at 0.99920–0.99930 after peg
  recovery (from 17:41:59 UTC).
- **Ending balances:** 9,808.44 USD1 + 89.52115792 USDT. Total fees
  19.71176708 USDT. Valued at the final close: **9,897.86 USDT**
  against 10,000 at par. 3 orders, 6 fills, 95,232 bars processed.
- **Honest comparison:** holding marked **9,400 USDT** at the $0.94
  trough; the guard had already received 9,900.59 USDT after sell
  fees. But USD1 recovered, so holding to the end was worth 9,999.90
  USDT and the guard **cost about 102 USDT** versus waiting. That is
  the insurance premium in a V-shaped depeg, stated plainly.

Backtest run twice from clean output: identical figures (only timing
fields differ). `result.json` is the engine's own output.

### 4.2 Expanded evidence: 160 records, 9 stablecoins

One event proves a mechanism, not a strategy. `evidence/` therefore
contains **160 measured records**: 9 stablecoins with real Binance
archive data (USD1, USDC, TUSD, FDUSD, UST, USDe, BUSD, USDP, RLUSD),
20 event and normal windows, timeframes 1m/15m/1h/1d, and five
threshold variants. Simulation records are labelled as simulation,
cross-checked against the engine result above (0.08% difference,
explained by fill model). Full method, sources, checksums and the
complete table: `evidence/summary.md`, `evidence/records.csv`,
`evidence/simulate.py`, `evidence/checksums.txt`.

Guard vs holding, base tiers $0.995/$0.990, 1m, 10,000 start:

| Event | Low | Guard end | Hold end | Guard − hold |
| --- | ---: | ---: | ---: | ---: |
| UST collapse, May 2022 | 0.225 | 9,907.08 | 2,457.79 | **+7,449.29** |
| TUSD, Jan 2024 | 0.9551 | 9,914.08 | 9,879.00 | +35.08 |
| USD1, Nov 2026 | 0.94 | 9,905.59 | 9,999.90 | −94.31 |
| FDUSD, Apr 2025 | 0.8726 | 9,847.03 | 9,984.00 | −136.97 |
| USDe, Oct 2025 | 0.65 | 9,682.63 | 9,993.00 | −310.37 |

- Median across the five clean events: **−94.31 USDT** (the premium).
- False exits: **2 of 9** normal windows (costs 14.97 and 58.95 USDT).
- Gap risk is real: USDe's first 1m close below $0.995 was **$0.9700**.
  Both tiers filled there. Early exit reduces loss; it does not erase it.
- Threshold sweep (0.998/0.995 down to 0.990/0.980): no variant
  dominates. Tighter tiers pay more fees and false-exit more; looser
  tiers exit later. The submitted **0.995/0.990** tiers stand on
  evidence, not preference.
- Coins with real depegs but no Binance archive pair for their event
  months (DAI, MIM, LUSD, USR, USDR, hyUSD and others) are listed as
  excluded with reasons in `evidence/summary.md`. Nothing was simulated
  from invented prices. USDT cannot be measured against itself; that
  limitation is stated, not hidden.

## 5. Reproduce it

Engine commit `0cc833dadc17d5e616a2109f1c7f184541184ab8`. Data: Binance
public archive (`data.binance.vision`), USD1USDT spot klines 2026-10
and 2026-11 at 1m, 15m, 1h, 1d, 1w, 1mo. Bar timestamps are Binance
close times, so a bar is only seen once closed. Fees 0.1% maker/taker
(stated assumption in `usd1usdt-instrument.json`; venue instrument
fetch was geo-blocked, HTTP 451, so the instrument is supplied here).
Fills are the engine's simulated bar-path fills; no extra slippage
model. No seed: deterministic. Raw data is not redistributed;
`fetch-data.sh` downloads it and verifies Binance `.CHECKSUM` files
(12/12 SHA-256 verified for the submitted run; hashes in
`evidence/checksums.txt`).

From the BYTEX repository root, with the .NET 10 SDK:

```sh
sh examples/community/Agozie180-depeg-strategy/fetch-data.sh
dotnet run --project src/Bytex.Cli -- documents validate \
  --document examples/community/Agozie180-depeg-strategy/strategy.json \
  --catalog ./catalog
dotnet run --project src/Bytex.Cli -- backtest \
  --config examples/community/Agozie180-depeg-strategy/backtest.json \
  --output ./reports
```

Expected: validation passes with one explained `NO_EXIT` warning;
backtest ends at 9,808.44 USD1 + 89.52115792 USDT, fees
19.71176708 USDT, matching `result.json`. Run it twice: figures are
identical.

## 6. Files in this entry

| File | What it is |
| --- | --- |
| `strategy.json` | The strategy document (JSON v2, name "Depeg strategy") |
| `backtest.json` | Runnable engine backtest configuration |
| `result.json` | Engine output from that configuration |
| `fetch-data.sh` | Downloads Binance archive data, verifies checksums, builds catalog |
| `usd1usdt-instrument.json` | Instrument definition (fee assumption stated) |
| `evidence/summary.md` | 160-record method, findings, exclusions, sources |
| `evidence/records.csv` | All 160 measured records |
| `evidence/simulate.py` | Reproduction script for the evidence records |
| `evidence/checksums.txt` | SHA-256 for every archive used |
| `verification.md` | Verification log: every check run and its outcome |
| `AUDIT.md` | Independent audit against track requirements, fixes made |

## 7. Limitations, stated plainly

- **Exit at par is not guaranteed.** A gap from $1.00 to $0.94 fills at
  the gapped price. Tiers help only when price travels through them.
- **Real fills can be worse.** Thin books, wide spreads, venue outages
  and withdrawal halts during a depeg are not modelled.
- **Converting to USDT swaps peg risk**, it does not remove it. It is a
  flight to the more liquid peg, not to cash.
- **One venue's price is watched.** A venue-specific dislocation can
  trigger an exit while the peg is intact elsewhere, and vice versa.
- **Fixed tiers assume a 10,000 holding.** Resize before use.
- **In most recovering depegs measured, the guard cost more than
  holding.** That is the premium. Anyone selling this as free
  protection is overstating it; this entry does not.

## 8. Requirements checklist

- [x] Original strategy in `examples/community/Agozie180-depeg-strategy/`
- [x] JSON strategy document, `documents validate` passing
- [x] README: idea, market, timeframes, entry/exit, sizing, risk
- [x] Backtest config + engine result, rerunnable to the same numbers
- [x] Dataset source, period, acquisition and SHA-256 checksums recorded
- [x] Deterministic: backtest twice, identical figures
- [x] No raw market data redistributed; fetch script supplied
- [ ] Fork, pull request, Discord, DoraHacks submission (submission steps)

## Author and disclosure

Agozie180. AI assistance was used to draft the
strategy document and this README; the strategy was then validated and
backtested as described, and every figure above is real engine output
or labelled simulation, checked against the fills and records.

## Licence

Apache License 2.0. See the `LICENSE` file in the repository root.
