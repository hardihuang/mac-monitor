#!/bin/bash
# ── mac-monitor one-click installer ──
# Sets up ~/.mac-monitor with venv, installs deps, copies scripts,
# and optionally installs a LaunchAgent for auto-start on login.
#
# Usage:
#   ./install.sh              # interactive (prompts for auto-start)
#   ./install.sh --auto-start # install with auto-start enabled
#   ./install.sh --no-auto-start

set -e

# ── Config ──
INSTALL_DIR="$HOME/.mac-monitor"
LAUNCH_AGENT_LABEL="com.github.mac-monitor"
LAUNCH_AGENT_PLIST="$HOME/Library/LaunchAgents/${LAUNCH_AGENT_LABEL}.plist"
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

AUTO_START=""

# Parse args
for arg in "$@"; do
  case "$arg" in
    --auto-start)    AUTO_START="yes" ;;
    --no-auto-start) AUTO_START="no" ;;
  esac
done

echo "╔══════════════════════════════════════╗"
echo "║   mac-monitor installer              ║"
echo "╚══════════════════════════════════════╝"
echo ""

# ── Check macOS ──
if [ "$(uname)" != "Darwin" ]; then
  echo "❌ mac-monitor requires macOS. This script only supports macOS."
  exit 1
fi

# ── Check Python 3 ──
echo "🔍 Checking Python 3..."
if ! command -v python3 &>/dev/null; then
  echo "❌ Python 3 not found."
  echo "   Install from https://python.org or run: brew install python"
  exit 1
fi
PY_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "   ✅ Python $PY_VERSION found"

# ── Create install directory ──
echo ""
echo "📁 Creating $INSTALL_DIR ..."
mkdir -p "$INSTALL_DIR/data"

# ── Copy scripts ──
echo "📋 Copying monitor scripts..."
cp "$REPO_DIR/monitor.py" "$INSTALL_DIR/"
cp "$REPO_DIR/mac-monitor.sh" "$INSTALL_DIR/"
cp "$REPO_DIR/analyze.py" "$INSTALL_DIR/" 2>/dev/null || true
chmod +x "$INSTALL_DIR/mac-monitor.sh"

# ── Create / refresh virtual environment ──
echo "🐍 Creating Python virtual environment..."
if [ -d "$INSTALL_DIR/venv" ]; then
  echo "   (existing venv found, recreating)"
  rm -rf "$INSTALL_DIR/venv"
fi
python3 -m venv "$INSTALL_DIR/venv"

# ── Install dependencies ──
echo "📦 Installing dependencies (rumps, psutil)..."
"$INSTALL_DIR/venv/bin/pip" install --upgrade pip --quiet
"$INSTALL_DIR/venv/bin/pip" install rumps psutil --quiet
echo "   ✅ Dependencies installed"

# ── LaunchAgent (auto-start on login) ──
if [ -z "$AUTO_START" ]; then
  echo ""
  read -p "🔧 Enable auto-start on login? (y/N) " -r
  if [[ $REPLY =~ ^[Yy]$ ]]; then
    AUTO_START="yes"
  else
    AUTO_START="no"
  fi
fi

if [ "$AUTO_START" = "yes" ]; then
  echo "🔧 Installing LaunchAgent..."
  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$LAUNCH_AGENT_PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${LAUNCH_AGENT_LABEL}</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
    <key>ProgramArguments</key>
    <array>
        <string>${INSTALL_DIR}/venv/bin/python3</string>
        <string>${INSTALL_DIR}/monitor.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>${INSTALL_DIR}</string>
    <key>StandardOutPath</key>
    <string>${INSTALL_DIR}/monitor.log</string>
    <key>StandardErrorPath</key>
    <string>${INSTALL_DIR}/monitor.err.log</string>
</dict>
</plist>
EOF
  launchctl unload "$LAUNCH_AGENT_PLIST" 2>/dev/null || true
  launchctl load "$LAUNCH_AGENT_PLIST" 2>/dev/null || true
  echo "   ✅ LaunchAgent installed — monitor will start on login"
else
  # Remove existing plist if present
  if [ -f "$LAUNCH_AGENT_PLIST" ]; then
    launchctl unload "$LAUNCH_AGENT_PLIST" 2>/dev/null || true
    rm -f "$LAUNCH_AGENT_PLIST"
    echo "   🗑️  Removed existing LaunchAgent"
  fi
fi

# ── Start now ──
echo ""
echo "🚀 Starting monitor..."
"$INSTALL_DIR/mac-monitor.sh" start

echo ""
echo "╔══════════════════════════════════════╗"
echo "║   ✅ Installation complete!          ║"
echo "╚══════════════════════════════════════╝"
echo ""
echo "📊 A menu-bar icon (📊) should appear in your top menu bar."
echo ""
echo "Data files:    $INSTALL_DIR/data/"
echo "Manage script: $INSTALL_DIR/mac-monitor.sh {start|stop|status|restart}"
echo ""
echo "To analyze collected data:"
echo "  $INSTALL_DIR/venv/bin/python3 $INSTALL_DIR/analyze.py"
