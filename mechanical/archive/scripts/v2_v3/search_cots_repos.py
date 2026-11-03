import urllib.request
import urllib.parse
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

queries = [
    "TP4056 STEP",
    "ESP32-C3 SuperMini",
    "MPU6050 STEP",
    "loadcell STEP",
    "WS2812B 24"
]

for q in queries:
    url = "https://api.github.com/search/repositories?q=" + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req) as r:
            res = json.loads(r.read().decode("utf-8"))
            print(f"=== Query: {q} ({res.get('total_count', 0)} repos) ===")
            for it in res.get("items", [])[:3]:
                print(f"   * {it['full_name']} : {it['html_url']}")
                print(f"     Desc: {it.get('description', '')}")
    except Exception as e:
        print(f"Error on {q}: {e}")
