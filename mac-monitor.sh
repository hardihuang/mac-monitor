#!/bin/bash
# ── mac-monitor management script ──
# Usage: mac-monitor.sh [start|stop|status|restart]
# Dynamically resolves paths via $HOME — no hardcoded usernames.

set -e

SCRIPT_DIR="$HOME/.mac-monitor"
PYTHON="$SCRIPT_DIR/venv/bin/python3"
MONITOR="$SCRIPT_DIR/monitor.py"
PIDFILE="$SCRIPT_DIR/monitor.pid"
ACTION="${1:-start}"

mkdir -p "$SCRIPT_DIR/data"

case "$ACTION" in
  stop)
    if [ -f "$PIDFILE" ]; then
      PID=$(cat "$PIDFILE")
      kill "$PID" 2>/dev/null && echo "✅ Monitor stopped (PID: $PID)"
      rm -f "$PIDFILE"
    else
      pkill -f "monitor.py" 2>/dev/null && echo "✅ Monitor stopped" || echo "⚠️  Monitor not running"
    fi
    ;;

  status)
    if [ -f "$PIDFILE" ]; then
      PID=$(cat "$PIDFILE")
      if kill -0 "$PID" 2>/dev/null; then
        echo "✅ Monitor running (PID: $PID)"
      else
        echo "⚠️  Monitor not running (stale PID file)"
      fi
    else
      echo "⚠️  Monitor not running"
    fi
    ;;

  restart)
    "$0" stop || true
    sleep 1
    "$0" start
    ;;

  start|*)
    if [ -f "$PIDFILE" ]; then
      OLDPID=$(cat "$PIDFILE")
      if kill -0 "$OLDPID" 2>/dev/null; then
        echo "⚠️  Monitor already running (PID: $OLDPID)"
        echo "To restart: $0 restart"
        exit 1
      fi
    fi

    if [ ! -f "$PYTHON" ]; then
      echo "❌ Python venv not found at $PYTHON"
      echo "Run the installer: ./install.sh"
      exit 1
    fi

    nohup "$PYTHON" "$MONITOR" > "$SCRIPT_DIR/monitor.log" 2>&1 &
    echo $! > "$PIDFILE"
    echo "✅ Monitor started (PID: $!)"
    echo "📊 Menu-bar icon will appear shortly"
    echo "📂 Data directory: $SCRIPT_DIR/data/"
    echo ""
    echo "Commands:"
    echo "  stop:    $0 stop"
    echo "  status:  $0 status"
    echo "  restart: $0 restart"
    ;;
esac
