#!/usr/bin/env bash
set -euo pipefail
mkdir -p tests/reports
adb install -r 08_Application/frontend/android/app/build/outputs/apk/debug/app-debug.apk
(cd 08_Application/backend && exec python -m uvicorn app.main:app --host 127.0.0.1 --port 8000) > tests/reports/backend.log 2>&1 &
backend=$!
appium --address 127.0.0.1 --port 4725 --allow-insecure=uiautomator2:chromedriver_autodownload > tests/reports/appium-server.log 2>&1 &
server=$!
trap 'kill "$backend" "$server" 2>/dev/null || true' EXIT
for url in http://127.0.0.1:8000/ready http://127.0.0.1:4725/status; do
  for i in {1..60}; do curl -fsS "$url" && break; sleep 2; done
  curl -fsS "$url"
done
export ANDROID_UDID=$(adb devices | awk '$2=="device" {print $1; exit}')
test -n "$ANDROID_UDID"
adb reverse tcp:8000 tcp:8000
export BASE_URL=http://127.0.0.1:8000
python -m pytest tests/mobile -q --html=tests/reports/appium.html --self-contained-html --junitxml=tests/reports/appium.xml
