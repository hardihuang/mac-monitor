#!/bin/bash
# ── mac-monitor uninstaller ──
# Stops the monitor, removes the LaunchAgent, and deletes ~/.mac-monitor.
# Use --purge to also delete the data directory.

set -e

INSTALL_DIR="$HOME/.mac-monitor"
LAUNCH_AGENT_LABEL="com.github.mac-monitor"
LAUNCH_AGENT_PLIST="$HOME/Library/LaunchAgents/${LAUNCH_AGENT_LABEL}.plist"
PURGE="no"

if [ "$1" = "--purge" ]; then
  PURGE="yes"
fi

echo "╔══════════════════════════════════════╗"
echo "║   mac-monitor uninstaller            ║"
echo "╚══════════════════════════════════════╝"
echo ""

# Stop running monitor
if [ -f "$INSTALL_DIR/mac-monitor.sh" ]; then
  echo "🛑 Stopping monitor..."
  "$INSTALL_DIR/mac-monitor.sh" stop || true
fi

# Unload LaunchAgent
if [ -f "$LAUNCH_AGENT_PLIST" ]; then
  echo "🔧 Removing LaunchAgent..."
  launchctl unload "$LAUNCH_AGENT_PLIST" 2>/dev/null || true
  rm -f "$LAUNCH_AGENT_PLIST"
  echo "   ✅ LaunchAgent removed"
fi

# Remove installation
if [ "$PURGE" = "yes" ]; then
  echo "🗑️  Removing all files including data..."
  rm -rf "$INSTALL_DIR"
  echo "   ✅ $INSTALL_DIR deleted (data lost)"
else
  echo "📁 Keeping data directory: $INSTALL_DIR/data/"
  # Remove everything except data
  find "$INSTALL_DIR" -mindepth 1 -maxdepth 1 ! -name "data" -exec rm -rf {} +
  echo "   ✅ Scripts removed, data preserved"
  echo "   To also remove data: $0 --purge"
fi

echo ""
echo "✅ Uninstall complete."
