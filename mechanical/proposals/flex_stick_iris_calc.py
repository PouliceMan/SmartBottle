"""Flex-stick iris (long curved PLA sticks, lap-jointed ends, crown drives the joints) — hand calculations.
Units: mm, N, MPa. Straight-beam formulas for a simply supported span with a centre load (Roark/Shigley tables):
k = 48EI/L^3, sigma = 6*E*h*delta/L^2. Curved spans are stiffer than this; FEA (ANSYS) should confirm."""
import math

E = 3500.0            # MPa, printed PLA along the extrusion lines, assumed
MU_PLA, MU_NBR, MU_PP = 0.25, 0.6, 0.25   # stick-tumbler PLA, NBR; crown-on-stick PLA-PLA (all assumed)
R_MIN, R_MAX = 35.0, 37.0


def head(t):
    print(f"\n== {t} ==")


head("1. Lever vs translation: why the stick ends must both be driven")
for L in (40, 60, 80):
    mid_travel = 4.0
    print(f"pivot at one end, L {L}: mid travel {mid_travel} needs tip travel {2*mid_travel} "
          f"-> tip reaches the tumbler first unless it starts {2*mid_travel - mid_travel:.0f} mm further out")

head("2. Virtual work: diameter reduction per crown degree costs torque (ideal, no friction)")
for dr_per_deg in (0.05, 0.1, 0.2):
    for N in (70, 140):
        T = N * dr_per_deg * 180 / math.pi / 1000
        print(f"dr/dtheta {dr_per_deg} mm/deg, N_total {N} N -> T_ideal {T:.2f} N*m")

head("3. Stick sizing: span L, thickness h, height b, mid deflection delta")
print("sigma limit 20 MPa sustained (creep), 30 MPa short-term (assumed)")
for n, b in [(3, 24), (4, 24), (6, 24)]:
    L = 2 * math.pi * 40.0 / n * 0.95           # span between crown drive points at R40, 5 % for the laps
    for h in (2.4, 2.8, 3.2):
        I = b * h**3 / 12
        k = 48 * E * I / L**3
        d20 = 20 * L**2 / (6 * E * h)
        for d in (1.0,):
            P = k * d
            s = 6 * E * h * d / L**2
            N = n * P
            print(f"n {n} L {L:4.1f} h {h}: k {k:5.1f} N/mm, delta(20MPa) {d20:4.2f} | delta {d}: P {P:5.1f} N, "
                  f"sigma {s:4.1f} MPa, N_total {N:5.1f} N, pull-out PLA {MU_PLA*N:4.1f} / NBR {MU_NBR*N:5.1f} N, "
                  f"twist PLA {MU_PLA*N*R_MIN/1000:.2f} N*m")

head("4. Chosen: n 4, b 24, h 2.8 — crown ramp and gear lock")
n, b, h = 4, 24, 2.8
L = 2 * math.pi * 40.0 / n * 0.95
k = 48 * E * (b * h**3 / 12) / L**3
r_drive = 42.0
travel = (38.0 - (R_MIN - 1.0))     # mid open R38 -> R34 (Ø70 + 1 mm bend)
for beta_deg in (6, 8, 10):
    beta = math.radians(beta_deg)
    rot = math.degrees(travel / (r_drive * math.tan(beta)))
    for z in (60, 72):
        step = r_drive * math.radians(360 / z) * math.tan(beta)
        print(f"beta {beta_deg}: crown rotation {rot:4.1f} deg; z {z}: radial step/tooth {step:.2f} mm "
              f"= {step*k*n:4.0f} N of clamp per tooth")
N = n * k * 1.0
for beta_deg in (6, 8, 10):
    for mu_pp, label in [(MU_PP, "dry PLA"), (0.15, "PTFE dry lube")]:
        T = N * r_drive / 1000 * math.tan(math.radians(beta_deg) + math.atan(mu_pp))
        print(f"N_total {N:.0f} N, beta {beta_deg}, {label}: crown torque {T:.2f} N*m, "
              f"self-locking {'yes' if beta_deg < math.degrees(math.atan(mu_pp)) else 'no'}")

head("5. Fully compliant ring (flexures take the circumference change)?")
for dr in (4.5, 1.0):
    dC = 2 * math.pi * dr
    per_joint = dC / n
    for l, t, folds in [(8, 0.6, 2), (15, 0.6, 4)]:
        d_beam = per_joint / (2 * folds)
        s = 3 * E * t * d_beam / l**2         # fixed-guided beam
        print(f"radial {dr}: circumference -{dC:4.1f}, {per_joint:4.2f}/joint; accordion {folds} folds l {l} t {t}: "
              f"sigma {s:5.0f} MPa, radial depth ~{l} mm")

head("6. Radial stack at the drive points (Ø74 open)")
stack = [("tumbler R", 37.0), ("open clearance at mid", 1.0), ("end lift (stick flatter than tumbler)", 1.2),
         ("stick h", 2.8), ("crown ramp/pin clearance", 0.3), ("crown wall", 1.6)]
r = 0.0
for name, v in stack:
    r += v
    print(f"{name:38s} -> R{r:.1f}")
print(f"envelope D{2*r:.1f}")
