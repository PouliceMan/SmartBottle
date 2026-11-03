import urllib.request
import urllib.parse
import json
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

repos_to_check = [
    'robotjaol/custom-components',
    'GeorgeIoak/3D_Component_Models',
    'NologoTech/ESP32C3-Supermini',
    'Yasu3D/SlimeX-FDM',
    'Aeurias/NadeshikoSlimeVR',
    'adafruit/Adafruit-WS2812-24-Ring-PCB',
    'kicad-packages3D/OptoDevice.3dshapes',
    'espressif/kicad-libraries'
]

def scan_repo(repo, path=''):
    url = f'https://api.github.com/repos/{repo}/contents/{path}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as r:
            items = json.loads(r.read().decode('utf-8'))
            if not isinstance(items, list):
                return
            for it in items:
                if it['type'] == 'dir':
                    # only recurse 2 levels deep
                    if path.count('/') < 2:
                        scan_repo(repo, it['path'])
                else:
                    name = it['name'].lower()
                    if name.endswith(('.step', '.stp', '.sldprt', '.stl')):
                        print(f"[{repo}] {it['name']} -> {it.get('download_url')}")
    except Exception as e:
        print(f"Error {repo} {path}: {e}")

for repo in repos_to_check:
    print(f"=== Scanning {repo} ===")
    scan_repo(repo)
