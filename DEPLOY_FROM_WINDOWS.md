# WINDOWS DEPLOY COMMANDS
# Open PowerShell as Administrator and run verse commands:
# (PowerShell has built-in OpenSSH — no separate software needed)

# ── STEP 1: SCP files to droplet ────────────────────────
# From your CHDIR to the coherencegraph folder first:
cd C:\Users\myspi\coherencegraph

# Send all files to droplet
scp -r * root@DROPLET_IP:/root/coherencegraph-staging/

# (Replace DROPLET_IP with your new droplet IP)
# (It will ask for your root password — enter it)
# (If prompted about host key fingerprint, yes)

# ── STEP 2: SSH into droplet and run setup ─────────────
ssh root@DROPLET_IP

# Now you're on the droplet. Run these commands:
mkdir -p /opt/coherencegraph
cp -r /root/coherencegraph-staging/* /opt/coherencegraph/
cd /opt/coherencegraph
chmod +x scripts/setup.sh
bash scripts/setup.sh

# ── STEP 3: Set DNS ────────────────────────────────────
# In WordPress com dashboard:
# - Domains → innerinetcompany.com → DNS
# - Add A record: Name: Coherence, Data: DROPLET_LB

# ── STEP 4: Verify ─────────────────────────────────────
# After setup finishes and DNS propagates (5 min):
start https://coherence.innerinetcompany.com
