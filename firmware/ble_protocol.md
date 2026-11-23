# SmartBottle BLE protocol (GATT)

**Owner:** firmware-expert · **Created:** 2026-10-19 · Implements decisions O26 (goal over BLE) and O27 (time sync).
Code: `src/SmartBottle/ble_link.*`; UUIDs and limits are constants in `config.h` §5b/§5c.
Stack: NimBLE through the core's `BLE` library (esp32 core 3.3.12, `CONFIG_BT_NIMBLE_ENABLED=y`). No pairing/bonding (prototype).

**Scope (2026-11-03):** BLE is **Tier 1**. There is **no custom app**: the client is **nRF Connect** (read/notify intake,
write goal and time as raw hex, examples in §2). The Tier 0 `SMARTBOTTLE_MVF` build and the Wokwi build compile BLE out.

## 1. Advertising
| Item | Value |
|---|---|
| Device name | `SmartBottle` |
| Advertised service UUID | `96b20001-8bd5-4438-9a3d-ed0b961c7ccd` (scan response on) |

### When the radio is on
The core has no automatic light sleep (`CONFIG_PM_ENABLE` unset), and a manual light sleep breaks an open link.
So BLE runs only in windows, and the stack is de-initialised between them (idle current is unchanged from the no-BLE build):

| Trigger | Radio on for |
|---|---|
| External power (VIN_DET HIGH), **rev C only** (`BLE_ON_WHILE_CHARGING`) | the whole time, + 120 s after unplugging (`BLE_LINGER_MS`). Rev Z: off, the system load must stay below the TP4056 termination current (O43) |
| Boot | 120 s (`BLE_WINDOW_MS`) |
| Short button press (also shows progress on the ring) | 120 s from the press |
| App connected while on battery | until it disconnects, at most 5 min from connecting (`BLE_MAX_CONNECTED_MS`) |

**Client guidance (nRF Connect):** tap the button, then connect within 120 s (also works while charging on rev Z).
Each battery window costs ≈ 25 mA × 120 s ≈ 0.8 mAh (`assumed` awake current), i.e. ≈ 1 % of the ~106 mAh/day budget for 8 days.

## 2. Service `96b20001-8bd5-4438-9a3d-ed0b961c7ccd`
All values are **little-endian**.

| Characteristic | UUID | Props | Format | Meaning |
|---|---|---|---|---|
| Intake today | `96b20002-8bd5-4438-9a3d-ed0b961c7ccd` | read, notify | `uint16` mL | Today's counted intake (drinks only). Notifies on change while connected; becomes 0 at the day reset |
| Daily goal | `96b20003-8bd5-4438-9a3d-ed0b961c7ccd` | read, write | `uint16` mL | Default **2000**. Accepted 250–6000 mL; saved to NVS (`goal`). An out-of-range write is ignored and the old value is published again |
| Time | `96b20004-8bd5-4438-9a3d-ed0b961c7ccd` | read, write | write: `uint32` UTC epoch s **[+ `int16` tz offset, minutes east of UTC]** (4 or 6 bytes); read: 6 bytes, epoch = 0 while unset | Sets the wall clock. tz −720…+840 is saved to NVS (`tz`); default +540 (KST). Epochs before 2023-11-14 (1 700 000 000) are rejected |

Writes are "write with response". Any other length is ignored.

### Example payloads
- Goal 2500 mL → `C4 09`
- Time 2026-10-19 12:00:00 KST (03:00:00 UTC = 1 792 378 800) with tz +540 → `B0 87 D5 6A 1C 02` (computed with Python `struct.pack('<Ih', 1792378800, 540)`)

## 3. Day reset (O27)
- Clock set: "today" resets at **local midnight**: local day number = ⌊(UTC + tz·60) / 86400⌋.
  The first check after a sync only records today, so a mid-day sync keeps the running total. A clock moved
  backwards never resets the total. A new tz offset re-records today without a reset.
- Clock never set since power-on: the total resets every 24 h after boot (fallback).
- The system time runs through light and deep sleep (RTC timer), so it is still valid after the low-battery
  shutdown wake. A full power loss (battery removed / empty) clears it → fallback until the next sync.

## 4. Not in this version
Intake log upload (per-event history), battery %, pairing/encryption, OTA.
