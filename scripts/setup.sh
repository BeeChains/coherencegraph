#!/bin/bash
###############################################################################
# CoherenceGraph — Production Setup Script v2
# Run ONCE on a fresh Ubuntu 22.04 droplet (root user)
#
# Usage:
#   curl -sL https://raw.githubusercontent.com/InnerI57/coherencegraph/main/scripts/setup.sh | bash
#
# OR (if you prefer to review first):
#   wget https://raw.githubusercontent.com/InnerI57/coherencegraph/main/scripts/setup.sh
#   cat scripts/setup.sh   # review
#   bash scripts/setup.sh
###############################################################################

set -euo pipefail

DOMAIN="coherence.innerinetcompany.com"
REPO="https://github.com/InnerI57/coherencegraph.git"
APP_DIR="/opt/coherencegraph"
APP_USER="coherence"

echo "═══════════════════════════════════════════════════════"
echo "  COHERENCEGRAPH v1.0 — Production Deployment"
echo "  Domain: $DOMAIN"
echo "  Source: $REPO"
echo "═══════════════════════════════════════════════════════"

# ── 1. System Setup ─────────────────────────────────────
echo ""
echo "[1/7] System updates + dependencies..."
apt update -y -qq
apt upgrade -y -qq -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold"
apt install -y -qq python3 python3-pip python3-venv nginx certbot python3-certbot-nginx git curl ufw

# ── 2. Create App User ──────────────────────────────────
echo "[2/7] Creating app user..."
if id "$APP_USER" &>/dev/null; then
    echo "  User $APP_USER already exists, skipping"
else
    useradd -r -m -s /bin/bash "$APP_USER"
    echo "  User $APP_USER created"
fi

# ── 3. Clone Repo ──────────────────────────────────────
echo "[3/7] Cloning CoherenceGraph into $APP_DIR..."
if [ -d "$APP_DIR/.git" ]; then
    echo "  Repo already exists, pulling latest..."
    cd "$APP_DIR"
    sudo -u "$APP_USER" git pull
else
    sudo -u "$APP_USER" git clone "$REPO" "$APP_DIR"
fi
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

# ── 4. Python Environment + Dependencies ────────────────
echo "[4/7] Installing Python dependencies..."
sudo -u "$APP_USER" python3 -m venv "$APP_DIR/venv"
sudo -u "$APP_USER" "$APP_DIR/venv/bin/pip" install --upgrade pip --quiet
sudo -u "$APP_USER" "$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt" --quiet
echo "  Dependencies installed"

# ── 5. Systemd Service ─────────────────────────────────
echo "[5/7] Creating systemd service..."
cat > /etc/systemd/system/coherencegraph.service << EOF
[Unit]
Description=CoherenceGraph API (Inner I Network)
After=network.target

[Service]
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin:/usr/bin"
ExecStart=$APP_DIR/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable coherencegraph
systemctl start coherencegraph
echo "  Service started"

# ── 6. Nginx Configuration ─────────────────────────────
echo "[6/7] Configuring Nginx..."
cat > /etc/nginx/sites-available/coherencegraph << 'NGINX_EOF'
server {
    listen 80;
    server_name coherence.innerinetcompany.com;

    client_max_body_size 1M;

    location /v1/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
NGINX_EOF

ln -sf /etc/nginx/sites-available/coherencegraph /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

# ── 7. Firewall + SSL ──────────────────────────────────
echo "[7/7] Firewall + SSL..."
ufw default deny incoming > /dev/null 2>&1
ufw default allow outgoing > /dev/null 2>&1
ufw allow ssh > /dev/null 2>&1
ufw allow 'Nginx Full' > /dev/null 2>&1
ufw --force enable > /dev/null 2>&1

# SSL Cert (Let's Encrypt)
certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos --email admin@innerinetcompany.com --redirect || {
    echo "  ⚠️  Let's Encrypt failed — DNS may not be pointing here yet"
    echo "  Run this command after DNS is set up:"
    echo "  certbot --nginx -d $DOMAIN --agree-tos --email admin@innerinetcompany.com --redirect"
}
systemctl reload nginx

# ── Verification ───────────────────────────────────────
echo ""
echo "  Verifying deployment..."
sleep 3

SERVICE_OK=false
if systemctl is-active --quiet coherencegraph; then
    echo "  ✅ Service: coherencegraph is running"
    SERVICE_OK=true
else
    echo "  ❌ Service: coherencegraph failed — check: journalctl -u coherencegraph -n 20"
fi

API_OK=false
if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
    echo "  ✅ API: responds on localhost:8000"
    API_OK=true
else
    echo "  ❌ API: not responding — check logs"
fi

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  DEPLOYMENT SUMMARY"
echo "═══════════════════════════════════════════════════════"
echo ""
echo "  Server IP:    $(curl -sf ifconfig.me)"
echo "  Domain:       $DOMAIN"
echo "  App Dir:      $APP_DIR"
echo "  Service:      systemctl status coherencegraph"
echo "  Logs:         journalctl -u coherencegraph -f"
echo "  Nginx Logs:   tail -f /var/log/nginx/error.log"
echo ""
echo "  NEXT STEPS:"
echo "  1. Set DNS A Record:"
echo "     $DOMAIN  →  $(curl -sf ifconfig.me)"
echo ""
echo "  2. After DNS propagates (5-10 min):"
echo "     Test: curl https://$DOMAIN/health"
echo ""
echo "  3. If SSL didn't get certified during setup:"
echo "     certbot --nginx -d $DOMAIN --agree-tos --email admin@innerinetcompany.com --redirect"
echo ""
echo "  Site:         https://$DOMAIN"
echo "  API Docs:     https://$DOMAIN/docs"
echo "  Score API:    POST https://$DOMAIN/v1/score"
echo ""
echo "═══════════════════════════════════════════════════════"
