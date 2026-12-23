# 1618 Frames: VOLTA GT-E AE montaj v1 (shriftlar: Michroma / Barlow / Barlow Condensed; imzo Unbounded) (quti + ochilish + 12 detal yozuvi + yakuniy karta/CTA) + ovoz.
# Faqat AGENT_OUT va ~/AgentOfis/1618/volta ga yozadi. Bepul, nashr qilmaydi.
import os, subprocess, glob, json, shutil, time, urllib.request
FONTS = ['Michroma-Regular', 'Barlow-SemiBold', 'BarlowCondensed-SemiBold']
FD = os.path.expanduser('~/Library/Fonts'); os.makedirs(FD, exist_ok=True)
newf = False
for fn in FONTS:
    dst = FD + '/' + fn + '.ttf'
    if not os.path.exists(dst):
        urllib.request.urlretrieve('https://raw.githubusercontent.com/alauddinakbarov/agent-ofis/claude/project-thread-8hnlm5/media/fonts/' + fn + '.ttf', dst); newf = True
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
H = os.path.expanduser('~'); OUT = os.path.abspath(os.environ.get('AGENT_OUT', '.'))
WD = H + '/AgentOfis/1618/volta'; SEQ = WD + '/frames_v1/f0001.png'
AEP = WD + '/volta_montage_v1.aep'; MP4 = OUT + '/volta_ae_v1_silent.mp4'
APP = '/Applications/Adobe After Effects 2027'
LOG = OUT + '/ae_volta_v1_log.txt'; jsx = OUT + '/volta_montage_v1.jsx'
FF = H + '/AgentOfis/tools/bin/ffmpeg'
n = len([p for p in glob.glob(WD + '/frames_v1/f*.png') if os.path.getsize(p) > 1000]); print('frames ok', n)
if n < 600: raise SystemExit('kadrlar to`liq emas: %d' % n)
LB = json.load(open(WD + '/labels.json'))
# JS literal: [ [text, side, in, out, [[t,ex,ey],...]], ... ]
rows = []
for L in LB['labels']:
    pts = [[round((p[0] - 1) / 25.0, 3), p[3], p[4]] for p in L['pts']]
    vis = [q for q in pts if (L['in'] - 1) / 25.0 <= q[0] <= (L['out'] - 1) / 25.0] or pts
    ax = sum(q[1] for q in vis) / len(vis); ay = sum(q[2] for q in vis) / len(vis)
    rows.append([L['text'], 'L' if ax < 540 else 'R', round((L['in'] - 1) / 25.0, 3), round((L['out'] - 1) / 25.0, 3), pts, ay, ax])
# tomonlar muvozanati (har biri <= 7), keyin ustun ichida y bo'yicha tartib va min oraliq
for _ in range(12):
    nl = sum(1 for r in rows if r[1] == 'L')
    if nl > 7: c = min((r for r in rows if r[1] == 'L'), key=lambda r: -r[6]); c[1] = 'R'
    elif len(rows) - nl > 7: c = min((r for r in rows if r[1] == 'R'), key=lambda r: r[6]); c[1] = 'L'
    else: break
GAP, Y0, Y1 = 70, 330, 1560
for sd in 'LR':
    col = sorted([r for r in rows if r[1] == sd], key=lambda r: r[5])
    ys = [min(max(r[5], Y0), Y1) for r in col]
    for k in range(1, len(ys)): ys[k] = max(ys[k], ys[k - 1] + GAP)
    over = ys[-1] - Y1 if ys else 0
    if over > 0: ys = [y - over for y in ys]
    for k in range(len(ys) - 2, -1, -1): ys[k] = min(ys[k], ys[k + 1] - GAP)
    for r, y in zip(col, ys): r[5] = round(y, 1)
for r in rows: print('label', r[0], r[1], r[5])
rows = [r[:6] for r in rows]
DATA = json.dumps(rows, ensure_ascii=True)
J = r'''
var log = new File("%(LOG)s"); log.encoding = "UTF-8"; log.open("w");
function L(s){ log.writeln(s); }
function setp(fx, mn, v){ try { fx.property(mn).setValue(v); L("ok " + mn); } catch(e){ L("skip " + mn + " " + e); } }
function setFont(td, names){ for (var i=0;i<names.length;i++){ try { td.font = names[i]; return names[i]; } catch(e){} } return "default"; }
var LBL = %(DATA)s;
try {
  app.beginSuppressDialogs();
  app.newProject(); try { app.project.bitsPerChannel = 16; } catch(e){}
  var io = new ImportOptions(new File("%(SEQ)s")); io.sequence = true;
  var ft = app.project.importFile(io); ft.mainSource.conformFrameRate = 25;
  L("footage frames=" + Math.round(ft.duration*25));
  var W = 1080, Hh = 1920, D = 24;
  var c = app.project.items.addComp("VOLTA_GT-E_v1", W, Hh, 1, D, 25);
  c.layers.addSolid([0.039,0.043,0.051], "OBSIDIAN", W, Hh, 1);
  var bg = c.layers.add(ft); bg.timeRemapEnabled = true; bg.outPoint = D;
  var adj = c.layers.addSolid([1,1,1], "GRADE", W, Hh, 1); adj.adjustmentLayer = true;
  var bc = adj.property("ADBE Effect Parade").addProperty("ADBE Brightness & Contrast 2");
  setp(bc, "ADBE Brightness & Contrast 2-0001", -2); setp(bc, "ADBE Brightness & Contrast 2-0002", 10);
  var vg = c.layers.addSolid([0,0,0], "VIGNETTE", W, Hh, 1);
  var m = vg.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
  var sh = new Shape(); var k = 0.5523, rx = 700, ry = 1150, cx = W/2, cy = Hh/2;
  sh.vertices = [[cx,cy-ry],[cx+rx,cy],[cx,cy+ry],[cx-rx,cy]];
  sh.inTangents = [[-rx*k,0],[0,-ry*k],[rx*k,0],[0,ry*k]]; sh.outTangents = [[rx*k,0],[0,ry*k],[-rx*k,0],[0,-ry*k]]; sh.closed = true;
  m.property("ADBE Mask Shape").setValue(sh); m.inverted = true; m.property("ADBE Mask Feather").setValue([380,380]);
  vg.property("ADBE Transform Group").property("ADBE Opacity").setValue(45);
  var F1 = ["Michroma-Regular","Michroma"];
  var F1B = ["Michroma-Regular","Michroma"];
  var F2 = ["Barlow-SemiBold","Barlow SemiBold"];
  var F3 = ["BarlowCondensed-SemiBold","Barlow Condensed SemiBold"];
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
  // ---- hook (0.3 - 3.9 s) ----
  var hk0 = txt("HOOK_TAG", "VOLTA GT-E \u00B7 ELEKTR KUPE", 34, 420, ION, 540, 1440, F3, 0.3, 4.2);
  var hk1 = txt("HOOK", "Ichida nima bor?", 62, 0, WHITE, 540, 1545, F1, 0.5, 4.2);
  var hds = [hk0, hk1]; for (var q=0;q<2;q++){ var dsh = hds[q].property("ADBE Effect Parade").addProperty("ADBE Drop Shadow"); setp(dsh, "ADBE Drop Shadow-0001", DEEP); setp(dsh, "ADBE Drop Shadow-0002", 160); setp(dsh, "ADBE Drop Shadow-0004", 3); setp(dsh, "ADBE Drop Shadow-0005", 18); }
  // ---- section tag during exploded view ----
  txt("SEC", "ICHKI TUZILISH \u00B7 12 DETAL", 32, 320, WHITE, 540, 1740, F3, 7.6, 15.8);
  // ---- part labels ----
  for (var i=0;i<LBL.length;i++){
    var R = LBL[i]; var name = R[0], side = R[1], tin = R[2], tout = R[3], P = R[4];
    var TY = R[5]; var EX = (side == "L") ? 292 : 788; var LX = (side == "L") ? EX + 14 : EX - 14;
    var times = [], shp = [], dpos = [];
    for (var j=0;j<P.length;j++){
      times.push(P[j][0]);
      var sh = new Shape(); sh.vertices = [[P[j][1], P[j][2]], [LX, TY - 11]]; sh.inTangents = [[0,0],[0,0]]; sh.outTangents = [[0,0],[0,0]]; sh.closed = false;
      shp.push(sh); dpos.push([P[j][1], P[j][2]]);
    }
    var sl = c.layers.addShape(); sl.name = "LINE_" + i;
    sl.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([0,0]);
    sl.property("ADBE Transform Group").property("ADBE Position").setValue([0,0]);
    var cont = sl.property("ADBE Root Vectors Group");
    var g = cont.addProperty("ADBE Vector Group"); var gv = g.property("ADBE Vectors Group");
    var pth = gv.addProperty("ADBE Vector Shape - Group"); pth.property("ADBE Vector Shape").setValuesAtTimes(times, shp);
    var st = gv.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue(ION); st.property("ADBE Vector Stroke Width").setValue(1.8);
    var tm = gv.addProperty("ADBE Vector Filter - Trim"); var te = tm.property("ADBE Vector Trim End");
    te.setValueAtTime(tin, 0); te.setValueAtTime(tin+0.45, 100);
    var g2 = cont.addProperty("ADBE Vector Group"); var gv2 = g2.property("ADBE Vectors Group");
    var el = gv2.addProperty("ADBE Vector Shape - Ellipse"); el.property("ADBE Vector Ellipse Size").setValue([12,12]);
    el.property("ADBE Vector Ellipse Position").setValuesAtTimes(times, dpos);
    var fl = gv2.addProperty("ADBE Vector Graphic - Fill"); fl.property("ADBE Vector Fill Color").setValue(ION);
    var sop = sl.property("ADBE Transform Group").property("ADBE Opacity");
    sop.setValueAtTime(tin, 0); sop.setValueAtTime(tin+0.15, 100); sop.setValueAtTime(tout-0.3, 100); sop.setValueAtTime(tout, 0);
    var t = mkText("LBL_" + i, name, 34, 20, WHITE, F2, side=="L" ? ParagraphJustification.RIGHT_JUSTIFY : ParagraphJustification.LEFT_JUSTIFY);
    t.property("ADBE Transform Group").property("ADBE Position").setValue([EX, TY]);
    var top_ = t.property("ADBE Transform Group").property("ADBE Opacity");
    top_.setValueAtTime(tin+0.2, 0); top_.setValueAtTime(tin+0.6, 100); top_.setValueAtTime(tout-0.3, 100); top_.setValueAtTime(tout, 0);
    var ds = t.property("ADBE Effect Parade").addProperty("ADBE Drop Shadow");
    setp(ds, "ADBE Drop Shadow-0001", DEEP); setp(ds, "ADBE Drop Shadow-0002", 200); setp(ds, "ADBE Drop Shadow-0004", 2); setp(ds, "ADBE Drop Shadow-0005", 14);
  }
  L("labels " + LBL.length);
  // ---- end card ----
  var dim = c.layers.addSolid([0.039,0.043,0.051], "ENDCARD_DIM", W, Hh, 1);
  var dop = dim.property("ADBE Transform Group").property("ADBE Opacity"); dop.setValueAtTime(20.6, 0); dop.setValueAtTime(21.4, 72);
  txt("NEYRO", "VOLTA", 132, 180, WHITE, 540, 760, F1B, 21.0);
  txt("SUB", "GT-E", 44, 900, ION, 540, 850, F3, 21.2);
  txt("CTA1", "Sizga ham shunday video kerak bo\u2018lsa,", 42, 0, WHITE, 540, 1320, F2, 21.6);
  txt("CTA2", "Direct\u2019ga murojaat qiling", 42, 0, ION, 540, 1380, F2, 21.7);
  txt("STUDIO", "1618 FRAMES", 24, 500, GREY, 540, 1640, FB, 21.9);
  app.project.save(new File("%(AEP)s")); L("saved aep");
  app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  app.endSuppressDialogs(false);
} catch (e) { L("ERROR " + e.toString() + " line " + e.line); try { app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); } catch(x){} }
log.close();
''' % dict(LOG=LOG, SEQ=SEQ, AEP=AEP, MP4=MP4, DATA=DATA)
open(jsx, 'w', encoding='utf-8').write(J)
osa = 'with timeout of 3000 seconds\ntell application "Adobe After Effects 2027" to DoScript "$.evalFile(' + "'" + jsx + "'" + ')"\nend timeout'
p = subprocess.run(['osascript', '-e', osa], capture_output=True, text=True, timeout=3100)
print('osascript', p.returncode, p.stdout[-500:], p.stderr[-800:])
print(open(LOG).read()[-3000:] if os.path.exists(LOG) else 'NO LOG')
if not os.path.exists(AEP) or 'saved aep' not in (open(LOG).read() if os.path.exists(LOG) else ''): raise SystemExit('AEP yo`q')
try:
    subprocess.run(['osascript', '-e', 'tell application "Adobe After Effects 2027" to quit saving no'], capture_output=True, timeout=60)
except subprocess.TimeoutExpired:
    pass
time.sleep(5); subprocess.run(['pkill', '-9', '-f', 'Adobe After Effects 2027.app/Contents/MacOS']); time.sleep(5)
AER = APP + '/aerender'
t1 = time.time()
ra = subprocess.run([AER, '-project', AEP, '-comp', 'VOLTA_GT-E_v1', '-output', MP4], capture_output=True, text=True, timeout=5400)
print('aerender rc', ra.returncode, '%.0fs' % (time.time() - t1), ra.stdout[-800:], ra.stderr[-400:])
if not os.path.exists(MP4): raise SystemExit('mp4 yo`q')
AUD = WD + '/volta_mix_v1.m4a'
subprocess.run(['curl', '-sSL', '-o', AUD, 'https://raw.githubusercontent.com/alauddinakbarov/agent-ofis/3a60de6/media/volta-mix-v1.m4a'], check=True)
print('audio bytes', os.path.getsize(AUD))
FIN = WD + '/volta_final_v1.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', MP4, '-i', AUD, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', FIN], check=True)
IG = OUT + '/volta_gte_v1_ig_9x16.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', FIN, '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', '3.4M', '-maxrate', '4.5M', '-bufsize', '8M', '-pix_fmt', 'yuv420p', '-r', '25', '-g', '50', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', IG], check=True)
subprocess.run([FF, '-y', '-v', 'error', '-i', FIN, '-vf', 'select=not(mod(n\\,40)),scale=216:-1,tile=5x3', '-frames:v', '1', '-q:v', '3', OUT + '/volta_v1_kadrlar.jpg'], check=True)
for ss, nm in [('9.6', 'lbl_a'), ('11.6', 'lbl_b'), ('14.5', 'lbl_c')]:
    subprocess.run([FF, '-y', '-v', 'error', '-ss', ss, '-i', FIN, '-frames:v', '1', '-q:v', '3', '-vf', 'scale=540:-1', OUT + '/volta_v1_%s.jpg' % nm], check=True)
for ss, nm in [('13.2', 'labels'), ('23.0', 'endcard'), ('2.6', 'hook')]:
    subprocess.run([FF, '-y', '-v', 'error', '-ss', ss, '-i', FIN, '-frames:v', '1', '-q:v', '3', '-vf', 'scale=540:-1', OUT + '/volta_v1_%s.jpg' % nm], check=True)
os.remove(MP4)
r = subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration:format=size', '-of', 'csv', IG], capture_output=True, text=True); print(r.stdout, r.stderr[-300:])
