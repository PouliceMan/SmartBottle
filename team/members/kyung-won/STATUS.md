# STATUS — kyung-won

**Last updated:** 2026-12-02  ← change this every time you edit (KST)

Keep this file short (≤ 40 lines) and current: delete lines that are no longer true.
Date every bullet (`MM-DD`). `/team-sync` reads exactly these headings, so do not rename them.

## Doing now
- 11-30 Switching 09 firmware from stand to attached design (device under the bottle); next: measure lift weight, tilt, settle time (plan: `mokm-firmware/CLAUDE.md` §11)

## Done since last sync
- 11-25 Wiring diagnostic: hardware is rev Z (HX711 DT=7/SCK=10, I2C SDA=4/SCL=5); old sketches read the wrong pins (`raw:0`), sensor was fine
- 11-26 Load cell re-mounted and calibrated: 404.045 counts/g, noise σ 0.127 g, 284 g placed 7× → 283.3–285.4 g (±1.4 g)
- 11-26 09 firmware on hardware: stand scenarios 17/17 (lift 7/7, sip 3/3, press 4/4, refill 3/3); reminder, snooze, button OK
- 11-26 OLED dropped (09 runs without it); new ring cues; snooze now +30 min per press up to 90 min; button debounce fix
- 11-30 Snooze is button-only (double-tap removed); decided: drinking judged by weight only; MPU-6050 used for motion gating, tilt correction (÷cos θ), >10° hold, face-down pause, wake-on-motion

## Blocked by / need from others
- 11-26 Load cell wires drop out when handled (raw stuck ≈ −4,500) → need soldered/secured connector in the final assembly
- 11-26 VIN_DET (GPIO20) reads LOW on USB, battery ADC (GPIO1) reads 5.1–5.8 V without battery → check divider wiring with electronics

## Next (≤ 1 week)
- 11-26 Solder/secure load cell wires, then re-check raw stability
- 11-26 Connect battery: verify battery voltage, VIN_DET, charging display priority
- 11-30 Attached-mode settings + tilt correction, then scenarios 10× each (incl. straw, tilted desk); final demo on battery

## Proposals for the group
- 11-26 Add a slide switch between battery (+) and the 5V pin (power off + prevents USB back-feed into the battery)
- 11-26 Mount the button away from the top plate (pressing it currently loads the scale by ~160 g; ignored correctly but cleaner)

## Requirements I cover
- 
