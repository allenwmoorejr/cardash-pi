#!/usr/bin/env bash
set -euo pipefail
sudo mkdir -p /opt/cardash
sudo chown -R $USER:$USER /opt/cardash
cp -r . /opt/cardash
cd /opt/cardash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip wheel
pip install -r requirements.txt
sudo cp systemd/cardash.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now cardash
echo 'CarDash installed and started.'
