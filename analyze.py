#!/usr/bin/env python3
"""
mac-monitor data analyzer
=========================
Reads all CSV files in ~/.mac-monitor/data/ and prints a health summary:
  - CPU/memory/swap/load averages
  - Battery drain rate
  - Peak usage times
  - Thermal pressure frequency
  - Top high-CPU moments

Usage:
  python3 analyze.py              # summary of all data
  python3 analyze.py --days 3     # last 3 days only
  python3 analyze.py --csv        # machine-readable output
"""

import csv
import sys
import os
import glob
import argparse
import datetime
from pathlib import Path
from collections import Counter

DATA_DIR = Path.home() / ".mac-monitor" / "data"


def load_records(days=None):
    """Load all CSV records, optionally filtered to last N days."""
    files = sorted(glob.glob(str(DATA_DIR / "monitor_*.csv")))
    if not files:
        return []

    records = []
    cutoff = None
    if days:
        cutoff = datetime.datetime.now() - datetime.timedelta(days=days)

    for f in files:
        try:
            with open(f, "r") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    try:
                        ts = datetime.datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
                    except (ValueError, KeyError):
                        continue
                    if cutoff and ts < cutoff:
                        continue
                    row["_ts"] = ts
                    records.append(row)
        except Exception as e:
            print(f"Warning: could not read {f}: {e}", file=sys.stderr)

    return records


def safe_float(val, default=0.0):
    try:
        return float(str(val).replace("%", "").replace("M", "").replace("G", "").strip())
    except (ValueError, TypeError):
        return default


def print_summary(records):
    if not records:
        print("No data found. Run the monitor first to collect data.")
        print(f"Expected data in: {DATA_DIR}")
        return

    print("=" * 60)
    print("  mac-monitor — Health Summary")
    print("=" * 60)
    print(f"  Records: {len(records)}")
    print(f"  Period:  {records[0]['timestamp']}  →  {records[-1]['timestamp']}")
    duration = records[-1]["_ts"] - records[0]["_ts"]
    print(f"  Span:    {duration}")
    print()

    # CPU
    cpus = [safe_float(r.get("cpu_percent")) for r in records]
    avg_cpu = sum(cpus) / len(cpus) if cpus else 0
    max_cpu = max(cpus) if cpus else 0
    high_cpu_count = sum(1 for c in cpus if c > 50)
    print(f"  CPU usage:")
    print(f"    Average:  {avg_cpu:.1f}%")
    print(f"    Peak:     {max_cpu:.1f}%")
    print(f"    >50% samples: {high_cpu_count}/{len(cpus)} ({100*high_cpu_count/len(cpus):.0f}%)")
    print()

    # Memory
    mems = [safe_float(r.get("mem_percent")) for r in records]
    avg_mem = sum(mems) / len(mems) if mems else 0
    max_mem = max(mems) if mems else 0
    print(f"  Memory usage:")
    print(f"    Average:  {avg_mem:.1f}%")
    print(f"    Peak:     {max_mem:.1f}%")
    print(f"    >90% samples: {sum(1 for m in mems if m > 90)}/{len(mems)}")
    print()

    # Swap
    swaps = [safe_float(r.get("swap_percent")) for r in records]
    avg_swap = sum(swaps) / len(swaps) if swaps else 0
    max_swap = max(swaps) if swaps else 0
    print(f"  Swap usage:")
    print(f"    Average:  {avg_swap:.1f}%")
    print(f"    Peak:     {max_swap:.1f}%")
    print()

    # Battery
    batt_records = [r for r in records if r.get("battery", "N/A") != "N/A"]
    if batt_records:
        batts = []
        for r in batt_records:
            pct_str = str(r.get("battery", "0%")).replace("%", "").strip()
            batts.append((r["_ts"], safe_float(pct_str)))

        # Find drain periods (discharging)
        drain_rates = []
        for i in range(1, len(batts)):
            prev_ts, prev_b = batts[i - 1]
            curr_ts, curr_b = batts[i]
            status = batt_records[i].get("battery_status", "")
            if "Discharg" in status and curr_b < prev_b:
                hours = (curr_ts - prev_ts).total_seconds() / 3600
                if hours > 0:
                    drain_per_hour = (prev_b - curr_b) / hours
                    drain_rates.append(drain_per_hour)

        if drain_rates:
            avg_drain = sum(drain_rates) / len(drain_rates)
            print(f"  Battery:")
            print(f"    Average drain rate: {avg_drain:.1f}%/hour (while discharging)")
            print(f"    Peak drain rate:    {max(drain_rates):.1f}%/hour")
        else:
            print(f"  Battery: no discharging periods detected")
        print()

    # Thermal
    thermals = Counter(r.get("thermal", "Unknown") for r in records)
    print(f"  Thermal pressure distribution:")
    for state, count in thermals.most_common():
        pct = 100 * count / len(records)
        print(f"    {state}: {count} samples ({pct:.0f}%)")
    print()

    # Load average
    loads = [safe_float(r.get("load_1")) for r in records]
    avg_load = sum(loads) / len(loads) if loads else 0
    max_load = max(loads) if loads else 0
    print(f"  Load average (1-min):")
    print(f"    Average: {avg_load:.2f}")
    print(f"    Peak:    {max_load:.2f}")
    print()

    # Top 5 peak CPU moments
    print(f"  Top 5 peak CPU moments:")
    sorted_by_cpu = sorted(records, key=lambda r: safe_float(r.get("cpu_percent", 0)), reverse=True)
    for r in sorted_by_cpu[:5]:
        print(f"    {r['timestamp']}  CPU:{r.get('cpu_percent','?')}%  MEM:{r.get('mem_percent','?')}%  Thermal:{r.get('thermal','?')}")
    print()

    # Hourly CPU heatmap (text)
    print(f"  CPU by hour of day (avg %):")
    hour_buckets = {}
    for r in records:
        h = r["_ts"].hour
        hour_buckets.setdefault(h, []).append(safe_float(r.get("cpu_percent")))
    for h in range(24):
        if h in hour_buckets:
            vals = hour_buckets[h]
            avg = sum(vals) / len(vals)
            bar = "█" * int(avg / 2)
            print(f"    {h:02d}:00  {avg:5.1f}%  {bar}")

    print()
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="Analyze mac-monitor CSV data")
    parser.add_argument("--days", type=int, help="Only analyze last N days")
    parser.add_argument("--csv", action="store_true", help="Output as CSV (machine-readable)")
    args = parser.parse_args()

    records = load_records(days=args.days)

    if args.csv:
        fields = ["timestamp", "cpu_percent", "mem_percent", "swap_percent", "battery", "thermal", "load_1"]
        writer = csv.DictWriter(sys.stdout, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for r in records:
            writer.writerow(r)
    else:
        print_summary(records)


if __name__ == "__main__":
    main()
