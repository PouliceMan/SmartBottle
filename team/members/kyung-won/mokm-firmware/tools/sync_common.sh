#!/usr/bin/env bash
# common/ 의 공용 헤더를 각 스케치 폴더로 복사합니다. (Arduino IDE 는 스케치 폴더 안의 파일만 컴파일)
cd "$(dirname "$0")/.."
cp_to() { local sk=$1; shift; for f in "$@"; do cp "common/$f" "sketches/$sk/$f"; done; }
cp_to 00_i2c_scanner          pins.h
cp_to 01_loadcell_calibration pins.h Hx711Lite.h
cp_to 02_weight_filter        pins.h Hx711Lite.h WeightFilter.h
cp_to 03_mpu6050_motion       pins.h MotionSense.h
cp_to 04_oled_display         pins.h WaterDropUI.h
cp_to 05_led_ring             pins.h HydrationLed.h
cp_to 06_drink_detection      pins.h Hx711Lite.h WeightFilter.h MotionSense.h DrinkDetector.h
cp_to 07_power_test           pins.h Hx711Lite.h MotionSense.h
cp_to 09_final_firmware       Hx711Lite.h WeightFilter.h MotionSense.h DrinkDetector.h HydrationLed.h WaterDropUI.h  # pins_revz.h 는 이 스케치 전용 (복사 대상 아님)
echo "synced"
