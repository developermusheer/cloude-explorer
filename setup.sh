#!/bin/bash
# Run on the server, inside this folder:
#   One EC2:           sudo bash setup.sh all
#   Two EC2, backend:  sudo bash setup.sh api
#   Two EC2, website:  sudo bash setup.sh web http://<PRIVATE-IP-OF-API-EC2>:5001
set -euo pipefail
ROLE=${1:-all}
API_URL=${2:-http://127.0.0.1:5001}
case $ROLE in
  all) API_BIND=127.0.0.1 ;;
  api) API_BIND=0.0.0.0 ;;
  web) [ $# -ge 2 ] || { echo "Give the API address, e.g. http://10.0.2.15:5001"; exit 1; } ;;
  *) echo "Use: all, api or web"; exit 1 ;;
esac

if command -v dnf >/dev/null; then dnf install -y python3 python3-pip
else apt-get update; DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-pip python3-venv; fi

id webapp >/dev/null 2>&1 || useradd --system --shell /usr/sbin/nologin webapp
DIR=/opt/cloud-explorer
mkdir -p $DIR/data
cp -r app.py api.py db.py requirements.txt templates $DIR/
chown -R webapp:webapp $DIR/data
python3 -m venv $DIR/venv
$DIR/venv/bin/pip install -r $DIR/requirements.txt

make_service() {   # name, address, file, environment
  cat > /etc/systemd/system/$1.service <<EOF
[Unit]
Description=Cloud Explorer $1
After=network-online.target
Wants=network-online.target
[Service]
User=webapp
WorkingDirectory=$DIR
Environment=$4
ExecStart=$DIR/venv/bin/gunicorn --preload --workers 2 --threads 4 --bind $2 $3:app
AmbientCapabilities=CAP_NET_BIND_SERVICE
Restart=always
[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload
  systemctl enable $1
  systemctl restart $1
}

if [ $ROLE != web ]; then make_service explorer-api $API_BIND:5001 api DB_PATH=$DIR/data/explorer.db; fi
if [ $ROLE != api ]; then make_service explorer-web 0.0.0.0:80 app API_URL=$API_URL; fi
echo "Done: $ROLE"
