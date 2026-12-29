"""NS 05 Kosmonavt v2 — kadrlar bitta plates.mp4 (build_plates.py: AI video + rasm + Blender grafik). After Effects loyiha generatori (.jsx), yakuniy montaj.
Kirish: overlay.json (spec.py), Blender PNG ketma-ketliklari BASE/renders/<SHOT>/f_####.png, BASE/assets/mix_05.wav (Mac skripti FLAC dan yasaydi; AE FLAC o'qimaydi).
Qatlamlar: kadr (Blender beauty: inson tanasi, umurtqa, Yer, XKS, Oy qog'oz fonda) -> masshtab sakrashlarida qisqa dissolve -> subtitr (so'zma-so'z),
yorliq (3D nuqtaga ulangan Null + leader), hisoblagich, formula (yozilib chiqadi), manba izohi, logo + CTA. Render: AE ichki H.264.
python3 build_ae4.py OVERLAY_JSON OUT_JSX [BASE]
"""
import json, sys

OV, OUT = sys.argv[1], sys.argv[2]
BASE = sys.argv[3] if len(sys.argv) > 3 else "~/AgentOfis/nega/ns05v2"
S = json.load(open(OV)); FPS = S["FPS"]; CL = S["colors"]
def js(x): return json.dumps(x, ensure_ascii=False)
J = [r"""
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
function fill(g,col,op){var s=g.addProperty("ADBE Vector Graphic - Fill"); s.property("ADBE Vector Fill Color").setValue(C(col)); if(op!==undefined) s.property("ADBE Vector Fill Opacity").setValue(op); return s;}
function rect(g,c,sz,rd){var r=g.addProperty("ADBE Vector Shape - Rect"); r.property("ADBE Vector Rect Position").setValue(c); r.property("ADBE Vector Rect Size").setValue(sz); if(rd) r.property("ADBE Vector Rect Roundness").setValue(rd); return r;}
function ell(g,c,sz){var r=g.addProperty("ADBE Vector Shape - Ellipse"); r.property("ADBE Vector Ellipse Position").setValue(c); r.property("ADBE Vector Ellipse Size").setValue(sz); return r;}
function pathExpr(g,expr){var p=g.addProperty("ADBE Vector Shape - Group"); p.property("ADBE Vector Shape").expression=expr; return p;}
function trimIn(g,t0,n){var tr=g.addProperty("ADBE Vector Filter - Trim"); var te=tr.property("ADBE Vector Trim End"); te.setValueAtTime(T(t0),0); te.setValueAtTime(T(t0+n),100);}
function fadeIn(l,t0,n){var o=P(l,"ADBE Opacity"); var v=o.value; o.setValueAtTime(T(t0),0); o.setValueAtTime(T(t0+n),v);}
function plate(l,t0,t1,px,py){var r=l.sourceRectAtTime(T(t1-1),false); var q=P(l,"ADBE Position").value; var pl=shapeLayer(comp,"plate",t0,t1); var g=grp(pl);
  rect(g,[q[0]+r.left+r.width/2,q[1]+r.top+r.height/2],[r.width+2*px,r.height+2*py],10); fill(g,"FAF8F3",86); pl.moveAfter(l); fadeIn(pl,t0,5); return pl;}
function centerAt(l,c){P(l,"ADBE Anchor Point").setValue(c); P(l,"ADBE Position").setValue(c);}
function popIn(l,t0){var s=P(l,"ADBE Scale"); s.setValueAtTime(T(t0),[70,70]); s.setValueAtTime(T(t0+4),[108,108]); s.setValueAtTime(T(t0+7),[100,100]);}
function importSeq(path){var io=new ImportOptions(new File(path)); io.sequence=true; io.forceAlphabetical=true; var it=app.project.importFile(io); it.mainSource.conformFrameRate=FPS; return it;}
function importOne(path){return app.project.importFile(new ImportOptions(new File(path)));}
function nullTrack(comp,name,t0,t1,times,vals){var n=comp.layers.addNull(); n.name=name; n.inPoint=T(t0); n.outPoint=T(t1); n.enabled=false; P(n,"ADBE Position").setValuesAtTimes(times,vals); return n;}
try{
app.beginSuppressDialogs(); try{app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);}catch(e){} app.newProject();
var fontsOK={}; try{var fl=["BarlowCondensed-Bold","BarlowCondensed-SemiBold","JetBrainsMono-Bold","Inter-Medium"];
  for(var i=0;i<fl.length;i++){fontsOK[fl[i]]=app.fonts.getFontsByPostScriptName(fl[i]).length;}}catch(e){log("fonts api: "+e);}
log("fonts "+fontsOK.toSource());
var FN={B:(fontsOK["BarlowCondensed-Bold"]>0)?"BarlowCondensed-Bold":"Arial-BoldMT", S:(fontsOK["BarlowCondensed-SemiBold"]>0)?"BarlowCondensed-SemiBold":"Arial-BoldMT",
        M:(fontsOK["JetBrainsMono-Bold"]>0)?"JetBrainsMono-Bold":"Menlo-Bold", I:(fontsOK["Inter-Medium"]>0)?"Inter-Medium":"Helvetica"};
var JU={C:ParagraphJustification.CENTER_JUSTIFY, L:ParagraphJustification.LEFT_JUSTIFY, R:ParagraphJustification.RIGHT_JUSTIFY};
var comp=app.project.items.addComp("NS05_kosmonavt",1080,1920,1,%f,FPS); comp.bgColor=C("%s");
comp.layers.add(importOne(BASE+"/assets/mix_05v2.wav")).name="diktor+musiqa+sfx";
var PL=comp.layers.add(importOne(BASE+"/plates.mp4")); PL.name="kadrlar"; PL.moveToEnd(); PL.startTime=0;
""" % (BASE, S["TOTAL"] / FPS, CL["PAPER"])]

# subtitr (har so'z alohida matn, rang kalitlari: kul -> qora/qizil -> to'q kul)
vis_chunks = {}
for w in S["subs"]: vis_chunks.setdefault((w["f_show"], w["f_hide"]), []).append(w)
for (fs, fh), ws in vis_chunks.items():
    y0 = min(w["y"] for w in ws) - 18; y1 = max(w["y"] for w in ws) + 96
    J.append(f'var pl=shapeLayer(comp,"subbg",{fs},{fh}); var g=grp(pl); rect(g,[540,{(y0 + y1) / 2}],[1000,{y1 - y0}],18); fill(g,"{CL["PAPER"]}",80); fadeIn(pl,{fs},3);\n')
for w in S["subs"]:
    on = CL["RED"] if w["key"] else CL["INK"]; off = CL["RED"] if w["key"] else CL["INK2"]
    J.append(f"""
var wl_=mkText(comp,{js(w["text"])},FN.B,76,"{CL["MUTE"]}",[{w["x"]},{w["base"]}],JU.L,{w["f_show"]},{w["f_hide"]});
var st=wl_.property("ADBE Text Properties").property("ADBE Text Document");
var d0=st.value; d0.fillColor=C("{CL["MUTE"]}"); st.setValueAtTime(T({w["f_show"]}),d0);
var d1=st.value; d1.fillColor=C("{on}"); st.setValueAtTime(T({w["f_on"]}),d1);
var d2=st.value; d2.fillColor=C("{off}"); st.setValueAtTime(T({w["f_off"]}),d2);
""")
    if w["key"]:
        cx, cy, bw = w["x"] + w["w"] / 2, w["y"] + 40, w["w"]
        J.append(f"""
var kb=shapeLayer(comp,"key",{w["f_on"]},{w["f_hide"]}); var g=grp(kb); rect(g,[{cx:.1f},{cy}],[{bw + 20:.1f},92]); stroke(g,"{CL["RED"]}",3);
var g2=grp(kb); ell(g2,[{w["x"] - 10:.1f},{cy - 46}],[10,10]); ell(g2,[{w["x"] + bw + 10:.1f},{cy - 46}],[10,10]); ell(g2,[{w["x"] - 10:.1f},{cy + 46}],[10,10]); ell(g2,[{w["x"] + bw + 10:.1f},{cy + 46}],[10,10]); fill(g2,"{CL["RED"]}");
P(kb,"ADBE Anchor Point").setValue([{cx:.1f},{cy}]); P(kb,"ADBE Position").setValue([{cx:.1f},{cy}]);
var ks=P(kb,"ADBE Scale"); ks.setValueAtTime(T({w["f_on"]}),[120,120]); ks.setValueAtTime(T({w["f_on"] + 4}),[100,100]);
""")

for i, L in enumerate(S["labels"]):
    nm = "A%d" % i; tr = L["track"]; t0 = L["t0"]
    tm = [round((t0 + j) / FPS, 4) for j in range(0, len(tr), 2)]
    right = L["lx"] < 540; tx = L["lx"] + 40 if right else L["lx"] - 40; col = L["col"]
    J.append(f"""
nullTrack(comp,"{nm}",{L["f0"]},{L["f1"]},{js(tm)},{js(tr[::2])});
var ll=shapeLayer(comp,"lead{i}",{L["f0"]},{L["f1"]}); var g=grp(ll);
pathExpr(g,"var a=thisComp.layer('{nm}').transform.position; createPath([a,[{L["lx"]},{L["ly"]}]],[],[],false)"); stroke(g,"{col}",3); trimIn(g,{L["f0"]},8);
var g3=grp(ll); var dot=ell(g3,[0,0],[14,14]); dot.property("ADBE Vector Ellipse Position").expression="thisComp.layer('{nm}').transform.position"; fill(g3,"{col}");
var g4=grp(ll); ell(g4,[{L["lx"]},{L["ly"]}],[52,52]); stroke(g4,"{col}",3); fill(g4,"{CL["PAPER"]}");
mkText(comp,{js(L["num"])},FN.M,26,"{col}",[{L["lx"]},{L["ly"] + 9}],JU.C,{L["f0"] + 6},{L["f1"]});
var lt=mkText(comp,{js(L["text"])},FN.S,44,"{col}",[{tx},{L["ly"] + 15}],{'JU.L' if right else 'JU.R'},{L["f0"] + 8},{L["f1"]}); fadeIn(lt,{L["f0"] + 8},5); plate(lt,{L["f0"] + 8},{L["f1"]},12,6);
""")

for c in S["counters"]:
    J.append(f"""
var cl=mkText(comp,"0",FN.M,{c["size"]},"{c["col"]}",{js(c["pos"])},JU.C,{c["f0"]},{c["f1"]});
var sl=cl.property("ADBE Effect Parade").addProperty("ADBE Slider Control").property(1); sl.setValueAtTime(T({c["c0"]}),{c["v0"]}); sl.setValueAtTime(T({c["c1"]}),{c["v1"]});
try{{sl.setTemporalEaseAtKey(1,[new KeyframeEase(0,33)]); sl.setTemporalEaseAtKey(2,[new KeyframeEase(0,75)]);}}catch(e){{}}
cl.property("ADBE Text Properties").property("ADBE Text Document").expression={js("var v=effect(1)(1).value; v.toFixed(%d).replace('.',',')+'%s'" % (c["dec"], c["suffix"]))};
plate(cl,{c["f0"]},{c["f1"]},20,8);
""")

for t in S["texts"]:
    J.append(f'var tt=mkText(comp,{js(t["text"])},FN.{t["font"]},{t["size"]},"{t["col"]}",{js(t["pos"])},JU.{t["just"]},{t["f0"]},{t["f1"]}); fadeIn(tt,{t["f0"]},5);\n')
    if t.get("plate", True) and not t["box"]:
        J.append(f'plate(tt,{t["f0"]},{t["f1"]},{max(10, t["size"] // 4)},{max(5, t["size"] // 8)});\n')
    if t["typed"]:
        J.append(f'tt.property("ADBE Text Properties").property("ADBE Text Document").expression={js("var s=" + js(t["text"]) + "; s.substr(0, Math.floor(Math.max(0,time-inPoint)*24))")};\n')
    if t["box"]:
        J.append(f"""
var bx=shapeLayer(comp,"box",{t["f0"]},{t["f1"]}); var g=grp(bx); var r_=tt.sourceRectAtTime(T({t["f1"] - 1}),false);
rect(g,[{t["pos"][0]},{t["pos"][1]}-{t["size"]}*0.3],[r_.width+48,{t["size"]}*1.25],12); stroke(g,"{t["box"]}",3); fill(g,"{CL["PAPER"]}",86); bx.moveAfter(tt); centerAt(bx,[{t["pos"][0]},{t["pos"][1]}]); popIn(bx,{t["f0"]});
""")

for i, wv in enumerate(S.get("waves", [])):
    pts = [[round(x, 1), round(y, 1)] for x, y in wv["pts"]]
    J.append(f"""
var wvl=shapeLayer(comp,"wave{i}",{wv["f0"]},{wv["f1"]}); var g=grp(wvl);
var g2=grp(wvl); var pp=g2.addProperty("ADBE Vector Shape - Group"); var sh2=new Shape(); sh2.vertices={js(pts)}; sh2.closed=false; pp.property("ADBE Vector Shape").setValue(sh2);
stroke(g2,"{wv["col"]}",{wv["w"]}); trimIn(g2,{wv["f0"]},{wv["n"]});
""")

for i, a in enumerate(S.get("arrows", [])):
    (x0, y0), (x1, y1) = a["p0"], a["p1"]
    import math as _m
    ang = _m.atan2(y1 - y0, x1 - x0); hl = a["w"] * 3.2
    h1 = [x1 - hl * _m.cos(ang - 0.45), y1 - hl * _m.sin(ang - 0.45)]; h2 = [x1 - hl * _m.cos(ang + 0.45), y1 - hl * _m.sin(ang + 0.45)]
    J.append(f"""
var ar=shapeLayer(comp,"arrow{i}",{a["f0"]},{a["f1"]}); var g=grp(ar);
var pp=g.addProperty("ADBE Vector Shape - Group"); var sh=new Shape(); sh.vertices=[[{x0},{y0}],[{x1},{y1}]]; sh.closed=false; pp.property("ADBE Vector Shape").setValue(sh);
var sk=stroke(g,"{a["col"]}",{a["w"]}); try{{sk.property("ADBE Vector Stroke Line Cap").setValue(2);}}catch(e){{}} trimIn(g,{a["f0"]},8);
var g2=grp(ar); var p2=g2.addProperty("ADBE Vector Shape - Group"); var s2=new Shape(); s2.vertices=[[{x1:.1f},{y1:.1f}],[{h1[0]:.1f},{h1[1]:.1f}],[{h2[0]:.1f},{h2[1]:.1f}]]; s2.closed=true; p2.property("ADBE Vector Shape").setValue(s2); fill(g2,"{a["col"]}");
var ho=g2.parentProperty.property("ADBE Vector Transform Group").property("ADBE Vector Group Opacity"); ho.setValueAtTime(T({a["f0"] + 7}),0); ho.setValueAtTime(T({a["f0"] + 9}),100);
""" + (f'var ao=P(ar,"ADBE Opacity"); ao.setValueAtTime(T({a["fo"]}),100); ao.setValueAtTime(T({a["fo"] + 12}),0);\n' if a.get("fo") else ""))

for i, L in enumerate(S.get("leaders", [])):
    (x0, y0), (x1, y1) = L["p0"], L["p1"]; right = x1 >= x0; col = L["col"]
    J.append(f"""
var ld=shapeLayer(comp,"leader{i}",{L["f0"]},{L["f1"]}); var g=grp(ld);
var pp=g.addProperty("ADBE Vector Shape - Group"); var sh=new Shape(); sh.vertices=[[{x0},{y0}],[{x1},{y1}]]; sh.closed=false; pp.property("ADBE Vector Shape").setValue(sh); stroke(g,"{col}",3); trimIn(g,{L["f0"]},8);
var g3=grp(ld); ell(g3,[{x0},{y0}],[16,16]); fill(g3,"{col}");
var lt=mkText(comp,{js(L["text"])},FN.S,46,"{col}",[{x1 + (10 if right else -10)},{y1 + 16}],{'JU.L' if right else 'JU.R'},{L["f0"] + 8},{L["f1"]}); fadeIn(lt,{L["f0"] + 8},5); plate(lt,{L["f0"] + 8},{L["f1"]},12,6);
""")

J.append(r"""
try{comp.openInViewer(); comp.time=0;}catch(e){log("viewer: "+e);}
var fo=new Folder(BASE+"/ae"); if(!fo.exists) fo.create(); var fo2=new Folder(BASE+"/out"); if(!fo2.exists) fo2.create();
app.project.save(new File(BASE+"/ae/NS05_kosmonavt.aep")); log("saved");
var rq=app.project.renderQueue.items.add(comp); var om=rq.outputModule(1); var tl=om.templates; var pick=null;
for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0 && tl[i].indexOf("40")>0){pick=tl[i];break;} }
if(!pick) for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0){pick=tl[i];break;} }
if(pick) om.applyTemplate(pick); log("template "+pick);
om.file=new File(BASE+"/out/NS05_kosmonavt.mp4");
for(var q=app.project.renderQueue.numItems;q>=1;q--){var it=app.project.renderQueue.item(q); if(it!==rq && it.status==RQItemStatus.QUEUED) it.render=false;}
log("rq status "+rq.status+" file "+om.file.fsName);
app.project.renderQueue.render(); log("rendered status "+rq.status+" exists "+(new File(BASE+"/out/NS05_kosmonavt.mp4")).exists); app.project.save();
}catch(e){log("ERR "+e.toString()+" line "+e.line);}
try{var lf=new File(BASE+"/ae/build_log.txt"); lf.encoding="UTF-8"; lf.open("w"); lf.write(LOG.join("\n")); lf.close();}catch(e){}
LOG.join("\n");
""")
open(OUT, "w", encoding="utf-8").write("".join(J))
print("jsx", OUT, len("".join(J)))
