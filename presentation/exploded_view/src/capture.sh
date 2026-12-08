#!/bin/bash
# usage: capture.sh OUTDIR WIDTH HEIGHT   (stops only the headless Edge started with the edgeprof_anim profile)
cd "$(dirname "$0")"; OUT=$1; W=$2; H=$3; U=$(cygpath -m "$PWD")
rm -rf "$OUT"; mkdir -p "$OUT"; /c/Python314/python.exe capserver.py web "$OUT" > "$OUT.log" 2>&1 &
SP=$!; sleep 2
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
"$E" --headless=new --disable-gpu-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader --hide-scrollbars --window-size=$W,$H --force-device-scale-factor=1 --user-data-dir="$U/edgeprof_anim" "http://127.0.0.1:8765/index.html#${4:-anim}" > /dev/null 2>&1 &
for i in $(seq 1 1800); do [ -f "$OUT/DONE" ] && break; sleep 2; done
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | Where-Object { \$_.CommandLine -like '*edgeprof_anim*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }"
kill $SP 2>/dev/null
ls "$OUT" | wc -l
