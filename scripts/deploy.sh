#!/bin/bash
###############################################################################
# CoherenceGraph — Deploy Latest Code
# Run this on the droplet AFTER setup.sh has been run once
# Updates the app and restarts the service
###############################################################################

set -euo pipefail

APP_DIR="/opt/coherencegraph"
APP_USER="coherence"

echo "Deploying latest CoherenceGraph code..."

# Pull latest code
cd "$APP_DIR"
sudo -u "$APP_USER" git pull origin main

# Install any new dependencies
sudo -u "$APP_USER" "$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt"

# Run database migrations (if any)
# sudo -u "$APP_USER" "$APP_DIR/venv/bin/python" -m app.database

# Restart service
systemctl restart coherencegraph

echo "✅ Deployment complete"
echo "Health check:"
curl -s http://127.0.0.1:8000/health | python3 -m json.tool
