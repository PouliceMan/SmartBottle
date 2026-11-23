# Mathematical Models & Algorithms

**Owner:** systems-expert · **Updated:** 2026-11-03 · Numbers in §2.4, §4 (charger heat) and §5 are reproduced by
`python tests/systems_calcs.py`. Values marked *assumed* are not measured yet; Stage 2 replaces them.

**Coordinate frame:** base frame, Z up along the load-cell sensing axis, origin at the Part 5 underside.
The IMU (MPU-6050) is fixed to Part 4, so it measures the motion and tilt of the **base**, not of the fluid.

## 1. Mass and volume

$$m_{\text{water}} = m_{\text{total}} - m_{\text{tare}}, \qquad V = \frac{m_{\text{water}}}{\rho_{\text{water}}}$$

$m_{\text{tare}}$ = empty tumbler + floating parts (v4.3E: cradle cup and sleeve; all PLA since 2026-10-26). With $\rho_{\text{water}} \approx 1.00\text{ g/mL}$
at 20 °C (assumption; tea/coffee differ by < 1 %), 1.0 g ≡ 1.0 mL.

## 2. Rest gating

The user lifts the tumbler together with the base (the sleeve holds the tumbler; bayonet keys carry the base).
A weight reading is only valid when the base is at rest and the fluid has settled.

### 2.1 Acceleration magnitude and tilt

$$\Vert\vec{a}\Vert = \sqrt{a_x^2 + a_y^2 + a_z^2}, \qquad
\theta_{\text{tilt}} = \arccos\!\left(\frac{a_z}{\Vert\vec{a}\Vert}\right)$$

### 2.2 Validity condition (both gates must hold)

$$\text{valid} \iff \underbrace{\big|\Vert\vec{a}\Vert - 1g\big| < 0.04g \;\land\; \theta_{\text{tilt}} \le 3.0^\circ \;\land\; \sigma_a < 0.05\text{ m/s}^2}_{\text{IMU gate, held for } \ge 1.5\text{ s}} \;\land\; \underbrace{\sigma_{\text{LC}} \le 0.30\text{ g}}_{\text{load-cell gate}}$$

- $\sigma_a$: rolling standard deviation of $\Vert\vec{a}\Vert$ (window $N = 30$ samples at 20 Hz).
- $\sigma_{\text{LC}}$: standard deviation of the last 5 HX711 readings. Thresholds are starting values (*assumed*),
  tuned in TC-S02.

**Why the load-cell gate is needed:** the IMU sits on the static base. Once the base is set down, it reads
1 g while the water is still sloshing, so the IMU gate alone cannot see slosh. Only the load cell senses it.

### 2.3 Tilt compensation

$$m_{\text{true}} = \frac{m_{\text{measured}}}{\cos\theta_{\text{tilt}}} \quad (0.5^\circ \le \theta_{\text{tilt}} \le 3.0^\circ); \qquad \theta_{\text{tilt}} > 3.0^\circ \Rightarrow \text{reject}$$

At 3° the uncompensated error is 1.03 g on a 750 g gross reading, but only 0.69 g on a 500 g intake difference,
because pre- and post-readings share the same tilt. With compensation and ±0.2° IMU uncertainty (*assumed*)
the residual on a 500 g difference is 0.09 g.

### 2.4 Sloshing

Fundamental antisymmetric mode of a cylinder of inner radius $R$ and fill depth $h$ (linear potential flow):

$$f_{11} = \frac{1}{2\pi}\sqrt{\frac{g\,\xi_{11}}{R}\tanh\!\left(\frac{\xi_{11}h}{R}\right)}, \qquad \xi_{11} = 1.8412$$

| Inner radius $R$ (*assumed* for Ø70–74 OD) | $h$ | $f_{11}$ |
|---|---|---|
| 31 mm | 100 mm | 3.84 Hz |
| 35 mm | 100 mm | 3.61 Hz |

Decay to 5 % amplitude: $t_{5\%} = -\ln 0.05 / (\zeta\,2\pi f_{11})$ = 13.2 s, 6.6 s, 2.6 s for damping ratio
$\zeta$ = 0.01, 0.02, 0.05 (*assumed* range; measure in TC-S02). A fixed 1.5 s wait therefore does not
guarantee settled fluid; the $\sigma_{\text{LC}}$ gate decides.

## 3. Intake event classification

$$\Delta V = V_{\text{pre-lift}} - V_{\text{post-rest}}$$

$V_{\text{pre-lift}}$ is the last valid reading before the IMU detects lift. At power-up, the first valid
reading becomes the baseline (no event is logged), so a start-up reading is never mistaken for a refill.

| Condition | Event | Action |
|---|---|---|
| $\Delta V \ge 15.0$ mL | Drink | log volume and time, 600 ms green flash on the ring |
| $\Delta V \le -30.0$ mL | Refill | new baseline, no intake logged |
| otherwise | Disturbance | discard (condensation, drift, touch) |

## 4. Thermal drift

Load-cell span drift with temperature is not in the listing; treat it as *assumed* until measured.
Rules: (1) a drink is a step change ≥ 15 g within a lift-to-rest window ≤ 30 s; (2) slow drift
$|dm/dt| \le 1.0$ g/min is ignored; (3) while charging (VIN_DET HIGH) weighing is blocked and the
**pre-charge baseline is kept** through charging and a cool-down after unplugging (≥ 120 s; ends when the reading
is stable, max 20 min *assumed*, O43). The first valid reading after the cool-down is compared with the pre-charge
baseline, so a drink taken while the bottle was on the charger is still counted (O24/O28, 2026-10-19).

**Charger heat at 1 A (2026-11-03).** Assumptions: the TP4056 is a linear charger, so the power it dissipates is
$P = (V_{IN} - V_{BAT})\,I_{CHG}$; $V_{IN} = 5.0$ V (USB-C); $I_{CHG} = 1.0$ A (stock R_PROG 1.2 kΩ) in the
constant-current phase. For $V_{BAT}$ = 3.55 → 4.2 V this gives ≈1.45 → 0.8 W (`interfaces.md` §3), about twice
the 0.40–0.73 W of the former 500 mA setting (`tests/systems_calcs.py` §4). Charge time ≈ 1.3 h (≈0.8 h constant current for ≈80 % of the
1000 mAh, *assumed* split, plus ≈0.5 h constant voltage). The heat warms the base air, the load cell and its PLA
supports, so the cool-down must last until the zero is stable again. **TC-P01 measures this zero-recovery time**
on USB-C in the closed base, and the firmware cool-down is set from it.

**PLA creep (all printed parts PLA since 2026-10-26).** The load path runs through PLA (cradle bosses under the
M4 heads, Part 4 at the fixed end). Creep under the constant tumbler weight shows as a slow zero drift, which
rule (2) ignores and the tare absorbs. Assumption: creep within one ≤ 30 s event is negligible against the
±0.30 g thermal-drift bound in §5, so no new error term is added. PLA creep rate rises steeply toward its glass
transition (≈55–60 °C, *assumed* generic), so this assumption holds only while R20 holds (PLA ≤ 50 °C,
TC-P01, TC-M08). Check it in TC-P01: compare the zero 120 s after charging with the pre-charge zero.

## 5. Intake-volume error budget (one event = difference of two valid readings)

Bounds are half-widths; for RSS each is treated as a uniform distribution ($\sigma = a/\sqrt{3}$) and
independent between readings. All bounds are *assumed* until Stage 2.

| Contributor | Bound | Readings | Worst case | $\sigma$ |
|---|---|---|---|---|
| Load-cell non-linearity + hysteresis (≈0.05 % FS, typical class, not from listing) | ±0.50 g | 1 | ±0.50 g | 0.289 g |
| HX711 noise after averaging | ±0.20 g | 2 | ±0.40 g | 0.163 g |
| Tilt residual (compensated, ≤3°) | ±0.09 g | 1 | ±0.09 g | 0.053 g |
| Slosh residual at the post reading (after both gates) | ±0.80 g | 1 | ±0.80 g | 0.462 g |
| Thermal drift within one event (≤30 s) | ±0.30 g | 1 | ±0.30 g | 0.173 g |
| Parasitic forces (wires, skirt contact) — passive cradle, verified by TC-M01 | 0 | 1 | 0 | 0 |
| **Total** | | | **±2.09 mL** | **RSS 2σ ±1.19 mL** |

**Check against R5 = ±5.0 mL (decided 2026-10-17):** worst case ±2.09 mL uses 42 % of the allowance
(margin ×2.4); RSS 2σ ±1.19 mL uses 24 %. The requirement still holds if the slosh residual, the dominant and
least certain term, grows from the assumed ±0.80 g to ±3.71 g (×4.6) with everything else unchanged
(worst-case sum). This holds only while the cradle stays passive (TC-M01) and the load-cell variance gate works (TC-S02).

The ERM haptic motor was dropped (2026-10-17), so the former actuator-blanking window is gone. The remaining
on-board load is the LED ring (≤150 mA from VBAT); its effect on the HX711 reading is checked in TC-E01 rather
than blanked. `tests/systems_calcs.py` asserts worst case < R5.
