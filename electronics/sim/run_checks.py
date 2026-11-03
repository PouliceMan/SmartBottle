"""SmartBottle power path + ring switch: numeric hand checks of the same pass criteria as the
ngspice netlists (power_path.cir, ring_switch.cir), for use while ngspice is not installed.

Circuit: electronics/schematics.md rev C §3.1 (power path) and §3.6 (ring switch).
Every parameter below is tagged datasheet / listing / assumed exactly as in models.lib and the docs.
Units: SI throughout (V, A, ohm, F, s, W).

Run:  python run_checks.py            (prints a PASS/FAIL/INFO table, exit code 0)
      python run_checks.py --strict   (exit code 1 if any FAIL)
Needs numpy + scipy (only for the switchover transient, section 6).
"""
from __future__ import annotations

import math
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

VT = 0.025852  # thermal voltage kT/q at 300 K [V]

# ---------------------------------------------------------------- parameters
P = dict(
    VB_LIST=(3.0, 3.4, 3.7, 4.2),  # cell OCV corners [V] (listing range 3.0-4.2; 3.4 = firmware cutoff)
    RINT=0.15,          # cell + PCM resistance [ohm], assumed (schematics.md §3.8: 0.1-0.2)
    VUSB_MIN=4.75, VUSB_MAX=5.5,  # USB Type-C vSafe5V window [V] (USB-IF Type-C spec; verify)
    RUSB=0.1,           # cable + connector [ohm], assumed
    VQI_MIN=4.75, VQI_NOM=5.0,    # Qi RX output [V]: listing "5 V 1 A"; -5 % corner assumed
    RQI=0.25,           # Qi RX output resistance [ohm], assumed
    IQI_MAX=1.0,        # Qi RX rating [A], listing
    ICHG=0.5,           # TP4056 charge current with R_PROG 2.4 kohm [A], design (1200 V / R_PROG, datasheet)
    TP_HEADROOM=0.10,   # TP4056 V(IN)-V(BAT) needed to charge [V], assumed
    RPD=1e3, RDIV_TOP=11e3, RDIV_BOT=20e3,  # schematics.md §3.1
    RSENSE_TOP=100e3, RSENSE_BOT=100e3,     # schematics.md §1 GPIO1
    VDD=3.3,            # ESP32-C3 supply from the LDO [V]
    VIH_FRAC=0.75,      # ESP32-C3 VIH = 0.75 VDD (datasheet per schematics.md, verify)
    VIL_FRAC=0.25,      # ESP32-C3 VIL = 0.25 VDD (datasheet class value, verify)
    VIO_MAX=3.6,        # ESP32-C3 IO limit VDD + 0.3 V (datasheet per schematics.md, verify table)
    ADC_MAX=2.5,        # ESP32-C3 ADC 11 dB usable range [V] (ESP-IDF docs per schematics.md)
    VDD_MIN=3.0,        # ESP32-C3 VDD minimum [V] (datasheet 3.0-3.6 V, verify)
    RDO=1.0,            # LDO dropout resistance [ohm] = 0.1 V / 0.1 A, assumed (schematics.md §3.2)
    IQ=2e-3,            # SuperMini overhead [A], assumed
    I_ESP_BASE=0.040,   # ESP32-C3 awake + HX711 + MPU-6050 [A], assumed (schematics.md §2.2 sum)
    I_ESP_PEAK=0.350,   # radio TX burst, total [A]: 335 mA Wi-Fi TX (datasheet, verify) used as a
                        # conservative bound for BLE (product uses BLE only)
    I_RING_CAP=0.150,   # firmware cap [A], design (schematics.md §2.3)
    I_RING_WHITE=24 * 0.060,  # full white [A], rule of thumb 60 mA/pixel (components_datasheets.md §5)
    I_RING_Q=24 * 1e-3,  # all pixels off [A], assumed upper end 1 mA/pixel
    WS_VDD_MIN=3.5,     # WS2812B VDD min [V], datasheet
    C_IN=10e-6,         # TP4056 module input capacitance [F], assumed (schematics.md §3.1)
    C_SYS=470e-6 + 0.1e-6 + 1e-6,  # SYS bank + SuperMini input [F], schematics.md §3.6 + assumed 1 uF
    ESR_SYS=0.1,        # 470 uF electrolytic ESR [ohm], assumed
    C_RING=10e-6 + 0.1e-6,  # ring-side capacitance [F], schematics.md §3.6
    R_WIRE=0.05,        # SYS -> ring wiring [ohm], assumed
    ESR_RING=0.005,     # 10 uF ceramic ESR [ohm], assumed
    R_PU=10e3, R_G3=1e3, R_G3D=10e3, R_GPIO=30.0,  # schematics.md §3.6; GPIO drive 30 ohm assumed
    CISS_Q2=600e-12 + 300e-12,  # Q2 Cgs + Cgd(max) [F], assumed (models.lib)
)

# Diode models (models.lib): typical = QSPICE-library 1N5819 core parameters; HI = conservative corner
DIODES = {
    "typ": dict(Is=3e-6, N=1.0, Rs=0.038),
    "hi": dict(Is=3e-6, N=1.0, Rs=0.225),
}
# Generic P-FET (models.lib PFET_CLASS): built to the selection rule, all assumed
PFET = dict(Vto=1.3, Kp=10.4, Rds=0.02, Is_bd=10e-12, N_bd=1.1, Rb=0.02)
# 2N7002 (models.lib): QSPICE-library Kp; threshold nominal 1.6 V, class max 2.5 V (assumed)
NFET = dict(Vto_nom=1.6, Vto_max=2.5, Kp=0.16, Rds=0.5)
# Proposed ring soft start (ring_switch.cir SOFT=1): design values, not yet in schematics.md
SOFT = dict(RPU=100e3, RG2=10e3, CGD=4.7e-9)

results: list[tuple[str, str, str]] = []


def report(status: str, tag: str, text: str) -> None:
    results.append((status, tag, text))


def check(ok: bool, tag: str, text: str) -> None:
    report("PASS" if ok else "FAIL", tag, text)


# ---------------------------------------------------------------- device functions
def vf(i: float, model: str = "typ") -> float:
    """Diode forward voltage at current i [A] (Shockley + series R)."""
    d = DIODES[model]
    if i <= 0:
        return 0.0
    return d["N"] * VT * math.log(i / d["Is"] + 1.0) + i * d["Rs"]


def id_diode(v: float, model: str = "typ") -> float:
    """Diode current at voltage v [V], solving Shockley + Rs."""
    d = DIODES[model]
    if v <= 0:
        return d["Is"] * (math.exp(max(v, -5.0) / (d["N"] * VT)) - 1.0)
    return brentq(lambda i: vf(i, model) - v, 0.0, max(10.0, v / d["Rs"] + 1))


def pfet_ron(vgs_mag: float) -> float:
    """Linear-region RDS(on) of the generic P-FET at |VGS| [ohm]; inf if below threshold."""
    vov = vgs_mag - PFET["Vto"]
    return math.inf if vov <= 0 else 1.0 / (PFET["Kp"] * vov) + PFET["Rds"]


def pfet_current(vd: float, vs: float, vg: float) -> float:
    """P-FET drain(BAT)->source(SYS) current incl. body diode [A] (positive = BAT -> SYS).
    Channel is symmetric: the higher of the two terminals acts as the source. Rd/Rs ignored (20 mohm)."""
    hi, lo = max(vd, vs), min(vd, vs)
    vov = (hi - vg) - PFET["Vto"]
    vds = hi - lo
    ich = 0.0
    if vov > 0:
        ich = PFET["Kp"] * (vov * vds - 0.5 * vds * vds) if vds < vov else 0.5 * PFET["Kp"] * vov * vov
    ich = ich if vd >= vs else -ich
    vbd = vd - vs  # body diode anode = drain (BAT), cathode = source (SYS)
    ibd = PFET["Is_bd"] * (math.exp(min(vbd, 1.2) / (PFET["N_bd"] * VT)) - 1.0)
    return ich + ibd


def tp4056(v_in: float, v_bat: float) -> float:
    """Behavioural TP4056 charge current IN+ -> BAT [A] (same expression as power_path.cir)."""
    f1 = 0.5 * (1 + math.tanh((v_in - v_bat - P["TP_HEADROOM"]) / 0.01))
    f2 = 0.5 * (1 + math.tanh((v_in - 3.9) / 0.02))
    f3 = 0.5 * (1 + math.tanh((4.2 - v_bat) / 0.005))
    return P["ICHG"] * f1 * f2 * f3


def ldo_out(v_sys: float, i_load: float) -> float:
    return max(0.0, min(P["VDD"], v_sys - P["RDO"] * i_load))


def div(v: float, top: float, bot: float) -> float:
    return v * bot / (top + bot)


# ---------------------------------------------------------------- 1. battery mode, steady state
def battery_steady() -> None:
    for vb in P["VB_LIST"]:
        for label, i_esp, i_ring in (
            ("base 40 mA, ring cap", P["I_ESP_BASE"], P["I_RING_CAP"]),
            ("TX burst 350 mA, ring cap", P["I_ESP_PEAK"], P["I_RING_CAP"]),
            ("TX burst, ring FULL WHITE (fault)", P["I_ESP_PEAK"], P["I_RING_WHITE"]),
        ):
            i_tot = i_esp + P["IQ"] + i_ring
            v_sys = vb
            for _ in range(20):  # fixed point: RDS(on) depends on |VGS| = V(SYS)
                v_sys = vb - i_tot * (P["RINT"] + pfet_ron(v_sys))
            v33 = ldo_out(v_sys, i_esp)
            txt = (f"VB={vb:.1f} V, {label}: SYS={v_sys:.3f} V, 3V3={v33:.3f} V, "
                   f"Q1 RDS(on)={pfet_ron(v_sys) * 1e3:.0f} mohm")
            if vb < 3.35:
                report("INFO", "P1", txt + " (below 3.4 V cutoff, not required)")
            elif "fault" in label:
                report("FAIL" if v33 < P["VDD_MIN"] else "INFO", "P1", txt + " - fault case")
            else:
                check(v33 >= P["VDD_MIN"], "P1", txt)
            if i_ring > 0 and "fault" not in label and vb >= 3.35:
                ring_v = v_sys - i_ring * (pfet_ron(v_sys) + P["R_WIRE"])
                if ring_v < P["WS_VDD_MIN"]:
                    report("INFO", "P1", f"   ring VDD {ring_v:.2f} V < 3.5 V: firmware must keep the ring off "
                                         f"(rule: ring off below SYS 3.5 V)")


# ---------------------------------------------------------------- 2. external power, steady state
def solve_inplus(v_src: float, r_src: float, diode: str | None, vb: float, i_sys: float, dmodel: str):
    """Solve IN+ for a Thevenin source (optionally through D1) feeding TP4056 + R_PD + divider + D2 load."""
    def resid(v_in: float) -> float:
        v_bat = vb + tp4056(v_in, vb) * P["RINT"]
        i_in = tp4056(v_in, v_bat) + v_in / P["RPD"] + v_in / (P["RDIV_TOP"] + P["RDIV_BOT"]) + i_sys
        v_drop = i_in * r_src + (vf(i_in, dmodel) if diode else 0.0)
        return v_src - v_drop - v_in
    v_in = brentq(resid, 0.5, v_src)
    v_bat = vb + tp4056(v_in, vb) * P["RINT"]
    i_chg = tp4056(v_in, v_bat)
    i_in = i_chg + v_in / P["RPD"] + v_in / (P["RDIV_TOP"] + P["RDIV_BOT"]) + i_sys
    return v_in, v_bat, i_chg, i_in


def external_steady() -> None:
    vih = P["VIH_FRAC"] * P["VDD"]
    for dmodel in ("typ", "hi"):
        for vb in (3.0, 3.7, 4.0, 4.2):
            for i_sys_lbl, i_sys in (("40 mA", P["I_ESP_BASE"] + P["IQ"]),
                                     ("350 mA burst", P["I_ESP_PEAK"] + P["IQ"])):
                # Qi minimum corner: lowest IN+ -> VIN_DET VIH margin, Q1 VGS, TP4056 headroom
                v_in, v_bat, i_chg, i_in = solve_inplus(P["VQI_MIN"], P["RQI"], "D1", vb, i_sys, dmodel)
                v_sys = v_in - vf(i_sys, dmodel)
                v20 = div(v_in, P["RDIV_TOP"], P["RDIV_BOT"])
                tag = f"Qi {P['VQI_MIN']} V, D={dmodel}, VB={vb}, load {i_sys_lbl}"
                check(v20 >= vih, "P3", f"{tag}: IN+={v_in:.3f} V, GPIO20={v20:.3f} V (VIH {vih:.3f}, "
                                        f"margin {v20 - vih:+.3f} V)")
                vgs = v_in - v_sys
                ibd = pfet_current(v_bat, v_sys, v_in)
                check(vgs > 0 and ibd > -100e-6, "P2/P5",
                      f"{tag}: Q1 VGS={vgs:+.3f} V (off), I(Q1)={ibd * 1e6:+.2f} uA (<0 = into BAT), "
                      f"SYS={v_sys:.3f} V")
                if v_sys < v_bat - 0.3:
                    report("INFO", "P2", f"{tag}: SYS {v_sys:.2f} V is {v_bat - v_sys:.2f} V below BAT -> "
                                         f"body diode near conduction, battery shares the load")
                if i_chg < 0.9 * P["ICHG"] and vb < 4.15:
                    report("INFO", "TP4056", f"{tag}: charge current only {i_chg * 1e3:.0f} mA (headroom "
                                             f"IN+-BAT {v_in - v_bat:.3f} V, assumed need 0.10 V)")
                if i_in > P["IQI_MAX"]:
                    report("FAIL", "Qi", f"{tag}: Qi current {i_in:.2f} A > 1 A rating")
    # USB maximum corner: highest IN+ -> GPIO20 abs max, GPIO1 max
    for vb in (3.0, 4.2):
        v_in, v_bat, i_chg, i_in = solve_inplus(P["VUSB_MAX"], P["RUSB"], None, vb, P["IQ"] + 0.005, "typ")
        v20 = div(v_in, P["RDIV_TOP"], P["RDIV_BOT"])
        check(v20 <= P["VIO_MAX"], "P3", f"USB {P['VUSB_MAX']} V, VB={vb}: IN+={v_in:.3f} V, GPIO20={v20:.3f} V "
                                         f"(limit {P['VIO_MAX']}, margin {P['VIO_MAX'] - v20:+.3f} V)")
        v_sys = v_in - vf(P["IQ"] + 0.005, "typ")
        v1 = div(v_sys, P["RSENSE_TOP"], P["RSENSE_BOT"])
        report("INFO" if v1 <= P["VIO_MAX"] else "FAIL", "P4",
               f"USB {P['VUSB_MAX']} V light load: SYS={v_sys:.3f} V, GPIO1={v1:.3f} V (> 2.5 V ADC range = "
               f"saturated reading, harmless; firmware ignores GPIO1 while VIN_DET HIGH)")
    v1b = div(4.2 + 0.0, P["RSENSE_TOP"], P["RSENSE_BOT"])
    check(v1b <= P["ADC_MAX"], "P4", f"battery mode max: SYS<=4.2 V -> GPIO1={v1b:.3f} V (ADC range {P['ADC_MAX']} V)")
    # VIN_DET window feasibility
    k = P["RDIV_BOT"] / (P["RDIV_TOP"] + P["RDIV_BOT"])
    report("INFO", "P3", f"divider ratio {k:.4f}; IN+ window for PASS: {vih / k:.3f} V ... {P['VIO_MAX'] / k:.3f} V")
    # Plug-in inrush into the SYS bank (USB, cell at 3.0 V): resistive upper bound
    r_loop = P["RUSB"] + 0.05 + DIODES["typ"]["Rs"] + P["ESR_SYS"]
    i_pk = (P["VUSB_MAX"] - 0.35 - 3.0) / r_loop
    report("INFO", "D2", f"USB plug-in inrush into 470 uF via D2 <= {i_pk:.1f} A for ~{r_loop * P['C_SYS'] * 1e6:.0f} us "
                         f"(resistive bound; 1N5819 IFSM not verified here - check the datasheet surge rating)")
    # Fault: ring full white while on external power -> D2 / Qi overload
    i_fault = P["I_RING_WHITE"] + P["I_ESP_PEAK"] + P["IQ"]
    report("FAIL" if i_fault > 1.0 else "PASS", "fault",
           f"ring full white on external power: D2 carries {i_fault:.2f} A (> 1 A 1N5819 rating), Qi would "
           f"need {i_fault + P['ICHG']:.2f} A (> 1 A). Firmware rule 'ring off while VIN_DET HIGH' is load-bearing")


# ---------------------------------------------------------------- 3. leakage on battery
def leakage() -> None:
    i_leak = DIODES["typ"]["Is"]  # reverse saturation at 25 C from the model (temperature raises it strongly)
    v_inp = i_leak * (1 / (1 / P["RPD"] + 1 / (P["RDIV_TOP"] + P["RDIV_BOT"])))
    report("INFO", "leak", f"D2 reverse leakage on battery ~{i_leak * 1e6:.0f} uA at 25 C (model Is) -> IN+ "
                           f"{v_inp * 1e3:.1f} mV, GPIO20 stays LOW; drain negligible vs 2-7 mA sleep floor")
    i_div = 4.2 / (P["RSENSE_TOP"] + P["RSENSE_BOT"])
    report("INFO", "leak", f"SYS divider {i_div * 1e6:.0f} uA at 4.2 V")


# ---------------------------------------------------------------- 4. ring switch
def ring_switch() -> None:
    v_g3 = 3.3 * P["R_G3D"] / (P["R_G3D"] + P["R_G3"] + P["R_GPIO"])
    for vto, lbl in ((NFET["Vto_nom"], "nominal"), (NFET["Vto_max"], "worst-case")):
        vov = v_g3 - vto
        i_sat = 0.5 * NFET["Kp"] * vov ** 2 if vov > 0 else 0.0
        i_need = 4.7 / P["R_PU"]
        check(i_sat > 5 * i_need, "R1",
              f"Q3 VGS={v_g3:.2f} V, Vth {lbl} {vto} V: can sink {i_sat * 1e3:.1f} mA vs {i_need * 1e3:.2f} mA "
              f"needed (pull-up at SYS 4.7 V)")
    for vb in (3.0, 3.4, 4.2):
        i_tot = P["I_ESP_BASE"] + P["IQ"] + P["I_RING_Q"] + P["I_RING_CAP"]
        v_sys = vb - i_tot * (P["RINT"] + pfet_ron(vb))
        vov3 = v_g3 - NFET["Vto_max"]
        r3 = 1 / (NFET["Kp"] * vov3) + NFET["Rds"]
        v_ds3 = (v_sys / P["R_PU"]) * r3
        vgs2 = -(v_sys - v_ds3)
        check(vgs2 <= -2.5, "R1", f"VB={vb}: SYS={v_sys:.3f} V -> Q2 VGS={vgs2:.3f} V (rule point -2.5 V), "
                                  f"RDS(on)={pfet_ron(-vgs2) * 1e3:.0f} mohm")
        drop = P["I_RING_CAP"] * pfet_ron(-vgs2)
        check(drop <= 0.05, "R4", f"VB={vb}: Q2 drop at 150 mA = {drop * 1e3:.1f} mV")
        p_white = P["I_RING_WHITE"] ** 2 * pfet_ron(-vgs2)
        report("INFO", "R4", f"VB={vb}: full-white fault: Q2 drop {P['I_RING_WHITE'] * pfet_ron(-vgs2) * 1e3:.0f} mV, "
                             f"dissipation {p_white:.2f} W (check SOT-23 PD rating)")
        # inrush, rev C (hard switch): charge sharing + resistive ESR spike bound (Q2 fully on at t=0+)
        v0 = vb
        dv = v0 * P["C_RING"] / (P["C_SYS"] + P["C_RING"])
        r_loop = pfet_ron(v0) + P["R_WIRE"] + P["ESR_SYS"] + P["ESR_RING"]
        i_pk = v0 / r_loop
        v_spike = i_pk * P["ESR_SYS"]
        e_q2 = 0.5 * P["C_RING"] * v0 ** 2
        check(dv + v_spike <= 0.2, "R2",
              f"VB={vb}, rev C hard switch: charge-sharing droop {dv * 1e3:.0f} mV + ESR spike <= {v_spike:.2f} V "
              f"(inrush <= {i_pk:.1f} A x 0.1 ohm ESR, ~{r_loop * P['C_RING'] * 1e6:.1f} us, no inductance), "
              f"energy in Q2 {e_q2 * 1e6:.0f} uJ")
        # proposed soft start: RPU 100k, RG2 10k, CGD 4.7 nF (Miller-limited dV/dt at the ring)
        vpl = PFET["Vto"] + 0.2  # |VGS| on the Miller plateau, assumed |Vth| + 0.2 V
        i_g = (v0 - vpl) / SOFT["RG2"] - vpl / SOFT["RPU"]
        dvdt = i_g / SOFT["CGD"]
        i_in = P["C_RING"] * dvdt + P["I_RING_Q"]
        r_par = 1 / (1 / P["ESR_SYS"] + 1 / (P["RINT"] + pfet_ron(v0)))
        droop_s = i_in * r_par
        vgs_s = -v0 * SOFT["RPU"] / (SOFT["RPU"] + SOFT["RG2"])
        check(droop_s <= 0.2 and vgs_s <= -2.5, "R1/R2",
              f"VB={vb}, soft start: dV/dt {dvdt / 1e3:.0f} V/ms, inrush {i_in * 1e3:.0f} mA, SYS droop "
              f"{droop_s * 1e3:.0f} mV, ramp {v0 / dvdt * 1e3:.2f} ms, Q2 VGS(on) {vgs_s:.2f} V")
    tau_off = P["R_PU"] * P["CISS_Q2"]
    t_off = tau_off * math.log(4.2 / 0.5)  # time for |VGS| to fall from 4.2 to 0.5 V
    check(t_off < 200e-6, "R3", f"turn-off: tau = 10 k x {P['CISS_Q2'] * 1e12:.0f} pF = {tau_off * 1e6:.1f} us, "
                                f"|VGS| < 0.5 V after {t_off * 1e6:.1f} us")


# ---------------------------------------------------------------- 5. switchover transient (unplug)
def switchover(vb: float, mode: str = "usb", r_pd: float = 1e3, d3: bool = False, dmodel: str = "typ",
               t_unplug: float = 10e-3, t_end: float = 60e-3):
    """Three-state ODE (V(IN+), V(SYS), V(Qi out)) of losing external power. Battery terminal solved
    algebraically. mode "usb": USB-C 5.5 V / 0.1 ohm straight on IN+, opened instantly (fast unplug).
    mode "qi": Qi RX 4.75 V / 0.25 ohm / 22 uF through D1, source ramps to 0 V in 1 ms (slow fade, as when
    the base is lifted off the pad). d3: optional Schottky across Q1 (anode BAT, cathode SYS).
    ESP load 40 mA + 310 mA burst for 1 ms every 10 ms; a burst starts exactly at t_unplug."""
    def i_esp(t: float) -> float:
        return P["I_ESP_PEAK"] if (t % 10e-3) < 1e-3 else P["I_ESP_BASE"]

    def q1d3(v_bat, v_sys, v_in):
        return pfet_current(v_bat, v_sys, v_in) + (id_diode(v_bat - v_sys, dmodel) if d3 else 0.0)

    def bat_node(v_in: float, v_sys: float) -> float:
        def kcl(v_bat):
            return (vb - v_bat) / P["RINT"] + tp4056(v_in, v_bat) - q1d3(v_bat, v_sys, v_in)
        return brentq(kcl, min(vb, v_sys) - 1.5, max(vb, v_sys) + 1.5)

    def v_ext(t: float) -> float:
        if mode == "usb":
            return P["VUSB_MAX"]
        return P["VQI_MIN"] * min(1.0, max(0.0, 1.0 - (t - t_unplug) / 1e-3))

    def rhs(t, y):
        v_in, v_sys, v_qi = y
        if mode == "usb":
            i_ext = (v_ext(t) - v_in) / P["RUSB"] if t < t_unplug else 0.0
            dvqi = 0.0
        else:
            i_d1 = id_diode(v_qi - v_in, dmodel)
            i_ext = i_d1
            dvqi = ((v_ext(t) - v_qi) / P["RQI"] - i_d1) / 22e-6
        v_bat = bat_node(v_in, v_sys)
        i_d2 = id_diode(v_in - v_sys, dmodel)
        i_in_out = tp4056(v_in, v_bat) + v_in / r_pd + v_in / (P["RDIV_TOP"] + P["RDIV_BOT"]) + i_d2
        i_load = i_esp(t) + P["IQ"] + v_sys / 200e3
        return [(i_ext - i_in_out) / P["C_IN"], (i_d2 + q1d3(v_bat, v_sys, v_in) - i_load) / P["C_SYS"], dvqi]

    v0 = P["VUSB_MAX"] if mode == "usb" else P["VQI_MIN"]
    y0 = [v0 - 0.3, v0 - 0.6, v0 - 0.1]
    t_eval = np.linspace(0, t_end, 6001)
    sol = solve_ivp(rhs, (0, t_end), y0, method="LSODA", t_eval=t_eval, max_step=20e-6, rtol=1e-6, atol=1e-8)
    if not sol.success:
        raise RuntimeError(sol.message)
    v_in, v_sys = sol.y[0], sol.y[1]
    i_l = np.array([i_esp(t) for t in sol.t])
    v33 = np.minimum(P["VDD"], v_sys - P["RDO"] * i_l)
    i_q1 = np.array([q1d3(bat_node(a, b), b, a) for a, b in zip(v_in, v_sys)])
    after = sol.t >= t_unplug
    below = after & (v33 < P["VDD_MIN"])
    t_below = below.sum() * (sol.t[1] - sol.t[0])
    on = after & (v_in - v_sys < -2.5)
    t_full = (sol.t[np.argmax(on)] - t_unplug) if np.any(on) else math.nan
    pre = (sol.t > 5e-3) & (sol.t < t_unplug)
    return dict(sys_min=v_sys[after].min(), v33_min=v33[after].min(), t_below=t_below, t_full_on=t_full,
                irev_min=i_q1[after].min(), irev_pre=i_q1[pre].min())


def switchover_checks() -> None:
    for mode in ("usb", "qi"):
        for vb in (3.4, 3.7, 4.2):
            r = switchover(vb, mode)
            txt = (f"{mode.upper()} loss, rev C, VB={vb}: SYS min {r['sys_min']:.3f} V, 3V3 min {r['v33_min']:.3f} V, "
                   f"3V3<3.0 V for {r['t_below'] * 1e3:.1f} ms, Q1 |VGS|>2.5 V after {r['t_full_on'] * 1e3:.1f} ms")
            check(r["v33_min"] >= P["VDD_MIN"], "P1", txt)
            check(r["irev_pre"] > -100e-6, "P2", f"{mode.upper()} VB={vb}: I(Q1) before power loss min "
                                                 f"{r['irev_pre'] * 1e6:+.2f} uA (<0 = into BAT)")
    for lbl, kw in (("D3 Schottky across Q1", dict(d3=True)), ("R_PD 470 ohm", dict(r_pd=470.0)),
                    ("D3 + R_PD 470 ohm", dict(d3=True, r_pd=470.0))):
        for vb in (3.4, 3.7):
            r = switchover(vb, "qi", **kw)
            report("INFO", "P1-mit", f"Qi loss, {lbl}, VB={vb}: SYS min {r['sys_min']:.3f} V, 3V3 min "
                                     f"{r['v33_min']:.3f} V, 3V3<3.0 V for {r['t_below'] * 1e3:.1f} ms, "
                                     f"I(Q1+D3) before loss {r['irev_pre'] * 1e6:+.2f} uA")


# ---------------------------------------------------------------- main
def main() -> int:
    battery_steady()
    external_steady()
    leakage()
    ring_switch()
    switchover_checks()
    w = max(len(t) for _, t, _ in results)
    for status, tag, text in results:
        print(f"{status:4s}  {tag:<{w}s}  {text}")
    n_fail = sum(1 for s, _, _ in results if s == "FAIL")
    n_pass = sum(1 for s, _, _ in results if s == "PASS")
    print(f"\nSUMMARY: {n_pass} PASS, {n_fail} FAIL, {len(results) - n_pass - n_fail} INFO")
    return 1 if ("--strict" in sys.argv and n_fail) else 0


if __name__ == "__main__":
    sys.exit(main())
