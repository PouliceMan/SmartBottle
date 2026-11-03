"""Hand calculations for the iris-grip variations study (SmartBottle, 2026-11-03).
Units: mm, N, MPa, rad unless stated. All material and friction values are assumed (see report §1)."""
import math

E_PLA = 3500.0        # MPa, assumed
MU_NBR = 0.6          # NBR on stainless, assumed
MU_PLA = 0.25         # PLA on stainless, assumed
R_MIN, R_MAX = 35.0, 37.0
F_PULL = 20.0         # N, pull-out target (T4)


def head(t):
    print(f"\n== {t} ==")


head("1. Friction-only grip: twist capacity (lid torque check)")
for N in (50, 100, 150):
    for mu in (MU_PLA, MU_NBR):
        T = mu * N * R_MIN / 1000
        print(f"N_total {N:3d} N, mu {mu:.2f}: twist capacity {T:.2f} N*m, pull-out {mu*N:5.1f} N")

head("2. Log-spiral cam: constant pressure angle over the whole range")
# r(theta) = r0 * exp(theta * tan(alpha)); pressure angle alpha is the same at every theta.
for alpha_deg, mu, name in [(13.75, MU_PLA, "PLA face (climbing-cam angle)"), (18.0, MU_NBR, "NBR face"),
                            (22.0, MU_NBR, "NBR face")]:
    a = math.radians(alpha_deg)
    margin = mu / math.tan(a)
    for r0, r1 in [(3.0, 6.5), (4.0, 7.5)]:
        dth = math.degrees(math.log(r1 / r0) / math.tan(a))
        print(f"alpha {alpha_deg:5.2f} deg ({name}): self-lock margin mu/tan(a) = {margin:.2f}; "
              f"cam radius {r0}->{r1}: rotation {dth:5.1f} deg")

head("3. Circular eccentric for comparison (pressure angle drifts)")
# eccentric disc radius rc, offset e from the pivot; pressure angle = asin(e*sin(phi)/rc) roughly
rc, e = 5.0, 2.0
for phi_deg in (30, 60, 90, 120):
    phi = math.radians(phi_deg)
    reach = e * math.cos(phi) + math.sqrt(rc**2 - (e * math.sin(phi))**2)
    pa = math.degrees(math.asin(e * math.sin(phi) / rc))
    print(f"eccentric phi {phi_deg:3d} deg: reach {reach:.2f} mm, pressure angle {pa:5.1f} deg")

head("4. Self-energising load on a jammed cam (pull-out)")
for F in (20, 100):
    for alpha_deg in (13.75, 18.0):
        n = 6
        Nc = F / n / math.tan(math.radians(alpha_deg))
        pin = math.hypot(Nc, F / n)
        print(f"pull {F:3d} N, alpha {alpha_deg:5.2f}: normal per cam {Nc:5.1f} N, pivot pin load {pin:5.1f} N; "
              f"bearing on a 2 mm x 6 mm PLA hub {pin/(2*6):4.1f} MPa")

head("5. Twist sprag (vertical pivots): grip from a hand twist")
for T_user in (0.5, 1.0):
    Ft = T_user * 1000 / R_MIN
    for alpha_deg in (18.0, 22.0):
        N = Ft / math.tan(math.radians(alpha_deg))
        print(f"twist {T_user} N*m -> tangential {Ft:4.1f} N; alpha {alpha_deg}: N_total {N:5.1f} N -> "
              f"pull-out (mu {MU_NBR}) {MU_NBR*N:5.1f} N")

head("6. Flexure pivot (monolithic iris), bending along the layers")
for t, l, th_deg in [(0.8, 8, 9), (0.6, 10, 9), (0.8, 12, 9), (0.6, 10, 12)]:
    th = math.radians(th_deg)
    s = E_PLA * t * th / (2 * l)
    k = E_PLA * (20 * t**3 / 12) / l          # N*mm/rad, flexure height 20 mm
    print(f"t {t} l {l} rot {th_deg} deg: sigma {s:5.1f} MPa, k {k:6.0f} N*mm/rad, "
          f"return moment {k*th:5.0f} N*mm")

head("7. Envelope for horizontal-axis cams")
for r_max_cam, boss in [(6.5, 1.5), (7.5, 1.5)]:
    pivot_R = R_MIN + r_max_cam          # closed on the smallest tumbler
    print(f"cam max reach {r_max_cam}: pivot at R{pivot_R:.1f}, boss to R{pivot_R+boss:.1f} "
          f"-> envelope D{2*(pivot_R+boss+1.6):.0f} with a 1.6 wall")
