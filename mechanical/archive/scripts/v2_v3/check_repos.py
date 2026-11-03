import urllib.request
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

for repo in ['GeorgeIoak/3D_Component_Models', 'robotjaol/custom-components']:
    url = f'https://api.github.com/repos/{repo}/contents'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as r:
            items = json.loads(r.read().decode('utf-8'))
            print(f'=== Repo: {repo} ===')
            for it in items:
                print(f"  {it['name']} ({it['type']})")
    except Exception as e:
        print(f'Error on {repo}: {e}')
