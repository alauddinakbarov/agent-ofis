"""Nega shunday? pilot 01 v2 — After Effects loyihasini yig'uvchi .jsx generatori.

Blender qatlamlari (renders/S*/obj|water|glass/f_####.png) + qog'oz foni + ovoz -> AE kompozit:
 - 3D qatlamlar MULTIPLY rejimida qog'ozga "chiziladi", Turbulent Displace = qalam titrashi (har 4 kadr)
 - subtitr tepada so'zma-so'z (Source Text hold keyframe'lari), kalit so'z qizil ramkada
 - raqamli yorliqlar 01..: Null (Blender'dan hisoblangan ekran nuqtasi) + leader chiziq (Trim Paths bilan chiziladi)
 - hisoblagichlar (Slider Control + Source Text expression), manba yozuvi, logo + CTA
 - render: AE ichki H.264
Ishga tushirish: python3 build_ae.py ANCHOR_DIR OUT_JSX   (ANCHOR_DIR: S*_anchors.json)
"""
import json, os, sys
from PIL import ImageFont

AD = sys.argv[1]; OUT = sys.argv[2]
FD = os.environ.get("NS_FONTS", "/tmp/ns/fonts")
W, H, FPS = 1080, 1920, 30
SAFE_T, SAFE_B, SAFE_S = 270, 1920 - 672, 65
BASE = "~/AgentOfis/nega/ns01v2"

PAPER, INK, INK2, GRID, RED, MUTE = "FAF8F3", "2B2B2B", "5A5A5A", "D9D6CE", "C8102E", "C8C5BE"
def rgb(h): return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]

F_SUB = ImageFont.truetype(os.path.join(FD, "BarlowCondensed-Bold.ttf"), 76)
ASC = F_SUB.getmetrics()[0]

# (sahna, start kadr, kadrlar, qatlamlar, masshtab, dy)
SC = [("S1", 0, 78, ["obj", "water"], 0.80, 110),
      ("S2", 78, 78, ["obj"], 0.95, 60),
      ("S3", 156, 84, ["obj"], 1.0, 60),
      ("S4", 240, 78, ["obj"], 0.92, 70),
      ("S5", 318, 78, ["obj", "water", "glass"], 0.92, 60),
      ("S6", 396, 39, ["obj"], 0.62, -70)]
TOTAL = 435
SUBS = [(0, 78, "Muz qattiq va og'ir ko'rinadi. Nega cho'kmaydi?", {6}),
        (78, 156, "Bir xil hajmda muz suvdan yengilroq.", {5}),
        (156, 240, "Muzlaganda molekulalar olti burchakli panjara quradi.", {2, 3}),
        (240, 318, "Panjara ichi bo'sh — shuning uchun zichligi kam.", {2}),
        (318, 396, "Zichligi kam narsa suzadi: muz ham, aysberg ham.", {3})]
# yorliqlar: (sahna, anchor, raqam, matn, label nuqtasi, boshlanish kadri (sahnaga nisbatan), rang)
LABELS = [("S1", "top", "01", "~10% suv ustida", (720, 600), 14, INK),
          ("S1", "under", "02", "~90% suv ostida", (640, 1215), 30, RED),
          ("S3", "ring", "01", "olti burchakli halqa", (600, 600), 24, RED),
          ("S4", "liq", "01", "SUV · 46 ta molekula", (560, 585), 10, INK),
          ("S4", "ice", "02", "MUZ · 42 ta, ichi bo'sh", (560, 1225), 26, RED),
          ("S5", "under", "01", "≈ 91,7% suv ostida", (600, 1215), 22, RED),
          ("S5", "top", "02", "≈ 8,3% suvdan chiqib turadi", (520, 600), 40, INK)]
SOURCES = {"S1": "Manba: USGS", "S2": "Manba: Lumen/OpenStax Chemistry", "S3": "Muz Ih: O···O ≈ 2,76 Å (model)",
           "S4": "Bir xil hajm, sxema. Manba: PSU MATSE 81", "S5": "Hisob: Arximed qonuni, chuchuk suv · 0,9168 ÷ 0,9998 ≈ 0,917"}

def tf(S, p):
    s, dy = next((x[4], x[5]) for x in SC if x[0] == S)
    return [round(540 + (p[0] - 540) * s, 1), round(960 + (p[1] - 960) * s + dy, 1)]

J = []
def js(x): return json.dumps(x, ensure_ascii=False)
J.append(r"""
var LOG=[]; function log(s){LOG.push(String(s));}
function C(h){return [parseInt(h.substr(0,2),16)/255,parseInt(h.substr(2,2),16)/255,parseInt(h.substr(4,2),16)/255];}
var FPS=30, BASE="%s";
function T(f){return f/FPS;}
function mkText(comp,str,font,size,col,pos,just,t0,t1,name){
  var l=comp.layers.addText(str); if(name) l.name=name;
  var p=l.property("ADBE Text Properties").property("ADBE Text Document"); var d=p.value;
  d.resetCharStyle(); d.font=font; d.fontSize=size; d.fillColor=C(col); d.applyFill=true; d.applyStroke=false;
  d.justification=just; p.setValue(d);
  l.property("ADBE Transform Group").property("ADBE Position").setValue(pos);
  l.inPoint=T(t0); l.outPoint=T(t1); return l;}
function shapeLayer(comp,name,t0,t1){var l=comp.layers.addShape(); l.name=name;
  l.property("ADBE Transform Group").property("ADBE Position").setValue([0,0]); l.inPoint=T(t0); l.outPoint=T(t1); return l;}
function grp(l){return l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");}
function stroke(g,col,w){var s=g.addProperty("ADBE Vector Graphic - Stroke"); s.property("ADBE Vector Stroke Color").setValue(C(col)); s.property("ADBE Vector Stroke Width").setValue(w); return s;}
function fill(g,col){var s=g.addProperty("ADBE Vector Graphic - Fill"); s.property("ADBE Vector Fill Color").setValue(C(col)); return s;}
function rect(g,c,sz){var r=g.addProperty("ADBE Vector Shape - Rect"); r.property("ADBE Vector Rect Position").setValue(c); r.property("ADBE Vector Rect Size").setValue(sz); return r;}
function ell(g,c,sz){var r=g.addProperty("ADBE Vector Shape - Ellipse"); r.property("ADBE Vector Ellipse Position").setValue(c); r.property("ADBE Vector Ellipse Size").setValue(sz); return r;}
function fadeIn(l,t0,n){var o=l.property("ADBE Transform Group").property("ADBE Opacity"); var v=o.value; o.setValueAtTime(T(t0),0); o.setValueAtTime(T(t0+n),v);}
function importSeq(path){var io=new ImportOptions(new File(path)); io.sequence=true; io.forceAlphabetical=true;
  var it=app.project.importFile(io); it.mainSource.conformFrameRate=FPS; return it;}
try{
app.beginSuppressDialogs();
app.newProject();
var fontsOK={};
try{ var fl=["BarlowCondensed-Bold","BarlowCondensed-SemiBold","JetBrainsMono-Bold","Inter-Medium"];
  for(var i=0;i<fl.length;i++){fontsOK[fl[i]]=app.fonts.getFontsByPostScriptName(fl[i]).length;} }catch(e){log("fonts api: "+e);}
log("fonts "+fontsOK.toSource());
var FB=(fontsOK["BarlowCondensed-Bold"]>0)?"BarlowCondensed-Bold":"Arial-BoldMT";
var FS=(fontsOK["BarlowCondensed-SemiBold"]>0)?"BarlowCondensed-SemiBold":"Arial-BoldMT";
var FM=(fontsOK["JetBrainsMono-Bold"]>0)?"JetBrainsMono-Bold":"Menlo-Bold";
var FI=(fontsOK["Inter-Medium"]>0)?"Inter-Medium":"Helvetica";
var comp=app.project.items.addComp("NS01_v2",1080,1920,1,%f,FPS);
comp.bgColor=C("%s");
var paper=app.project.importFile(new ImportOptions(new File(BASE+"/assets/paper.png")));
var pl=comp.layers.add(paper); pl.name="paper";
var snd=app.project.importFile(new ImportOptions(new File(BASE+"/assets/sfx.wav")));
comp.layers.add(snd).name="sfx";
""" % (BASE, TOTAL / FPS, PAPER))

# 3D qatlamlar
for S, f0, n, layers, s, dy in SC:
    for ly in layers:
        J.append(f"""
var it=importSeq(BASE+"/renders/{S}/{ly}/f_0001.png"); var L=comp.layers.add(it); L.name="{S}_{ly}";
L.startTime=T({f0}); L.inPoint=T({f0}); L.outPoint=T({f0 + n});
L.property("ADBE Transform Group").property("ADBE Scale").setValue([{s * 100},{s * 100}]);
L.property("ADBE Transform Group").property("ADBE Position").setValue([540,{960 + dy}]);
L.blendingMode=BlendingMode.MULTIPLY;
{'L.property("ADBE Transform Group").property("ADBE Opacity").setValue(42);' if ly == 'water' else ''}
try{{var td=L.property("ADBE Effect Parade").addProperty("ADBE Turbulent Displace");
  td.property("ADBE Turbulent Displace-0002").setValue(2.2); td.property("ADBE Turbulent Displace-0003").setValue(14);
  td.property("ADBE Turbulent Displace-0006").expression="posterizeTime(7.5); seedRandom(index,false); random(0,720)";
}}catch(e){{log("turb {S}: "+e);}}
fadeIn(L,{f0},3);
""")
    if S in SOURCES:
        J.append(f'var sl=mkText(comp,{js(SOURCES[S])},FI,26,"{INK2}",[{W - SAFE_S},{SAFE_B + 50}],ParagraphJustification.RIGHT_JUSTIFY,{f0},{f0 + n});\n')

# S2 hisoblagichlar
for side, val, x, col in (("SUV", 0.9998, 300, INK), ("MUZ", 0.9168, 780, RED)):
    J.append(f"""
mkText(comp,"{side} · 1 sm³",FS,44,"{col}",[{x},640],ParagraphJustification.CENTER_JUSTIFY,90,156);
var cl=mkText(comp,"0,0000 g",FM,58,"{col}",[{x},712],ParagraphJustification.CENTER_JUSTIFY,90,156);
var sl2=cl.property("ADBE Effect Parade").addProperty("ADBE Slider Control");
var sv=sl2.property(1); sv.setValueAtTime(T(90),0); sv.setValueAtTime(T(120),{val});
cl.property("ADBE Text Properties").property("ADBE Text Document").expression="var v=effect(1)(1).value; v.toFixed(4).replace('.',',')+' g'";
""")
J.append(f'mkText(comp,"0 °C",FM,34,"{INK2}",[540,780],ParagraphJustification.CENTER_JUSTIFY,96,156);\n')
# S3 legenda
leg = [("O — kislorod", INK, 0), ("H — vodorod", INK, 1), ("- - - vodorod bog'i", INK, 2), ("● bitta olti burchak", RED, 3)]
for t, col, i in leg:
    x = SAFE_S + 20 + (i % 2) * 470; y = SAFE_B - 70 + (i // 2) * 52
    J.append(f'mkText(comp,{js(t)},FS,40,"{col}",[{x},{y}],ParagraphJustification.LEFT_JUSTIFY,170,240);\n')
# S6 logo + CTA
J.append(f"""
var lg=mkText(comp,"NEGA SHUNDAY?",FB,120,"{INK}",[540,1180],ParagraphJustification.CENTER_JUSTIFY,400,435); fadeIn(lg,400,6);
var ct=mkText(comp,"Keyingi savolingizni izohda yozing",FS,46,"{RED}",[540,1250],ParagraphJustification.CENTER_JUSTIFY,410,435); fadeIn(ct,410,6);
""")

# subtitrlar
for t0, t1, text, key in SUBS:
    words = text.split(); n = len(words); dur = (t1 - t0) * 0.78
    lines, line, wl = [], [], 0
    for i, w in enumerate(words):
        ww = F_SUB.getlength(w + " ")
        if wl + ww > W - 2 * SAFE_S - 20 and line:
            lines.append(line); line, wl = [], 0
        line.append((i, w, ww)); wl += ww
    lines.append(line)
    y = SAFE_T + 30
    for ln in lines:
        tot = sum(x[2] for x in ln); x = (W - tot) / 2
        for i, w, ww in ln:
            ton = t0 + int(i / n * dur); toff = t0 + int((i + 1) / n * dur)
            final = RED if i in key else INK2
            J.append(f"""
var wl_=mkText(comp,{js(w)},FB,76,"{MUTE}",[{x:.1f},{y + ASC}],ParagraphJustification.LEFT_JUSTIFY,{t0},{t1});
var st=wl_.property("ADBE Text Properties").property("ADBE Text Document");
var d0=st.value; d0.fillColor=C("{MUTE}"); st.setValueAtTime(T({t0}),d0);
var d1=st.value; d1.fillColor=C("{RED if i in key else INK}"); st.setValueAtTime(T({ton}),d1);
var d2=st.value; d2.fillColor=C("{final}"); st.setValueAtTime(T({toff}),d2);
""")
            if i in key:
                bw = F_SUB.getlength(w)
                cx, cy = x + bw / 2, y + 40
                J.append(f"""
var kb=shapeLayer(comp,"key_{t0}_{i}",{ton},{t1}); var g=grp(kb);
rect(g,[{cx:.1f},{cy}],[{bw + 20:.1f},92]); stroke(g,"{RED}",3);
var g2=grp(kb); ell(g2,[{x - 10:.1f},{cy - 46}],[10,10]); ell(g2,[{x + bw + 10:.1f},{cy - 46}],[10,10]);
ell(g2,[{x - 10:.1f},{cy + 46}],[10,10]); ell(g2,[{x + bw + 10:.1f},{cy + 46}],[10,10]); fill(g2,"{RED}");
var ks=kb.property("ADBE Transform Group").property("ADBE Scale"); kb.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([{cx:.1f},{cy}]);
kb.property("ADBE Transform Group").property("ADBE Position").setValue([{cx:.1f},{cy}]);
ks.setValueAtTime(T({ton}),[120,120]); ks.setValueAtTime(T({ton + 4}),[100,100]);
""")
            x += ww
        y += 96

# yorliqlar (Blender'dan hisoblangan nuqtalar)
for S, key, num, text, (lx, ly), d0, col in LABELS:
    f0, n = next((x[1], x[2]) for x in SC if x[0] == S)
    A = json.load(open(os.path.join(AD, f"{S}_anchors.json")))[key]
    times, vals = [], []
    for k in range(0, len(A), 2):
        times.append(round((f0 + k) / FPS, 4)); vals.append(tf(S, A[k]))
    right = lx < 540
    tx = lx + 40 if right else lx - 40
    J.append(f"""
var nl=comp.layers.addNull(); nl.name="A_{S}_{key}"; nl.inPoint=T({f0}); nl.outPoint=T({f0 + n}); nl.enabled=false;
nl.property("ADBE Transform Group").property("ADBE Position").setValuesAtTimes({js(times)},{js(vals)});
var ll=shapeLayer(comp,"lead_{S}_{key}",{f0 + d0},{f0 + n}); var g=grp(ll);
var pth=g.addProperty("ADBE Vector Shape - Group");
pth.property("ADBE Vector Shape").expression="var a=thisComp.layer('A_{S}_{key}').transform.position; createPath([a,[{lx},{ly}]],[],[],false)";
stroke(g,"{col}",3);
var tr=g.addProperty("ADBE Vector Filter - Trim"); var te=tr.property("ADBE Vector Trim End"); te.setValueAtTime(T({f0 + d0}),0); te.setValueAtTime(T({f0 + d0 + 8}),100);
var g3=grp(ll); var dot=ell(g3,[0,0],[14,14]); fill(g3,"{col}");
dot.property("ADBE Vector Ellipse Position").expression="thisComp.layer('A_{S}_{key}').transform.position";
var g4=grp(ll); ell(g4,[{lx},{ly}],[52,52]); stroke(g4,"{col}",3); fill(g4,"{PAPER}");
var nt=mkText(comp,"{num}",FM,26,"{col}",[{lx},{ly + 9}],ParagraphJustification.CENTER_JUSTIFY,{f0 + d0 + 6},{f0 + n});
var lt=mkText(comp,{js(text)},FS,44,"{col}",[{tx},{ly + 15}],{'ParagraphJustification.LEFT_JUSTIFY' if right else 'ParagraphJustification.RIGHT_JUSTIFY'},{f0 + d0 + 8},{f0 + n});
fadeIn(lt,{f0 + d0 + 8},5);
""")

J.append(r"""
app.project.save(new File(BASE+"/ae/NS01_v2.aep")); log("saved");
var rq=app.project.renderQueue.items.add(comp); var om=rq.outputModule(1); var tl=om.templates; var pick=null;
for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0 && tl[i].indexOf("15")>0){pick=tl[i];break;} }
if(!pick) for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0){pick=tl[i];break;} }
if(pick) om.applyTemplate(pick); log("template "+pick);
om.file=new File(BASE+"/out/NS01_v2_ae.mp4");
app.project.renderQueue.render(); log("rendered");
app.project.save();
}catch(e){log("ERR "+e.toString()+" line "+e.line);}
try{var lf=new File(BASE+"/ae/build_log.txt"); lf.encoding="UTF-8"; lf.open("w"); lf.write(LOG.join("\n")); lf.close();}catch(e){}
LOG.join("\n");
""")
open(OUT, "w", encoding="utf-8").write("".join(J))
print("jsx", OUT, len("".join(J)))
