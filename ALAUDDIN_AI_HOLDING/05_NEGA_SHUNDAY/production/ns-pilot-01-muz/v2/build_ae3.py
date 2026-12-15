"""Nega shunday? pilot 01 v2 (boyitilgan, 10 kadr) — After Effects loyihasi generatori (.jsx).

Qatlam tartibi (pastdan): qog'oz -> fill (Multiply) -> shtrix-soya (hatch, shade precomp bilan Luma Inverted matte)
 -> suv -> stakan -> kontur (Linear Wipe bilan chizilib chiqadi + Turbulent Displace titrash) -> fx -> grafika.
Grafika: subtitr (so'zma-so'z), yorliqlar (3D nuqtaga ulangan Null + leader), hisoblagichlar, masshtab chiziqlari,
✗/✓ kartasi, formula (yozilib chiqadi), logo + CTA. Render: AE ichki H.264.
python3 build_ae3.py ANCHOR_DIR OUT_JSX
"""
import json, os, sys
from PIL import ImageFont

AD, OUT = sys.argv[1], sys.argv[2]
FD = os.environ.get("NS_FONTS", "/tmp/ns/fonts")
W, H, FPS = 1080, 1920, 30
SAFE_T, SAFE_B, SAFE_S = 270, 1920 - 672, 65
BASE = "~/AgentOfis/nega/ns01v2"
PAPER, INK, INK2, RED, MUTE = "FAF8F3", "2B2B2B", "5A5A5A", "C8102E", "C8C5BE"
F_SUB = ImageFont.truetype(os.path.join(FD, "BarlowCondensed-Bold.ttf"), 76); ASC = F_SUB.getmetrics()[0]

SHOTS = [  # (kadr, qatlamlar, suv shaffofligi)
    ("K1", ["fill", "shade", "water", "line", "fx"], 82),
    ("K2", ["fill", "shade", "water", "line", "fx"], 50),
    ("K3", ["fill", "shade", "water", "glass", "line"], 45),
    ("K4", ["fill", "shade", "line"], 0),
    ("K5", ["fill", "shade", "line"], 0),
    ("K6", ["fill", "shade", "line"], 0),
    ("K7", ["fill", "shade", "line"], 0),
    ("K8", ["fill", "shade", "line"], 0),
    ("K9", ["fill", "shade", "water", "line"], 62),
    ("K10", ["fill", "shade", "line"], 0)]
TM = json.load(open(os.environ.get("NS_TIMING", os.path.join(os.path.dirname(os.path.abspath(__file__)), "timing.json"))))
START = {k: v[0] for k, v in TM["shots"].items()}; TOTAL = TM["total"]
def span(k): return tuple(TM["shots"][k])

SUBS = [("K1", "Muz qattiq va og'ir ko'rinadi.", {3}),
        ("K2", "Lekin aysbergning 90% suv ostida.", {2}),
        ("K3", "Stakandagi muz ham xuddi shunday suzadi.", {5}),
        ("K4", "Bir xil hajmda muz suvdan yengil.", {5}),
        ("K5", "Demak, muz og'ir emas — yengil.", {5}),
        ("K6", "Sababi — muzning ichki tuzilishida.", {3}),
        ("K7", "Muzlaganda molekulalar olti burchak quradi.", {3, 4}),
        ("K8", "Panjara ichi bo'sh: molekulalar kamroq sig'adi.", {2}),
        ("K9", "Zichligi kam narsa suzadi.", {1})]
LABELS = [  # (kadr, anchor, raqam, matn, label nuqtasi, kechikish, rang)
    ("K2", "under", "01", "suv ostidagi qism", (250, 1040), 14, RED),
    ("K3", "under", "01", "≈ 91,7% suv ostida", (620, 1215), 10, RED),
    ("K3", "top", "02", "≈ 8,3% ustida", (560, 610), 22, INK),
    ("K5", "water", "01", "SUV · 1 sm³", (330, 620), 4, INK),
    ("K5", "ice", "02", "MUZ · 1 sm³", (760, 620), 8, RED),
    ("K6", "corner", "01", "muz kubi burchagi, qirov", (330, 1060), 8, INK),
    ("K7", "ring", "01", "olti burchakli halqa", (600, 600), 20, RED),
    ("K8", "liq", "01", "SUV · 46 ta", (110, 545), 6, INK),
    ("K8", "ice", "02", "MUZ · 42 ta", (970, 545), 18, RED),
    ("K9", "wl", "01", "suv chizig'i", (700, 610), 8, RED)]
SOURCES = {"K1": "Manba: USGS", "K2": "Manba: USGS (~90% suv ostida)", "K3": "Hisob: 0,9168 ÷ 0,9998 ≈ 0,917 (chuchuk suv)",
           "K4": "Manba: Lumen/OpenStax Chemistry, 0 °C", "K6": "Masshtab: kub qirrasi ~3 sm deb olingan",
           "K7": "Muz Ih modeli: O···O ≈ 2,77 Å", "K8": "Sxema. Hisob: 0,9998 ÷ 0,9168 ≈ 1,09", "K9": "Manba: USGS; Lumen/OpenStax"}

def A(k, key): return json.load(open(os.path.join(AD, k + "_anchors.json")))[key]
def js(x): return json.dumps(x, ensure_ascii=False)
J = []
J.append(r"""
var LOG=[]; function log(s){LOG.push(String(s));}
function C(h){return [parseInt(h.substr(0,2),16)/255,parseInt(h.substr(2,2),16)/255,parseInt(h.substr(4,2),16)/255];}
var FPS=30, BASE="%s"; function T(f){return f/FPS;}
function P(l,n){return l.property("ADBE Transform Group").property(n);}
function mkText(comp,str,font,size,col,pos,just,t0,t1,name){
  var l=comp.layers.addText(str); if(name) l.name=name;
  var p=l.property("ADBE Text Properties").property("ADBE Text Document"); var d=p.value;
  d.resetCharStyle(); d.font=font; d.fontSize=size; d.fillColor=C(col); d.applyFill=true; d.applyStroke=false; d.justification=just; p.setValue(d);
  P(l,"ADBE Position").setValue(pos); l.inPoint=T(t0); l.outPoint=T(t1); return l;}
function shapeLayer(comp,name,t0,t1){var l=comp.layers.addShape(); l.name=name; P(l,"ADBE Position").setValue([0,0]); l.inPoint=T(t0); l.outPoint=T(t1); return l;}
function grp(l){return l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");}
function stroke(g,col,w){var s=g.addProperty("ADBE Vector Graphic - Stroke"); s.property("ADBE Vector Stroke Color").setValue(C(col)); s.property("ADBE Vector Stroke Width").setValue(w); return s;}
function fill(g,col){var s=g.addProperty("ADBE Vector Graphic - Fill"); s.property("ADBE Vector Fill Color").setValue(C(col)); return s;}
function rect(g,c,sz,rd){var r=g.addProperty("ADBE Vector Shape - Rect"); r.property("ADBE Vector Rect Position").setValue(c); r.property("ADBE Vector Rect Size").setValue(sz); if(rd) r.property("ADBE Vector Rect Roundness").setValue(rd); return r;}
function ell(g,c,sz){var r=g.addProperty("ADBE Vector Shape - Ellipse"); r.property("ADBE Vector Ellipse Position").setValue(c); r.property("ADBE Vector Ellipse Size").setValue(sz); return r;}
function pathExpr(g,expr){var p=g.addProperty("ADBE Vector Shape - Group"); p.property("ADBE Vector Shape").expression=expr; return p;}
function trimIn(g,t0,n){var tr=g.addProperty("ADBE Vector Filter - Trim"); var te=tr.property("ADBE Vector Trim End"); te.setValueAtTime(T(t0),0); te.setValueAtTime(T(t0+n),100);}
function fadeIn(l,t0,n){var o=P(l,"ADBE Opacity"); var v=o.value; o.setValueAtTime(T(t0),0); o.setValueAtTime(T(t0+n),v);}
function centerAt(l,c){P(l,"ADBE Anchor Point").setValue(c); P(l,"ADBE Position").setValue(c);}
function popIn(l,t0){var s=P(l,"ADBE Scale"); s.setValueAtTime(T(t0),[70,70]); s.setValueAtTime(T(t0+4),[108,108]); s.setValueAtTime(T(t0+7),[100,100]);}
function importSeq(path){var io=new ImportOptions(new File(path)); io.sequence=true; io.forceAlphabetical=true; var it=app.project.importFile(io); it.mainSource.conformFrameRate=FPS; return it;}
function importOne(path){return app.project.importFile(new ImportOptions(new File(path)));}
function nullTrack(comp,name,t0,t1,times,vals){var n=comp.layers.addNull(); n.name=name; n.inPoint=T(t0); n.outPoint=T(t1); n.enabled=false; P(n,"ADBE Position").setValuesAtTimes(times,vals); return n;}
function counter(comp,t0,t1,pos,size,col,v0,v1,dec,suffix,c0,c1){
  var l=mkText(comp,"0",FM,size,col,pos,ParagraphJustification.CENTER_JUSTIFY,t0,t1);
  var s=l.property("ADBE Effect Parade").addProperty("ADBE Slider Control").property(1); s.setValueAtTime(T(c0),v0); s.setValueAtTime(T(c1),v1);
  l.property("ADBE Text Properties").property("ADBE Text Document").expression="var v=effect(1)(1).value; v.toFixed("+dec+").replace('.',',')+'"+suffix+"'";
  return l;}
try{
app.beginSuppressDialogs(); try{app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);}catch(e){} app.newProject();
var fontsOK={}; try{var fl=["BarlowCondensed-Bold","BarlowCondensed-SemiBold","JetBrainsMono-Bold","Inter-Medium"];
  for(var i=0;i<fl.length;i++){fontsOK[fl[i]]=app.fonts.getFontsByPostScriptName(fl[i]).length;}}catch(e){log("fonts api: "+e);}
log("fonts "+fontsOK.toSource());
var FB=(fontsOK["BarlowCondensed-Bold"]>0)?"BarlowCondensed-Bold":"Arial-BoldMT";
var FS=(fontsOK["BarlowCondensed-SemiBold"]>0)?"BarlowCondensed-SemiBold":"Arial-BoldMT";
var FM=(fontsOK["JetBrainsMono-Bold"]>0)?"JetBrainsMono-Bold":"Menlo-Bold";
var FI=(fontsOK["Inter-Medium"]>0)?"Inter-Medium":"Helvetica";
var comp=app.project.items.addComp("NS01_v2",1080,1920,1,%f,FPS); comp.bgColor=C("%s");
comp.layers.add(importOne(BASE+"/assets/paper.png")).name="paper";
comp.layers.add(importOne(BASE+"/assets/mix_v3.wav")).name="diktor+sfx";
var HATCH=importOne(BASE+"/assets/hatch.png");
var WHITE=null;
""" % (BASE, TOTAL / FPS, PAPER))

for k, layers, wop in SHOTS:
    f0, f1 = span(k)
    for ly in layers:
        if ly == "shade":  # shade -> oq fon ustida precomp -> hatch uchun luma inverted matte
            J.append(f"""
var sp=app.project.items.addComp("shade_{k}",1080,1920,1,{(f1 - f0) / FPS},FPS);
sp.layers.addSolid([1,1,1],"white",1080,1920,1);
sp.layers.add(importSeq(BASE+"/renders4/{k}/shade/f_0001.png"));
var mt=comp.layers.add(sp); mt.startTime=T({f0}); mt.inPoint=T({f0}); mt.outPoint=T({f1});
var ht=comp.layers.add(HATCH); ht.inPoint=T({f0}); ht.outPoint=T({f1}); ht.blendingMode=BlendingMode.MULTIPLY; P(ht,"ADBE Opacity").setValue(45);
ht.moveBefore(mt);
try{{ht.setTrackMatte(mt,TrackMatteType.LUMA_INVERTED);}}catch(e){{try{{ht.trackMatteType=TrackMatteType.LUMA_INVERTED;}}catch(e2){{log("matte {k}: "+e2);}}}}
""")
            continue
        J.append(f"""
var L=comp.layers.add(importSeq(BASE+"/renders4/{k}/{ly}/f_0001.png")); L.name="{k}_{ly}";
L.startTime=T({f0}); L.inPoint=T({f0}); L.outPoint=T({f1});
""")
        if ly == "fill":
            J.append("L.blendingMode=BlendingMode.MULTIPLY;\n")
        if ly == "water":
            J.append(f'P(L,"ADBE Opacity").setValue({wop}); L.blendingMode=BlendingMode.MULTIPLY;\n')
        if ly in ("line", "glass"):
            J.append(f"""
try{{var td=L.property("ADBE Effect Parade").addProperty("ADBE Turbulent Displace");
 td.property("ADBE Turbulent Displace-0002").setValue(2.0); td.property("ADBE Turbulent Displace-0003").setValue(14);
 td.property("ADBE Turbulent Displace-0006").expression="posterizeTime(7.5); seedRandom(index,false); random(0,720)";}}catch(e){{log("turb {k}: "+e);}}
try{{var lw=L.property("ADBE Effect Parade").addProperty("ADBE Linear Wipe"); var tc=lw.property("ADBE Linear Wipe-0001");
 lw.property("ADBE Linear Wipe-0002").setValue(200); lw.property("ADBE Linear Wipe-0003").setValue(60);
 tc.setValueAtTime(T({f0}),100); tc.setValueAtTime(T({f0 + 9}),0);}}catch(e){{log("wipe {k}: "+e);}}
""")
    if k in SOURCES:
        J.append(f'mkText(comp,{js(SOURCES[k])},FI,26,"{INK2}",[{W - SAFE_S},{SAFE_B + 50}],ParagraphJustification.RIGHT_JUSTIFY,{f0},{f1});\n')

# --- kadrga xos grafika ---
f0, f1 = span("K1")
J.append(f"""
var c1=counter(comp,{f0 + 8},{f1},[850,800],110,"{INK}",0,10,0,"%",{f0 + 8},{f0 + 30}); c1.name="pct10";
var t1=mkText(comp,"~ SUV USTIDA",FS,40,"{INK2}",[850,860],ParagraphJustification.CENTER_JUSTIFY,{f0 + 14},{f1}); fadeIn(t1,{f0 + 14},6);
""")
f0, f1 = span("K2")
J.append(f'var c2=counter(comp,{f0 + 4},{f1},[300,{SAFE_B - 20}],120,"{RED}",0,90,0,"%",{f0 + 4},{f0 + 34});\n')
f0, f1 = span("K4")
for side, val, x, col, key in (("SUV", 0.9998, 780, INK, "water"), ("MUZ", 0.9168, 300, RED, "ice")):
    J.append(f"""
mkText(comp,"{side} · 1 sm³",FS,44,"{col}",[{x},640],ParagraphJustification.CENTER_JUSTIFY,{f0 + 6},{f1});
counter(comp,{f0 + 6},{f1},[{x},712],58,"{col}",0,{val},4," g",{f0 + 6},{f0 + 30});
""")
f0, f1 = span("K5")
J.append(f"""
var cx=shapeLayer(comp,"wrong",{f0 + 6},{f1}); var g=grp(cx); rect(g,[540,1080],[520,96],14); stroke(g,"{INK}",3); fill(g,"{PAPER}"); centerAt(cx,[540,1080]);
var tw=mkText(comp,"✗  Muz og'irroq",FB,62,"{INK}",[540,1102],ParagraphJustification.CENTER_JUSTIFY,{f0 + 6},{f1}); popIn(cx,{f0 + 6});
var sk=shapeLayer(comp,"strike",{f0 + 16},{f1}); var g=grp(sk); pathExpr(g,"createPath([[300,1080],[780,1080]],[],[],false)"); stroke(g,"{RED}",7); trimIn(g,{f0 + 16},6);
var ok=shapeLayer(comp,"right",{f0 + 26},{f1}); var g=grp(ok); rect(g,[540,1200],[560,96],14); stroke(g,"{RED}",4); fill(g,"{PAPER}"); centerAt(ok,[540,1200]); popIn(ok,{f0 + 26});
mkText(comp,"✓  Muz yengilroq",FB,62,"{RED}",[540,1222],ParagraphJustification.CENTER_JUSTIFY,{f0 + 26},{f1});
""")
def scalebar(k, text, d0):
    f0, f1 = span(k); a0, a1 = A(k, "bar0"), A(k, "bar1")
    tm = [round((f0 + i) / FPS, 4) for i in range(0, len(a0), 2)]
    J.append(f"""
nullTrack(comp,"B0_{k}",{f0},{f1},{js(tm)},{js(a0[::2])}); nullTrack(comp,"B1_{k}",{f0},{f1},{js(tm)},{js(a1[::2])});
var sb=shapeLayer(comp,"bar_{k}",{f0 + d0},{f1}); var g=grp(sb);
pathExpr(g,"var a=thisComp.layer('B0_{k}').transform.position, b=thisComp.layer('B1_{k}').transform.position; var n=mul(normalize([b[1]-a[1],a[0]-b[0]]),14); createPath([add(a,n),sub(a,n),a,b,sub(b,n),add(b,n)],[],[],false)");
stroke(g,"{RED}",4); trimIn(g,{f0 + d0},8);
var st=mkText(comp,{js(text)},FM,34,"{RED}",[0,0],ParagraphJustification.CENTER_JUSTIFY,{f0 + d0 + 6},{f1});
P(st,"ADBE Position").expression="var a=thisComp.layer('B0_{k}').transform.position, b=thisComp.layer('B1_{k}').transform.position; add(div(add(a,b),2),[0,-34])";
fadeIn(st,{f0 + d0 + 6},5);
""")
scalebar("K6", "1 mm", 14)
scalebar("K7", "≈ 0,28 nm", 30)
f0, f1 = span("K7")
for t, col, i in [("O — kislorod", INK, 0), ("H — vodorod", INK, 1), ("- - - vodorod bog'i", INK, 2), ("● olti burchak", RED, 3)]:
    J.append(f'var lg=mkText(comp,{js(t)},FS,40,"{col}",[{SAFE_S + 20 + (i % 2) * 470},{SAFE_B - 70 + (i // 2) * 52}],ParagraphJustification.LEFT_JUSTIFY,{f0 + 4},{f1}); fadeIn(lg,{f0 + 4 + i * 2},5);\n')
f0, f1 = span("K8")
J.append(f"""
var rc=shapeLayer(comp,"res",{f0 + 30},{f1}); var g=grp(rc); rect(g,[540,{SAFE_B - 10}],[820,80],12); stroke(g,"{RED}",3); fill(g,"{PAPER}"); centerAt(rc,[540,{SAFE_B - 10}]); popIn(rc,{f0 + 30});
mkText(comp,"Suvda ~9% ko'proq molekula",FB,54,"{RED}",[540,{SAFE_B + 9}],ParagraphJustification.CENTER_JUSTIFY,{f0 + 30},{f1});
""")
f0, f1 = span("K9")
J.append(f"""
var fm=mkText(comp,"",FM,52,"{INK}",[540,{SAFE_B - 10}],ParagraphJustification.CENTER_JUSTIFY,{f0 + 6},{f1});
fm.property("ADBE Text Properties").property("ADBE Text Document").expression="var s='ρ muz < ρ suv  →  suzadi'; s.substr(0, Math.floor(Math.max(0,time-inPoint)*24))";
""")
f0, f1 = span("K10")
J.append(f"""
var lg=mkText(comp,"NEGA SHUNDAY?",FB,120,"{INK}",[540,1240],ParagraphJustification.CENTER_JUSTIFY,{f0 + 12},{f1}); fadeIn(lg,{f0 + 12},5); popIn(lg,{f0 + 12});
P(lg,"ADBE Anchor Point").setValue([0,-40]);
var ct=mkText(comp,"Keyingi savolingizni izohda yozing",FS,46,"{RED}",[540,1310],ParagraphJustification.CENTER_JUSTIFY,{f0 + 18},{f1}); fadeIn(ct,{f0 + 18},5);
""")

# --- yorliqlar ---
for k, key, num, text, (lx, ly), d0, col in LABELS:
    f0, f1 = span(k); a = A(k, key)
    tm = [round((f0 + i) / FPS, 4) for i in range(0, len(a), 2)]
    right = lx < 540; tx = lx + 40 if right else lx - 40
    nm = f"A_{k}_{key}"
    J.append(f"""
nullTrack(comp,"{nm}",{f0},{f1},{js(tm)},{js(a[::2])});
var ll=shapeLayer(comp,"lead_{k}_{key}",{f0 + d0},{f1}); var g=grp(ll);
pathExpr(g,"var a=thisComp.layer('{nm}').transform.position; createPath([a,[{lx},{ly}]],[],[],false)"); stroke(g,"{col}",3); trimIn(g,{f0 + d0},8);
var g3=grp(ll); var dot=ell(g3,[0,0],[14,14]); dot.property("ADBE Vector Ellipse Position").expression="thisComp.layer('{nm}').transform.position"; fill(g3,"{col}");
var g4=grp(ll); ell(g4,[{lx},{ly}],[52,52]); stroke(g4,"{col}",3); fill(g4,"{PAPER}");
mkText(comp,"{num}",FM,26,"{col}",[{lx},{ly + 9}],ParagraphJustification.CENTER_JUSTIFY,{f0 + d0 + 6},{f1});
var lt=mkText(comp,{js(text)},FS,44,"{col}",[{tx},{ly + 15}],{'ParagraphJustification.LEFT_JUSTIFY' if right else 'ParagraphJustification.RIGHT_JUSTIFY'},{f0 + d0 + 8},{f1});
fadeIn(lt,{f0 + d0 + 8},5);
""")

# --- subtitrlar ---
for si, (k, text, key) in enumerate(SUBS):
    t0, t1 = span(k); words = text.split(); n = len(words)
    sw = TM["sentences"][si]  # diktor so'z vaqtlari (sekund)
    wf = [round(w["s"] * FPS) for w in sw]
    idx, j = [], 0  # subtitr so'zi -> aytilgan so'z ("—" oldingisi bilan, "90%" = "to'qson foizi")
    for w in words:
        if w == "—": idx.append(max(j - 1, 0)); continue
        idx.append(j); j += 2 if w.endswith("%") else 1
    assert j == len(sw), (k, j, len(sw))
    def ton_of(i): return max(t0, wf[idx[i]])
    lines, line, wl = [], [], 0
    for i, w in enumerate(words):
        ww = F_SUB.getlength(w + " ")
        if wl + ww > W - 2 * SAFE_S - 20 and line: lines.append(line); line, wl = [], 0
        line.append((i, w, ww)); wl += ww
    lines.append(line); y = SAFE_T + 30
    for ln in lines:
        tot = sum(x[2] for x in ln); x = (W - tot) / 2
        for i, w, ww in ln:
            ton = ton_of(i); toff = ton_of(i + 1) if i + 1 < n else t1
            J.append(f"""
var wl_=mkText(comp,{js(w)},FB,76,"{MUTE}",[{x:.1f},{y + ASC}],ParagraphJustification.LEFT_JUSTIFY,{t0},{t1});
var st=wl_.property("ADBE Text Properties").property("ADBE Text Document");
var d0=st.value; d0.fillColor=C("{MUTE}"); st.setValueAtTime(T({t0}),d0);
var d1=st.value; d1.fillColor=C("{RED if i in key else INK}"); st.setValueAtTime(T({ton}),d1);
var d2=st.value; d2.fillColor=C("{RED if i in key else INK2}"); st.setValueAtTime(T({toff}),d2);
""")
            if i in key:
                bw = F_SUB.getlength(w); cx, cy = x + bw / 2, y + 40
                J.append(f"""
var kb=shapeLayer(comp,"key_{k}_{i}",{ton},{t1}); var g=grp(kb); rect(g,[{cx:.1f},{cy}],[{bw + 20:.1f},92]); stroke(g,"{RED}",3);
var g2=grp(kb); ell(g2,[{x - 10:.1f},{cy - 46}],[10,10]); ell(g2,[{x + bw + 10:.1f},{cy - 46}],[10,10]); ell(g2,[{x - 10:.1f},{cy + 46}],[10,10]); ell(g2,[{x + bw + 10:.1f},{cy + 46}],[10,10]); fill(g2,"{RED}");
P(kb,"ADBE Anchor Point").setValue([{cx:.1f},{cy}]); P(kb,"ADBE Position").setValue([{cx:.1f},{cy}]);
var ks=P(kb,"ADBE Scale"); ks.setValueAtTime(T({ton}),[120,120]); ks.setValueAtTime(T({ton + 4}),[100,100]);
""")
            x += ww
        y += 96

J.append(r"""
try{comp.openInViewer(); comp.time=0;}catch(e){log("viewer: "+e);}
app.project.save(new File(BASE+"/ae/NS01_v2_rich.aep")); log("saved");
var rq=app.project.renderQueue.items.add(comp); var om=rq.outputModule(1); var tl=om.templates; var pick=null;
for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0 && tl[i].indexOf("40")>0){pick=tl[i];break;} }
if(!pick) for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0){pick=tl[i];break;} }
if(pick) om.applyTemplate(pick); log("template "+pick);
om.file=new File(BASE+"/out/NS01_v2_rich.mp4");
app.project.renderQueue.render(); log("rendered"); app.project.save();
}catch(e){log("ERR "+e.toString()+" line "+e.line);}
try{var lf=new File(BASE+"/ae/build_log.txt"); lf.encoding="UTF-8"; lf.open("w"); lf.write(LOG.join("\n")); lf.close();}catch(e){}
LOG.join("\n");
""")
open(OUT, "w", encoding="utf-8").write("".join(J))
print("jsx", OUT, len("".join(J)), "frames", TOTAL)
