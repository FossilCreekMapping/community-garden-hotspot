#!/bin/bash
# Installs garden-commons as a systemd service that starts on boot
# and restarts automatically on crash.
#
# Run from the project root on the Raspberry Pi:
#   bash scripts/install_service.sh

set -e

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_USER="$(whoami)"
SERVICE_NAME="garden-commons"
LOG_DIR="/var/log/garden-commons"

echo "App directory : $APP_DIR"
echo "Running as    : $APP_USER"
echo ""

# ── gunicorn must be installed ──────────────────────────────────────────────
if [ ! -f "$APP_DIR/venv/bin/gunicorn" ]; then
    echo "gunicorn not found in venv. Run: source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# ── create log directory ─────────────────────────────────────────────────────
sudo mkdir -p "$LOG_DIR"
sudo chown "$APP_USER":"$APP_USER" "$LOG_DIR"

# ── fill in the service template ─────────────────────────────────────────────
SERVICE_FILE="$APP_DIR/scripts/garden.service"
TMP_SERVICE="/tmp/${SERVICE_NAME}.service"

sed \
    -e "s|__USER__|$APP_USER|g" \
    -e "s|__APP_DIR__|$APP_DIR|g" \
    "$SERVICE_FILE" > "$TMP_SERVICE"

echo "Generated service file:"
echo "──────────────────────────────────────────"
cat "$TMP_SERVICE"
echo "──────────────────────────────────────────"
echo ""

# ── install and enable ────────────────────────────────────────────────────────
sudo cp "$TMP_SERVICE" "/etc/systemd/system/${SERVICE_NAME}.service"
sudo systemctl daemon-reload
sudo systemctl enable "$SERVICE_NAME"
sudo systemctl restart "$SERVICE_NAME"

echo ""
echo "✓ Service installed and started."
echo ""
echo "Useful commands:"
echo "  sudo systemctl status  $SERVICE_NAME"
echo "  sudo systemctl restart $SERVICE_NAME"
echo "  sudo systemctl stop    $SERVICE_NAME"
echo "  sudo journalctl -u     $SERVICE_NAME -f    # live logs"
echo "  tail -f $LOG_DIR/error.log                 # gunicorn error log"
