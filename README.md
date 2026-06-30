# 📊 mac-monitor

**A lightweight macOS menu-bar app that continuously monitors your Mac's health — CPU, memory, swap, battery, thermal pressure, and system load — and logs everything to CSV for long-term trend analysis.**

> Find out *why* your Mac is running hot, draining battery, or slowing down — with real data, not guesses.

---

## 🎯 Why mac-monitor?

Every Mac user has been there:

- 🔥 **"My MacBook is burning hot and I don't know why"**
- 🔋 **"Battery dies in 2 hours but I'm just browsing"**
- 🐌 **"Everything feels sluggish but Activity Monitor shows nothing obvious"**
- 💸 **"Should I upgrade to 16GB RAM? Is it really a memory problem?"**

You open Activity Monitor, stare at it for 30 seconds, see nothing alarming, close it. The problem comes back tomorrow. **You never have data when it matters.**

**mac-monitor fixes this.** It runs silently in your menu bar 24/7, recording a system snapshot every 5 minutes. After a few days, you have a complete picture:

- Exactly *when* your CPU spikes and *what* caused it
- Whether your memory is actually leaking or just under-provisioned
- How fast your battery drains in real conditions
- Whether thermal throttling is killing your performance
- Which hours of the day your machine is under the most stress

### ✨ What makes it different

| | Activity Monitor | mac-monitor |
|---|---|---|
| **Always running** | ❌ You have to open it | ✅ Lives in menu bar |
| **Historical data** | ❌ Only shows "now" | ✅ Days/weeks of CSV data |
| **Trend analysis** | ❌ No history | ✅ Spot patterns over time |
| **Thermal pressure** | ❌ Not shown | ✅ Tracked & logged |
| **Swap usage** | ❌ Buried in menus | ✅ Front and center |
| **Battery drain rate** | ❌ No | ✅ Calculated from data |
| **Glanceable** | ❌ Full window | ✅ One emoji + numbers |
| **Free & open source** | ✅ | ✅ |

---

## 📸 What you see

### Menu bar icon (always visible)

```
🟢 12% 45% 87%       ← CPU% MEM% Battery%  (green = healthy)
🟡 65% 82% 54%       ← yellow = warning
🔴 91% 94% 23%       ← red = critical
```

### Dropdown menu (click the icon)

```
📊 ─── Real-time ───
🖥️ CPU:    23.4%  (load 1.88)
💾 Memory: 6.2GB / 8.0GB (78%)
📋 Swap:   1.2G / 4.0G
🔋 Battery: 87% (Discharging)
⏳ Remaining: 4:20 remaining
🔥 Thermal: Normal

── CPU TOP 5 ──
   34.1% CPU   5.2% MEM  Google Chrome
   12.6% CPU  21.4% MEM  Lark
    8.3% CPU   3.1% MEM  WindowServer
    5.1% CPU   2.8% MEM  claude
    3.7% CPU   1.9% MEM  Spotlight

📝 ─── History ───
🟢 14:35  CPU:8%   MEM:45%  BAT:87%
🟢 14:30  CPU:12%  MEM:47%  BAT:87%
🟡 14:25  CPU:56%  MEM:79%  BAT:88%
...

⏰ Next record: 3m 42s
📅 Uptime: 2d 4h 15m

🔄 Refresh now
⏸️ Pause recording
📂 Open data file
❌ Quit monitor
```

### CSV data (for analysis)

```csv
timestamp,cpu_percent,mem_used_gb,mem_total_gb,mem_percent,mem_available_gb,swap,swap_used_gb,swap_percent,battery,battery_status,battery_remaining,thermal,load_1,load_5,load_15
2026-06-29 17:43:13,35.9,3.50,8.0,79.7,1.62,3549M / 4096M,3.47,86.7,37%,Discharging,1:17 remaining,Normal,1.88,6.04,6.96
2026-06-29 17:48:13,28.2,3.41,8.0,77.3,1.82,3451M / 4096M,3.37,84.2,36%,Discharging,1:12 remaining,Normal,1.45,5.88,6.91
...
```

---

## 🚀 Quick start

### One-line install

```bash
git clone https://github.com/hardihuang/mac-monitor.git
cd mac-monitor
./install.sh
```

The installer will:
1. Create `~/.mac-monitor/` with a Python virtual environment
2. Install `rumps` and `psutil`
3. Copy the monitor scripts
4. Optionally set up auto-start on login (LaunchAgent)
5. Launch the menu-bar app immediately

That's it. The 📊 icon appears in your menu bar and data starts flowing.

### Manual start / stop / status

```bash
~/.mac-monitor/mac-monitor.sh start     # start monitoring
~/.mac-monitor/mac-monitor.sh stop      # stop
~/.mac-monitor/mac-monitor.sh status    # check if running
~/.mac-monitor/mac-monitor.sh restart   # restart
```

### Uninstall

```bash
./uninstall.sh           # remove scripts but keep your data
./uninstall.sh --purge   # remove everything including data
```

---

## 📈 Analyzing your data

After letting the monitor run for a day or more, generate a health summary:

```bash
~/.mac-monitor/venv/bin/python3 ~/.mac-monitor/analyze.py
```

You'll get a report like:

```
============================================================
  mac-monitor — Health Summary
============================================================
  Records: 287
  Period:  2026-06-29 17:43  →  2026-06-30 10:24
  Span:    16:41:37

  CPU usage:
    Average:  18.4%
    Peak:     94.2%
    >50% samples: 23/287 (8%)

  Memory usage:
    Average:  82.1%
    Peak:     94.7%
    >90% samples: 89/287

  Swap usage:
    Average:  78.3%
    Peak:     91.2%

  Battery:
    Average drain rate: 12.3%/hour (while discharging)
    Peak drain rate:    28.7%/hour

  Thermal pressure distribution:
    Normal: 241 samples (84%)
    High: 39 samples (14%)
    Critical: 7 samples (2%)

  Top 5 peak CPU moments:
    2026-06-29 18:12:00  CPU:94.2%  MEM:91%  Thermal:High
    2026-06-29 22:35:00  CPU:87.1%  MEM:88%  Thermal:High
    ...

  CPU by hour of day (avg %):
    00:00   8.2%  ████
    01:00   5.1%  ██
    ...
    14:00  34.7%  █████████████████
    15:00  41.2%  ████████████████████
```

### Options

```bash
analyze.py --days 3     # only last 3 days
analyze.py --csv        # output raw CSV (pipe to other tools)
```

### Using the data elsewhere

The CSV files in `~/.mac-monitor/data/` are standard CSV — open them in Excel, Numbers, Google Sheets, or pipe into `awk`/`grep`/`jq`:

```bash
# Quick chart of CPU over time
tail -100 ~/.mac-monitor/data/monitor_$(date +%Y%m%d).csv | cut -d, -f1,2

# Find all thermal-throttle events
grep -i "High\|Critical" ~/.mac-monitor/data/monitor_*.csv

# Import into pandas
python3 -c "import pandas as pd; df = pd.read_csv('~/.mac-monitor/data/monitor_20260629.csv'); print(df.describe())"
```

---

## 🔧 How it works

| Component | Tech |
|---|---|
| **Menu-bar app** | [rumps](https://github.com/rumps/pyrumps) (Ridiculously Uncomplicated macOS Python Statusbar apps) |
| **System metrics** | [psutil](https://github.com/giampaolo/psutil) (cross-platform system & process utilities) |
| **Battery/thermal** | `pmset` (built-in macOS command) |
| **Swap info** | `sysctl vm.swapusage` |
| **Process list** | `ps aux -r` |
| **Auto-start** | macOS LaunchAgent (`~/Library/LaunchAgents/com.github.mac-monitor.plist`) |
| **Data storage** | Daily CSV files in `~/.mac-monitor/data/` |

The monitor records a snapshot every **5 minutes** (configurable via `MAC_MONITOR_INTERVAL` env var). The menu-bar UI refreshes every **10 seconds** for real-time display. Data is stored in daily CSV files named `monitor_YYYYMMDD.csv`.

### Files & directories

```
~/.mac-monitor/                     # installation root
├── monitor.py                      # main app (menu-bar + CSV logger)
├── mac-monitor.sh                  # management script
├── analyze.py                      # data analysis tool
├── venv/                           # isolated Python environment
├── monitor.log                     # stdout log
├── monitor.err.log                 # stderr log
├── monitor.pid                     # PID file
└── data/
    ├── monitor_20260629.csv        # daily data files
    ├── monitor_20260630.csv
    └── ...
```

### Customizing the recording interval

Set the environment variable before starting (or in the LaunchAgent plist):

```bash
# Record every 2 minutes instead of 5
export MAC_MONITOR_INTERVAL=120
~/.mac-monitor/mac-monitor.sh restart
```

---

## 📋 System requirements

- **macOS 13.0** (Ventura) or later
- **Python 3.9+** (install via `brew install python` or from [python.org](https://python.org))
- ~50MB disk space (venv + dependencies)
- Does **not** require `sudo` or special permissions

### Known limitations

1. **CPU temperature** — Apple Silicon doesn't expose CPU temperature without `sudo powermetrics`. mac-monitor avoids sudo to keep things frictionless. If you want temperature, run `sudo powermetrics --samplers smc -n 1` manually.

2. **Apple Silicon vs Intel** — Works on both, but thermal pressure reporting is more detailed on Apple Silicon.

3. **Menu bar space** — The icon takes ~80px of menu-bar space. On small screens with many menu-bar apps, this may be tight.

---

## 🤔 When to use mac-monitor

### ✅ Perfect for

- **"My Mac is running hot"** — identify the exact times and processes causing thermal spikes
- **"Battery life sucks"** — measure real-world drain rate and find power-hungry hours
- **"Is 8GB RAM enough?"** — quantify swap usage and memory pressure over days
- **"Should I buy the M4 or keep my M2?"** — baseline your current machine before deciding
- **"My Mac feels slow on Mondays"** — verify with data, find the pattern
- **Developers** — correlate performance issues with specific workflows (builds, Docker, VMs)
- **IT teams** — deploy across a fleet to identify machines that need attention
- **Used Mac buyers** — benchmark a machine before purchase, spot degraded batteries

### ❌ Not for

- Windows/Linux (macOS only — uses `pmset`, `sysctl`, and rumps)
- Real-time process killing (use Activity Monitor for that)
- Hardware diagnostics (use Apple Diagnostics for that)
- Network monitoring (this is local-system only)

---

## ❓ FAQ

**Q: Does it drain my battery or slow down my Mac?**

No. The monitor uses ~0.1% CPU on average. A snapshot takes <1 second every 5 minutes. The menu-bar refresh is negligible. You won't notice it.

**Q: Where is my data stored?**

Locally in `~/.mac-monitor/data/`. Nothing is uploaded anywhere. Ever. Your data never leaves your machine.

**Q: Can I run it alongside Activity Monitor?**

Yes. They don't interfere. mac-monitor is read-only — it doesn't kill processes or change system settings.

**Q: How much disk space does the data use?**

About 500 bytes per record × 288 records/day ≈ 140KB/day. A year of data is ~50MB. Negligible.

**Q: Can I change what it records?**

The CSV fields are defined in `monitor.py`. It's plain Python — fork it and customize. PRs welcome for new metrics (disk I/O, network throughput, GPU usage, etc.).

**Q: Will it work on my Hackintosh / old Intel Mac?**

Probably yes, as long as you're on macOS 13+ with Python 3.9+. Thermal pressure may report differently on non-Apple hardware. Let us know if it works for you.

---

## 🛠️ Troubleshooting

### The menu-bar icon doesn't appear

```bash
~/.mac-monitor/mac-monitor.sh status     # is it running?
~/.mac-monitor/mac-monitor.sh restart    # try restarting
cat ~/.mac-monitor/monitor.err.log       # check for errors
```

### Python venv is broken

```bash
rm -rf ~/.mac-monitor/venv
cd mac-monitor && ./install.sh
```

### Data file is empty

```bash
# Manually trigger a snapshot
~/.mac-monitor/venv/bin/python3 -c "
import sys; sys.path.insert(0, '$HOME/.mac-monitor')
from monitor import collect_snapshot, save_to_csv
snap = collect_snapshot()
save_to_csv(snap)
print('Saved:', snap['timestamp'])
"
```

### LaunchAgent not auto-starting

```bash
launchctl list | grep mac-monitor                           # is it loaded?
launchctl unload ~/Library/LaunchAgents/com.github.mac-monitor.plist
launchctl load ~/Library/LaunchAgents/com.github.mac-monitor.plist
```

---

## 🤝 Contributing

Contributions welcome! Especially useful additions:

- 🌡️ CPU temperature reading (without sudo — maybe via `osx-cpu-temp` or SMCKit)
- 📊 Built-in charting (matplotlib or a small web dashboard)
- 🌐 Network throughput monitoring
- 💾 Disk I/O metrics
- 🔔 Alerting (notify when CPU > 90% for 10 minutes, etc.)
- 📱 iOS companion app to view data remotely

```bash
git clone https://github.com/hardihuang/mac-monitor.git
cd mac-monitor
# make your changes
# test with: ./install.sh --no-auto-start
```

---

## 📄 License

MIT — see [LICENSE](LICENSE). Use it, fork it, sell it, just don't sue me.

---

## ⭐ Star this repo

If mac-monitor helped you diagnose a problem or decide on an upgrade, give it a star ⭐ — it helps others discover it.

---

*Built because Activity Monitor only shows you the present. To fix a problem, you need to see the past.*
