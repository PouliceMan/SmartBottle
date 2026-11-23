"""SmartBottle systems calculations (owner: systems-expert).

Reproduces the numbers quoted in docs/mathematical_models.md:
  1. Fundamental sloshing frequency and settling time of water in the tumbler.
  2. Tilt error on a single reading and on an intake difference.
  3. Intake-volume error budget (worst case and RSS), per docs/mathematical_models.md section 5.
  4. TP4056 dissipation and charge time at 0.5 A vs 1 A (section 4).
  5. Mean-current limits for the R18 runtime targets (1 day, 8 days).

Every input marked ASSUMED is not measured yet; Stage 2 bench tests replace them.
Run:  python tests/systems_calcs.py   (exits non-zero if a self-check fails)
"""
import math

G = 9.80665          # m/s^2, standard gravity
R5_ML = 5.0          # mL, intake-event accuracy requirement (decided 2026-10-17)
XI_11 = 1.8412       # first root of J1'(x) = 0 (fundamental antisymmetric sloshing mode)


def slosh_frequency(radius_m: float, depth_m: float) -> float:
    """Fundamental sloshing frequency [Hz] of an upright cylinder (linear potential-flow theory)."""
    k = XI_11 / radius_m
    omega = math.sqrt(G * k * math.tanh(k * depth_m))
    return omega / (2 * math.pi)


def settle_time(f_hz: float, zeta: float, fraction: float = 0.05) -> float:
    """Time [s] for an underdamped mode to decay to `fraction` of its initial amplitude."""
    return -math.log(fraction) / (zeta * 2 * math.pi * f_hz)


def main() -> None:
    print("1) Sloshing (inner radius ASSUMED 31-35 mm for Ø70-74 mm OD tumblers, depth 100 mm)")
    for r_mm in (31.0, 35.0):
        f = slosh_frequency(r_mm / 1000, 0.100)
        print(f"   R = {r_mm:.0f} mm: f11 = {f:.2f} Hz")
    f_ref = slosh_frequency(0.035, 0.100)
    assert 3.5 < f_ref < 3.7, f_ref
    for zeta in (0.01, 0.02, 0.05):   # ASSUMED damping range, to be measured in TC-S02
        print(f"   zeta = {zeta:.2f}: t(5 %) = {settle_time(f_ref, zeta):.1f} s")

    print("2) Tilt (cosine) error")
    m_gross = 750.0        # g: tumbler ~250 g (ASSUMED) + 500 g water
    d_m = 500.0            # g: largest possible intake difference
    th = math.radians(3.0)
    d_th = math.radians(0.2)   # ASSUMED IMU tilt uncertainty after calibration
    e_single = m_gross * (1 - math.cos(th))
    e_diff_uncomp = d_m * (1 - math.cos(th))
    e_diff_comp = d_m * math.tan(th) * d_th
    print(f"   single reading, uncompensated, 3 deg: {e_single:.2f} g")
    print(f"   intake difference, uncompensated, 3 deg: {e_diff_uncomp:.2f} g")
    print(f"   intake difference, 1/cos compensated, 3 deg +/-0.2 deg: {e_diff_comp:.3f} g")

    print("3) Intake error budget (one intake = difference of two rest readings), all bounds ASSUMED")
    # name: (half-width bound in g, number of independent readings it enters)
    budget = {
        "Load cell non-linearity + hysteresis": (0.50, 1),
        "HX711 noise after averaging (per reading)": (0.20, 2),
        "Tilt residual (compensated, <=3 deg)": (round(e_diff_comp, 3), 1),
        "Slosh residual after rest gate (post reading)": (0.80, 1),
        "Thermal drift within one event (<=30 s)": (0.30, 1),
        "Parasitic forces (wires/skirt contact)": (0.00, 1),
    }
    worst = 0.0
    var = 0.0
    for name, (a, n) in budget.items():
        w = a * n                       # worst case adds linearly
        v = n * (a / math.sqrt(3)) ** 2  # rectangular distribution, independent readings
        worst += w
        var += v
        print(f"   {name:<48s} +/-{w:5.2f} g   sigma = {math.sqrt(v):.3f} g")
    rss2 = 2 * math.sqrt(var)
    print(f"   Worst case: +/-{worst:.2f} g (= mL)    RSS (2 sigma): +/-{rss2:.2f} mL")
    assert worst < R5_ML and rss2 < worst
    slosh = budget["Slosh residual after rest gate (post reading)"][0]
    slosh_max = slosh + (R5_ML - worst)   # slosh bound that would use up all of R5, others unchanged
    print(f"   R5 = +/-{R5_ML:.1f} mL: worst case uses {100*worst/R5_ML:.0f} %, RSS uses {100*rss2/R5_ML:.0f} %")
    print(f"   Slosh bound may grow to +/-{slosh_max:.2f} g ({slosh_max/slosh:.1f}x) before R5 is violated")

    print("4) Charging at 1 A (TP4056 linear charger, V_IN = 5.0 V USB-C; mathematical_models.md section 4)")
    v_in = 5.0
    cap_mah = 1000.0
    for i_chg in (0.5, 1.0):
        p_hi = (v_in - 3.55) * i_chg   # start of constant current (V_BAT ~3.55 V, interfaces.md section 3)
        p_lo = (v_in - 4.20) * i_chg   # end of constant current
        t_h = 0.8 * cap_mah / (1000 * i_chg) + 0.5   # ASSUMED: 80 % in CC, ~0.5 h CV tail
        print(f"   I = {i_chg:.1f} A: P_TP4056 = {p_hi:.2f} -> {p_lo:.2f} W, full charge ~{t_h:.1f} h")
    p_peak_1a = (v_in - 3.55) * 1.0
    assert abs(p_peak_1a - 1.45) < 1e-9, p_peak_1a
    print("5) Runtime targets (R18, full nominal capacity ASSUMED usable)")
    for days in (1, 8):
        print(f"   {days} day(s): mean battery current <= {cap_mah / (24 * days):.1f} mA")
    assert round(cap_mah / 24, 1) == 41.7 and round(cap_mah / 192, 1) == 5.2
    print("All self-checks passed.")


if __name__ == "__main__":
    main()
