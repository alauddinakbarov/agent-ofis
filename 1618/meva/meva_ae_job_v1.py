# 1618 Frames: MEVA Cold Press v1 — muz va tomchilar makro reklama, yozuvsiz (Higgsfield kadrlari + AE montaj + ElevenLabs ovoz). Oxirida faqat logo + CTA.
# Faqat AGENT_OUT, ~/Library/Fonts va ~/AgentOfis/1618/meva ga yozadi. Bepul, nashr qilmaydi.
import os, subprocess, glob, json, time, urllib.request
H = os.path.expanduser('~'); OUT = os.path.abspath(os.environ.get('AGENT_OUT', '.'))
WD = H + '/AgentOfis/1618/meva/v1'; os.makedirs(WD, exist_ok=True)
RAW = 'https://raw.githubusercontent.com/alauddinakbarov/agent-ofis/%s/media/meva-v1/' % os.environ.get('MEVA_SHA', '__SHA__')
for n in ['v0.mp4','v1.mp4','v2.mp4','v3.mp4','v4.mp4','v5.mp4','v6.mp4','mix.m4a']:
    subprocess.run(['curl', '-sSL', '-o', WD + '/' + n, RAW + n], check=True); print(n, os.path.getsize(WD + '/' + n))
FD = H + '/Library/Fonts'; os.makedirs(FD, exist_ok=True)
for fn in ['BricolageGrotesque-ExtraBold', 'DMSans-SemiBold']:
    dst = FD + '/' + fn + '.ttf'
    if not os.path.exists(dst):
        urllib.request.urlretrieve('https://raw.githubusercontent.com/alauddinakbarov/agent-ofis/%s/media/fonts/%s.ttf' % (os.environ.get('MEVA_SHA'), fn), dst)
    print('font', fn, os.path.getsize(dst))
# AE: crash holatini tozalash, qayta ochish va javob berishini kutish (GUI faqat AEP yasaydi, render aerender CLI bilan).
for pat in ['AdobeCrashReport', 'Adobe After Effects 2027.app/Contents/MacOS']:
    print('pkill', pat, subprocess.run(['pkill', '-9', '-f', pat]).returncode)
time.sleep(10)
subprocess.run(['open', '-a', 'Adobe After Effects 2027'])
ready = False
for k in range(24):
    time.sleep(10)
    try:
        q = subprocess.run(['osascript', '-e', 'with timeout of 15 seconds\ntell application "Adobe After Effects 2027" to DoScript "1"\nend timeout'], capture_output=True, text=True, timeout=25)
        if q.returncode == 0: ready = True; break
        print('wait', k, q.stderr.strip()[-120:])
    except subprocess.TimeoutExpired:
        print('wait', k, 'timeout')
print('AE ready', ready)
if not ready:
    subprocess.run(['screencapture', '-x', os.path.abspath(os.environ.get('AGENT_OUT', '.')) + '/ae_ekran.png'])
    raise SystemExit('AE javob bermadi (dialog/crash oynasi bo`lishi mumkin)')
AEP = WD + '/meva_v1.aep'; MP4 = OUT + '/meva_v1_silent.mp4'
APP = '/Applications/Adobe After Effects 2027'
LOG = OUT + '/ae_meva_v1_log.txt'; jsx = OUT + '/meva_v1.jsx'
FF = H + '/AgentOfis/tools/bin/ffmpeg'
# [klip, komp_boshi, komp_oxiri, manba_boshi]
CUTS = [[0, 0.0, 3.0, 1.0], [1, 3.0, 6.5, 0.8], [2, 6.5, 9.5, 0.8], [3, 9.5, 12.5, 0.8], [4, 12.5, 15.5, 0.8], [5, 15.5, 19.5, 0.6]]
J = r'''
var log = new File("%(LOG)s"); log.encoding = "UTF-8"; log.open("w");
function L(s){ log.writeln(s); }
function setp(fx, mn, v){ try { fx.property(mn).setValue(v); L("ok " + mn); } catch(e){ L("skip " + mn + " " + e); } }
function setFont(td, names){ for (var i=0;i<names.length;i++){ try { td.font = names[i]; return names[i]; } catch(e){} } return "default"; }
var CUTS = %(CUTS)s;
try {
  app.beginSuppressDialogs();
  app.newProject();
  var W = 1080, Hh = 1920, D = 24;
  var c = app.project.items.addComp("MEVA_Cold_Press_v1", W, Hh, 1, D, 25);
  c.layers.addSolid([0.039,0.043,0.051], "OBSIDIAN", W, Hh, 1);
  var FT = [];
  for (var i=0;i<7;i++){ FT.push(app.project.importFile(new ImportOptions(new File("%(WD)s/v" + i + ".mp4")))); }
  for (var j=0;j<CUTS.length;j++){
    var q = CUTS[j]; var ly = c.layers.add(FT[q[0]]); ly.audioEnabled = false;
    ly.startTime = q[1] - q[3]; ly.inPoint = q[1]; ly.outPoint = q[2];
    ly.property("ADBE Transform Group").property("ADBE Scale").setValue([150,150]);
    ly.property("ADBE Transform Group").property("ADBE Position").setValue([540,960]);
  }
  // final hero
  var cbg = c.layers.addSolid([0.886,0.39,0.27], "CORAL_BG", W, Hh, 1); cbg.startTime = 19.5; cbg.inPoint = 19.5; cbg.outPoint = D;
  var hero = c.layers.add(FT[6]); hero.audioEnabled = false; hero.startTime = 19.5; hero.inPoint = 19.5; hero.outPoint = D;
  var hs = hero.property("ADBE Transform Group").property("ADBE Scale"); hs.setValueAtTime(20.0, [150,150]); hs.setValueAtTime(21.0, [120,120]);
  var hp = hero.property("ADBE Transform Group").property("ADBE Position"); hp.setValueAtTime(20.0, [540,960]); hp.setValueAtTime(21.0, [540,1150]);
  var ease = new KeyframeEase(0, 60); for (var kk=1; kk<=2; kk++){ hs.setTemporalEaseAtKey(kk, [ease,ease,ease], [ease,ease,ease]); hp.setTemporalEaseAtKey(kk, [ease], [ease]); }
  var hm = hero.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); var hr = new Shape();
  hr.vertices = [[0,0],[720,0],[720,1280],[0,1280]]; hr.closed = true; hm.property("ADBE Mask Shape").setValue(hr); hm.property("ADBE Mask Feather").setValue([90,140]);
  L("cuts ok");
  // drop paytida oq chaqnash
  var fl = c.layers.addSolid([1,1,1], "FLASH", W, Hh, 1); var fo = fl.property("ADBE Transform Group").property("ADBE Opacity");
  fo.setValueAtTime(0, 0); fo.setValueAtTime(2.96, 0); fo.setValueAtTime(3.0, 45); fo.setValueAtTime(3.25, 0);
  var adj = c.layers.addSolid([1,1,1], "GRADE", W, Hh, 1); adj.adjustmentLayer = true;
  var bc = adj.property("ADBE Effect Parade").addProperty("ADBE Brightness & Contrast 2");
  setp(bc, "ADBE Brightness & Contrast 2-0001", 0); setp(bc, "ADBE Brightness & Contrast 2-0002", 10);
  var vg = c.layers.addSolid([0,0,0], "VIGNETTE", W, Hh, 1);
  var m = vg.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
  var sh = new Shape(); var k = 0.5523, rx = 700, ry = 1150, cx = W/2, cy = Hh/2;
  sh.vertices = [[cx,cy-ry],[cx+rx,cy],[cx,cy+ry],[cx-rx,cy]];
  sh.inTangents = [[-rx*k,0],[0,-ry*k],[rx*k,0],[0,ry*k]]; sh.outTangents = [[rx*k,0],[0,ry*k],[-rx*k,0],[0,-ry*k]]; sh.closed = true;
  m.property("ADBE Mask Shape").setValue(sh); m.inverted = true; m.property("ADBE Mask Feather").setValue([380,380]);
  vg.property("ADBE Transform Group").property("ADBE Opacity").setValue(30);
  var F1B = ["BricolageGrotesque-ExtraBold","Bricolage Grotesque MEVA ExtraBold"];
  var F2 = ["DMSans-SemiBold","DM Sans MEVA SemiBold"];
  var CHAMP = [1.0,0.86,0.72];
  var FB = ["Unbounded-SemiBold","Unbounded-Bold"];
  var WHITE = [0.96,0.97,0.98], ION = [0,0.82,1], GREY = [0.80,0.86,0.92], DEEP = [0.02,0.16,0.27];
  function mkText(name, s, size, track, col, fonts, just){
    var t = c.layers.addText(s); t.name = name;
    var p = t.property("ADBE Text Properties").property("ADBE Text Document"); var d = p.value;
    d.resetCharStyle(); d.fontSize = size; d.tracking = track; d.fillColor = col; d.applyFill = true; d.applyStroke = false;
    d.justification = just || ParagraphJustification.CENTER_JUSTIFY;
    var f = setFont(d, fonts); p.setValue(d); L(name + " font=" + p.value.font); if (p.value.font != fonts[0] && p.value.font.replace(" ","-") != fonts[0]) throw new Error("FONT_MISSING " + fonts[0] + " got " + p.value.font);
    return t;
  }
  function fade(t, t0, t1, dy){
    var tr = t.property("ADBE Transform Group"); var op = tr.property("ADBE Opacity");
    op.setValueAtTime(t0, 0); op.setValueAtTime(t0+0.45, 100);
    if (t1) { op.setValueAtTime(t1-0.35, 100); op.setValueAtTime(t1, 0); }
  }
  function txt(name, s, size, track, col, x, y, fonts, t0, t1, just){
    var t = mkText(name, s, size, track, col, fonts, just);
    var pos = t.property("ADBE Transform Group").property("ADBE Position");
    pos.setValueAtTime(t0, [x, y+24]); pos.setValueAtTime(t0+0.6, [x, y]);
    fade(t, t0, t1); return t;
  }
  // ---- yakuniy karta (faqat logo + CTA) ----
  var dim = c.layers.addSolid([0.02,0.025,0.03], "ENDCARD_DIM", W, Hh, 1);
  var dm = dim.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); var r = new Shape();
  r.vertices = [[0,-400],[W,-400],[W,-300],[0,-300]]; r.closed = true; dm.property("ADBE Mask Shape").setValue(r); dm.property("ADBE Mask Feather").setValue([0,10]);
  var dm2 = dim.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); var r2 = new Shape();
  r2.vertices = [[0,1420],[W,1420],[W,1920],[0,1920]]; r2.closed = true; dm2.property("ADBE Mask Shape").setValue(r2); dm2.property("ADBE Mask Feather").setValue([0,260]); dm2.maskMode = MaskMode.ADD;
  var dop = dim.property("ADBE Transform Group").property("ADBE Opacity"); dop.setValueAtTime(19.7, 0); dop.setValueAtTime(20.4, 62);
  txt("LOGO", "MEVA", 190, 60, WHITE, 540, 230, F1B, 20.0);
  txt("SUB", "COLD PRESS", 32, 700, CHAMP, 540, 310, F2, 20.3);
  txt("CTA1", "Sizga ham shunday video kerak bo\u2018lsa,", 38, 0, WHITE, 540, 1580, F2, 20.9);
  txt("CTA2", "Direct\u2019ga murojaat qiling", 38, 0, ION, 540, 1634, F2, 21.0);
  txt("STUDIO", "1618 FRAMES", 24, 500, WHITE, 540, 1840, FB, 21.2);
  app.project.save(new File("%(AEP)s")); L("saved aep");
  app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  app.endSuppressDialogs(false);
} catch (e) { L("ERROR " + e.toString() + " line " + e.line); try { app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); } catch(x){} }
log.close();
''' % dict(LOG=LOG, WD=WD, AEP=AEP, CUTS=json.dumps(CUTS))
open(jsx, 'w', encoding='utf-8').write(J)
osa = 'with timeout of 1800 seconds\ntell application "Adobe After Effects 2027" to DoScript "$.evalFile(' + "'" + jsx + "'" + ')"\nend timeout'
time.sleep(45)
for att in range(5):
    p = subprocess.run(['osascript', '-e', osa], capture_output=True, text=True, timeout=1900)
    print('osascript', att, p.returncode, p.stdout[-300:], p.stderr[-500:])
    time.sleep(3)
    if os.path.exists(LOG) and 'saved aep' in open(LOG).read(): break
    if os.path.exists(LOG) and 'ERROR' in open(LOG).read(): break
    time.sleep(15)
lg = open(LOG).read() if os.path.exists(LOG) else 'NO LOG'; print(lg[-2500:])
if 'saved aep' not in lg: raise SystemExit('AEP yo`q')
try:
    subprocess.run(['osascript', '-e', 'tell application "Adobe After Effects 2027" to quit saving no'], capture_output=True, timeout=60)
except subprocess.TimeoutExpired:
    pass
time.sleep(5); subprocess.run(['pkill', '-9', '-f', 'Adobe After Effects 2027.app/Contents/MacOS']); time.sleep(5)
t1 = time.time()
ra = subprocess.run([APP + '/aerender', '-project', AEP, '-comp', 'MEVA_Cold_Press_v1', '-output', MP4], capture_output=True, text=True, timeout=3600)
print('aerender rc', ra.returncode, '%.0fs' % (time.time() - t1), ra.stdout[-600:], ra.stderr[-300:])
if not os.path.exists(MP4): raise SystemExit('mp4 yo`q')
IG = OUT + '/meva_cold_press_v1_ig_9x16.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', MP4, '-i', WD + '/mix.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', '6M', '-maxrate', '8M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-r', '25', '-g', '50', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', IG], check=True)
subprocess.run([FF, '-y', '-v', 'error', '-i', IG, '-vf', 'select=not(mod(n\\,40)),scale=216:-1,tile=5x3', '-frames:v', '1', '-q:v', '3', OUT + '/meva_v1_kadrlar.jpg'], check=True)
os.remove(MP4)
b = open(IG, 'rb').read()
for i in range(0, len(b), 9000000):
    open(OUT + '/meva_v1.part%02d.bin' % (i // 9000000), 'wb').write(b[i:i+9000000])
r = subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration:format=size', '-of', 'csv', IG], capture_output=True, text=True); print(r.stdout)
