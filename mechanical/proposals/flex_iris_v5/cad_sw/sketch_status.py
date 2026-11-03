import sys, pythoncom, win32com.client
from win32com.client import VARIANT
sys.path.insert(0, sys.argv[1]); from swkit import P
app = win32com.client.Dispatch("SldWorks.Application")
for name in sys.argv[2:]:
    e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0); w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    m = app.OpenDoc6(f"{sys.argv[1]}/parts/{name}.SLDPRT", 1, 1, "", e, w)
    f = P(m, "FirstFeature"); out = []
    while f is not None:
        if P(f, "GetTypeName2") == "ProfileFeature":
            sk = P(f, "GetSpecificFeature2")
            out.append(f"{f.Name}={P(sk, 'GetConstrainedStatus')}")
        f = P(f, "GetNextFeature")
    print(name, " ".join(out))
    app.CloseDoc(P(m, "GetTitle"))
