import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

BASE_DIR = Path(r"c:\Users\poulv\OneDrive - Danmarks Tekniske Universitet\0DTU-Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
OUT_DIR = BASE_DIR / "presentation" / "cad_infographics"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["font.family"] = "sans-serif"

def create_hardware_stack_diagram():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=200, facecolor="#0B0E14")
    ax.set_facecolor("#0B0E14")
    ax.set_xlim(-100, 100)
    ax.set_ylim(-40, 75)
    ax.axis("off")

    # Header
    ax.text(-90, 68, "SmartBottle Modular Hardware & Fabrication Stack", fontsize=24, fontweight="bold", color="#FFFFFF")
    ax.text(-90, 61, "5-Layer Mechanical Breakdown — Ready for FDM 3D Printing in PETG (SKKU Makerspace)", fontsize=14, color="#7E8B9B")
    ax.plot([-90, 90], [56, 56], color="#00D2FF", lw=2, alpha=0.8)

    layers = [
        {
            "name": "PART 1B: CLAMP COLLAR",
            "spec": "Ø86.0 mm × 24.0 mm | Material: PETG (Dark Grey)",
            "desc": "18x ergonomic tactile flutes, internal 4.0 mm buttress threads, 15° compression cone.",
            "color": "#384252",
            "border": "#718096",
            "y": 42,
            "h": 9.5,
            "w": 56,
        },
        {
            "name": "PART 1: FLOATING CRADLE",
            "spec": "Ø86.0 mm × 42.0 mm | Material: PETG (White)",
            "desc": "6 monolithic flexible collet fingers, 100% passive weighing platform, dual weep holes.",
            "color": "#E2E8F0",
            "border": "#CBD5E0",
            "y": 28,
            "h": 10.5,
            "w": 54,
        },
        {
            "name": "COTS: 1.0 KG CANTILEVER LOAD CELL",
            "spec": "47.0 × 12.0 × 6.0 mm | Material: 6061-T6 Aluminum",
            "desc": "Parallel binocular beam with 4-element strain gauge Wheatstone bridge (3.3 μV/g).",
            "color": "#A0AEC0",
            "border": "#E2E8F0",
            "y": 14,
            "h": 9.5,
            "w": 36,
        },
        {
            "name": "PART 4: MID-CHASSIS ENCLOSURE",
            "spec": "Ø86.0 mm × 26.0 mm | Material: PETG (Charcoal)",
            "desc": "Houses ESP32-C3 SuperMini, MPU-6050, ERM motor, and calibrated 0.35 mm overload stop.",
            "color": "#1F2633",
            "border": "#4A5568",
            "y": 0,
            "h": 10.5,
            "w": 56,
        },
        {
            "name": "PART 2: DIFFUSER RING & LEDS",
            "spec": "Ø85.8 mm × 3.0 mm | Material: Frosted Optical PMMA",
            "desc": "Total Internal Reflection (TIR) light guide directing 24x WS2812B LEDs downward onto desk.",
            "color": "#00E5FF",
            "border": "#00B4D8",
            "y": -14,
            "h": 9.5,
            "w": 56,
        },
        {
            "name": "PART 5: BASEPLATE & QI TRAY",
            "spec": "Ø86.0 mm × 10.0 mm | Material: PETG (Obsidian)",
            "desc": "1000 mAh LiPo bay, TP4056 charger, and 1.2 mm membrane for 5W Qi wireless charging.",
            "color": "#141821",
            "border": "#2D3748",
            "y": -28,
            "h": 9.5,
            "w": 56,
        },
    ]

    for lyr in layers:
        bx = -75 + (56 - lyr["w"]) / 2
        p = FancyBboxPatch((bx, lyr["y"]), lyr["w"], lyr["h"], boxstyle="round,pad=0,rounding_size=2",
                           facecolor=lyr["color"], edgecolor=lyr["border"], lw=1.5)
        ax.add_patch(p)
        ax.plot([-47, -47], [lyr["y"] - 4, lyr["y"]], color="#4A5568", lw=1.2, linestyle=":")

    # Alignment center arrow
    ax.annotate("", xy=(-47, 53), xytext=(-47, -33), arrowprops=dict(arrowstyle="<->", color="#00D2FF", lw=1.5))
    ax.text(-47, 54.5, "CENTRAL ALIGNMENT AXIS (Ø86 mm)", fontsize=9, fontweight="bold", color="#00D2FF", ha="center")

    # Right side: Detail Cards
    card_x = -10
    card_w = 100
    for i, lyr in enumerate(layers):
        cy = lyr["y"]
        ch = lyr["h"]
        card = FancyBboxPatch((card_x, cy), card_w, ch, boxstyle="round,pad=0,rounding_size=2",
                              facecolor="#181D28", edgecolor="#2D3748", lw=1)
        ax.add_patch(card)
        
        # Color indicator stripe
        ax.plot([card_x, card_x], [cy, cy + ch], color=lyr["border"], lw=4)
        
        # Text with proportional positions
        ax.text(card_x + 4, cy + ch * 0.70, lyr["name"], fontsize=11, fontweight="bold", color="#FFFFFF")
        ax.text(card_x + 4, cy + ch * 0.42, lyr["spec"], fontsize=9.5, fontweight="bold", color="#00E5FF" if "DIFFUSER" in lyr["name"] else "#A0AEC0")
        ax.text(card_x + 4, cy + ch * 0.15, lyr["desc"], fontsize=8.5, color="#718096")

    # Bottom Verification Badge
    ax.text(0, -36, "Design for Additive Manufacturing (DFM) Verified: 0.20 mm Layers | 35% Gyroid Infill | Embedded Brass Inserts",
            fontsize=10, color="#48BB78", fontweight="bold", ha="center")

    out_file = OUT_DIR / "Slide_3_Modular_Hardware_Stack.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor="#0B0E14", dpi=200)
    plt.close(fig)
    print(f"[+] Saved updated: {out_file}")

create_hardware_stack_diagram()
