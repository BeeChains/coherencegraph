#!/bin/bash
###############################################################################
# One-liner to run on the NEW DROPLET after you provision it:
#
# curl -sL https://raw.githubusercontent.com/InnerI57/coherencegraph/main/scripts/setup.sh | bash
#
# That's it. Everything else is automatic.
#
# PREREQUISITES:
# 1. Provision a fresh Ubuntu 22.04 droplet (1 vCPU, 1GB RAM, $6/mo)
# 2. Add your SSH key during provisioning OR know the root password
# 3. Point DNS A record: coherence.innerinetcompany.com → DROPLET_IP
#    (Do this NOW before running setup.sh)
###############################################################################
