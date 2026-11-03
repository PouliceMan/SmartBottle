import urllib.request
import urllib.parse
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

queries = [
    "extension:step TP4056",
    "extension:step ESP32-C3",
    "extension:step MPU6050",
    "extension:step loadcell",
    "extension:step WS2812"
]

for q in queries:
    url = "https://api.github.com/search/code?q=" + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req) as r:
            res = json.loads(r.read().decode("utf-8"))
            cnt = res.get("total_count", 0)
            print(f"Query: {q} -> Total: {cnt}")
            for item in res.get("items", [])[:4]:
                name = item["name"]
                repo = item["repository"]["full_name"]
                path = item["path"]
                raw_url = f"https://raw.githubusercontent.com/{repo}/master/{path}"
                print(f"   * {name} ({repo}) -> {raw_url}")
    except Exception as e:
        print(f"Query: {q} -> Error: {e}")
