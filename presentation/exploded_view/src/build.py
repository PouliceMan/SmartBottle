import base64,sys,os
d=os.path.dirname(os.path.abspath(__file__))+'/'
t=open(d+'template.html',encoding='utf-8').read()
g=base64.b64encode(open(d+'smartbottle_v44.glb','rb').read()).decode()
w=open(d+'wires.json',encoding='utf-8').read()
t=t.replace('__GLB__',g).replace('__WIRES__',w)
open(d+'../SmartBottle_exploded_view.html','w',encoding='utf-8').write(t);print(len(t))
