"""Patch web/template.html:
1. #anim: the collar now UNSCREWS (counter-clockwise seen from above, +Y rotation) by 2 turns (6 mm, RH P3)
   before the tumbler is lifted out; the scene starts with the collar clamped (6 mm below the CAD 'open' position)
   and the fingers deflected.
2. New #grip mode: half-section (cut plane z = 0) of cradle, collar, silicone ring and tumbler. The tumbler drops in,
   the collar screws down 2 turns clockwise, the 20 deg cone pushes the finger tips inward until the silicone ring
   meets the tumbler wall. Labels + live readout + force arrows.
Finger model: CAD cone slope dr/dy = -2.4/7.5 = -0.32 (collar cone r 39.8 @ y71 -> r 37.4 @ y78.5), so a collar
descent d gives a tip displacement 0.32 d (1.92 mm at d = 6). Finger root y = 53, tip y = 72 -> linear tilt about the root.
"""
import sys
p = 'web/template.html'
s = open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} x, found {n}: {old[:80]!r}')
    s = s.replace(old, new)

# --- mode flags + clipping ---------------------------------------------------------------
rep("const anim=location.hash.startsWith('#anim');",
    "const grip=location.hash.startsWith('#grip');const anim=location.hash.startsWith('#anim')||grip;")
rep("R.shadowMap.enabled=true;", "R.shadowMap.enabled=true;R.localClippingEnabled=true;")

# --- finger deformation + grip scene, hooked into the GLB load ------------------------------
rep(" document.getElementById('load').remove();ready=true;",
    " initFingers();if(grip)setupGrip();\n document.getElementById('load').remove();ready=true;")

rep("let ready=false;", r"""let ready=false;
/* ---------- collet fingers: deflection driven by the collar descent ---------- */
const SLOPE=0.32,ROOT=53,TIP=72;const fing=[];
const fW=y=>Math.min(1,Math.max(0,(y-ROOT)/(TIP-ROOT)));
function prepDeform(mesh,sel){const pa=mesh.geometry.attributes.position,a=pa.array,orig=a.slice(),idx=[];
 for(let i=0;i<pa.count;i++){const x=a[3*i],y=a[3*i+1],z=a[3*i+2],r=Math.hypot(x,z);if(sel(r,y))idx.push(i);}
 fing.push({pa,orig,idx});}
function initFingers(){G.cradle.traverse(o=>{if(o.isMesh&&!o.userData.cap)prepDeform(o,(r,y)=>y>ROOT&&r>37.3&&r<40.4);});}
let lastD=-1;
function deform(d){if(Math.abs(d-lastD)<1e-4)return;lastD=d;
 fing.forEach(f=>{const a=f.pa.array,o=f.orig;f.idx.forEach(i=>{const x=o[3*i],y=o[3*i+1],z=o[3*i+2],r=Math.hypot(x,z);
  const dl=SLOPE*d*fW(y),k=(r-dl)/r;a[3*i]=x*k;a[3*i+2]=z*k;});f.pa.needsUpdate=true;});}
const dTip=d=>SLOPE*d;
/* ---------- #grip: half-section ---------- */
const clipP=new THREE.Plane(new THREE.Vector3(0,0,-1),0);
function cutMesh(o,capCol){const m=o.material.clone();m.clippingPlanes=[clipP];m.side=THREE.FrontSide;o.material=m;o.castShadow=false;
 const c=new THREE.Mesh(o.geometry,new THREE.MeshBasicMaterial({color:capCol,side:THREE.BackSide,clippingPlanes:[clipP]}));c.userData.cap=true;o.add(c);}
let ringMesh=null;
function setupGrip(){
 ['part5','ring','diffuser','part4','loadcell'].forEach(k=>G[k].visible=false);
 ground.visible=false;key.castShadow=false;
 G.tumbler.clear();
 const tp=[[0,45],[34.8,45],[34.8,212],[36,212],[36,42],[0,42]].map(q=>new THREE.Vector2(q[0],q[1]));
 const tm=new THREE.Mesh(new THREE.LatheGeometry(tp,128),M(0xb9c1c9,{metalness:0.55,roughness:0.32}));G.tumbler.add(tm);
 const rp=[[37.6,67.5],[37.6,70.2],[38.55,70.2],[38.55,67.5],[37.6,67.5]].map(q=>new THREE.Vector2(q[0],q[1]));
 ringMesh=new THREE.Mesh(new THREE.LatheGeometry(rp,128),M(0xe8590c,{roughness:0.7}));G.cradle.add(ringMesh);
 prepDeform(ringMesh,()=>true);
 const caps={cradle:0x8796a3,collar:0x123f5e};
 ['cradle','collar'].forEach(k=>G[k].traverse(o=>{if(o.isMesh&&!o.userData.cap&&o!==ringMesh)cutMesh(o,caps[k]);}));
 cutMesh(ringMesh,0xb8420a);cutMesh(tm,0x5d6873);
 G.tumbler.visible=true;}
""")

# --- #anim: collar unscrews (CCW from above) before the tumbler comes out --------------------
rep(" o.tumbler=360*seg(t,1.4,3.6);\n up(['collar'],64*seg(t,4.2,6.2));",
    " o.tumbler=360*seg(t,2.6,4.2);\n o.collar=-6*(1-seg(t,1.2,2.6));\n up(['collar'],64*seg(t,4.4,6.2));")
rep(" [0,30,16,720,100],[1.6,33,16,720,100],[3.8,36,24,390,30],",
    " [0,30,16,720,100],[2.6,33,16,720,100],[4.4,36,24,390,30],")
rep(" G.tumbler.visible=t<3.6;\n G.collar.rotation.y=-Math.PI*1.5*seg(t,4.2,6.2);",
    " G.tumbler.visible=t<4.2;\n G.collar.rotation.y=Math.PI*4*seg(t,1.2,2.6);deform(Math.max(0,-o.collar));")

# --- #grip timeline, camera and overlay ---------------------------------------------------
rep("if(anim){window.__anim={FPS,TEND,CUTS};", r"""const TEND_G=12.6;
const gKeys=[[0,18,14,480,0,120],[2.6,18,14,480,0,120],[4.6,10,6,165,44,64],[TEND_G,10,6,165,44,64]];
let gS={};
function applyGrip(t){
 for(const k in OFF)OFF[k]=0;exT=exGoal=1;exMul=1;
 OFF.tumbler=130*(1-seg(t,0.5,2.5));
 const turns=2*seg(t,5.2,10.0),d=3*turns;OFF.collar=-d;G.collar.rotation.y=-Math.PI*2*turns;deform(d);
 let i=0;while(i<gKeys.length-2&&t>gKeys[i+1][0])i++;const a=gKeys[i],b=gKeys[i+1],u=ease((t-a[0])/(b[0]-a[0]));
 const az=lerp(a[1],b[1],u)*Math.PI/180,el=lerp(a[2],b[2],u)*Math.PI/180,dd=lerp(a[3],b[3],u),tx=lerp(a[4],b[4],u),ty=lerp(a[5],b[5],u);
 cam.position.set(tx+Math.sin(az)*Math.cos(el)*dd,ty+Math.sin(el)*dd,Math.cos(az)*Math.cos(el)*dd);ctl.target.set(tx,ty,0);cam.lookAt(tx,ty,0);
 gS={t,turns,d,lab:seg(t,4.6,5.2),arr:seg(t,10.1,10.7)};}
function drawGrip(w,h){
 ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,ov.width,ov.height);if(!ready||!gS.lab)return;
 const s=ov.width/w;ctx.scale(s,s);const A=gS.lab;
 const ink='#0f2a3d',mute='#4a5f6c',line='#8fa3ad',acc='#e8590c';const big=Math.round(w/62),sm=Math.round(big*0.78);
 const P=(x,y)=>{v3.set(x,y,0).project(cam);return[(v3.x+1)/2*w,(1-v3.y)/2*h];};
 const d=gS.d,dl=y=>SLOPE*d*fW(y),cy=OFF.collar;
 const items=[
  ['Clamp collar','Right-hand thread, 3 mm pitch',P(42.1,58+cy),'r'],
  ['20° cone','Turns screwing into a radial push',P(38.7,74.6+cy),'r'],
  ['Silicone ring','Grips the tumbler wall',P(37.6-dl(68.8),68.8),'r'],
  ['PLA finger, 1.8 mm','Bends at the root',P(39.8-dl(58),58),'r'],
  ['Tumbler wall','Ø72 mm steel',P(35.4,46+OFF.tumbler),'l'],
 ];
 ctx.globalAlpha=A;
 ['l','r'].forEach(side=>{
  const col=items.filter(i=>i[3]===side).sort((a,b)=>a[2][1]-b[2][1]);
  const n=col.length,y0=h*0.22,y1=h*0.82;
  col.forEach((it,k)=>{const ly=n===1?(y0+y1)/2:y0+(y1-y0)*k/(n-1);const [x,y]=it[2];
   const ex=side==='r'?w*0.70:w*0.30;
   ctx.strokeStyle=line;ctx.lineWidth=Math.max(1,big/14);ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(ex,ly);ctx.lineTo(side==='r'?ex+big*0.6:ex-big*0.6,ly);ctx.stroke();
   ctx.fillStyle=ink;ctx.beginPath();ctx.arc(x,y,Math.max(2.4,big/6),0,7);ctx.fill();
   ctx.textAlign=side==='r'?'left':'right';const tx=side==='r'?ex+big*0.9:ex-big*0.9;
   ctx.font=`600 ${big}px ${LF},sans-serif`;ctx.fillStyle=ink;ctx.fillText(it[0],tx,ly-big*0.15);
   ctx.font=`400 ${sm}px ${LF},sans-serif`;ctx.fillStyle=mute;ctx.fillText(it[1],tx,ly+sm*1.15);});
 });
 // live readout
 ctx.textAlign='left';const rx=w*0.035,ry=h*0.10;
 ctx.font=`600 ${big}px ${LF},sans-serif`;ctx.fillStyle=ink;ctx.fillText(`Collar: ${gS.turns.toFixed(2)} turns clockwise`,rx,ry);
 ctx.font=`400 ${sm*1.05}px ${LF},sans-serif`;ctx.fillStyle=mute;
 ctx.fillText(`Collar down ${d.toFixed(1)} mm  →  finger tip in ${dTip(d).toFixed(2)} mm`,rx,ry+big*1.35);
 // clamp-force arrows at the silicone ring
 if(gS.arr>0){ctx.globalAlpha=A*gS.arr;const [x,y]=P(37.6-dl(68.8),68.8),[x2,y2]=P(36,68.8);
  ctx.strokeStyle=acc;ctx.fillStyle=acc;ctx.lineWidth=big/5;const L=big*4.2;
  [-1,0,1].forEach(k=>{const yy=y+k*big*1.1,xe=x2+big*0.2;ctx.beginPath();ctx.moveTo(xe+L,yy);ctx.lineTo(xe+big*0.9,yy);ctx.stroke();
   ctx.beginPath();ctx.moveTo(xe,yy);ctx.lineTo(xe+big*1.1,yy-big*0.55);ctx.lineTo(xe+big*1.1,yy+big*0.55);ctx.closePath();ctx.fill();});
  ctx.font=`600 ${sm}px ${LF},sans-serif`;ctx.textAlign='left';ctx.fillText('Clamp force',x2+L*0.35,y-big*2.0);}
 ctx.globalAlpha=1;}
if(anim){window.__anim={FPS,TEND:grip?TEND_G:TEND,CUTS};""")

# --- frame loop: use the grip timeline/overlay ------------------------------------------------
rep("try{applyAnim(fi/FPS);}", "try{grip?applyGrip(fi/FPS):applyAnim(fi/FPS);}")
rep("R.render(scene,cam);drawLabels(...wh);", "R.render(scene,cam);if(grip)drawGrip(...wh);else drawLabels(...wh);")
rep("if(anim&&ready&&!busy&&fi/FPS<=TEND+1e-6)", "const TT=grip?TEND_G:TEND;\n if(anim&&ready&&!busy&&fi/FPS<=TT+1e-6)")
rep("if(fi/FPS>TEND+1e-6)fetch('/done'", "if(fi/FPS>TT+1e-6)fetch('/done'")

open(p, 'w', encoding='utf-8').write(s)
print('patched', len(s))
