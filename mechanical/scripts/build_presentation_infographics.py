import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Polygon, Arc, Wedge
import numpy as np
from pathlib import Path

BASE_DIR = Path(r"c:\Users\poulv\OneDrive - Danmarks Tekniske Universitet\0DTU-Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
OUT_DIR = BASE_DIR / "presentation" / "cad_infographics"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["font.family"] = "sans-serif"

# ==============================================================================
# DIAGRAM 1: SLIDE 2 - TWO-BODY DECOUPLED ARCHITECTURE & OVERLOAD STOP
# ==============================================================================
def create_cross_section_diagram():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=200, facecolor="#0B0E14")
    ax.set_facecolor("#0B0E14")
    ax.set_xlim(-110, 110)
    ax.set_ylim(-35, 95)
    ax.set_aspect("equal")
    ax.axis("off")

    # Header
    ax.text(-100, 85, "Two-Body Decoupled Weighing Architecture", fontsize=24, fontweight="bold", color="#FFFFFF")
    ax.text(-100, 78, "Section View: 100% Passive Floating Cradle & Calibrated Overload Protection", fontsize=14, color="#7E8B9B")
    ax.plot([-100, 100], [73, 73], color="#00D2FF", lw=2, alpha=0.8)

    # --- GEOMETRY IN CROSS SECTION (Centered at X=0) ---
    # Baseplate (Part 5): Y = -22 to -12, X = -43 to 43
    base = FancyBboxPatch((-43, -22), 86, 10, boxstyle="round,pad=0,rounding_size=2",
                          facecolor="#1A1E29", edgecolor="#2D3748", lw=1.5)
    ax.add_patch(base)
    # Qi coil cavity in baseplate (1.2mm floor)
    qi_pocket = patches.Rectangle((-24.5, -22), 49, 1.5, facecolor="#FFB300", alpha=0.8, edgecolor="none")
    ax.add_patch(qi_pocket)

    # Halo Diffuser Ring (Part 2): Y = -12 to -8, X = -43 to 43 (perimeter strip)
    diff_L = patches.Rectangle((-43, -12), 6, 4, facecolor="#00E5FF", alpha=0.9, edgecolor="#00A8CC", lw=1)
    diff_R = patches.Rectangle((37, -12), 6, 4, facecolor="#00E5FF", alpha=0.9, edgecolor="#00A8CC", lw=1)
    ax.add_patch(diff_L)
    ax.add_patch(diff_R)

    # Mid-Chassis (Part 4): Y = -8 to 22, X = -43 to 43
    # Outer walls
    chassis_L = patches.Polygon([(-43, -8), (-43, 22), (-38, 22), (-38, -6), (-43, -8)],
                                facecolor="#242A38", edgecolor="#3A465C", lw=1.2)
    chassis_R = patches.Polygon([(43, -8), (43, 22), (38, 22), (38, -6), (43, -8)],
                                facecolor="#242A38", edgecolor="#3A465C", lw=1.2)
    chassis_floor = patches.Rectangle((-38, -8), 76, 3, facecolor="#242A38", edgecolor="#3A465C", lw=1.2)
    ax.add_patch(chassis_L)
    ax.add_patch(chassis_R)
    ax.add_patch(chassis_floor)

    # Load Cell Pedestal (Rigid fixed ground inside chassis): X = -28 to -10, Y = -5 to 10
    pedestal = patches.Rectangle((-28, -5), 18, 15, facecolor="#323B4E", edgecolor="#4A5873", lw=1.2)
    ax.add_patch(pedestal)

    # Cantilever Load Cell (Aluminium beam 1kg): X = -25 to 15, Y = 10 to 18
    # Fixed on left to pedestal, floating on right
    lc_beam = patches.Rectangle((-25, 10), 40, 8, facecolor="#A0AEC0", edgecolor="#CBD5E0", lw=1.5)
    ax.add_patch(lc_beam)
    # Binocular strain gauge holes inside beam
    hole1 = patches.Circle((-12, 14), 2.2, facecolor="#1A202C", edgecolor="#718096", lw=1)
    hole2 = patches.Circle((2, 14), 2.2, facecolor="#1A202C", edgecolor="#718096", lw=1)
    ax.add_patch(hole1)
    ax.add_patch(hole2)

    # Fixed bolts (Left)
    ax.plot([-20, -20], [8, 19], color="#CBD5E0", lw=2)
    ax.plot([-7, -7], [8, 19], color="#CBD5E0", lw=2)

    # Mechanical Overload Stop Boss (on chassis floor directly under the live right boss):
    # Live boss at X = 5 to 15. Stop boss rises to Y = 9.65 (gap = 0.35 mm)
    stop_boss = patches.Rectangle((5, -5), 10, 14.65, facecolor="#E53E3E", alpha=0.85, edgecolor="#FF8787", lw=1.5)
    ax.add_patch(stop_boss)

    # Upper Floating Cradle (Part 1): Rests solely on the live right end of the load cell!
    # Mounting boss descending down from cradle floor: X = 5 to 15, Y = 18 to 22
    cradle_boss = patches.Rectangle((5, 18), 10, 4, facecolor="#EDF2F7", edgecolor="#A0AEC0", lw=1.5)
    ax.add_patch(cradle_boss)
    # Cradle floor: Y = 22 to 26, X = -38 to 38
    cradle_floor = patches.Rectangle((-38, 22), 76, 4, facecolor="#EDF2F7", edgecolor="#A0AEC0", lw=1.5)
    ax.add_patch(cradle_floor)
    # Cradle collet walls: Y = 26 to 56, X = -38 to -36.5 (left) and X = 36.5 to 38 (right)
    cradle_wall_L = patches.Rectangle((-38, 26), 2.0, 30, facecolor="#EDF2F7", edgecolor="#A0AEC0", lw=1.2)
    cradle_wall_R = patches.Rectangle((36, 26), 2.0, 30, facecolor="#EDF2F7", edgecolor="#A0AEC0", lw=1.2)
    ax.add_patch(cradle_wall_L)
    ax.add_patch(cradle_wall_R)

    # Downward labyrinth skirt (overlap with Part 4 chassis, leaving 1.5mm air gap):
    skirt_L = patches.Rectangle((-41, 18), 1.5, 6, facecolor="#EDF2F7", edgecolor="#A0AEC0", lw=1)
    skirt_R = patches.Rectangle((39.5, 18), 1.5, 6, facecolor="#EDF2F7", edgecolor="#A0AEC0", lw=1)
    ax.add_patch(skirt_L)
    ax.add_patch(skirt_R)

    # Clamp Collar (Part 1B): Ergonomic ring outside the collet fingers
    collar_L = patches.Rectangle((-43, 30), 4.5, 20, facecolor="#4A5568", edgecolor="#718096", lw=1.2)
    collar_R = patches.Rectangle((38.5, 30), 4.5, 20, facecolor="#4A5568", edgecolor="#718096", lw=1.2)
    ax.add_patch(collar_L)
    ax.add_patch(collar_R)

    # Bottle / Tumbler sitting in cradle (Phantom outline)
    bottle = patches.Rectangle((-36, 26), 72, 45, facecolor="#3182CE", alpha=0.15, edgecolor="#63B3ED", lw=1.5, linestyle="--")
    ax.add_patch(bottle)
    ax.text(0, 48, "COMMERCIAL TUMBLER (Ø66 - Ø74 mm)", fontsize=11, fontweight="bold", color="#90CDF4", ha="center")
    # Downward force arrows from tumbler
    ax.annotate("", xy=(0, 28), xytext=(0, 42), arrowprops=dict(arrowstyle="->", color="#63B3ED", lw=2))

    # --- CALLOUT 1: OVERLOAD STOP ZOOM BUBBLE (Right Side) ---
    ax.plot([10, 52], [9.8, -2], color="#FC8181", lw=1.5, linestyle=":")
    ax.plot([10, 52], [9.8, -20], color="#FC8181", lw=1.5, linestyle=":")
    
    # Zoom card
    card1 = FancyBboxPatch((52, -26), 52, 28, boxstyle="round,pad=0,rounding_size=2",
                           facecolor="#1E2330", edgecolor="#E53E3E", lw=2)
    ax.add_patch(card1)
    ax.text(56, -3, "CRITICAL PROTECTION STOP", fontsize=11, fontweight="bold", color="#FC8181")
    ax.text(56, -9, "• Calibrated Gap: 0.35 mm ± 0.05 mm", fontsize=10, fontweight="bold", color="#FFFFFF")
    ax.text(56, -15, "• Normal Range: Up to 1.2 kg (12 N)", fontsize=9.5, color="#A0AEC0")
    ax.text(56, -21, "• Overload > 12 N: Shunts load directly", fontsize=9.5, color="#A0AEC0")
    ax.text(56, -25, "  into chassis, preventing sensor yield.", fontsize=9.5, color="#FC8181")

    # --- CALLOUT 2: 100% PASSIVE CRADLE (Left Side) ---
    ax.plot([-36, -55], [24, 24], color="#63B3ED", lw=1.5, linestyle=":")
    card2 = FancyBboxPatch((-104, 12), 49, 24, boxstyle="round,pad=0,rounding_size=2",
                           facecolor="#1E2330", edgecolor="#00D2FF", lw=1.5)
    ax.add_patch(card2)
    ax.text(-100, 31, "100% PASSIVE CRADLE", fontsize=11, fontweight="bold", color="#00D2FF")
    ax.text(-100, 25, "• Upper cradle holds NO wires or PCBs", fontsize=9.5, color="#FFFFFF")
    ax.text(-100, 19, "• Prevents wire spring stiffness", fontsize=9.5, color="#A0AEC0")
    ax.text(-100, 14, "• Gram-accurate weight reading", fontsize=9.5, color="#38A169")

    # --- CALLOUT 3: LABYRINTH SEAL & DRAINAGE ---
    card3 = FancyBboxPatch((-104, -22), 49, 22, boxstyle="round,pad=0,rounding_size=2",
                           facecolor="#1E2330", edgecolor="#4A5568", lw=1.5)
    ax.add_patch(card3)
    ax.text(-100, -5, "FLUID & CONDENSATION SEAL", fontsize=11, fontweight="bold", color="#CBD5E0")
    ax.text(-100, -11, "• 1.5 mm non-contact labyrinth gap", fontsize=9.5, color="#FFFFFF")
    ax.text(-100, -16, "• Dual Ø2.0 mm weep holes eject", fontsize=9.5, color="#A0AEC0")
    ax.text(-100, -20, "  condensation away from electronics", fontsize=9.5, color="#A0AEC0")

    # Bottom Legend / Attribution
    ax.text(0, -32, "SmartBottle Mechanical Cross-Section  |  SolidWorks 2025 Parametric Architecture",
            fontsize=10, color="#4A5568", ha="center")

    out_file = OUT_DIR / "Slide_2_Mechanical_CrossSection_Architecture.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor="#0B0E14", dpi=200)
    plt.close(fig)
    print(f"[+] Saved: {out_file}")

# ==============================================================================
# DIAGRAM 2: SLIDE 3 - CABLE GLAND COLLET CLAMPING MECHANISM ACTION
# ==============================================================================
def create_collet_mechanism_diagram():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=200, facecolor="#0B0E14")
    ax.set_facecolor("#0B0E14")
    ax.set_xlim(-100, 100)
    ax.set_ylim(-35, 75)
    ax.axis("off")

    # Header
    ax.text(-90, 68, "Cable-Gland Collet Locking Mechanism", fontsize=24, fontweight="bold", color="#FFFFFF")
    ax.text(-90, 61, "How the stand stays locked to the tumbler without loose play or accidental detachment", fontsize=14, color="#7E8B9B")
    ax.plot([-90, 90], [56, 56], color="#00D2FF", lw=2, alpha=0.8)

    # Left Column: State A (Unlocked / Relaxed)
    ax.text(-50, 48, "STATE A: UNLOCKED (RELAXED)", fontsize=14, fontweight="bold", color="#63B3ED", ha="center")
    ax.text(-50, 43, "Ø74.4 mm Bore (Free Slip-In)", fontsize=11, color="#A0AEC0", ha="center")

    # Cradle outline (Left)
    ax.add_patch(patches.Rectangle((-70, -15), 40, 6, facecolor="#2D3748", edgecolor="#4A5568"))
    # Relaxed fingers (straight)
    ax.add_patch(patches.Rectangle((-70, -9), 2.5, 42, facecolor="#EDF2F7", edgecolor="#A0AEC0"))
    ax.add_patch(patches.Rectangle((-32.5, -9), 2.5, 42, facecolor="#EDF2F7", edgecolor="#A0AEC0"))
    # Collar in high position
    ax.add_patch(patches.Rectangle((-74, 12), 3.5, 22, facecolor="#4A5568", edgecolor="#CBD5E0"))
    ax.add_patch(patches.Rectangle((-29.5, 12), 3.5, 22, facecolor="#4A5568", edgecolor="#CBD5E0"))
    # Tumbler inside with clearance gap
    ax.add_patch(patches.Rectangle((-65, -9), 30, 45, facecolor="#3182CE", alpha=0.2, edgecolor="#63B3ED", linestyle="--"))
    ax.text(-50, 12, "TUMBLER\nØ72 mm", fontsize=10, color="#63B3ED", ha="center")
    # Clearance arrows
    ax.annotate("", xy=(-67.5, 25), xytext=(-65, 25), arrowprops=dict(arrowstyle="<->", color="#00D2FF", lw=1.5))
    ax.text(-66, 28, "+1.2 mm clearance", fontsize=8.5, color="#00D2FF", ha="center")

    # Center Transition Graphic: Twist Arrow
    ax.annotate("", xy=(5, 15), xytext=(-10, 15), arrowprops=dict(arrowstyle="->", color="#00E5FF", lw=4))
    ax.text(-2.5, 22, "TWIST COLLAR", fontsize=12, fontweight="bold", color="#00E5FF", ha="center")
    ax.text(-2.5, 8, "Internal 15° cone\nmoves down 6 mm", fontsize=9.5, color="#A0AEC0", ha="center")

    # Right Column: State B (Clamped & Locked)
    ax.text(50, 48, "STATE B: CLAMPED & LOCKED", fontsize=14, fontweight="bold", color="#48BB78", ha="center")
    ax.text(50, 43, "Radially compressed to Ø66 - Ø74 mm", fontsize=11, color="#A0AEC0", ha="center")

    # Cradle outline (Right)
    ax.add_patch(patches.Rectangle((30, -15), 40, 6, facecolor="#2D3748", edgecolor="#4A5568"))
    # Bent fingers (deflected inward by cone)
    fing_L = patches.Polygon([(30, -9), (32.5, -9), (35.5, 33), (33, 33)], facecolor="#EDF2F7", edgecolor="#A0AEC0")
    fing_R = patches.Polygon([(70, -9), (67.5, -9), (64.5, 33), (67, 33)], facecolor="#EDF2F7", edgecolor="#A0AEC0")
    ax.add_patch(fing_L)
    ax.add_patch(fing_R)
    # Collar driven down into clamping position
    ax.add_patch(patches.Rectangle((26, 0), 3.5, 22, facecolor="#4A5568", edgecolor="#48BB78", lw=1.5))
    ax.add_patch(patches.Rectangle((70.5, 0), 3.5, 22, facecolor="#4A5568", edgecolor="#48BB78", lw=1.5))
    # Tumbler gripped tightly
    ax.add_patch(patches.Rectangle((35, -9), 30, 45, facecolor="#38A169", alpha=0.3, edgecolor="#48BB78", lw=2))
    ax.text(50, 12, "TUMBLER\nTIGHTLY LOCKED", fontsize=10, fontweight="bold", color="#48BB78", ha="center")

    # Inward squeeze force arrows
    ax.annotate("", xy=(36, 25), xytext=(28, 25), arrowprops=dict(arrowstyle="->", color="#E53E3E", lw=2.5))
    ax.annotate("", xy=(64, 25), xytext=(72, 25), arrowprops=dict(arrowstyle="->", color="#E53E3E", lw=2.5))
    ax.text(50, 27, "Radial Clamping Force", fontsize=9.5, fontweight="bold", color="#FC8181", ha="center")

    # Bottom 3 Feature Pills
    features = [
        ("Monolithic 6-Finger Collet", "Single-piece 3D printed PETG with 6 axial spring slits for uniform deflection."),
        ("15° Internal Wedge Cone", "Converts light rotational collar torque into powerful radial clamping friction."),
        ("One-Handed Lift & Drink", "Users pick up their bottle naturally—the stand stays securely attached."),
    ]
    for i, (title, desc) in enumerate(features):
        px = -85 + i * 58
        card = FancyBboxPatch((px, -32), 54, 14, boxstyle="round,pad=0,rounding_size=2",
                              facecolor="#181C26", edgecolor="#2D3748", lw=1)
        ax.add_patch(card)
        ax.text(px + 4, -22, f"✓  {title}", fontsize=10.5, fontweight="bold", color="#FFFFFF")
        ax.text(px + 4, -28, desc, fontsize=8.5, color="#8E9AA8")

    out_file = OUT_DIR / "Slide_3_Collet_Mechanism_Action.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor="#0B0E14", dpi=200)
    plt.close(fig)
    print(f"[+] Saved: {out_file}")

create_cross_section_diagram()
create_collet_mechanism_diagram()
