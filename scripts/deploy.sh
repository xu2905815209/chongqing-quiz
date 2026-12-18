#!/bin/bash
# Deploy to VPS. Config via environment or deploy.local.env (gitignored):
#   DEPLOY_HOST=root@1.2.3.4 DEPLOY_KEY=~/.ssh/key QUIZ_PASSWORD=xxxx ./deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f deploy.local.env ] && set -a && . ./deploy.local.env && set +a
: "${DEPLOY_HOST:?set DEPLOY_HOST}" "${QUIZ_PASSWORD:?set QUIZ_PASSWORD}"
KEY="${DEPLOY_KEY:-~/.ssh/id_ed25519}"; KEY="${KEY/#\~/$HOME}"
SSH="ssh -i $KEY -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15"
SCP="scp -i $KEY -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15"

DATA=app/questions.placeholder.json
if [ -f data/questions.json ] && python3 scripts/validate_questions.py data/questions.json >/dev/null 2>&1; then
  DATA=data/questions.json
  echo "Using real data: $(python3 -c "import json;print(len(json.load(open('data/questions.json'))))") questions"
else
  echo "Real data not ready/valid, using placeholder test questions"
fi

$SSH "$DEPLOY_HOST" 'mkdir -p /opt/quiz'
$SCP app/server.py app/index.html app/sw.js app/manifest.webmanifest app/icon.svg "$DEPLOY_HOST:/opt/quiz/"
$SCP "$DATA" "$DEPLOY_HOST:/opt/quiz/questions.json"
[ -f data/highfreq-notes.md ] && $SCP data/highfreq-notes.md "$DEPLOY_HOST:/opt/quiz/highfreq-notes.md"
[ -f data/math2-formulas.json ] && $SCP data/math2-formulas.json "$DEPLOY_HOST:/opt/quiz/math2-formulas.json"
[ -f data/politics-cards.json ] && $SCP data/politics-cards.json "$DEPLOY_HOST:/opt/quiz/politics-cards.json"
if [ -d data/images ] && [ -n "$(ls -A data/images 2>/dev/null)" ]; then
  $SSH "$DEPLOY_HOST" 'mkdir -p /opt/quiz/images'
  $SCP data/images/* "$DEPLOY_HOST:/opt/quiz/images/"
  echo "Images deployed: $(ls data/images | wc -l)"
fi
$SSH "$DEPLOY_HOST" "cat > /etc/systemd/system/quiz.service <<UNIT
[Unit]
Description=Chongqing quiz site
After=network.target
[Service]
WorkingDirectory=/opt/quiz
Environment=QUIZ_PORT=8090
Environment=QUIZ_PASSWORD=$QUIZ_PASSWORD
ExecStart=/usr/bin/python3 /opt/quiz/server.py
Restart=always
RestartSec=2
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable quiz >/dev/null 2>&1 || true
systemctl restart quiz
sleep 1
systemctl is-active quiz
curl -s http://127.0.0.1:8090/healthz; echo
curl -s -o /dev/null -w 'unauth api: %{http_code}\n' http://127.0.0.1:8090/api/questions"
echo "Deployed."
