r"""
flex_iris_v5_model.py — parametric layout, kinematics and clash check for the flex-stick iris inside the Ø86 envelope.

Architecture (see flex_iris_v5_design.md):
  4 curved PLA sticks stand on a fixed guide plate. Each stick has 2 feet that pass down through straight slots in the plate
  and are screwed to a "bridge" under the plate. A Ø3 steel pin in the middle of each bridge runs in a spiral cam slot in the
  floor of the crown (a cup: floor = cam disc, wall = the Ø86 outer skin). Turning the crown pulls all bridges inward along
  their stick's mid-axis; the bridge pushes both feet, the tumbler stops the stick's middle, and the stick bends.
  The crown rests on a 120-tooth face gear on the cradle floor (gravity = locked). Lift the crown 1.5 mm to turn it.

Plan coordinates (x, y) = assembly (X, Z); heights are assembly Y (table = 0). Units mm, N, MPa.
Run:  C:\Python314\python.exe flex_iris_v5_model.py   (writes results.txt and layout SVGs next to this file)
"""
import math
from pathlib import Path
import numpy as np
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity

OUT = Path(__file__).resolve().parent
LOG = []


def log(s=""):
    print(s)
    LOG.append(s)


# ---------------------------------------------------------------- parameters
D_RANGE = (70.0, 74.0)
R_ENV = 43.0                 # Ø86 envelope (crown outer wall)
CROWN_IN = 41.4              # crown wall inner radius (wall 1.6)
N_ST = 4
MID = [0.0, 90.0, 180.0, 270.0]   # stick mid-axis angles; M4 heads sit at 90 deg under the cradle floor
H = 2.2                      # stick radial thickness
B = 28.0                     # stick height: must reach the tumbler grip zone (Ø70-73 at ~17-27 mm above its base)
H_PAD = (15.0, 27.0)         # contact pad band above the plate; the stick is relieved 0.5 mm elsewhere
BRIDGE_PLATE_CLR = 0.2       # vertical clearance bridge top / plate underside
FLARE_OUT, FLARE_IN = 1.3, 1.5   # stick base flare (lowest 4 mm): outward to R41.0 at the middle, inward 45 deg into the
                                 # tumbler's bottom edge radius (assumed >= 3 mm, measure)
MU_PTFE = 0.10               # PLA on PTFE tape / dry PTFE lube under the stick edge (assumed)
R_M0 = 37.5                  # stick-middle inner radius when open (Ø74 + 2 x 0.5)
LIFT = 1.2                   # foot-centre inner face is LIFT further out than the middle (stick flatter than tumbler)
FOOT_POLAR = 31.0            # foot centre, polar angle from the mid-axis (open); >~32 and the swept feet cross the 45 deg line
END_POLAR = 39.0             # stick end, polar angle (open)
FOOT_LEN = 6.0               # foot length along the stick
FOOT_IN = 2.0                # foot widens inward by this much below the stick (inside the plate slot)
R_STICK_TRIM = 41.0          # outer end corners trimmed to this radius (open) -> clearance to the crown wall
U_MAX = 4.2                  # bridge/stick travel along the mid-axis: Ø74 contact at 0.5, Ø70 at 2.5, + clamp + spare
THETA = 70.0                 # crown rotation for U_MAX (deg)
Z_TEETH = 120                # face gear: 3 deg per tooth
R_PLATE = 41.2               # guide plate outer radius
SLOT_CLR = 0.2               # foot-in-slot clearance
R_B_IN, R_B_OUT = 27.5, 37.0 # bridge band (open)
R_PIN0, PIN_D, SLOT_W = 31.5, 3.0, 3.3
R_POST, POST_D, POST_BOSS_D = 17.0, 5.0, 8.0
POST_ANG = [30.0, 150.0, 270.0]   # 3 posts: 4 windows of 70 deg + post width do not fit in 360 deg
R_HUB, R_CROWN_BORE = 8.0, 8.3
R_TEETH = (37.0, 41.4)
M4 = [(0.0, 20.0), (0.0, 35.0)]
CBORE_D = 7.9

E = 3500.0                   # PLA, along the extrusion lines (assumed)
MU_PLA_STEEL, MU_PP = 0.25, 0.25
SIG_SUST = 20.0              # sustained-stress limit for creep (assumed)

# vertical stack (assembly Y)
STACK = [
    ("cradle floor top (existing v4.2 lower cradle)", 42.0),
    ("cradle face teeth tips", 42.9),
    ("crown floor (locked, resting on the teeth): bottom/top", (43.0, 45.5)),
    ("crown lift for unlocking", 1.5),
    ("bridge pin tip (locked: 2.3 in slot; lifted: 2.5)", 43.2),
    ("bridges", (47.2, 49.8)),
    ("guide-plate bosses (crown up-stop when lifted)", 47.0),
    ("guide plate", (50.0, 52.5)),
    ("sticks = tumbler base plane", (52.5, 80.5)),
    ("contact pad (15-27 above the plate)", (67.5, 79.5)),
    ("crown rim", 81.0),
]

# ---------------------------------------------------------------- geometry helpers
def rmax(g):
    return max(math.hypot(*p) for p in np.asarray(g.boundary.coords if g.boundary.geom_type == 'LineString' else
               [c for ln in g.boundary.geoms for c in ln.coords]))


def rmin(g):
    return min(math.hypot(*p) for p in np.asarray(g.boundary.coords if g.boundary.geom_type == 'LineString' else
               [c for ln in g.boundary.geoms for c in ln.coords]))


def rot(v, deg):
    a = math.radians(deg)
    return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


def annulus(r0, r1, n=360):
    return Point(0, 0).buffer(r1, n // 4).difference(Point(0, 0).buffer(r0, n // 4))


def sector(r0, r1, a0, a1, n=80):
    a = np.radians(np.linspace(a0, a1, n))
    pts = [(r1 * math.cos(t), r1 * math.sin(t)) for t in a] + [(r0 * math.cos(t), r0 * math.sin(t)) for t in a[::-1]]
    return Polygon(pts)


def solve_stick_circle():
    """Inner face = circle of radius rho centred on the mid-axis at (R_M0 - rho, 0) (local frame, mid-axis = +x).
    Find rho so that the point at polar FOOT_POLAR has radius R_M0 + LIFT."""
    def foot_radius(rho):
        c = R_M0 - rho
        lo, hi = 0.0, math.pi / 2
        for _ in range(80):                       # alpha with polar angle FOOT_POLAR
            al = (lo + hi) / 2
            p = (c + rho * math.cos(al), rho * math.sin(al))
            if math.degrees(math.atan2(p[1], p[0])) < FOOT_POLAR:
                lo = al
            else:
                hi = al
        al = (lo + hi) / 2
        return math.hypot(c + rho * math.cos(al), rho * math.sin(al)), al
    lo, hi = R_M0, 400.0
    for _ in range(100):
        rho = (lo + hi) / 2
        r, _ = foot_radius(rho)
        if r < R_M0 + LIFT:
            lo = rho
        else:
            hi = rho
    r, al_f = foot_radius(rho)
    return rho, al_f


RHO, AL_FOOT = solve_stick_circle()


def alpha_at_polar(polar):
    c = R_M0 - RHO
    lo, hi = 0.0, math.pi / 2
    for _ in range(80):
        al = (lo + hi) / 2
        if math.degrees(math.atan2(RHO * math.sin(al), c + RHO * math.cos(al))) < polar:
            lo = al
        else:
            hi = al
    return (lo + hi) / 2


AL_END = alpha_at_polar(END_POLAR)
DAL_FOOT = (FOOT_LEN / 2) / (RHO + H / 2)


def band_local(r_in, r_out, a0, a1, n=60):
    """Region between circles of radius r_in, r_out about the stick centre (local frame), alpha a0..a1 (rad)."""
    c = R_M0 - RHO
    a = np.linspace(a0, a1, n)
    pts = [(c + r_out * math.cos(t), r_out * math.sin(t)) for t in a] + \
          [(c + r_in * math.cos(t), r_in * math.sin(t)) for t in a[::-1]]
    return Polygon(pts)


STICK_L = band_local(RHO, RHO + H, -AL_END, AL_END).intersection(Point(0, 0).buffer(R_STICK_TRIM, 180))
FOOT_L = unary_union([band_local(RHO - FOOT_IN, RHO + H, s * AL_FOOT - DAL_FOOT, s * AL_FOOT + DAL_FOOT)
                      for s in (-1, 1)])
# every part that moves along its own mid-axis must stay on its side of the 45 deg lines over the whole stroke:
# local y <= x - U_MAX - margin (and mirrored), else it meets the neighbouring stick's part
WEDGE_L = Polygon([(U_MAX + 0.6, 0), (80, 80 - U_MAX - 0.6), (80, -(80 - U_MAX - 0.6))])


def place(local, k, u):
    """Local frame (mid-axis = +x) -> world for stick k, translated inward by u along its mid-axis."""
    g = affinity.translate(local, xoff=-u)
    return affinity.rotate(g, MID[k], origin=(0, 0))


BRIDGE_L = unary_union([sector(R_B_IN, R_B_OUT, -(FOOT_POLAR + 5.5), FOOT_POLAR + 5.5),
                        FOOT_L.intersection(Point(0, 0).buffer(40.6, 90))]).buffer(0).intersection(WEDGE_L)

# ---------------------------------------------------------------- kinematics
def theta_of_u(u):
    return THETA * u / U_MAX


DU_DTH = U_MAX / math.radians(THETA)           # mm/rad
DU_TOOTH = DU_DTH * math.radians(360 / Z_TEETH)

# ---------------------------------------------------------------- stiffness (straight-beam bounds; FEA to refine)
L_SPAN = 2 * (R_M0 + LIFT + H / 2) * math.sin(math.radians(FOOT_POLAR))   # chord between foot centres
I_ST = B * H**3 / 12
K_ST = 48 * E * I_ST / L_SPAN**3
B_H, B_D = 2.6, R_B_OUT - R_B_IN
I_BR = B_H * B_D**3 / 12
K_BR = 48 * E * I_BR / L_SPAN**3
K_EFF = 1 / (1 / K_ST + 1 / K_BR)


def main():
    log("FLEX-STICK IRIS v5 — layout, kinematics and clash check (" + str(np.datetime64('today')) + ")")
    log(f"Stick inner circle rho {RHO:.2f} (centre {R_M0 - RHO:+.2f} on the mid-axis); foot polar {FOOT_POLAR} -> "
        f"alpha {math.degrees(AL_FOOT):.2f} deg; end alpha {math.degrees(AL_END):.2f} deg")
    log(f"Span between foot centres L = {L_SPAN:.1f}; k_stick {K_ST:.1f}, k_bridge {K_BR:.1f}, k_eff {K_EFF:.1f} N/mm "
        f"per stick, {N_ST*K_EFF:.0f} N/mm total")
    log(f"Crown: {THETA} deg for {U_MAX} mm -> du/dtheta {DU_DTH:.2f} mm/rad; {Z_TEETH} teeth -> {DU_TOOTH:.3f} mm "
        f"= {N_ST*K_EFF*DU_TOOTH:.0f} N of clamp per tooth")

    us = np.linspace(0, U_MAX, 43)
    fails = []

    # A. stick layer -------------------------------------------------------------------------------
    log("\n[A] Stick layer (Y 52.5-72.5)")
    min_ss, max_r = 1e9, 0
    for u in us:
        st = [place(STICK_L, k, u) for k in range(N_ST)]
        for k in range(N_ST):
            min_ss = min(min_ss, st[k].distance(st[(k + 1) % N_ST]))
            max_r = max(max_r, rmax(st[k]))
    log(f"  min gap between neighbouring stick ends over the stroke: {min_ss:.2f} mm (need > 0.5)")
    log(f"  max stick radius over the stroke: {max_r:.2f} (crown wall R{CROWN_IN}) -> clearance {CROWN_IN - max_r:.2f}")
    if min_ss < 0.5:
        fails.append("stick ends collide")
    if CROWN_IN - max_r < 0.15:
        fails.append("stick hits crown wall")

    # contact per tumbler size: rigid stick, inner face min radius
    log("  contact (rigid stick): u_c where the middle touches, and the smallest gap elsewhere at that moment")
    contact = {}
    for D in (70.0, 72.0, 74.0):
        R = D / 2
        u_c = R_M0 - R                       # middle moves straight along the mid-axis
        st = place(STICK_L, 0, u_c)
        al = np.linspace(-AL_END, AL_END, 201)
        c = R_M0 - RHO - u_c
        r = np.hypot(c + RHO * np.cos(al), RHO * np.sin(al))
        outer = np.abs(al) > 0.25 * AL_END
        contact[D] = u_c
        log(f"   Ø{D:.0f}: u_c {u_c:.2f}, crown {theta_of_u(u_c):5.1f} deg; min gap away from the middle {r[outer].min() - R:.3f}")

    # bending: gap profile after the clamp deflection (beam shape)
    log("  contact spreading: free gap ~ LIFT*(2e)^2, bent shape 1-w ~ 6e^2 near the middle (e = s/L), so the contact")
    log("  stays central while LIFT_radial > 1.5*delta_s (delta_s = stick bending only; the bridge moves the stick rigidly)")
    for P in (25.0, 30.0, 35.0):
        d_s = P / K_ST
        x = np.linspace(0, 0.5, 201)
        w = 3 * x - 4 * x**3                 # simply supported, centre load, normalised to 1 at mid
        e = 0.5 - x
        gap = LIFT * (2 * e)**2 - d_s * (1 - w)
        g = gap[e >= 0.05].min()
        log(f"   P {P:.0f} N/stick: delta_s {d_s:.2f}, sigma {6*E*H*d_s/L_SPAN**2:.1f} MPa, LIFT/delta_s "
            f"{LIFT/d_s:.2f}; min gap outside the central 10 % {g:+.3f} "
            f"({'central contact' if g >= 0 else 'contact spreads outward'})")
        if P == 30.0 and g < -0.05:
            fails.append("contact jumps to the stick ends at 30 N")

    # B. guide plate --------------------------------------------------------------------------------
    log("\n[B] Guide plate (Y 50.0-52.5): foot slots")
    slots = []
    for k in range(N_ST):
        sweep = unary_union([place(FOOT_L, k, u) for u in np.linspace(0, U_MAX, 22)])
        slots.append(sweep.convex_hull.buffer(SLOT_CLR, 16) if sweep.geom_type != "Polygon" else sweep.buffer(SLOT_CLR, 16))
    # each stick has two feet -> split
    slot_parts = []
    for k in range(N_ST):
        for s in (-1, 1):
            f = band_local(RHO - FOOT_IN, RHO + H, s * AL_FOOT - DAL_FOOT, s * AL_FOOT + DAL_FOOT)
            sw = unary_union([place(f, k, u) for u in np.linspace(0, U_MAX, 22)]).convex_hull.buffer(SLOT_CLR, 16)
            slot_parts.append(sw)
    dmin = min(slot_parts[i].distance(slot_parts[j]) for i in range(8) for j in range(i + 1, 8))
    bosses = [Point(R_POST * math.cos(math.radians(a)), R_POST * math.sin(math.radians(a))).buffer(POST_BOSS_D / 2, 32)
              for a in POST_ANG]
    dpost = min(s.distance(b) for s in slot_parts for b in bosses)
    rmax_slot = max(rmax(s) for s in slot_parts)
    log(f"  min web between slots {dmin:.2f} (need >= 1.2); slot to post boss {dpost:.2f}")
    log(f"  slots reach R{rmax_slot:.2f} vs plate edge R{R_PLATE}: "
        f"{'open notches at the edge' if rmax_slot > R_PLATE - 1.0 else 'closed slots'}")
    plate = Point(0, 0).buffer(R_PLATE, 90).difference(unary_union(slot_parts))
    for a in POST_ANG:
        plate = plate.difference(Point(R_POST * math.cos(math.radians(a)), R_POST * math.sin(math.radians(a))).buffer(POST_D / 2 + 0.1, 24))
    for D in D_RANGE:
        ring = annulus(D / 2 - 3, D / 2)
        log(f"  tumbler Ø{D:.0f} base ring (3 mm wide) supported on {100*plate.intersection(ring).area/ring.area:.0f} % solid plate")
    if dmin < 1.2:
        fails.append("slot webs too thin")

    # C. bridge layer -------------------------------------------------------------------------------
    log("\n[C] Bridge layer (Y 47.2-49.8)")
    bb, bw, bp, brin = 1e9, 1e9, 1e9, 1e9
    for u in us:
        br = [place(BRIDGE_L, k, u) for k in range(N_ST)]
        for k in range(N_ST):
            bb = min(bb, br[k].distance(br[(k + 1) % N_ST]))
            bw = min(bw, CROWN_IN - rmax(br[k]))
            bp = min(bp, min(br[k].distance(b) for b in bosses))
            brin = min(brin, rmin(br[k]))
    log(f"  min bridge-bridge gap {bb:.2f}; bridge to crown wall {bw:.2f}; bridge to post boss {bp:.2f}; "
        f"bridge min radius {brin:.2f}")
    if bb < 0.5 or bw < 0.3 or bp < 0.5:
        fails.append("bridge clash")

    # D. crown floor ---------------------------------------------------------------------------------
    log("\n[D] Crown floor (Y 43.0-45.5): 4 cam slots, 3 post windows, face-gear ring")
    cam = []
    for k in range(N_ST):
        pts = []
        for u in np.linspace(0, U_MAX, 60):
            r = R_PIN0 - u
            a = math.radians(MID[k] - theta_of_u(u))       # crown frame
            pts.append((r * math.cos(a), r * math.sin(a)))
        cam.append(LineString(pts).buffer(SLOT_W / 2, 16))
    win = []
    for a in POST_ANG:
        # in the crown frame the post sits at a - theta, theta 0..THETA
        pts = [(R_POST * math.cos(math.radians(a - t)), R_POST * math.sin(math.radians(a - t))) for t in np.linspace(0, THETA, 40)]
        win.append(LineString(pts).buffer(POST_D / 2 + 0.3, 16))
    dcam = min(cam[i].distance(cam[j]) for i in range(4) for j in range(i + 1, 4))
    dcw = min(c.distance(w) for c in cam for w in win)
    dww = min(win[i].distance(win[j]) for i in range(len(win)) for j in range(i + 1, len(win)))
    rcam_max = max(rmax(c) for c in cam)
    rwin_min = min(rmin(w) for w in win)
    log(f"  cam slot web {dcam:.2f}; cam to window {dcw:.2f}; window to window {dww:.2f}")
    log(f"  cam slots reach R{rcam_max:.2f} (teeth ring from R{R_TEETH[0]}); windows from R{rwin_min:.2f} "
        f"(crown bore R{R_CROWN_BORE}) -> inner ring {rwin_min - R_CROWN_BORE:.2f} wide")
    beta = math.degrees(math.atan(DU_DTH / (R_PIN0 - U_MAX)))
    log(f"  cam pressure angle beta {beta:.1f} deg at the inner end (self-locking if < atan(mu) = "
        f"{math.degrees(math.atan(MU_PP)):.1f})")
    if dcam < 1.5 or dcw < 1.5 or dww < 1.5:
        fails.append("crown floor webs too thin")
    # face gear vs the M4 counterbore under it
    m4 = [Point(*p).buffer(CBORE_D / 2, 24) for p in M4]
    gear = annulus(*R_TEETH)
    hit = gear.intersection(unary_union(m4)).area
    log(f"  face-gear ring overlaps the M4 counterbores by {hit:.1f} mm^2 -> interrupt the cradle teeth at 90 deg +-10 deg")

    # E. forces -----------------------------------------------------------------------------------------
    log("\n[E] Clamp, holding, torque (straight-beam stiffness; real curved, end-restrained sticks are stiffer)")
    for D in (70.0, 72.0, 74.0):
        u_c = contact[D]
        # tooth positions after contact
        teeth = np.arange(0, 61) * DU_TOOTH
        u_t = teeth[teeth > u_c]
        N1 = N_ST * K_EFF * (u_t[0] - u_c)
        Ns = [N_ST * K_EFF * (x - u_c) for x in u_t[:6]]
        sel = next(n for n in Ns if n >= 100.0)
        P = sel / N_ST
        d_s = P / K_ST
        T = sel * (R_PIN0 - u_c) / 1000 * math.tan(math.atan(DU_DTH / (R_PIN0 - u_c)) + math.atan(MU_PP))
        log(f"  Ø{D:.0f}: clamp per tooth after contact {', '.join(f'{n:.0f}' for n in Ns)} N; "
            f"first >= 100 N: {sel:.0f} N -> pull-out {MU_PLA_STEEL*sel:.0f} N, twist {MU_PLA_STEEL*sel*D/2000:.2f} N*m, "
            f"stick sigma {6*E*H*d_s/L_SPAN**2:.1f} MPa, crown torque ~{T:.2f} N*m (dry)")
    P = 30.0
    M_br = 2 * P * L_SPAN / 4
    log(f"  bridge bending at P {P:.0f} N/stick (straight-beam upper bound): {M_br/(B_H*B_D**2/6):.1f} MPa along the layers "
        f"(the curved bridge with slot-restrained feet acts partly as an arch, so lower)")
    # tilt: the tumbler pushes the stick outward at the pad height; the bridge holds the feet in x at the bridge level.
    # The stick tips about the outer edge of its bottom at the middle; the feet (further in, because the stick is an arc)
    # are held down by the bridge, which bears up against the plate underside.
    x_mid_out = R_M0 + H + FLARE_OUT
    x_foot = (R_M0 + LIFT + H / 2 - FOOT_IN / 2) * math.cos(math.radians(FOOT_POLAR))
    arm = x_mid_out - x_foot
    log(f"  tilt: pivot at the outer bottom edge (x {x_mid_out:.1f}), feet at x {x_foot:.1f} -> arm {arm:.1f} mm")
    for h_c, case in ((sum(H_PAD) / 2, "pad 15-27 (grip zone only)"), (12.0, "pad 4-20 (if the tumbler is cylindrical low down)")):
        M = P * (h_c + 1.3)                     # about the bridge level, 1.3 below the plate top... per stick
        V = M / arm                             # vertical couple force per stick (feet in tension, stick edge in compression)
        slop = math.degrees(BRIDGE_PLATE_CLR / arm)
        log(f"   {case}: centroid {h_c:.0f} -> M {M:.0f} N*mm/stick, couple {V:.0f} N/stick ({V/2:.0f} N per foot screw), "
            f"tilt slop {slop:.1f} deg = {math.radians(slop)*h_c:.2f} mm at the pad")
        for mu, lab in ((MU_PP, "dry PLA"), (MU_PTFE, "PTFE")):
            log(f"     extra sliding drag under the stick edge, {lab}: {mu*V:.0f} N/stick = {100*mu*V/P:.0f} % of the clamp "
                f"-> crown torque x{1+mu*V/P:.2f}")
        Z_foot = FOOT_LEN * (H + FOOT_IN)**2 / 6
        t_base = H + FLARE_OUT + FLARE_IN
        log(f"     foot root ({FOOT_LEN:.0f} x {H+FOOT_IN:.1f}) bending across the layers {V/2*(H+FOOT_IN)/2/Z_foot:.1f} MPa")
        for l_eff in (10.0, 20.0):
            log(f"     stick wall bending across the layers, moment spread over {l_eff:.0f} mm per half: plain wall {H} -> "
                f"{(M/2)/(l_eff*H**2/6):.0f} MPa; flared base {t_base:.1f} -> {(M/2)/(l_eff*t_base**2/6):.0f} MPa "
                f"(just above the 4 mm flare the moment is {100*(h_c-4)/(h_c+1.3):.0f} % of it: "
                f"{(M/2)*(h_c-4)/(h_c+1.3)/(l_eff*H**2/6):.0f} MPa in the plain wall)")
    log(f"  pin: {P*2:.0f} N on a Ø{PIN_D} pin over 2.3 mm of slot -> bearing {P*2/(PIN_D*2.3):.1f} MPa on PLA")

    log("\n[F] Vertical stack (assembly Y)")
    for name, v in STACK:
        log(f"  {name:55s} {v}")

    log("\nRESULT: " + ("ALL CHECKS PASS" if not fails else "FAIL: " + "; ".join(fails)))
    (OUT / "results.txt").write_text("\n".join(LOG), encoding="utf-8")
    draw(contact)


# ---------------------------------------------------------------- drawings
def svg_poly(g, fill, stroke, op=1.0, sw=0.15):
    out = []
    geoms = getattr(g, "geoms", [g])
    for p in geoms:
        if p.is_empty:
            continue
        d = "M" + " L".join(f"{x:.2f},{-y:.2f}" for x, y in p.exterior.coords) + " Z"
        for hole in p.interiors:
            d += " M" + " L".join(f"{x:.2f},{-y:.2f}" for x, y in hole.coords) + " Z"
        out.append(f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}" fill-rule="evenodd"/>')
    return "\n".join(out)


def panel(title, items, extra=""):
    body = "\n".join(svg_poly(*it) for it in items)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-46 -50 92 98" width="460" height="490" '
            f'font-family="sans-serif"><rect x="-46" y="-50" width="92" height="98" fill="white"/>'
            f'<text x="-44" y="-45.5" font-size="3">{title}</text>{body}{extra}</svg>')


def draw(contact):
    env = annulus(CROWN_IN, R_ENV)
    for name, u, D in (("open_D74", 0.0, 74.0), ("clamped_D74", contact[74.0] + 0.9, 74.0),
                       ("clamped_D70", contact[70.0] + 0.9, 70.0)):
        st = [place(STICK_L, k, u) for k in range(N_ST)]
        br = [place(BRIDGE_L, k, u) for k in range(N_ST)]
        tum = Point(0, 0).buffer(D / 2, 90)
        items = [(env, "#7F77DD", "#534AB7", 0.5), (tum, "#378ADD", "#185FA5", 0.15)]
        items += [(b, "#BA7517", "#854F0B", 0.35) for b in br]
        items += [(s, "#1D9E75", "#0F6E56", 0.9) for s in st]
        pins = "".join(f'<circle cx="{(R_PIN0-u)*math.cos(math.radians(a)):.2f}" cy="{-(R_PIN0-u)*math.sin(math.radians(a)):.2f}" '
                       f'r="{PIN_D/2}" fill="#444"/>' for a in MID)
        posts = "".join(f'<circle cx="{R_POST*math.cos(math.radians(a)):.2f}" cy="{-R_POST*math.sin(math.radians(a)):.2f}" '
                        f'r="{POST_D/2}" fill="#888"/>' for a in POST_ANG)
        (OUT / f"layout_{name}.svg").write_text(panel(
            f"{name}: u {u:.2f} mm, crown {theta_of_u(u):.0f} deg (sticks green, bridges amber, crown purple)",
            items, pins + posts), encoding="utf-8")
    # crown floor
    cam = []
    for k in range(N_ST):
        pts = [((R_PIN0 - u) * math.cos(math.radians(MID[k] - theta_of_u(u))),
                (R_PIN0 - u) * math.sin(math.radians(MID[k] - theta_of_u(u)))) for u in np.linspace(0, U_MAX, 60)]
        cam.append(LineString(pts).buffer(SLOT_W / 2, 16))
    win = [LineString([(R_POST * math.cos(math.radians(a - t)), R_POST * math.sin(math.radians(a - t)))
                       for t in np.linspace(0, THETA, 40)]).buffer(POST_D / 2 + 0.3, 16) for a in POST_ANG]
    floor = annulus(R_CROWN_BORE, R_ENV).difference(unary_union(cam + win))
    gear = annulus(*R_TEETH)
    (OUT / "layout_crown_floor.svg").write_text(panel(
        "crown floor: 4 spiral cam slots, 3 post windows, face-gear ring (hatched)",
        [(floor, "#7F77DD", "#534AB7", 0.45), (gear, "#534AB7", "#534AB7", 0.25)]), encoding="utf-8")
    # guide plate
    slot_parts = []
    for k in range(N_ST):
        for s in (-1, 1):
            f = band_local(RHO - FOOT_IN, RHO + H, s * AL_FOOT - DAL_FOOT, s * AL_FOOT + DAL_FOOT)
            slot_parts.append(unary_union([place(f, k, u) for u in np.linspace(0, U_MAX, 22)]).convex_hull.buffer(SLOT_CLR, 16))
    plate = Point(0, 0).buffer(R_PLATE, 90).difference(unary_union(slot_parts))
    for a in POST_ANG:
        plate = plate.difference(Point(R_POST * math.cos(math.radians(a)), R_POST * math.sin(math.radians(a))).buffer(POST_D / 2 + 0.1, 24))
    (OUT / "layout_guide_plate.svg").write_text(panel(
        "guide plate: 8 foot slots (stroke 0-4.2 mm), 3 post holes", [(plate, "#888780", "#5F5E5A", 0.5)]), encoding="utf-8")


if __name__ == "__main__":
    main()
