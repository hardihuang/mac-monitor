---
name: mac-monitor
description: Install, manage, and analyze a macOS menu-bar health monitor that logs CPU, memory, swap, battery, thermal pressure, and load average to CSV every 5 minutes. Use when the user wants to set up system monitoring on their Mac, diagnose why their Mac is running hot/slow/draining battery, or analyze collected monitoring data. macOS only.
---

# mac-monitor

A macOS menu-bar app that continuously records system health metrics to CSV, plus an analyzer for trend analysis.

## When to use

- User wants to monitor their Mac's health/performance over time
- User's Mac is running hot, slow, or draining battery fast — they want data to diagnose it
- User wants to install/start/stop/check the monitor
- User wants to analyze collected monitoring data
- User asks "why is my Mac slow/hot" and wants to set up monitoring to find out

## Installation

Run the one-click installer from the repo directory:

```bash
cd /path/to/mac-monitor
./install.sh
```

This creates `~/.mac-monitor/` with a Python venv, installs `rumps` and `psutil`, copies scripts, and optionally sets up a LaunchAgent for auto-start on login.

For non-interactive installs: `./install.sh --auto-start` or `./install.sh --no-auto-start`.

## Management commands

```bash
~/.mac-monitor/mac-monitor.sh start     # start the menu-bar app
~/.mac-monitor/mac-monitor.sh stop      # stop it
~/.mac-monitor/mac-monitor.sh status    # check if running
~/.mac-monitor/mac-monitor.sh restart   # restart
```

## Data analysis

```bash
# Full summary report
~/.mac-monitor/venv/bin/python3 ~/.mac-monitor/analyze.py

# Last 3 days only
~/.mac-monitor/venv/bin/python3 ~/.mac-monitor/analyze.py --days 3

# Raw CSV output (pipe to other tools)
~/.mac-monitor/venv/bin/python3 ~/.mac-monitor/analyze.py --csv
```

Data files are at `~/.mac-monitor/data/monitor_YYYYMMDD.csv` — standard CSV, openable in Excel/Numbers/pandas.

## CSV fields

`timestamp, cpu_percent, mem_used_gb, mem_total_gb, mem_percent, mem_available_gb, swap, swap_used_gb, swap_percent, battery, battery_status, battery_remaining, thermal, load_1, load_5, load_15`

## Configuration

- Recording interval: default 300s (5 min). Override with `MAC_MONITOR_INTERVAL` env var (seconds).
- Data dir: `~/.mac-monitor/data/`
- LaunchAgent: `~/Library/LaunchAgents/com.github.mac-monitor.plist`

## Uninstall

```bash
./uninstall.sh           # remove scripts, keep data
./uninstall.sh --purge   # remove everything including data
```

## Requirements

- macOS 13.0+ (Ventura or later)
- Python 3.9+ (`brew install python` if needed)
- No sudo required

## Diagnosis workflow

When a user reports Mac performance problems:

1. **Install the monitor**: `./install.sh --auto-start`
2. **Let it run** for 1–3 days covering normal usage patterns
3. **Analyze**: `~/.mac-monitor/venv/bin/python3 ~/.mac-monitor/analyze.py`
4. **Interpret the report**:
   - High average CPU (>30%) → look for runaway processes
   - Memory consistently >85% with high swap → RAM is under-provisioned
   - High/critical thermal pressure → check for blocked vents, heavy sustained workloads
   - Battery drain >15%/hour → identify power-hungry apps via the CPU TOP 5 in snapshots
   - Load average consistently > CPU core count → system is over-subscribed
5. **Recommend fixes** based on the data pattern (kill processes, reduce background services, enable Low Power Mode, suggest RAM upgrade, etc.)
