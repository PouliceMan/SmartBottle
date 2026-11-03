import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Failed to connect to SolidWorks.")
    sys.exit(1)

app = server.connection.app
server._route_tool("solidworks_new_part", {})
doc = app.ActiveDoc

fm_methods = [m for m in dir(doc.FeatureManager) if any(k in m.lower() for k in ['helix', 'thread', 'sweep', 'curve'])]
print("doc.FeatureManager methods:", fm_methods)

doc_methods = [m for m in dir(doc) if any(k in m.lower() for k in ['helix', 'thread', 'sweep', 'curve'])]
print("doc methods:", doc_methods)

# Close doc
doc_title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(doc_title))
app.ExitApp()
