#!/usr/bin/env python3
"""Depeg strategy breadth simulation (NOT the Bytex engine).

Replicates the strategy tiers on Binance archive 1m klines:
start 10,000 base stablecoin; close < tier1 sells half; close < tier2 sells
rest; re-entry after 60 consecutive 1m closes >= 0.999 (scaled by timeframe:
60 bars at 1m, 4 at 15m, 1 at 1h/1d) buying with 99% of USDT. Fee 0.1% per
trade, fill at candle close. Higher-timeframe regime conditions of the
engine document are NOT replicated here; this is labelled simulation and is
cross-checked against the engine USD1 result in summary.md.

Usage: python3 simulate.py <data-dir-with-zips> <out-csv>
Data: https://data.binance.vision/data/spot/monthly/klines/<PAIR>/1m/<PAIR>-1m-<YYYY-MM>.zip
Verify each .CHECKSUM (sha256) before use; see checksums.txt.
"""
import csv, os, sys, zipfile, statistics
from datetime import datetime, timezone

WINDOWS = [
    ("USD1", "USD1USDT", "2026-10", "normal"), ("USD1", "USD1USDT", "2026-11", "event: 28 Nov depeg to 0.94"),
    ("USDC", "USDCUSDT", "2023-03", "event: SVB depeg (archive starts 11 Mar 14:00 UTC, mid-depeg)"), ("USDC", "USDCUSDT", "2023-04", "normal"),
    ("TUSD", "TUSDUSDT", "2023-06", "minor deviation"), ("TUSD", "TUSDUSDT", "2023-11", "minor depeg"),
    ("TUSD", "TUSDUSDT", "2023-12", "normal"), ("TUSD", "TUSDUSDT", "2024-01", "event: Jan depeg to ~0.97"),
    ("FDUSD", "FDUSDUSDT", "2025-03", "normal"), ("FDUSD", "FDUSDUSDT", "2025-04", "event: 2 Apr depeg to ~0.87"),
    ("UST", "USTUSDT", "2022-04", "normal"), ("UST", "USTUSDT", "2022-05", "event: Terra collapse"),
    ("USDe", "USDEUSDT", "2025-09", "normal"), ("USDe", "USDEUSDT", "2025-10", "event: 10 Oct Binance print ~0.65"),
    ("BUSD", "BUSDUSDT", "2022-11", "FTX period"), ("BUSD", "BUSDUSDT", "2023-01", "normal"),
    ("BUSD", "BUSDUSDT", "2023-02", "wind-down, no major depeg"),
    ("USDP", "USDPUSDT", "2023-03", "SVB contagion (archive starts 11 Mar 14:00 UTC, mid-event)"), ("USDP", "USDPUSDT", "2023-04", "normal"),
    ("RLUSD", "RLUSDUSDT", "2026-06", "normal"),
]
VARIANTS = [(0.998, 0.995), (0.997, 0.993), (0.995, 0.990), (0.993, 0.985), (0.990, 0.980)]
BASE = (0.995, 0.990)
TF_MIN = {"1m": 1, "15m": 15, "1h": 60, "1d": 1440}
FEE = 0.001

def load(data_dir, pair, month):
    path = os.path.join(data_dir, f"{pair}-1m-{month}.zip")
    rows = []
    with zipfile.ZipFile(path) as z:
        name = z.namelist()[0]
        for line in z.read(name).decode().splitlines():
            p = line.split(",")
            try:
                ts = int(p[0]); close = float(p[4]); low = float(p[3])
            except ValueError:
                continue  # header row in newer archives
            if ts > 10**15:  # microseconds in newer archives
                ts //= 1000
            rows.append((ts, low, close))
    rows.sort()
    return rows

def resample(rows, minutes):
    if minutes == 1:
        return rows
    out, bucket = [], None
    span = minutes * 60_000
    for ts, low, close in rows:
        b = ts // span
        if bucket is None or b != bucket[0]:
            if bucket: out.append((bucket[1], bucket[2], bucket[3]))
            bucket = [b, ts, low, close]
        else:
            bucket[1] = ts; bucket[2] = min(bucket[2], low); bucket[3] = close
    if bucket: out.append((bucket[1], bucket[2], bucket[3]))
    return out

def simulate(rows, tier1, tier2, tf):
    base, usdt, fees = 10000.0, 0.0, 0.0
    phase, hold = "holding", 0
    need = max(1, 60 // TF_MIN[tf])
    exits, reentries, false_exits = [], 0, 0
    min_close = min(r[2] for r in rows); min_low = min(r[1] for r in rows)
    for ts, low, close in rows:
        if phase == "holding" and close < tier1:
            qty = base / 2; proceeds = qty * close; fee = proceeds * FEE
            base -= qty; usdt += proceeds - fee; fees += fee
            exits.append((ts, close, qty)); phase = "reduced"
            if close >= tier2: pass
        if phase == "reduced" and close < tier2:
            qty = base; proceeds = qty * close; fee = proceeds * FEE
            base -= qty; usdt += proceeds - fee; fees += fee
            exits.append((ts, close, qty)); phase = "exited"; hold = 0
        elif phase == "exited":
            hold = hold + 1 if close >= 0.999 else 0
            if hold >= need:
                spend = usdt * 0.99; fee = spend * FEE
                base += (spend - fee) / close; usdt -= spend; fees += fee
                reentries += 1; phase = "holding"; hold = 0
    final = rows[-1][2]
    end_value = usdt + base * final
    return dict(exits=exits, reentries=reentries, fees=fees, end_value=end_value,
                base_end=base, usdt_end=usdt, final_close=final,
                min_close=min_close, min_low=min_low,
                hold_trough=10000 * min_low, hold_end=10000 * final)

def fmt_ts(ts):
    return datetime.fromtimestamp(ts / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def main():
    data_dir, out_csv = sys.argv[1], sys.argv[2]
    records = []
    for coin, pair, month, kind in WINDOWS:
        rows1m = load(data_dir, pair, month)
        for tf in TF_MIN:
            rows = resample(rows1m, TF_MIN[tf])
            variants = VARIANTS if tf == "1m" else [BASE]
            for tier1, tier2 in variants:
                r = simulate(rows, tier1, tier2, tf)
                ex = "; ".join(f"{fmt_ts(t)} @{c:.5f} x{q:.0f}" for t, c, q in r["exits"])
                records.append({
                    "stablecoin": coin, "pair": pair, "window": month, "window_kind": kind,
                    "timeframe": tf, "tier1": tier1, "tier2": tier2,
                    "bars": len(rows), "min_low": round(r["min_low"], 5),
                    "min_close": round(r["min_close"], 5), "final_close": round(r["final_close"], 5),
                    "exits": ex, "exit_count": len(r["exits"]), "reentries": r["reentries"],
                    "fees_usdt": round(r["fees"], 2), "guard_end_usdt": round(r["end_value"], 2),
                    "hold_trough_usdt": round(r["hold_trough"], 2),
                    "hold_end_usdt": round(r["hold_end"], 2),
                    "guard_vs_hold_end": round(r["end_value"] - r["hold_end"], 2),
                    "drawdown_avoided_vs_trough": round(r["end_value"] - r["hold_trough"], 2),
                    "method": "simulation (close fills, 0.1% fee)",
                })
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0].keys())); w.writeheader(); w.writerows(records)
    print(f"{len(records)} records -> {out_csv}")
    base_recs = [r for r in records if (r["tier1"], r["tier2"]) == BASE and r["timeframe"] == "1m"]
    for r in base_recs:
        print(r["stablecoin"], r["window"], r["window_kind"][:28], "minlow", r["min_low"],
              "exits", r["exit_count"], "guard", r["guard_end_usdt"], "hold_end", r["hold_end_usdt"],
              "diff", r["guard_vs_hold_end"], "fees", r["fees_usdt"])

if __name__ == "__main__":
    main()
