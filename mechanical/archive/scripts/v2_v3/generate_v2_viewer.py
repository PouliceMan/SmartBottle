import base64
from pathlib import Path

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
INSP_V2 = BASE_DIR / "mechanical" / "cad_models" / "exports" / "v2" / "inspection"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

def img_to_b64(path):
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("utf-8")

img_sec_front = img_to_b64(ARTIFACTS_DIR / "v2_Section_CloseUp_front.png")
img_sec_iso = img_to_b64(ARTIFACTS_DIR / "v2_Section_CloseUp_isometric.png")
img_asm_front = img_to_b64(ARTIFACTS_DIR / "v2_Master_Assembly_front.png")
img_asm_iso = img_to_b64(ARTIFACTS_DIR / "v2_Master_Assembly_isometric.png")
img_p1_iso = img_to_b64(ARTIFACTS_DIR / "v2_Part1_Cradle_isometric.png")
img_p1_bot = img_to_b64(ARTIFACTS_DIR / "v2_Part1_Cradle_bottom.png")
img_p1b_iso = img_to_b64(ARTIFACTS_DIR / "v2_Part1B_ClampCollar_isometric.png")
img_p4_iso = img_to_b64(ARTIFACTS_DIR / "v2_Part4_MidChassis_isometric.png")
img_p4_top = img_to_b64(ARTIFACTS_DIR / "v2_Part4_MidChassis_top.png")
img_p5_iso = img_to_b64(ARTIFACTS_DIR / "v2_Part5_Baseplate_isometric.png")
img_p2_iso = img_to_b64(ARTIFACTS_DIR / "v2_Part2_DiffuserRing_isometric.png")

html_content = f"""<!DOCTYPE html>
<html lang="da">
<head>
  <meta charset="UTF-8">
  <title>SmartBottle v2.0 Mekanisk Arkitektur & Design Verifikation</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    .tab-btn.active {{
      background-color: #1e3a8a;
      color: #ffffff;
      font-weight: 600;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
  </style>
</head>
<body class="bg-slate-100 text-slate-800 antialiased p-4">
  <div class="bg-white border border-slate-300 rounded-xl p-6 shadow-xl max-w-6xl mx-auto">
    <!-- Header -->
    <div class="flex flex-col lg:flex-row lg:items-center lg:justify-between pb-4 border-b border-slate-200 gap-3">
      <div>
        <div class="flex items-center gap-2">
          <span class="bg-blue-600 text-white text-xs font-bold px-2 py-0.5 rounded">v2.0 MASTER ARCHITECTURE</span>
          <span class="bg-emerald-600 text-white text-xs font-bold px-2 py-0.5 rounded">VERIFIED & MATED</span>
        </div>
        <h1 class="text-2xl font-extrabold text-slate-900 mt-1">SmartBottle v2.0 CAD Inspektion & Funktionsanalyse</h1>
        <p class="text-xs text-slate-500">Halo Downlight • 14.0 mm Ergonomisk Modholdskrave • Dog-Clutch Feder/Not Torsionssikring • Kabel-forskruningslås</p>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button onclick="showTab(0)" id="btn-0" class="tab-btn active px-3 py-1.5 text-xs rounded-lg border border-slate-300 transition">1: Gennemskæring (Section Cut)</button>
        <button onclick="showTab(1)" id="btn-1" class="tab-btn px-3 py-1.5 text-xs rounded-lg border border-slate-300 transition">2: Feder/Not (Dog-Clutch)</button>
        <button onclick="showTab(2)" id="btn-2" class="tab-btn px-3 py-1.5 text-xs rounded-lg border border-slate-300 transition">3: Halo Downlight (Lysring)</button>
        <button onclick="showTab(3)" id="btn-3" class="tab-btn px-3 py-1.5 text-xs rounded-lg border border-slate-300 transition">4: Spændemekanisme (Collet)</button>
        <button onclick="showTab(4)" id="btn-4" class="tab-btn px-3 py-1.5 text-xs rounded-lg border border-slate-300 transition">5: Fuld Samling & Versionering</button>
      </div>
    </div>

    <!-- Viewer Panels -->
    <div class="mt-5">
      <!-- TAB 0: Cross Section -->
      <div id="panel-0" class="tab-panel flex flex-col items-center">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Front Gennemskæring (Komponent-stak & Intern Mekanik)</span>
            <img src="{img_sec_front}" alt="Front Section Cut" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-blue-900">Nøglefeatures i Front-snittet:</strong>
              <ul class="list-disc pl-4 mt-1 space-y-0.5">
                <li><strong>Overload Stop Boss:</strong> 0.35 mm kalibreret frigang under vejecellens live-end.</li>
                <li><strong>Buttress Gevind:</strong> Asymmetrisk profil med vandret bæreflade (0°) og 45° ledeflade.</li>
                <li><strong>Dynamisk Vejespalte:</strong> 1.5 mm luftspalte mellem Cradle og Mid-Chassis (0 friktion).</li>
                <li><strong>Halo Reflektor:</strong> 45° konisk rampe i bunden kaster lys ud og ned på bordfladen.</li>
              </ul>
            </div>
          </div>
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Isometrisk Gennemskæring (Feder/Not Indgreb & Lameller)</span>
            <img src="{img_sec_iso}" alt="Isometric Section Cut" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-blue-900">Mekanisk Indgreb:</strong>
              <ul class="list-disc pl-4 mt-1 space-y-0.5">
                <li><strong>Snit gennem Torsions-not:</strong> Venstre snitflade afslører Part 1's feder i Part 4's not.</li>
                <li><strong>Aksial Frigang i Not:</strong> 2.0 mm luft i bunden af noten (vejecellen afbøjer maks 0.28 mm).</li>
                <li><strong>Kabelforskrunings-kegle:</strong> 15.0° indvendig konus presser på collet-fingrene.</li>
                <li><strong>Elektronik-bay:</strong> Rummelig base til 1000 mAh LiPo, Qi-spole og TP4056 USB-C.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- TAB 1: Dog Clutch Keyway (Feder / Not) -->
      <div id="panel-1" class="tab-panel hidden flex flex-col items-center">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Part 4 Mid-Chassis: 2x Torsions-noter (Bredde 4.0 mm, Længde 15.0 mm, Ø79 mm OD)</span>
            <img src="{img_p4_iso}" alt="Part 4 Mid Chassis Noter" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-indigo-900">Part 4 Geometri (Stationær Kappe Ø79 mm):</strong>
              <ul class="list-disc pl-4 mt-1 space-y-0.5">
                <li>To aksiale noter udfræset i overkanten fra Y=24.0 til Y=9.0 mm ved X = ±39.5 mm.</li>
                <li>Robust rektangulært sokkelleje til vejecellens faste ende (M3 gevind).</li>
                <li>Mekanisk overbelastningsstop (H = 11.65 mm) med 0.35 mm kalibreret spalte.</li>
              </ul>
            </div>
          </div>
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Part 1 Cradle: 2x Indvendige Federe i 24 mm Skørt (Bredde 3.0 mm, Længde 10.0 mm)</span>
            <img src="{img_p1_bot}" alt="Part 1 Cradle Federe" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-indigo-900">Kinematisk Torsionsspærre & Overlap:</strong>
              <ul class="list-disc pl-4 mt-1 space-y-0.5">
                <li><strong>Overlappende Skørt:</strong> Skørtet går 18.3 mm ned udenom Mid-Chassis med 0.7 mm radial friktionfri spalte.</li>
                <li><strong>Tangentialt Slør:</strong> ±0.5 mm (4.0 mm not vs. 3.0 mm feder = 1.0 mm total tolerance).</li>
                <li><strong>Aksial Frigang:</strong> 1.7 mm i bunden og 3.3 mm i toppen (vejecellen afbøjer maks 0.28 mm).</li>
                <li><strong>Moment-shunt:</strong> 100% af vridningsmomentet optages af chassisvæggen, 0 Nm overføres til vejecellen.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- TAB 2: Halo Downlight -->
      <div id="panel-2" class="tab-panel hidden flex flex-col items-center">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Part 5 Baseplate v2.0: Retvendt med 45° Nedadvendt Reflektor</span>
            <img src="{img_p5_iso}" alt="Part 5 Baseplate" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-emerald-900">Optisk Reflektionskonus:</strong>
              <p class="mt-1">Part 5 er retvendt med plan bund mod bordet (og Qi-lomme). Den 45° skrå affasning reflekterer lyset 360° ud og ned på bordpladen som en elegant halo-belysning uden blænding.</p>
            </div>
          </div>
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Part 2 Diffuser Ring v2.0: Monteret i Stationær Chassis-samling</span>
            <img src="{img_p2_iso}" alt="Part 2 Diffuser Ring" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-emerald-900">Stationær Samling (Y = 7.0 - 10.0 mm):</strong>
              <p class="mt-1">I v2.0 er lysringen placeret stationært mellem bundpladen (Part 5) og midterchassiset (Part 4). Det giver <strong>nul friktion</strong> mod vejesystemet og perfekt nedadrettet bordlys.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- TAB 3: Collet Clamping Mechanism -->
      <div id="panel-3" class="tab-panel hidden flex flex-col items-center">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Part 1 Cradle v2.0: 24.0 mm Udvendigt Skørt med 18x Riller (Omslutter Mid-Chassis)</span>
            <img src="{img_p1_iso}" alt="Part 1 Cradle" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-amber-900">To-hånds Modhold om Cradle Skørtet:</strong>
              <p class="mt-1">Cradle-skørtet går helt ned uden om midterchassiset og giver 24.0 mm gribeflade med 18 aksiale flutes. Brugeren holder om dette skørt med den ene hånd og drejer spændekraven med den anden, så $T_{{collar}} = -T_{{cradle}}$ direkte mellem hænderne.</p>
            </div>
          </div>
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">Part 1B Spændekrave: 15.0° Konus & Buttress Gevind (+0.8 mm Frigang)</span>
            <img src="{img_p1b_iso}" alt="Part 1B Clamp Collar" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
            <div class="mt-2 text-xs text-slate-600 w-full bg-white p-2.5 rounded border border-slate-200">
              <strong class="text-amber-900">Industriel Spændevirkning:</strong>
              <p class="mt-1">Det indvendige buttress-gevind har en minor diameter på 78.6 mm (+0.8 mm frigang over lamellerne), og 15.0° konussen klemmer jævnt om flasken ved 1.5 omgang.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- TAB 4: Full Assembly & Versioning -->
      <div id="panel-4" class="tab-panel hidden flex flex-col items-center">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 w-full">
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">SmartBottle v2.0 Master Assembly (Front View)</span>
            <img src="{img_asm_front}" alt="Master Assembly Front" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
          </div>
          <div class="bg-slate-50 rounded-lg p-3 border border-slate-200 flex flex-col items-center">
            <span class="text-xs font-semibold text-slate-700 mb-1">SmartBottle v2.0 Master Assembly (Isometric View)</span>
            <img src="{img_asm_iso}" alt="Master Assembly Iso" class="rounded border border-slate-300 shadow-sm max-h-[380px] object-contain">
          </div>
        </div>
        <div class="mt-4 bg-slate-50 border border-slate-200 rounded-lg p-4 w-full text-xs">
          <h3 class="font-bold text-slate-900 text-sm mb-2">Arkitektonisk Sammenligning (v1.0 vs v2.0)</h3>
          <div class="overflow-x-auto">
            <table class="w-full text-left border-collapse">
              <thead>
                <tr class="border-b border-slate-300 text-slate-600">
                  <th class="py-1.5 px-2">Funktionsområde</th>
                  <th class="py-1.5 px-2 text-red-700">Tidligere Løsning (v1.0)</th>
                  <th class="py-1.5 px-2 text-emerald-700">Optimeret Løsning (v2.0)</th>
                  <th class="py-1.5 px-2">Gevinst / Forbedring</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200">
                <tr>
                  <td class="py-1.5 px-2 font-semibold">Torsionsstop</td>
                  <td class="py-1.5 px-2 text-red-600">Vertikalt stablede klodser (ikke i indgreb, 0 Nm optag)</td>
                  <td class="py-1.5 px-2 text-emerald-600">Dog-clutch feder/not med 4.0 mm overlap & ±0.5 mm slør</td>
                  <td class="py-1.5 px-2">100% moment afledes til chassis, vejecelle fuldt beskyttet</td>
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-semibold">Ergonomisk Modhold</td>
                  <td class="py-1.5 px-2 text-red-600">6.0 mm glat kant (for smal til tommel/pegefinger)</td>
                  <td class="py-1.5 px-2 text-emerald-600">14.0 mm modholdskrave med 18x aksiale riller</td>
                  <td class="py-1.5 px-2">Intuitiv to-hånds betjening: $T_{{collar}} = -T_{{cradle}}$</td>
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-semibold">LED Lysring Placering</td>
                  <td class="py-1.5 px-2 text-red-600">Øverst i vuggespalten (risiko for friktion, direkte blænding)</td>
                  <td class="py-1.5 px-2 text-emerald-600">Nederst mellem Baseplate & Mid-Chassis (stationær)</td>
                  <td class="py-1.5 px-2">Bordbelysning (halo downlight), nul vejecelle-friktion</td>
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-semibold">Overbelastningsbeskyttelse</td>
                  <td class="py-1.5 px-2 text-slate-500">Teoretisk bosshøjde</td>
                  <td class="py-1.5 px-2 text-emerald-600">0.35 mm kalibreret stop direkte under live-end</td>
                  <td class="py-1.5 px-2">Vejecelle kan ikke overbøjes selv ved hårdt tryk ovenfra</td>
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-semibold">Gevindindgreb</td>
                  <td class="py-1.5 px-2 text-slate-500">M82x2 metrisk gevind</td>
                  <td class="py-1.5 px-2 text-emerald-600">4.0 mm stigning asymmetrisk buttress med +0.8 mm frigang</td>
                  <td class="py-1.5 px-2">Ingen krydsgevind, nem samling i FDM/SLA print</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>

  <script>
    function showTab(idx) {{
      for (let i = 0; i < 5; i++) {{
        const panel = document.getElementById('panel-' + i);
        const btn = document.getElementById('btn-' + i);
        if (panel && btn) {{
          if (i === idx) {{
            panel.classList.remove('hidden');
            btn.classList.add('active');
          }} else {{
            panel.classList.add('hidden');
            btn.classList.remove('active');
          }}
        }}
      }}
    }}
  </script>
</body>
</html>
"""

output_path = ARTIFACTS_DIR / "smartbottle_v2_architecture_viewer.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"[+] Successfully wrote {output_path} ({len(html_content)} bytes)")

# Also overwrite thread_inspection_viewer.html so the existing artifact is updated
dest2 = ARTIFACTS_DIR / "thread_inspection_viewer.html"
with open(dest2, "w", encoding="utf-8") as f:
    f.write(html_content)
print(f"[+] Also updated {dest2}")
