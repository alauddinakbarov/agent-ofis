# 1618 Frames: NEYRO Buds AE montaj v2 (C stil) (grade, vinyetka, texnik yozuv, yakuniy karta + CTA) + ovoz. Faqat AGENT_OUT va ~/AgentOfis/1618/neyro ga yozadi.
import os, subprocess, glob, shutil
H = os.path.expanduser('~'); OUT = os.path.abspath(os.environ.get('AGENT_OUT', '.'))
WD = H + '/AgentOfis/1618/neyro'; SEQ = WD + '/frames_v2/f0001.png'
AEP = WD + '/neyro_montage_v2.aep'; MP4 = OUT + '/neyro_ae_v2_silent.mp4'
APP = '/Applications/Adobe After Effects 2027'
LOG = OUT + '/ae_neyro_v2_log.txt'; jsx = OUT + '/neyro_montage.jsx'
FF = H + '/AgentOfis/tools/bin/ffmpeg'
n = len([p for p in glob.glob(WD + '/frames_v2/f*.png') if os.path.getsize(p) > 1000]); print('frames ok', n)
if n < 400: raise SystemExit('kadrlar to`liq emas: %d' % n)
J = r'''
var log = new File("%(LOG)s"); log.encoding = "UTF-8"; log.open("w");
function L(s){ log.writeln(s); }
function setp(fx, mn, v){ try { fx.property(mn).setValue(v); L("ok " + mn); } catch(e){ L("skip " + mn + " " + e); } }
function setFont(td, names){ for (var i=0;i<names.length;i++){ try { td.font = names[i]; return names[i]; } catch(e){} } return "default"; }
try {
  app.beginSuppressDialogs();
  app.newProject(); try { app.project.bitsPerChannel = 16; L("bpc16"); } catch(e){ L("bpc skip " + e); }
  var io = new ImportOptions(new File("%(SEQ)s")); io.sequence = true;
  var ft = app.project.importFile(io); ft.mainSource.conformFrameRate = 25;
  L("footage frames=" + Math.round(ft.duration*25));
  var W = 1080, Hh = 1920, D = 19;
  var c = app.project.items.addComp("NEYRO_Buds_19s", W, Hh, 1, D, 25);
  var bgs = c.layers.addSolid([0.039,0.043,0.051], "OBSIDIAN", W, Hh, 1);
  var bg = c.layers.add(ft);
  bg.timeRemapEnabled = true; bg.outPoint = D; L("footage out=" + bg.outPoint);
  var adj = c.layers.addSolid([1,1,1], "GRADE", W, Hh, 1); adj.adjustmentLayer = true;
  var fx = adj.property("ADBE Effect Parade");
  var bc = fx.addProperty("ADBE Brightness & Contrast 2"); setp(bc, "ADBE Brightness & Contrast 2-0001", -2); setp(bc, "ADBE Brightness & Contrast 2-0002", 10);
  var vg = c.layers.addSolid([0,0,0], "VIGNETTE", W, Hh, 1);
  var m = vg.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
  var sh = new Shape(); var k = 0.5523, rx = 700, ry = 1150, cx = W/2, cy = Hh/2;
  sh.vertices = [[cx,cy-ry],[cx+rx,cy],[cx,cy+ry],[cx-rx,cy]];
  sh.inTangents = [[-rx*k,0],[0,-ry*k],[rx*k,0],[0,ry*k]]; sh.outTangents = [[rx*k,0],[0,ry*k],[-rx*k,0],[0,-ry*k]]; sh.closed = true;
  m.property("ADBE Mask Shape").setValue(sh); m.inverted = true;
  m.property("ADBE Mask Feather").setValue([380,380]);
  vg.property("ADBE Transform Group").property("ADBE Opacity").setValue(55);
  var dim = c.layers.addSolid([0.039,0.043,0.051], "ENDCARD_DIM", W, Hh, 1);
  var dop = dim.property("ADBE Transform Group").property("ADBE Opacity");
  dop.setValueAtTime(15.6, 0); dop.setValueAtTime(16.4, 78);
  function txt(name, s, size, track, col, x, y, fonts, t0, t1, just){
    var t = c.layers.addText(s); t.name = name;
    var p = t.property("ADBE Text Properties").property("ADBE Text Document"); var d = p.value;
    d.resetCharStyle(); d.fontSize = size; d.tracking = track; d.fillColor = col; d.applyFill = true; d.applyStroke = false;
    d.justification = just || ParagraphJustification.CENTER_JUSTIFY;
    var f = setFont(d, fonts); p.setValue(d); L(name + " font=" + p.value.font + " want=" + f);
    var tr = t.property("ADBE Transform Group");
    tr.property("ADBE Position").setValue([x, y]);
    var op = tr.property("ADBE Opacity"); op.setValueAtTime(t0, 0); op.setValueAtTime(t0+0.5, 100);
    if (t1) { op.setValueAtTime(t1-0.4, 100); op.setValueAtTime(t1, 0); }
    var sc = tr.property("ADBE Scale"); sc.setValueAtTime(t0, [104,104]); sc.setValueAtTime(t0+1.6, [100,100]);
    return t;
  }
  var F1 = ["Unbounded-Bold","Unbounded-SemiBold","Montserrat-SemiBold","HelveticaNeue-Medium","Helvetica"];
  var F2 = ["Inter-Medium","Inter-Regular","HelveticaNeue","Helvetica"];
  var F3 = ["JetBrainsMono-Regular","JetBrainsMono-Medium","Menlo-Regular","Courier"];
  var WHITE = [0.933,0.949,0.965], ION = [0,0.82,1], GREY = [0.55,0.58,0.62];
  txt("TECH1", "EXPLODED VIEW", 26, 300, ION, 90, 170, F3, 5.4, 10.9, ParagraphJustification.LEFT_JUSTIFY);
  txt("TECH2", "15 QISM \u00B7 NEYRO BUDS", 22, 250, GREY, 90, 212, F3, 5.8, 10.9, ParagraphJustification.LEFT_JUSTIFY);
  txt("NEYRO", "NEYRO", 150, 420, WHITE, 540, 860, F1, 16.1);
  txt("SUB", "BUDS", 40, 900, ION, 540, 940, F2, 16.4);
  txt("CTA1", "Sizga ham shunday video kerak bo\u2018lsa,", 40, 20, WHITE, 540, 1400, F2, 16.9);
  txt("CTA2", "Direct\u2019ga murojaat qiling", 40, 20, ION, 540, 1458, F2, 17.0);
  txt("STUDIO", "1618 FRAMES", 24, 500, GREY, 540, 1760, F2, 17.2);
  app.project.save(new File("%(AEP)s")); L("saved aep");
  var rq = app.project.renderQueue.items.add(c);
  var om = rq.outputModule(1); var t = om.templates; var pick = null;
  for (var i=0;i<t.length;i++){ if (/H\.264/.test(t[i]) && /40/.test(t[i])) { pick = t[i]; break; } }
  if (!pick) for (var i=0;i<t.length;i++){ if (/H\.264/.test(t[i])) { pick = t[i]; break; } }
  L("template=" + pick); if (pick) om.applyTemplate(pick);
  om.file = new File("%(MP4)s");
  app.project.renderQueue.render();
  L("render status=" + rq.status);
  app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  app.endSuppressDialogs(false);
} catch (e) { L("ERROR " + e.toString() + " line " + e.line); try { app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); } catch(x){} }
log.close();
''' % dict(LOG=LOG, SEQ=SEQ, AEP=AEP, MP4=MP4)
open(jsx, 'w', encoding='utf-8').write(J)
p = subprocess.run(['osascript', '-e', 'with timeout of 3000 seconds', '-e', 'tell application "%s/Adobe After Effects 2027.app" to DoScriptFile "%s"' % (APP, jsx), '-e', 'end timeout'], capture_output=True, text=True, timeout=3100)
print('osascript', p.returncode, p.stdout[-500:], p.stderr[-800:])
print(open(LOG).read() if os.path.exists(LOG) else 'NO LOG')
if not os.path.exists(MP4): raise SystemExit('mp4 yo`q')
AUD = WD + '/neyro_mix_v1.m4a'
subprocess.run(['curl', '-sSL', '-o', AUD, 'https://raw.githubusercontent.com/alauddinakbarov/agent-ofis/claude/project-thread-8hnlm5/media/neyro-mix-v1.m4a'], check=True)
print('audio bytes', os.path.getsize(AUD))
FIN = WD + '/neyro_buds_final_v2.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', MP4, '-i', AUD, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', FIN], check=True)
IG = OUT + '/neyro_buds_v2_ig_9x16.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', FIN, '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', '4.2M', '-maxrate', '5M', '-bufsize', '9M', '-pix_fmt', 'yuv420p', '-r', '25', '-g', '50', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', IG], check=True)
subprocess.run([FF, '-y', '-v', 'error', '-i', FIN, '-vf', 'select=not(mod(n\\,38)),scale=270:-1,tile=5x3', '-frames:v', '1', '-q:v', '3', OUT + '/neyro_v2_kadrlar.jpg'], check=True)
subprocess.run([FF, '-y', '-v', 'error', '-ss', '18.2', '-i', FIN, '-frames:v', '1', '-q:v', '2', OUT + '/neyro_v2_endcard.jpg'], check=True)
os.remove(MP4)
r = subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration:format=size', '-of', 'csv', IG], capture_output=True, text=True); print(r.stdout, r.stderr[-300:])
