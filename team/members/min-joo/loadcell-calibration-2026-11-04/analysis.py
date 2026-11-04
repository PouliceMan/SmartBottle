"""Load cell (1 kg bar + HX711) calibration analysis.

Usage:  python analysis.py loadcell_raw_measurements.csv
Saves figures next to this script and prints a summary table.

Each column of the CSV is one trial recorded as:
  empty (before)  ->  bottle placed (plateau)  ->  empty (after)
Zero  = mean(before mean, after mean)
Net   = plateau mean - zero
Error = sqrt(plateau SD^2 + (|before - after| / 2)^2)
"""
import csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = sys.argv[1] if len(sys.argv) > 1 else "loadcell_raw_measurements.csv"
with open(path, newline="") as f:
    rows = list(csv.reader(f))[1:]          # skip header
# columns A..K = iPhone, 1000 mL, 900 mL, ..., 200 mL, 0 mL (bottle only)
cols = {c: [float(r[i]) for r in rows if i < len(r) and r[i] != ""]
        for i, c in enumerate("ABCDEFGHIJK")}

# (before, plateau, after) index ranges, inclusive; transition samples excluded
SEG = {
    "A": ((0, 5), (8, 10), (12, 17)),   # iPhone 16 Pro (saturated, excluded from fit)
    "B": ((0, 13), (16, 29), (31, 36)), "C": ((0, 3), (5, 15), (17, 20)),
    "D": ((0, 1), (3, 15), (16, 19)),   "E": ((0, 5), (7, 19), (22, 24)),
    "F": ((0, 2), (6, 17), (19, 21)),   "G": ((0, 3), (6, 16), (18, 19)),
    "H": ((0, 3), (5, 17), (19, 21)),   "I": ((0, 7), (9, 22), (24, 25)),
    "J": ((0, 3), (5, 18), (20, 21)),   "K": ((0, 2), (3, 20), (22, 25)),
}
VOL = {"B": 1000, "C": 900, "D": 800, "E": 700, "F": 600, "G": 500,
       "H": 400, "I": 300, "J": 200, "K": 0}
BOTTLE_G = 177.25
SPEC_CPG = 0.001 * 256 * 2**23 / 1000   # 1.0 mV/V, gain 128 -> ~2147 counts/g

seg = lambda c, r: np.array(cols[c][r[0]:r[1] + 1])
res = {}
for c, (b, p, a) in SEG.items():
    pre, pl, post = seg(c, b), seg(c, p), seg(c, a)
    zero = (pre.mean() + post.mean()) / 2
    dz = abs(pre.mean() - post.mean()) / 2
    res[c] = dict(pre=pre.mean(), post=post.mean(), zero=zero, dz=dz,
                  plat=pl.mean(), sd=pl.std(ddof=1), net=pl.mean() - zero,
                  err=np.hypot(pl.std(ddof=1), dz))

print(f"{'trial':>12} {'mass_g':>8} {'zero':>9} {'±':>6} {'plateau':>9} {'SD':>6} {'net':>9} {'err':>6}")
for c, r in res.items():
    lab = "iPhone" if c == "A" else f"{VOL[c]} mL"
    m = "" if c == "A" else f"{VOL[c] + BOTTLE_G:.2f}"
    print(f"{lab:>12} {m:>8} {r['zero']:9.0f} {r['dz']:6.0f} {r['plat']:9.0f} {r['sd']:6.0f} {r['net']:9.0f} {r['err']:6.0f}")

cs = [c for c in "BCDEFGHIJK"]
v = np.array([VOL[c] for c in cs], float)
m = v + BOTTLE_G
net = np.array([res[c]["net"] for c in cs])
err = np.array([res[c]["err"] for c in cs])
w = v > 0
k, b = np.polyfit(m[w], net[w], 1)
r2 = 1 - ((net[w] - (k * m[w] + b))**2).sum() / ((net[w] - net[w].mean())**2).sum()
print(f"\nWater-point fit: {k:.1f} counts/g, intercept {b:.0f}, R^2={r2:.4f}")
print(f"Spec expectation: {SPEC_CPG:.0f} counts/g")
print(f"Bottle only: observed net {net[~w][0]:.0f}, fit predicts {k*BOTTLE_G+b:.0f}")

# ---- Figure 1: zero-corrected response vs mass, vs spec ----
C, O, G, S = "#2a6fbb", "#d9711c", "#8a8f98", "#2e9e6a"
fig, ax = plt.subplots(1, 2, figsize=(14, 5.8), dpi=85)
a = ax[0]
xx = np.linspace(0, 1250, 50)
a.fill_between(xx, 0.9*SPEC_CPG*xx/1e6, 1.1*SPEC_CPG*xx/1e6, color=S, alpha=.12, lw=0)
a.plot(xx, SPEC_CPG*xx/1e6, color=S, lw=1.5,
       label=f"Expected from spec: 1.0±0.1 mV/V, gain 128\n(≈{SPEC_CPG:.0f} counts/g, through zero)")
xs = np.linspace(150, 1250, 50)
a.plot(xs, (k*xs + b)/1e6, "--", color=G, lw=1.5,
       label=f"Linear fit, water points 200–1000 mL\n({k:.0f} counts/g, R²={r2:.3f})")
a.axhline(0, color="#bbb", lw=.8)
a.axvline(1000, color="#c0392b", lw=1, ls=":")
a.text(1005, 2.45, "1 kg rated load", fontsize=8, color="#c0392b", rotation=90, va="top")
a.errorbar(m[w], net[w]/1e6, yerr=err[w]/1e6, fmt="o", color=C, ms=7, capsize=4,
           label="Bottle + eyeballed water (net ± error)")
a.errorbar(m[~w], net[~w]/1e6, yerr=err[~w]/1e6, fmt="s", color=O, ms=8, capsize=4,
           label=f"Bottle only, {BOTTLE_G} g (exact mass)")
for vi, mi, ni in zip(v, m, net):
    a.annotate(f"{int(vi)} mL", (mi, ni/1e6), textcoords="offset points", xytext=(-7, 7),
               ha="right", fontsize=8, color="#444")
a.set_xlabel(f"Total mass (g) = {BOTTLE_G} g bottle + water (nominal, 1 mL ≈ 1 g)")
a.set_ylabel("Net reading = plateau − zero  (×10^6 counts)")
a.set_title("Zero-corrected reading vs. mass", loc="left")
a.legend(frameon=False, fontsize=8.5, loc="upper left"); a.grid(alpha=.25)
bx = ax[1]
iv = (net[w] - b)/k - BOTTLE_G
bx.plot([150, 1050], [150, 1050], color=G, lw=1, label="Implied = nominal")
bx.errorbar(v[w], iv, yerr=err[w]/k, fmt="o", color=C, ms=7, capsize=4)
for vi, ii in zip(v[w], iv):
    bx.annotate(f"{ii-vi:+.0f} mL", (vi, ii), textcoords="offset points", xytext=(8, -12),
                fontsize=8.5, color="#444")
bx.set_xlabel("Eyeballed (nominal) water volume (mL)")
bx.set_ylabel("Water volume implied by the fit (mL)")
bx.set_title("If the scale were linear, how much water was really added?", loc="left", fontsize=11)
bx.grid(alpha=.25); bx.legend(frameon=False, fontsize=9)
for a_ in ax: a_.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("calibration_vs_spec.png")

# ---- Figure 2: raw time series with zero / plateau windows ----
fig, axs = plt.subplots(2, 5, figsize=(16, 6.2), dpi=85)
for a_, c in zip(axs.flat, cs):
    d = np.array(cols[c])/1e6; x = np.arange(len(d)) + 2
    a_.plot(x, d, ".-", color=G, ms=4, lw=.8)
    pre, pl, post = SEG[c]
    for r in (pre, post): a_.axvspan(r[0]+1.5, r[1]+2.5, color="#999", alpha=.18)
    a_.axvspan(pl[0]+1.5, pl[1]+2.5, color=C, alpha=.2)
    a_.axhline(res[c]["zero"]/1e6, color=O, lw=1, ls="--")
    a_.set_title(f"{VOL[c]} mL   net = {res[c]['net']/1e3:,.0f}k", fontsize=9.5, loc="left")
    a_.grid(alpha=.2); a_.set_xlabel("Excel row", fontsize=8)
    a_.spines[["top", "right"]].set_visible(False)
axs[0, 0].set_ylabel("Raw (×10^6)"); axs[1, 0].set_ylabel("Raw (×10^6)")
fig.suptitle("Gray = before/after (zero), blue = loaded plateau, orange dashed = zero (mean of before & after)",
             x=.01, ha="left")
fig.tight_layout(); fig.savefig("timeseries_zero_plateau.png")
print("Figures saved")
