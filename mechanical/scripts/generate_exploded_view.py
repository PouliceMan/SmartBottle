import trimesh
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import LightSource
from pathlib import Path
import tempfile

SB = Path(__file__).resolve().parents[2]                       # .../SmartBottle
cad_v2 = SB / "mechanical" / "archive" / "exports" / "v2"      # v2 STLs (archived; this slide shows the v2 stack)
out_dir = SB / "presentation" / "cad_infographics"
out_dir.mkdir(parents=True, exist_ok=True)

# Define parts, colors, vertical offsets, and slide labels
parts_spec = [
    {
        "file": "SmartBottle_v2.0_Part1B_ClampCollar.STL",
        "name": "Part 1B: Clamp Collar",
        "subtitle": "Ergonomic 18-Flute Ring & 15° Compression Cone",
        "color": (0.35, 0.38, 0.42, 1.0), # Titanium Grey
        "edge_color": (0.2, 0.22, 0.25, 0.3),
        "y_offset": 125.0,
    },
    {
        "file": "SmartBottle_v2.0_Part1_Cradle.STL",
        "name": "Part 1: Floating Cradle",
        "subtitle": "6 Flexible Collet Fingers & Load Cell Mount",
        "color": (0.88, 0.90, 0.94, 1.0), # Satin Ceramic White
        "edge_color": (0.7, 0.72, 0.76, 0.3),
        "y_offset": 65.0,
    },
    {
        "file": "SmartBottle_v2.0_Part4_MidChassis.STL",
        "name": "Part 4: Mid-Chassis",
        "subtitle": "Electronics Enclosure & 0.35 mm Overload Stop",
        "color": (0.22, 0.24, 0.27, 1.0), # Matte Tech Charcoal
        "edge_color": (0.1, 0.12, 0.14, 0.3),
        "y_offset": 10.0,
    },
    {
        "file": "SmartBottle_v2.0_Part2_DiffuserRing.STL",
        "name": "Part 2: Halo Diffuser Ring",
        "subtitle": "360° Downward Tabletop Optical Light Guide",
        "color": (0.0, 0.85, 0.95, 0.85), # Luminous Cyan
        "edge_color": (0.0, 0.6, 0.7, 0.3),
        "y_offset": -32.0,
    },
    {
        "file": "SmartBottle_v2.0_Part5_Baseplate.STL",
        "name": "Part 5: Baseplate",
        "subtitle": "1.2 mm Floor for Qi Wireless Inductive Charging",
        "color": (0.16, 0.17, 0.19, 1.0), # Dark Obsidian
        "edge_color": (0.08, 0.08, 0.10, 0.3),
        "y_offset": -68.0,
    },
]

# Set up figure
fig = plt.figure(figsize=(16, 10), dpi=200, facecolor="#0F1117")
ax = fig.add_subplot(111, projection="3d", facecolor="#0F1117")
ax.grid(False)
ax.set_axis_off()

ls = LightSource(azdeg=220, altdeg=40)

label_positions = []

for spec in parts_spec:
    stl_path = cad_v2 / spec["file"]
    mesh = trimesh.load(stl_path)
    
    # Center X and Z, offset Y
    verts = mesh.vertices.copy()
    center_x = (mesh.bounds[0][0] + mesh.bounds[1][0]) / 2.0
    center_z = (mesh.bounds[0][2] + mesh.bounds[1][2]) / 2.0
    
    # In SolidWorks STL: X=X, Y=Height, Z=Z
    # For matplotlib standard 3D view: let X=X, Y=Z (horizontal depth), Z=Y (vertical height)
    vx = verts[:, 0] - center_x
    vy = verts[:, 2] - center_z
    vz = verts[:, 1] + spec["y_offset"]
    
    tris = np.column_stack([vx[mesh.faces], vy[mesh.faces], vz[mesh.faces]]).reshape(-1, 3, 3)
    
    # Compute normals and simple Lambertian shading
    normals = mesh.face_normals
    # Map normal to our coordinate swap: nx=normal_x, ny=normal_z, nz=normal_y
    n_mapped = np.column_stack([normals[:, 0], normals[:, 2], normals[:, 1]])
    
    # Light direction: from upper-left-front
    light_dir = np.array([0.5, -0.6, 0.65])
    light_dir = light_dir / np.linalg.norm(light_dir)
    
    intensity = np.clip(np.dot(n_mapped, light_dir), 0.15, 1.0)
    
    base_rgb = np.array(spec["color"][:3])
    face_colors = np.zeros((len(mesh.faces), 4))
    for i in range(3):
        face_colors[:, i] = np.clip(base_rgb[i] * (0.35 + 0.65 * intensity), 0.0, 1.0)
    face_colors[:, 3] = spec["color"][3]
    
    poly = Poly3DCollection(tris, facecolors=face_colors, edgecolors=spec["edge_color"], linewidths=0.15)
    ax.add_collection3d(poly)
    
    max_z = np.max(vz)
    label_positions.append((spec["name"], spec["subtitle"], max_z))

# Set limits
ax.set_xlim(-60, 60)
ax.set_ylim(-60, 60)
ax.set_zlim(-80, 160)

ax.view_init(elev=18, azim=-55)

# Render initial 3D model
plt.subplots_adjust(left=0.0, right=0.72, top=1.0, bottom=0.0)
temp_3d_png = Path(tempfile.gettempdir()) / "temp_exploded_3d.png"   # scratch only, not kept
plt.savefig(temp_3d_png, facecolor="#0F1117", dpi=200)
plt.close(fig)

print("[+] 3D exploded render complete. Generating annotated presentation slide...")

# Now load with PIL and create clean, modern technical slide with typography and callout leader lines
from PIL import Image, ImageDraw, ImageFont

img = Image.open(temp_3d_png).convert("RGBA")
W, H = img.size
draw = ImageDraw.Draw(img)

# Try loading standard windows fonts
try:
    font_title = ImageFont.truetype("segoeui.ttf", 46)
    font_subtitle = ImageFont.truetype("segoeui.ttf", 26)
    font_part_title = ImageFont.truetype("segoeuib.ttf", 28)
    font_part_desc = ImageFont.truetype("segoeui.ttf", 20)
    font_tag = ImageFont.truetype("segoeuib.ttf", 18)
except:
    font_title = ImageFont.load_default()
    font_subtitle = font_title
    font_part_title = font_title
    font_part_desc = font_title
    font_tag = font_title

# Header / Title Bar
draw.text((60, 45), "SmartBottle™ Mechanical Stack Architecture", fill="#FFFFFF", font=font_title)
draw.text((60, 105), "Exploded 5-Component Modular Assembly — Two-Body Decoupled Weighing Platform", fill="#8E9AA8", font=font_subtitle)

# Add sleek accent line
draw.line([(60, 150), (1200, 150)], fill="#00D2FF", width=3)

# Part Annotations on the Right Column
y_start = 220
y_spacing = 115

callouts = [
    ("PART 1B: CLAMP COLLAR", "18-flute ergonomic twist ring with 15° internal compression cone", "#A8B4C0"),
    ("PART 1: FLOATING CRADLE", "6-finger collet gripping mechanism + 100% passive weighing platform", "#FFFFFF"),
    ("PART 4: MID-CHASSIS", "Houses ESP32-C3, IMU, battery & calibrated 0.35 mm overload limit stop", "#708090"),
    ("PART 2: DIFFUSER RING", "Total internal reflection (TIR) optical ring for 360° desk halo illumination", "#00E5FF"),
    ("PART 5: BASEPLATE", "Inductive cavity with 1.2 mm floor membrane for 5W Qi wireless charging", "#5A6572"),
]

for i, (title, desc, accent) in enumerate(callouts):
    cy = y_start + i * y_spacing
    
    # Card / pill background
    box_x0 = W - 780
    box_x1 = W - 60
    draw.rounded_rectangle([(box_x0, cy - 10), (box_x1, cy + 85)], radius=12, fill="#181C26", outline="#2A3142", width=1)
    
    # Left accent indicator
    draw.rounded_rectangle([(box_x0, cy - 10), (box_x0 + 6, cy + 85)], radius=3, fill=accent)
    
    # Number badge
    badge_text = f"0{i+1}"
    draw.text((box_x0 + 20, cy + 20), badge_text, fill=accent, font=font_part_title)
    
    # Text
    draw.text((box_x0 + 75, cy + 8), title, fill="#FFFFFF", font=font_part_title)
    draw.text((box_x0 + 75, cy + 45), desc, fill="#8E9AA8", font=font_part_desc)

# Footer metadata
draw.text((60, H - 55), "EQI2008 ENGINEERING DESIGN  |  MIDTERM PRESENTATION  |  POUL (MECHANICAL & PROTOTYPE)", fill="#4E5A6A", font=font_tag)
draw.text((W - 380, H - 55), "FABRICATION: PETG / FDM 3D PRINT", fill="#00D2FF", font=font_tag)

out_final = out_dir / "Slide_Exploded_Stack_Architecture_16x9.png"
img.save(out_final, quality=95)
print(f"[+] Final presentation slide image created: {out_final}")
