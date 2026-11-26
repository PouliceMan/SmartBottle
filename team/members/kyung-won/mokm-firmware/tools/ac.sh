#!/usr/bin/env bash
# arduino-cli 래퍼.  사용:  tools/ac.sh compile 09_final_firmware
#                          tools/ac.sh upload  01b_loadcell_rawcheck [PORT]
#                          tools/ac.sh both    10_wiring_diagnostic  [PORT]   (컴파일 + 업로드)
#                          tools/ac.sh check-all                            (전 스케치 컴파일만)
# FQBN 이 다르면 환경변수로 덮어쓰기:  FQBN=esp32:esp32:esp32c3:CDCOnBoot=cdc tools/ac.sh compile 00_i2c_scanner
# 처음 한 번:  arduino-cli board details -b esp32:esp32:nologo_esp32c3_super_mini  로 보드 이름과 메뉴 옵션 확인
set -euo pipefail
cd "$(dirname "$0")/.."
FQBN="${FQBN:-esp32:esp32:nologo_esp32c3_super_mini:CDCOnBoot=cdc}"

port() {
  if [[ -n "${1:-}" ]]; then echo "$1"; return; fi
  local p; p=$(ls /dev/cu.usbmodem* 2>/dev/null | head -1 || true)
  [[ -z "$p" ]] && { echo "포트 없음: USB 연결 확인 (arduino-cli board list)" >&2; exit 1; }
  echo "$p"
}

case "${1:-}" in
  compile) arduino-cli compile --fqbn "$FQBN" "sketches/$2" ;;
  upload)  arduino-cli upload  --fqbn "$FQBN" -p "$(port "${3:-}")" "sketches/$2" ;;
  both)    arduino-cli compile --fqbn "$FQBN" "sketches/$2" && arduino-cli upload --fqbn "$FQBN" -p "$(port "${3:-}")" "sketches/$2" ;;
  check-all)
    for d in sketches/*/; do
      n=$(basename "$d")
      if arduino-cli compile --fqbn "$FQBN" "$d" >/tmp/ac_$n.log 2>&1; then echo "OK   $n"; else echo "FAIL $n  (/tmp/ac_$n.log)"; fi
    done ;;
  *) sed -n '2,7p' "$0"; exit 1 ;;
esac
