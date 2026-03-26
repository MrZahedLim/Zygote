#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# Zygote – One-liner bootstrap script
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/MrZahedLim/Zygote/main/setup.sh | sudo bash
# ─────────────────────────────────────────────────────────────
set -euo pipefail

REPO_URL="https://github.com/MrZahedLim/Zygote.git"
INSTALL_DIR="/opt/zygote"

echo "══════════════════════════════════════"
echo " Zygote DevOps Installer – Bootstrap"
echo "══════════════════════════════════════"

# Must be root
if [ "$EUID" -ne 0 ]; then
  echo "ERROR: Please run with sudo."
  exit 1
fi

# Install git + python3 + pip if missing
apt-get update -y
apt-get install -y git python3 python3-pip python3-venv

# Clone or pull
if [ -d "$INSTALL_DIR" ]; then
  echo "Updating existing Zygote installation..."
  cd "$INSTALL_DIR"
  git pull --ff-only
else
  echo "Cloning Zygote..."
  git clone "$REPO_URL" "$INSTALL_DIR"
  cd "$INSTALL_DIR"
fi

# Create venv & install deps
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Launch
echo ""
python3 zygote.py
