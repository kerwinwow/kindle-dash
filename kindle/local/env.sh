#!/usr/bin/env sh
# kindle-dash config for Kai's Kindle Paperwhite 10th gen (fridge, on battery)
export WIFI_TEST_IP=${WIFI_TEST_IP:-1.1.1.1}
# "Balanced": refresh at :05 and :35, 07:05-21:35 London time, every day
export REFRESH_SCHEDULE=${REFRESH_SCHEDULE:-"5,35 7-21 * * *"}
export TIMEZONE=${TIMEZONE:-"Europe/London"}
# Full (flashing) refresh every 4th update to clear ghosting
export FULL_DISPLAY_REFRESH_RATE=${FULL_DISPLAY_REFRESH_RATE:-4}
# Overnight (next wake > 1 h away) show the sleeping screen and stay suspended
export SLEEP_SCREEN_INTERVAL=3600
export LOW_BATTERY_REPORTING=${LOW_BATTERY_REPORTING:-false}
export LOW_BATTERY_THRESHOLD_PERCENT=10
