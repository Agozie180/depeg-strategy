# Depeg strategy — expanded evidence (160 records)

Generated 2026-12-30. Local only; nothing submitted.

## Method, stated plainly

- **Engine record (1):** the Bytex engine backtest in `../result.json`
  (USD1/USDT, Oct–Nov 2026, all six timeframes). Re-validated and re-run
  twice on 2026-12-30: identical figures, only timing fields differ
  (3 orders, ending 9,808.44 USD1 + 89.52115792 USDT, fees 19.71176708 USDT).
- **Simulation records (160):** `simulate.py` replicates the tiers on Binance
  archive 1m klines (start 10,000 base; sell half below tier1, rest below
  tier2; re-enter after 60 consecutive 1m closes >= 0.999, scaled by
  timeframe; 99% of USDT; 0.1% fee; fill at candle close). The engine
  document's higher-timeframe regime conditions are not replicated, so these
  are labelled simulation, not engine output.
- **Cross-check:** simulation on USD1 Nov 2026 gives guard end 9,905.59 USDT,
  fees 19.73, exits 28 Nov 06:30 @0.99488 and 06:41 @0.98883. Engine gives
  9,897.86 USDT valued, fees 19.71, exits 06:30:59 @0.99488 and 06:41:59
  @0.98722 (bar-path fill vs close fill) and a later re-entry. Difference
  7.73 USDT (0.08%) — close enough to trust the simulation's direction, not
  its last digits.
- Records = 20 windows x (4 timeframes at base tiers 0.995/0.990 + 4 extra
  threshold variants at 1m). Full table: `records.csv`. Archive SHA-256:
  `checksums.txt` (every download verified against Binance `.CHECKSUM`).
  Data itself is not redistributed; download from
  `https://data.binance.vision/data/spot/monthly/klines/<PAIR>/1m/`.

## Stablecoins tested (Binance pair vs USDT, archive data exists)

| Coin | Windows | Event |
| --- | --- | --- |
| USD1 | 2026-10 normal, 2026-11 event | 28 Nov 2026 low 0.94 on Binance, recovered same day |
| USDC | 2023-03 event*, 2023-04 normal | SVB, low ~0.87–0.88 |
| TUSD | 2023-06, 2023-11, 2023-12, 2024-01 event | Jan 2024 low ~0.97 |
| FDUSD | 2025-03 normal, 2025-04 event | 2 Apr 2025 low ~0.87 vs USDT |
| UST | 2022-04 normal, 2022-05 event | Terra collapse, never recovered |
| USDe | 2025-09 normal, 2025-10 event | 10 Oct 2025 Binance-only print ~0.65 |
| BUSD | 2022-11, 2023-01, 2023-02 | Wind-down; no major depeg (control) |
| USDP | 2023-03*, 2023-04 normal | SVB contagion window |
| RLUSD | 2026-06 normal | Control, no depeg |

\* USDCUSDT and USDPUSDT archive data **starts 11 Mar 2023 14:00 UTC,
mid-depeg** (pair listed then; first bar close 0.9121 / 0.9695). Those two
records start already depegged, so the guard exits at the first bar. They
measure gap/listing risk, not early exit, and are excluded from the
headline median below.

## Excluded, with reasons (checked 2026-12-30, Binance archive HEAD requests)

- **DAI, FRAX (legacy), USDD, MIM, LUSD, sUSD, GUSD, PYUSD, crvUSD, DOLA,
  USR (Resolv), USDR (StablR), hyUSD:** no `<COIN>USDT` monthly kline archive
  on Binance for their event months (404). Their depegs are real (DAI ~0.886
  and FRAX ~0.877 Mar 2023; USDD ~0.93 Jun 2022; MIM ~0.49 Jun 2026, wind-down
  ~0.04 Sep 2026; USR/USDR/hyUSD 2026), but there is no Binance pair data to
  measure honestly. Not simulated from invented prices.
- **FRAX 2026 pair:** exists, but FRAX ticker is now the Frax governance/gas
  token (frxUSD is the stablecoin); price ~0.23–0.73 is not a peg. Excluded
  after inspection — including it would have flattered the guard.
- **USDT itself:** cannot be measured against USDT. Its depegs (~0.95 May
  2022, ~0.997 Jun 2023) are the risk the guard converts *into*; stated as a
  limitation, not hidden.

## Findings (base tiers 0.995/0.990, 1m, 10,000 start)

Event windows, guard end vs hold-to-window-end (USDT):

| Event | Min low | Guard | Hold end | Guard − hold | Hold trough |
| --- | ---: | ---: | ---: | ---: | ---: |
| UST May 2022 | 0.225 | 9,907.08 | 2,457.79 | **+7,449.29** | 2,250 |
| TUSD Jan 2024 | 0.9551 | 9,914.08 | 9,879.00 | +35.08 | 9,551 |
| USD1 Nov 2026 | 0.94 | 9,905.59 | 9,999.90 | −94.31 | 9,400 |
| FDUSD Apr 2025 | 0.8726 | 9,847.03 | 9,984.00 | −136.97 | 8,726 |
| USDe Oct 2025 | 0.65 | 9,682.63 | 9,993.00 | −310.37 | 6,500 |
| USDC Mar 2023* | 0.882 | 9,108.27 | 9,997.00 | −888.73 | 8,820 |
| USDP Mar 2023* | 0.9402 | 9,679.55 | 9,998.00 | −318.45 | 9,402 |

- Median guard−hold across the 5 clean event windows: **−94.31 USDT**
  (values +7,449.29, +35.08, −94.31, −136.97, −310.37).
  In V-shaped depegs that recover, the guard costs money versus holding.
  That is the insurance premium, now measured on 5 events, not 1.
- In the one non-recovery (UST), the guard saved **7,449 USDT** of 10,000:
  exits 7 May 21:08 @0.9935 and 22:38 @0.9899, before the collapse.
- USDe shows gap risk: first 1m close below 0.995 was **0.9700** (previous
  close 0.9993). Both tiers filled at 0.97. Tiers do not help when price
  gaps through them in one minute.
- Normal windows: 9 tested, **2 false exits** (TUSD Dec 2023 cost 14.97;
  USDe Sep 2025, a 0.99 print, cost 58.95). False-exit rate 2/9 windows at
  base tiers. BUSD/RLUSD/USDC/USD1/FDUSD/UST normal windows: zero exits.
- Timeframes (base tiers, sum guard−hold over 20 windows): 1m +5,636.65,
  15m +5,016.54, 1h +4,796.14, 1d +5,604.88 (1d figure is flattered by UST
  timing; slower triggers exit later in fast events). 1m remains the trigger.

## Threshold sensitivity (1m, 20 windows, guard−hold sum)

| Tiers | Sum incl. UST | Sum excl. UST | Total fees | Exits |
| --- | ---: | ---: | ---: | ---: |
| 0.998/0.995 | +5,621.70 | −1,867.55 | 215.05 | 28 |
| 0.997/0.993 | +5,632.72 | −1,847.54 | 160.44 | 21 |
| **0.995/0.990 (current)** | **+5,636.65** | **−1,812.64** | **130.81** | **17** |
| 0.993/0.985 | +5,495.50 | −1,924.32 | 120.57 | 15 |
| 0.990/0.980 | +5,392.64 | −1,981.23 | 115.39 | 14 |

Tighter tiers exit nearer par in recovering depegs but pay more fees and
false-exit more; looser tiers do the opposite. No variant dominates.
**Recommendation: keep 0.995/0.990.** Evidence is not overwhelming for a
change, so `strategy.json` was not changed.

## Limits

Close-price fills, no slippage/spread model, one venue, converting into
USDT swaps peg risk, re-entry rule simplified in simulation, two windows
start mid-depeg, several real depegged coins have no Binance data and are
excluded above. No profit or capital guarantee; exit at par is not
guaranteed, and in most recovering depegs measured here the guard cost
more than holding.

## Sources for event history

- USD1: reports of 28 Nov 2026 fall to $0.94 on Binance, OCC review
  (see README). https://www.thestablecoinbanker.com/the-stablecoin-banker-december-15/
- USDC/DAI/FRAX Mar 2023: https://www.bankless.com/silvergate-silicon-valley-bank-stablecoin-depeg
- TUSD Jan 2024: https://www.theblock.co/news/markets/2024-01-18-trueusd-continues-to-depeg-hits-low-point-of-0-97-273263
- FDUSD Apr 2025: https://pharos.watch/learn/case-studies/fdusd-sun-fdt-2025/
- UST May 2022: https://pharos.watch/learn/case-studies/terra-ust-2022/
- USDe Oct 2025: https://pharos.watch/learn/case-studies/usde-oracle-2025/
- BUSD wind-down: https://pharos.watch/learn/case-studies/busd-paxos-2023/
- USDD Jun 2022: https://decrypt.co/103338/trons-usdd-stablecoin-still-hasnt-recovered-its-dollar-peg
- MIM 2026: https://cryptobriefing.com/abracadabra-mim-wind-down-proposal/
- USDT deviations: https://chainhandbook.com/learn/stablecoin-depeg-history/
- FRAX ticker change: https://www.coindesk.com/price/frax
