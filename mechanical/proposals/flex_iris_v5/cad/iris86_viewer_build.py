r"""
iris86_viewer_build.py — writes out/iris86_viewer.html: a self-contained three.js viewer of the Ø86 iris sub-assembly with the
mesh data embedded (works from file://). Controls: crown angle (moves the sticks), crown lift, explode, half section,
optional ghost tumbler (not part of the model) to see where contact starts.
Run: C:\Python314\python.exe iris86_viewer_build.py   (after iris86_build_freecad.py)
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
mesh = json.loads((OUT / "iris86_mesh.json").read_text(encoding="utf-8"))

HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Iris 86 Viewer</title>
<style>
:root{--bg:#f6f5f2;--panel:#ffffffee;--text:#222;--muted:#666;--line:#ddd}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#1b1b1d;--panel:#26262aee;--text:#eee;--muted:#aaa;--line:#444}}
:root[data-theme="dark"]{--bg:#1b1b1d;--panel:#26262aee;--text:#eee;--muted:#aaa;--line:#444}
html,body{margin:0;height:100%;background:var(--bg);color:var(--text);font:14px/1.4 system-ui,sans-serif;overflow:hidden}
#ui{position:absolute;left:12px;top:12px;width:300px;max-width:calc(100vw - 24px);background:var(--panel);border:1px solid var(--line);
border-radius:10px;padding:12px 14px;box-sizing:border-box}
#ui h1{font-size:15px;margin:0 0 6px} #ui p{margin:4px 0;color:var(--muted);font-size:12px}
label{display:block;margin:8px 0 2px} input[type=range]{width:100%} .row{display:flex;gap:10px;flex-wrap:wrap;margin-top:6px}
.row label{display:flex;gap:4px;align-items:center;margin:0} #read{font-variant-numeric:tabular-nums;margin-top:8px;font-size:13px}
.key span{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 4px 0 8px;vertical-align:-1px}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<div id="ui">
<h1>Flex-stick iris, Ø86</h1>
<p>Crown turns the cam; each stick+bridge unit slides in along its mid-axis.</p>
<label for="ang">Crown angle: <b id="angv">0</b>°</label><input id="ang" type="range" min="0" max="70" step="0.5" value="0">
<label for="exp">Explode</label><input id="exp" type="range" min="0" max="25" step="0.5" value="0">
<div class="row"><label><input id="lift" type="checkbox">Lift crown (unlock)</label><label><input id="cut" type="checkbox">Half section</label></div>
<div class="row"><label>Ghost tumbler <select id="tum"><option value="0">off</option><option>70</option><option>72</option><option>74</option></select></label></div>
<div id="read"></div>
<p class="key"><span style="background:#7F77DD"></span>crown<span style="background:#9a9890"></span>plate<span style="background:#1D9E75"></span>sticks<span style="background:#D4911F"></span>bridges</p>
<p>Ghost tumbler is for reference only (rigid sticks: they pass into it after contact, real sticks bend).</p>
</div>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const D = __DATA__;
const M = D.meta;
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(innerWidth, innerHeight);
renderer.localClippingEnabled = true; document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(getComputedStyle(document.body).backgroundColor);
const cam = new THREE.PerspectiveCamera(35, innerWidth/innerHeight, 1, 2000);
cam.up.set(0,0,1); cam.position.set(170,-200,170);
const ctl = new OrbitControls(cam, renderer.domElement); ctl.target.set(0,0,60); ctl.update();
scene.add(new THREE.HemisphereLight(0xffffff, 0x666666, 1.6));
const sun = new THREE.DirectionalLight(0xffffff, 1.4); sun.position.set(100,-150,250); scene.add(sun);
const clip = new THREE.Plane(new THREE.Vector3(0,1,0), 0);
function geo(name){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(D[name].v,3));
 g.setIndex(D[name].f); g.computeVertexNormals(); return g;}
function mat(c){return new THREE.MeshStandardMaterial({color:c, roughness:.6, metalness:.05, side:THREE.DoubleSide, clippingPlanes:[]});}
const mats=[];
function mk(name,c){const m=mat(c);mats.push(m);const o=new THREE.Mesh(geo(name),m);return o;}
const crown = mk('crown',0x7F77DD); scene.add(crown);
const plate = mk('plate',0x9a9890); scene.add(plate);
const m3 = mk('m3',0x555555); scene.add(m3);
const units=[];
const sg=geo('stick'), bg=geo('bridge'), pg=geo('pin'), s0=geo('m2_0'), s1=geo('m2_1');
for(let k=0;k<4;k++){
  const grp=new THREE.Group(), slide=new THREE.Group(); grp.rotation.z=M.mid[k]*Math.PI/180; grp.add(slide);
  const ms=mat(0x1D9E75), mb=mat(0xD4911F), mp=mat(0x555555); mats.push(ms,mb,mp);
  const st=new THREE.Mesh(sg,ms), br=new THREE.Mesh(bg,mb), pin=new THREE.Mesh(pg,mp), a=new THREE.Mesh(s0,mp), b=new THREE.Mesh(s1,mp);
  slide.add(st); const low=new THREE.Group(); low.add(br,pin,a,b); slide.add(low); scene.add(grp); units.push({slide,st,low});
}
let ghost=null;
const $=id=>document.getElementById(id);
function update(){
  const ang=+$('ang').value, u=ang/M.theta_max*M.u_max, e=+$('exp').value;
  $('angv').textContent=ang.toFixed(1);
  crown.rotation.z=ang*Math.PI/180; crown.position.z=($('lift').checked?M.lift:0)-2*e;
  m3.position.z=2*e;
  for(const U of units){U.slide.position.x=-u; U.st.position.z=e; U.low.position.z=-e;}
  for(const m of mats) m.clippingPlanes=$('cut').checked?[clip]:[];
  const D_t=+$('tum').value; let txt=`Stick travel u = ${u.toFixed(2)} mm`;
  if(ghost){scene.remove(ghost);ghost=null;}
  if(D_t){
    const g=new THREE.CylinderGeometry(D_t/2,D_t/2,120,96,1,true); g.rotateX(Math.PI/2); g.translate(0,0,M.z_plate_top+60);
    ghost=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:0x378ADD,transparent:true,opacity:.25,side:THREE.DoubleSide,
      depthWrite:false,clippingPlanes:$('cut').checked?[clip]:[]})); scene.add(ghost);
    const uc=37.5-D_t/2, ac=uc/M.u_max*M.theta_max;
    txt+=`<br>Ø${D_t}: first contact at ${ac.toFixed(0)}° (u ${uc.toFixed(1)} mm)`;
    txt+= u>uc? `<br>clamp ≈ ${(214*(u-uc)).toFixed(0)} N (214 N/mm, beam estimate)` : `<br>gap at stick middle ${(uc-u).toFixed(2)} mm`;
  }
  $('read').innerHTML=txt;
}
for(const id of ['ang','exp','lift','cut','tum']) $(id).addEventListener('input',update);
update();
addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
(function loop(){requestAnimationFrame(loop);renderer.render(scene,cam);})();
</script></body></html>
"""
(OUT / "iris86_viewer.html").write_text(HTML.replace("__DATA__", json.dumps(mesh, separators=(",", ":"))), encoding="utf-8")
print("viewer written", round((OUT / "iris86_viewer.html").stat().st_size / 1e6, 2), "MB")
