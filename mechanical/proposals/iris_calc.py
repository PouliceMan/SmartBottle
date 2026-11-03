"""Hand calculations for the adaptive-grip study (SmartBottle). Units: mm, N, MPa, rad."""
import math

E_PLA = 3500.0          # MPa, assumed generic printed PLA (same as v4_design_review §13.1)
D_MIN, D_MAX = 70.0, 74.0
F_PULL = 20.0           # N, T4 pull-out target

print("== 1. Radial stroke ==")
clear_open = 1.0        # radial insertion clearance at D_MAX
preload_over = 0.5      # radial overtravel past D_MIN contact for preload/compliance
r_open = D_MAX / 2 + clear_open
r_closed = D_MIN / 2 - preload_over
stroke = r_open - r_closed
print(f"contact radius open {r_open:.2f}, closed {r_closed:.2f}, stroke {stroke:.2f}")

print("\n== 2. Required normal force ==")
for mu, name in [(0.20, "PLA on steel low"), (0.30, "PLA on steel high"), (0.6, "NBR on steel (assumed)")]:
    print(f"mu {mu:.2f} {name:24s}: N_total >= {F_PULL/mu:6.1f} N  (x1.5 SF: {1.5*F_PULL/mu:6.1f} N)")

print("\n== 3. Ramp crown: rotation, self-locking, torque ==")
r_cam = 41.0            # radius of the crown ramp surface
for beta_deg in (6, 8, 10, 12):
    beta = math.radians(beta_deg)
    s = stroke / math.tan(beta)          # tangential travel along the ramp
    theta = math.degrees(s / r_cam)
    print(f"beta {beta_deg:2d} deg: crown rotation {theta:5.1f} deg")
for mu_pp in (0.20, 0.30):
    phi = math.degrees(math.atan(mu_pp))
    print(f"PLA-PLA mu {mu_pp}: friction angle {phi:.1f} deg -> ramp self-locks if beta < {phi:.1f} deg")
beta = math.radians(8)
for N_total in (40, 75, 150):
    for mu_pp in (0.20, 0.30):
        phi = math.atan(mu_pp)
        T = N_total * r_cam * math.tan(beta + phi) / 1000  # N*m
        print(f"N_total {N_total:3d} N, mu_pp {mu_pp}: crown torque ~ {T:4.2f} N*m")

print("\n== 4. Face-spline push lock resolution ==")
for z in (36, 48, 72):
    dth = 2 * math.pi / z
    dr = r_cam * dth * math.tan(math.radians(8))
    pitch = 2 * math.pi * 42.0 / z
    print(f"z {z:2d}: step {360/z:4.1f} deg -> radial step {dr:.2f} mm, tooth pitch at R42 {pitch:.2f} mm")

print("\n== 5. Bowed PLA stick as a spring (pinned-pinned, centre load) ==")
# P = 48 E I d / L^3 ; sigma = 6 E h d / L^2
L = 22.0
for b, h, d in [(6, 1.0, 0.5), (6, 1.0, 0.8), (8, 1.2, 0.5), (8, 0.8, 0.8)]:
    I = b * h**3 / 12
    P = 48 * E_PLA * I * d / L**3
    s = 6 * E_PLA * h * d / L**2
    print(f"b {b} h {h} d {d}: P = {P:5.2f} N/stick, sigma = {s:5.1f} MPa, 8 sticks = {8*P:5.1f} N")
# steel rods for comparison
for dia, P in [(2.0, 15.0), (1.0, 15.0)]:
    I = math.pi * dia**4 / 64
    d = P * L**3 / (48 * 200000 * I)
    s = (P * L / 4) * (dia / 2) / I
    print(f"steel rod d{dia}: P {P} N -> deflection {d:.3f} mm, sigma {s:.0f} MPa")

print("\n== 6. Floor-rooted cantilever fingers (why not) ==")
for t in (1.2, 1.8):
    s = 3 * E_PLA * t * stroke / (2 * 25.0**2)
    print(f"t {t}, L 25, tip travel {stroke:.1f}: root stress {s:.0f} MPa")

print("\n== 7. Sprag / cam-cleat self-locking ==")
for mu in (0.25, 0.6):
    a = math.degrees(math.atan(mu))
    print(f"mu {mu}: strut/cam pressure angle must be < {a:.1f} deg (from radial) to jam on pull-out")

print("\n== 8. Cord (Boa-type) contracting band ==")
N_total = 150.0
T_cord = N_total / (2 * math.pi)
r_spool = 6.0
dL = 2 * math.pi * stroke
print(f"N_total {N_total} N -> cord tension {T_cord:.1f} N, spool torque {T_cord*r_spool/1000:.3f} N*m, "
      f"cord take-up {dL:.1f} mm = {dL/(2*math.pi*r_spool):.2f} rev of R{r_spool} spool")
for mu_c in (0.10, 0.20):
    print(f"capstan loss mu {mu_c}: one end pulled e^(mu*2pi) = {math.exp(mu_c*2*math.pi):.2f}, "
          f"both ends e^(mu*pi) = {math.exp(mu_c*math.pi):.2f}")

print("\n== 9. Radial space at D 74, open, inside the 86 envelope ==")
stack = {"insert clearance": 1.0, "stick (radial)": 3.0, "stick/ramp clearance": 0.3, "crown wall": 1.6}
r = D_MAX / 2
for k, v in stack.items():
    r += v
    print(f"{k:22s} +{v:.1f} -> R{r:.1f}")
print(f"envelope R43.0 -> margin {43.0 - r:.1f} mm")
