#!/usr/bin/env bash
set -euo pipefail
mkdir -p tests/reports
export ANDROID_UDID=$(adb devices | awk '$2=="device" {print $1; exit}')
test -n "$ANDROID_UDID"
collect_diagnostics() {
  { date; df -h; free -h; adb devices -l; timeout 10 adb -s "$ANDROID_UDID" shell df -h; } >> tests/reports/emulator-resources.log 2>&1 || true
}
collect_diagnostics
for i in {1..60}; do
  if [ "$(timeout 10 adb -s "$ANDROID_UDID" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && timeout 10 adb -s "$ANDROID_UDID" shell pm path android >/dev/null 2>&1; then break; fi
  sleep 2
done
test "$(timeout 10 adb -s "$ANDROID_UDID" shell getprop sys.boot_completed | tr -d '\r')" = 1
timeout 15 adb -s "$ANDROID_UDID" shell pm path android
adb -s "$ANDROID_UDID" logcat -v threadtime > tests/reports/emulator-logcat.log 2>&1 &
logcat_pid=$!
trap 'collect_diagnostics; kill "$logcat_pid" 2>/dev/null || true' EXIT
adb -s "$ANDROID_UDID" install -r 08_Application/frontend/android/app/build/outputs/apk/debug/app-debug.apk
(cd 08_Application/backend && exec python -m uvicorn app.main:app --host 127.0.0.1 --port 8000) > tests/reports/backend.log 2>&1 &
backend=$!
appium --address 127.0.0.1 --port 4725 --allow-insecure=uiautomator2:chromedriver_autodownload > tests/reports/appium-server.log 2>&1 &
server=$!
trap 'collect_diagnostics; kill "$backend" "$server" "$logcat_pid" 2>/dev/null || true' EXIT
for url in http://127.0.0.1:8000/ready http://127.0.0.1:4725/status; do
  for i in {1..60}; do curl -fsS "$url" && break; sleep 2; done
  curl -fsS "$url"
done
test "$(adb -s "$ANDROID_UDID" get-state)" = device
adb -s "$ANDROID_UDID" reverse tcp:8000 tcp:8000
export BASE_URL=http://127.0.0.1:8000
python -m pytest tests/mobile -q --html=tests/reports/appium.html --self-contained-html --junitxml=tests/reports/appium.xml
