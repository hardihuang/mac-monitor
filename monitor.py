#!/usr/bin/env python3
"""
mac-monitor — macOS System Health Monitor
==========================================
A lightweight menu-bar app that continuously tracks your Mac's vital signs:
  - CPU usage & top processes
  - Memory & swap pressure
  - Battery status
  - Thermal pressure
  - System load average

Data is logged to CSV every 5 minutes for long-term trend analysis.

Requirements: macOS 13+, Python 3.9+, rumps, psutil
"""

import os
import sys
import csv
import time
import subprocess
import threading
import datetime
from pathlib import Path

import rumps
import psutil

# ── Path Configuration ──
# Resolves to ~/.mac-monitor regardless of where the script is invoked from
BASE_DIR = Path.home() / ".mac-monitor"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = DATA_DIR / f"monitor_{datetime.datetime.now().strftime('%Y%m%d')}.csv"

# ── Recording interval (seconds) ──
RECORD_INTERVAL = int(os.environ.get("MAC_MONITOR_INTERVAL", "300"))  # default 5 min


def get_thermal_pressure():
    """Query system thermal pressure via pmset."""
    try:
        result = subprocess.run(
            ["pmset", "-g", "therm"],
            capture_output=True, text=True, timeout=5
        )
        output = result.stdout.strip()
        if "No thermal warning" in output or "Note: No" in output:
            return "Normal"
        elif "Critical" in output:
            return "Critical"
        elif "High" in output:
            return "High"
        return "Normal"
    except Exception:
        return "Unknown"


def get_battery_info():
    """Parse battery status from pmset."""
    try:
        result = subprocess.run(
            ["pmset", "-g", "batt"],
            capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.strip().split("\n"):
            if "InternalBattery" in line:
                parts = line.split("\t")[-1].strip()
                segments = [s.strip() for s in parts.split(";")]
                pct = segments[0] if len(segments) > 0 else "N/A"
                status = segments[1] if len(segments) > 1 else ""
                remaining = segments[2] if len(segments) > 2 else ""
                if "discharg" in status:
                    status = "Discharging"
                elif "charg" in status:
                    status = "Charging"
                return {"percent": pct, "status": status, "remaining": remaining}
    except Exception:
        pass
    return {"percent": "N/A", "status": "N/A", "remaining": "N/A"}


def get_swap_str():
    """Return human-readable swap usage like '3.47G / 4.00G'."""
    try:
        result = subprocess.run(
            ["sysctl", "vm.swapusage"],
            capture_output=True, text=True, timeout=5
        )
        parts = result.stdout.split("=")
        total = parts[1].split()[0] if len(parts) > 1 else "?"
        used = parts[2].split()[0] if len(parts) > 2 else "?"
        return f"{used} / {total}"
    except Exception:
        return "N/A"


def get_top_processes(n=5):
    """Return the top-N CPU-consuming processes as a formatted string."""
    try:
        result = subprocess.run(
            ["ps", "aux", "-r"],
            capture_output=True, text=True, timeout=5
        )
        lines = result.stdout.strip().split("\n")[1:]
        procs = []
        for line in lines[:n]:
            parts = line.split(None, 10)
            if len(parts) >= 11:
                cpu = float(parts[2])
                mem = float(parts[3])
                name = parts[10].split("/")[-1].split(" ")[0][:25]
                procs.append(f"   {cpu:5.1f}% CPU  {mem:4.1f}% MEM  {name}")
        return "\n".join(procs)
    except Exception:
        return "   (failed to read processes)"


def collect_snapshot():
    """Collect one system snapshot (called by both UI and CSV writer)."""
    now = datetime.datetime.now()
    cpu_percent = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    battery = get_battery_info()
    swap_str = get_swap_str()
    thermal = get_thermal_pressure()
    load_avg = os.getloadavg()
    top_procs = get_top_processes(5)

    return {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent": round(cpu_percent, 1),
        "mem_used_gb": round(mem.used / (1024**3), 2),
        "mem_total_gb": round(mem.total / (1024**3), 2),
        "mem_percent": round(mem.percent, 1),
        "mem_available_gb": round(mem.available / (1024**3), 2),
        "swap": swap_str,
        "swap_used_gb": round(swap.used / (1024**3), 2),
        "swap_percent": round(swap.percent, 1),
        "battery": battery["percent"],
        "battery_status": battery["status"],
        "battery_remaining": battery["remaining"],
        "thermal": thermal,
        "load_1": round(load_avg[0], 2),
        "load_5": round(load_avg[1], 2),
        "load_15": round(load_avg[2], 2),
        "top_processes": top_procs,
    }


CSV_FIELDS = [
    "timestamp", "cpu_percent", "mem_used_gb", "mem_total_gb",
    "mem_percent", "mem_available_gb", "swap", "swap_used_gb",
    "swap_percent", "battery", "battery_status", "battery_remaining",
    "thermal", "load_1", "load_5", "load_15",
]


def save_to_csv(snapshot):
    """Append a snapshot to today's CSV file (creates header if new)."""
    file_exists = LOG_FILE.exists()
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        if not file_exists:
            writer.writeheader()
        writer.writerow(snapshot)


def get_status_emoji(cpu_percent, mem_percent):
    """Map CPU/memory pressure to a traffic-light emoji."""
    if cpu_percent > 80 or mem_percent > 90:
        return "🔴"
    elif cpu_percent > 50 or mem_percent > 75:
        return "🟡"
    else:
        return "🟢"


def format_duration(delta):
    """Format a timedelta as '2d3h15m' style string."""
    total_secs = int(delta.total_seconds())
    days, remainder = divmod(total_secs, 86400)
    hours, remainder = divmod(remainder, 3600)
    mins, secs = divmod(remainder, 60)
    if days > 0:
        return f"{days}d {hours}h {mins}m"
    elif hours > 0:
        return f"{hours}h {mins}m"
    else:
        return f"{mins}m {secs}s"


class MacMonitor(rumps.App):
    """Menu-bar application showing real-time stats and recording CSV history."""

    def __init__(self):
        super().__init__("📊", quit_button=None)
        self.snapshots = []
        self.next_record_time = datetime.datetime.now() + datetime.timedelta(seconds=RECORD_INTERVAL)
        self.start_time = datetime.datetime.now()
        self.is_recording = True

        self._load_existing_data()

        # Menu items
        self.realtime_item = rumps.MenuItem("📊 Real-time\nLoading...")
        self.history_item = rumps.MenuItem("📝 History\nLoading...")
        self.next_record_item = rumps.MenuItem("⏰ Next record: --")
        self.duration_item = rumps.MenuItem("📅 Uptime: --")
        self.open_log_item = rumps.MenuItem("📂 Open data file", callback=self.open_log)
        self.toggle_item = rumps.MenuItem("⏸️ Pause recording", callback=self.toggle_recording)
        self.refresh_item = rumps.MenuItem("🔄 Refresh now", callback=self.manual_refresh)
        self.quit_item = rumps.MenuItem("❌ Quit monitor", callback=self.quit_app)

        self.menu = [
            "📊 ─── Real-time ───",
            self.realtime_item,
            rumps.separator,
            "📝 ─── History ───",
            self.history_item,
            rumps.separator,
            self.next_record_item,
            self.duration_item,
            rumps.separator,
            self.refresh_item,
            self.toggle_item,
            self.open_log_item,
            self.quit_item,
        ]

        # Background recording thread
        threading.Thread(target=self._record_loop, daemon=True).start()
        # UI refresh timer (every 10 seconds)
        rumps.Timer(self.update_ui, 10).start()

    def _load_existing_data(self):
        """Load today's existing CSV data into memory for history view."""
        if LOG_FILE.exists():
            try:
                with open(LOG_FILE, "r") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        self.snapshots.append(row)
                    if len(self.snapshots) > 200:
                        self.snapshots = self.snapshots[-200:]
            except Exception:
                pass

    def _record_loop(self):
        """Background loop that writes a snapshot every RECORD_INTERVAL seconds."""
        while True:
            if not self.is_recording:
                time.sleep(10)
                continue
            try:
                snapshot = collect_snapshot()
                save_to_csv(snapshot)
                self.snapshots.append(snapshot)
                if len(self.snapshots) > 200:
                    self.snapshots = self.snapshots[-200:]
                self.next_record_time = datetime.datetime.now() + datetime.timedelta(seconds=RECORD_INTERVAL)
            except Exception as e:
                print(f"Record error: {e}", file=sys.stderr)
            time.sleep(RECORD_INTERVAL)

    def update_ui(self, sender=None):
        """Refresh the menu-bar title and dropdown contents."""
        try:
            snap = collect_snapshot()
        except Exception:
            return

        cpu = snap["cpu_percent"]
        mem_pct = snap["mem_percent"]
        mem_used = snap["mem_used_gb"]
        mem_total = snap["mem_total_gb"]
        swap = snap["swap"]
        batt = snap["battery"]
        batt_status = snap["battery_status"]
        batt_remaining = snap["battery_remaining"]
        thermal = snap["thermal"]
        load1 = snap["load_1"]

        emoji = get_status_emoji(cpu, mem_pct)
        self.title = f"{emoji} {cpu:.0f}% {mem_pct:.0f}% {batt}"

        realtime_text = (
            f"🖥️ CPU:    {cpu}%  (load {load1})\n"
            f"💾 Memory: {mem_used:.1f}GB / {mem_total:.1f}GB ({mem_pct}%)\n"
            f"📋 Swap:   {swap}\n"
            f"🔋 Battery: {batt} ({batt_status})\n"
            f"⏳ Remaining: {batt_remaining}\n"
            f"🔥 Thermal: {thermal}\n"
            f"\n── CPU TOP 5 ──\n{snap['top_processes']}"
        )
        self.realtime_item.title = realtime_text

        # History (last 10 entries, newest first)
        if self.snapshots:
            lines = []
            recent = self.snapshots[-10:]
            for s in reversed(recent):
                ts = s.get("timestamp", "?")
                c = s.get("cpu_percent", "?")
                m = s.get("mem_percent", "?")
                b = s.get("battery", "?")
                try:
                    e = get_status_emoji(float(c), float(m))
                except (ValueError, TypeError):
                    e = "⚪"
                lines.append(f"{e} {ts[11:]}  CPU:{c}%  MEM:{m}%  BAT:{b}")
            self.history_item.title = "\n".join(lines)
        else:
            self.history_item.title = "No history yet"

        now = datetime.datetime.now()
        if self.is_recording:
            remaining = self.next_record_time - now
            remaining_secs = max(0, int(remaining.total_seconds()))
            mins, secs = divmod(remaining_secs, 60)
            self.next_record_item.title = f"⏰ Next record: {mins}m {secs}s"
        else:
            self.next_record_item.title = "⏸️ Recording paused"

        self.duration_item.title = f"📅 Uptime: {format_duration(now - self.start_time)}"

    def manual_refresh(self, sender):
        rumps.notification("Mac Monitor", "Refreshing data...", "")
        self.update_ui()

    def toggle_recording(self, sender):
        self.is_recording = not self.is_recording
        if self.is_recording:
            sender.title = "⏸️ Pause recording"
            self.next_record_time = datetime.datetime.now() + datetime.timedelta(seconds=RECORD_INTERVAL)
            rumps.notification("Mac Monitor", "✅ Recording resumed", f"Next record in {RECORD_INTERVAL // 60} min")
        else:
            sender.title = "▶️ Resume recording"
            rumps.notification("Mac Monitor", "⏸️ Recording paused", "Click to resume")

    def open_log(self, sender):
        if LOG_FILE.exists():
            subprocess.Popen(["open", str(LOG_FILE)])
        else:
            rumps.notification("Mac Monitor", "Data file not found", str(LOG_FILE))

    def quit_app(self, sender):
        rumps.notification("Mac Monitor", "Monitor stopped", f"Data saved to\n{LOG_FILE}")
        rumps.quit_application()


if __name__ == "__main__":
    MacMonitor().run()
