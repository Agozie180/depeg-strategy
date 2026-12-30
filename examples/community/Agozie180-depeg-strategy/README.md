# Depeg strategy

A capital-protection guard for someone already holding a dollar stablecoin.
It does not try to profit from a depeg and it does not guarantee exit at par:
it exits early, in tiers, when the market price breaks away from $1, and only
re-enters after the peg has recovered across every timeframe it watches.

Market in the backtest: **USD1/USDT spot on Binance**, starting balance
**10,000 USD1, 0 USDT**. USD1 fell to a 0.94 low on Binance on 28 Nov 2026
and recovered the same day, which makes it a clean test of the exact failure
this strategy exists for: a holder who did nothing watched $10,000 of
"stable" value mark at $9,400 at the low.

## Timeframes and rules

Deviation is measured against the $1 peg: `depeg_bps = (1 - price) x 10,000`.
50 bps = price below 0.995, 100 bps = price below 0.990. All comparisons use
candle closes. The fastest timeframe is the trigger; slower timeframes never
delay an exit.

| Timeframe | Role | Rule |
| --- | --- | --- |
| 1m | Fast exit trigger | Close < 0.995 sells 5,000 USD1 (half). Close < 0.990 sells the remaining 5,000. |
| 15m | Confirmation / backup trigger | Same 0.995 / 0.990 tiers if the 1m feed gaps. |
| 1h | Confirmation / backup trigger | Same 0.995 / 0.990 tiers. |
| 24h (1d) | Peg-regime context | A daily close < 0.995 means the regime is broken: exit the rest. Daily close >= 0.998 required to re-enter. |
| 7d (1w) | Peg-regime context | Weekly close < 0.995 exits the rest. Weekly close >= 0.998 required to re-enter. |
| 1M (1mo) | Peg-regime context | Monthly close < 0.995 exits the rest. Monthly close >= 0.998 required to re-enter. |

Phases: `holding` -> `reduced` (half sold) -> `exited` -> back to `holding`
only on re-entry. If price gaps straight through both tiers in one bar, both
sell orders fire and the full 10,000 exits.

**Re-entry** (all must hold): 1m close >= 0.999 for 60 consecutive bars,
15m close >= 0.999, 1h close >= 0.999, and the latest 1d, 1w and 1M closes
all >= 0.998. It then buys back with 99% of the free USDT balance. Re-entry
is deliberately slower than exit.

**Sizing and risk:** fixed tiers sized to the 10,000 USD1 starting balance
(5,000 + 5,000); scale the fixed quantities to the amount actually held.
One instrument, no leverage, no shorting, market orders only. The validator
reports one `NO_EXIT` warning because the exit is expressed as tiered sell
orders in phases, not a `risk.exit` node attached to an opened position; the
starting balance is held, not opened by the strategy.

## Backtest

Engine commit `0cc833dadc17d5e616a2109f1c7f184541184ab8`. Data: Binance
public archive (`data.binance.vision`), USD1USDT spot klines for
2026-10 and 2026-11 at 1m, 15m, 1h, 1d, 1w and 1mo (Binance's monthly
interval code). October is the normal period, November contains the depeg.
Bar timestamps are the Binance close times, so a bar is only seen once it has
closed. Fees: 0.1% maker/taker in `usd1usdt-instrument.json` (stated
assumption; venue instrument fetch was geo-blocked with HTTP 451, so the
instrument definition is supplied in this directory). Fills are the engine's
simulated bar-path fills; no extra slippage model was added. No seed: the
run is deterministic. Data files are not redistributed here; `fetch-data.sh`
downloads them and verifies Binance's `.CHECKSUM` files.

SHA-256 of the archives used:

```
1a7c64acd007d71cba9d4f0b4256654c3c974832086ccdecbbe2f454ffd58803  USD1USDT-1m-2026-10.zip
c5c93a369ebe5d416e67d241e11d5d3029c2637e7b06853701db3604b52f9b0d  USD1USDT-1m-2026-11.zip
5cd67191aeed283d73ccec2b70b34a297f9b503c871f2951e57fd43384570088  USD1USDT-15m-2026-10.zip
6028279a79952c4da90640300fc0270baf2fbed320dcafc61527bce204b42a5e  USD1USDT-15m-2026-11.zip
8d184e16636f53a98d540e9196613c2af3fe2e13e6055721da1a08a064e1951a  USD1USDT-1h-2026-10.zip
cab692cf5a3ec331ae373ae7488a1147d9c6abba2518ab458a6ee9e9bfa84984  USD1USDT-1h-2026-11.zip
adf5e61a2c71967c0dc3360507b209f1261d14310c588f147382572c5790a3f8  USD1USDT-1d-2026-10.zip
d156c7b2e19ce17bc1ee40c76bbea2bd00849469a4ab21c45c4537046fbc9187  USD1USDT-1d-2026-11.zip
dcc256b89f37d18e6f8be202bf13b77a58f3b5d600e5c1772d9a615723198bdb  USD1USDT-1w-2026-10.zip
c174f3b1229fcd360eac54b4f65da009ec69790423d12bf9f836ed98d56582fe  USD1USDT-1w-2026-11.zip
8bfbe53d89f3f5eba924cd08465eb0dfa255ee50de1b84e5e747dcc5ba06cf8e  USD1USDT-1mo-2026-10.zip
3d2be22aca050da0358d2486c9ebe60f01ae0ce0e46ab94c5a6d185a4a792b75  USD1USDT-1mo-2026-11.zip
```

### Reproduce

From the repository root, with the .NET 10 SDK:

```sh
sh examples/community/Agozie180-depeg-strategy/fetch-data.sh
dotnet run --project src/Bytex.Cli -- documents validate \
  --document examples/community/Agozie180-depeg-strategy/strategy.json \
  --catalog ./catalog
dotnet run --project src/Bytex.Cli -- backtest \
  --config examples/community/Agozie180-depeg-strategy/backtest.json \
  --output ./reports
```

### Results (checkable figures, USDT unless stated)

3 orders, 6 fills, 95,232 bars processed. No trades at all in October
(minimum 1m close 0.99889, never below the 0.995 tier), so the normal-period
false-exit cost in this window was zero. On 28 Nov 2026:

| Time (UTC) | Action | Fill |
| --- | --- | --- |
| 06:30:59 | Sell 5,000 USD1 (1m close 0.99488 broke 50 bps) | 0.99488, fee 4.9744 USDT |
| 06:41:59 | Sell 5,000 USD1 (100 bps tier) | 0.98722, fee 4.9361 USDT |
| 17:41:59-17:44:59 | Buy back 9,808.44 USD1 in 4 fills after peg recovery | 0.99920-0.99930, fees 9.8013 USDT |

Ending balances: **9,808.44 USD1 + 89.52115792 USDT**, total fees
**19.71176708 USDT**. Valued at the final 1m close (0.99999, 30 Nov), that
is **9,897.86 USDT** against 10,000 at par. The engine's per-currency
maximum drawdown figures are 599.15132928 USDT (USDT equity starts at 0, so
this is not a portfolio drawdown percentage) and 0 USD1; the valued
portfolio ended about 102 USDT below par, as below.

Honest comparison on the same data:

- Hold through the trough: 10,000 USD1 marked **9,400 USDT** at the 0.94 low
  (9,403.50 at the lowest 1m close, 0.94035). The guard had already exited
  at 0.99488 / 0.98722, receiving 9,900.59 USDT after sell fees.
- Hold to recovery: 10,000 USD1 was worth 9,999.90 USDT at the end, so
  against a holder who waited out this V-shaped depeg, the guard **cost
  about 102 USDT** in discount plus fees. That is the insurance premium.
  The guard pays off only when a depeg does not recover, or recovers after
  the holder would have been forced to sell lower.

## Limitations

- Exit at par is not guaranteed. A gap straight from 1.00 to 0.94 fills at
  the gapped price; the tiers only help when price travels through them.
- Market-order fills in a real depeg can be far worse than simulated
  bar-path fills: thin books, wide spreads, venue outages and withdrawal
  halts are not modelled here.
- Converting into USDT swaps one stablecoin's risk for another's. It is a
  flight to the more liquid peg, not to cash.
- Thresholds are a trade-off: tighter tiers exit nearer par but false-exit
  on ordinary noise and bleed fees; the 50/100 bps tiers did not trigger in
  the normal month tested, which is one month on one pair, not proof.
- One venue's price is watched. A venue-specific dislocation can trigger an
  exit while the peg is intact elsewhere, and vice versa.
- Fixed 5,000 tiers assume a 10,000 USD1 holding; resize before use.
- This is a backtest of one depeg event. It shows the mechanism works and
  what it cost; it is not evidence about the next depeg.

AI assistance disclosure: this strategy document and README were drafted with
AI assistance, then validated and backtested as described above; the figures
are real engine output, checked against the fills.

## Expanded evidence (160 records)

Beyond the single engine backtest above, `evidence/` contains 160 measured
records across 9 stablecoins with Binance archive data (USD1, USDC, TUSD,
FDUSD, UST, USDe, BUSD, USDP, RLUSD), event and normal windows, timeframes
1m/15m/1h/1d, and five threshold variants. Method, aggregate findings,
excluded coins with reasons, and sources: `evidence/summary.md`; full table
`evidence/records.csv`; reproduction `evidence/simulate.py`; archive
SHA-256 `evidence/checksums.txt`. Headline: in recovering depegs the guard
cost a median 94.31 USDT per 10,000 versus holding across the five clean
event windows (insurance premium);
in the UST collapse it saved 7,449.29 USDT. Threshold sweep supports
keeping the 0.995/0.990 tiers. Simulation records are labelled as such and
cross-checked against the engine result; they are not engine output.
