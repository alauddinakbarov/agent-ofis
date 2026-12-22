# Olma v6: After Effects yakuniy 4K montaj (bepul; nashr yo'q; fayl o'chirmaydi; video Drive'ga chiqmaydi).
# mac_navbat python job: git fetch + `git show FETCH_HEAD:<shu fayl>` bilan exec qilinadi.
# Kirish (Mac): production/olma-v6/clips4k/K*.mp4 (list2.txt tartibi, durs.txt uzunliklari), audio/Olma_v6_mix.wav.
# AE: kadrlar qo'shiq vaqtiga qo'yiladi, joy almashganda 0.4 s yumshoq o'tish, boshida nom, oxirida kanal nomi (Baloo 2 / Nunito).
# Chiqish (faqat Mac): production/olma-v6/ae/Olma_v6_AE_4k.mp4 va _final.mp4 (-14 LUFS). AGENT_OUT ga faqat json + kadrlar varag'i.
import subprocess, os, json, time, shutil, re
try: subprocess.Popen(['caffeinate', '-ims', '-w', str(os.getpid())])
except Exception as ex: print('caffeinate', ex)
H = os.path.expanduser('~')
W = H + '/AgentOfis/holding/ALAUDDIN_AI_HOLDING/07_HASAN_VA_AKA_UKALAR/production/olma-v6'
OUT = os.environ.get('AGENT_OUT', W + '/ae'); AE = W + '/ae'; os.makedirs(AE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FF = next((x for x in (H + '/AgentOfis/tools/bin/ffmpeg', shutil.which('ffmpeg') or '', H + '/AgentOfis/keyframes/.keyframes/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
FP = FF[:-6] + 'ffprobe'
R = {}
names = re.findall(r"file '([^']+)'", open(W + '/clips4k/list2.txt').read())
durs = [float(l.split()[1]) for l in open(W + '/clips4k/durs.txt') if l.strip()]
assert len(names) == len(durs) == 26, (len(names), len(durs))
st = [0.0]
for d in durs[:-1]: st.append(round(st[-1] + d, 3))
total = round(st[-1] + durs[-1], 3); R['total'] = total
scene_cuts = [i for i, t in enumerate(st) if any(abs(t - x) < 0.01 for x in (13.8, 27.6, 55.2, 59.8, 94.6))]
stamp = time.strftime('%Y%m%d_%H%M%S')
aep = '%s/Olma_v6_AE_%s.aep' % (AE, stamp); mp4 = '%s/Olma_v6_AE_4k.mp4' % AE
if os.path.exists(mp4): os.rename(mp4, mp4.replace('.mp4', '_eski_%s.mp4' % stamp))
blog = '%s/build_log_%s.txt' % (AE, stamp)
clips = json.dumps([W + '/clips4k/' + n for n in names]); jst = json.dumps(st); jd = json.dumps(durs); jcut = json.dumps(scene_cuts)
JSX = r'''
var LOG=[]; function log(s){LOG.push(String(s));}
function C(h){return [parseInt(h.substr(1,2),16)/255,parseInt(h.substr(3,2),16)/255,parseInt(h.substr(5,2),16)/255];}
function pick(fam,styles){ for(var i=0;i<styles.length;i++){ try{var f=app.fonts.getFontsByFamilyNameAndStyleName(fam,styles[i]); if(f&&f.length){return f[0].postScriptName;}}catch(e){} } return null; }
function imp(p){ return app.project.importFile(new ImportOptions(new File(p))); }
var CL=__CLIPS__, ST=__ST__, DU=__DU__, CUT=__CUT__, TOT=__TOT__, X=0.4;
try{
app.beginSuppressDialogs(); app.newProject();
var BF=pick("Baloo 2",["ExtraBold","Bold"]); var NF=pick("Nunito",["Bold","SemiBold"]); log("fonts "+BF+" "+NF);
var comp=app.project.items.addComp("Olma_v6",3840,2160,1,TOT,24);
var L=[];
for(var i=0;i<CL.length;i++){ var it=imp(CL[i]); var ly=comp.layers.add(it); ly.startTime=ST[i]; ly.outPoint=ST[i]+DU[i]; L.push(ly); }
for(var k=0;k<CUT.length;k++){ var i=CUT[k]; if(i<1) continue; var p=L[i-1];
  try{ p.timeRemapEnabled=true; p.outPoint=ST[i]+X; }catch(e){log("remap "+i+" "+e);}
  var o=L[i].property("Transform").property("Opacity"); o.setValueAtTime(ST[i],0); o.setValueAtTime(ST[i]+X,100); }
var au=comp.layers.add(imp("__WAV__")); au.startTime=0; au.moveToEnd();
function txt(str,font,size,pos,t0,t1){ var t=comp.layers.addText(str); var p=t.property("Source Text"); var d=p.value; d.resetCharStyle();
  if(font) d.font=font; d.fontSize=size; d.fillColor=C("#FFF4E0"); d.applyFill=true; d.applyStroke=true; d.strokeColor=C("#4A2E1A"); d.strokeWidth=Math.round(size*0.08); d.strokeOverFill=false;
  d.justification=ParagraphJustification.CENTER_JUSTIFY; p.setValue(d);
  var tr=t.property("Transform"); tr.property("Position").setValue(pos); t.inPoint=t0; t.outPoint=t1;
  var o=tr.property("Opacity"); o.setValueAtTime(t0,0); o.setValueAtTime(t0+0.5,100); o.setValueAtTime(t1-0.5,100); o.setValueAtTime(t1,0);
  try{ var sh=t.property("Effects").addProperty("ADBE Drop Shadow"); sh.property("Opacity").setValue(110); sh.property("Distance").setValue(10); sh.property("Softness").setValue(30);}catch(e){log("shadow "+e);}
  return t; }
txt("Olma qo'shig'i",BF,230,[1920,380],0.6,4.4);
txt("Hasan va aka-ukalar",NF,110,[1920,560],0.9,4.4);
txt("Hasan va aka-ukalar",BF,200,[1920,380],TOT-4.2,TOT-0.2);
app.project.save(new File("__AEP__")); log("saved");
var rq=app.project.renderQueue.items.add(comp); var om=rq.outputModule(1); var tl=om.templates; var pk=null;
for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0 && tl[i].indexOf("40")>0){pk=tl[i];break;} }
if(!pk) for(var i=0;i<tl.length;i++){ if(tl[i].indexOf("H.264")==0){pk=tl[i];break;} }
if(pk) om.applyTemplate(pk); log("template "+pk);
om.file=new File("__MP4__");
app.project.renderQueue.render(); log("rendered"); app.project.save(); app.endSuppressDialogs(false);
}catch(e){log("ERR "+e.toString()+" line "+e.line);}
try{var lf=new File("__LOG__"); lf.encoding="UTF-8"; lf.open("w"); lf.write(LOG.join("\n")); lf.close();}catch(e){}
LOG.join("\n");
'''
for k, v in (('__CLIPS__', clips), ('__ST__', jst), ('__DU__', jd), ('__CUT__', jcut), ('__TOT__', str(total)), ('__WAV__', W + '/audio/Olma_v6_mix.wav'), ('__AEP__', aep), ('__MP4__', mp4), ('__LOG__', blog)):
    JSX = JSX.replace(k, v)
jsx = '%s/Olma_v6_AE_%s.jsx' % (AE, stamp); open(jsx, 'w').write(JSX)
t0 = time.time()
osa = 'with timeout of 7200 seconds\ntell application "Adobe After Effects 2027" to DoScript "$.evalFile(' + "'" + jsx + "'" + ')"\nend timeout'
r = subprocess.run(['osascript', '-e', osa], capture_output=True, text=True, timeout=7300)
R['ae_rc'] = r.returncode; R['ae_seconds'] = round(time.time() - t0); R['ae_stderr'] = r.stderr[-400:]
R['build_log'] = open(blog).read() if os.path.exists(blog) else 'yoq'
final = None
if os.path.exists(mp4):
    pr = lambda f: subprocess.run([FP, '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration,size', '-of', 'compact', f], capture_output=True, text=True).stdout
    R['ffprobe_ae'] = pr(mp4)
    e = subprocess.run([FF, '-hide_banner', '-nostats', '-i', mp4, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    R['lufs_ae'] = float(m[-1]) if m else None; R['true_peak_ae'] = float(tp[-1]) if tp else None
    final = mp4.replace('.mp4', '_final.mp4')
    if os.path.exists(final): os.rename(final, final.replace('.mp4', '_eski_%s.mp4' % stamp))
    if R['lufs_ae'] is not None and (abs(R['lufs_ae'] + 14) > 1 or (R['true_peak_ae'] or -9) > -1):
        subprocess.run([FF, '-v', 'error', '-y', '-i', mp4, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', final], check=True)
        R['loudnorm'] = 'qilindi'
    else:
        shutil.copy(mp4, final); R['loudnorm'] = 'kerak emas'
    e = subprocess.run([FF, '-hide_banner', '-nostats', '-i', final, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    R['lufs_final'] = float(m[-1]) if m else None; R['true_peak_final'] = float(tp[-1]) if tp else None
    R['ffprobe_final'] = pr(final); R['final_path'] = final
    subprocess.run([FF, '-v', 'error', '-y', '-i', final, '-vf', 'fps=1/5,scale=384:-1,tile=6x4', '-frames:v', '1', OUT + '/Olma_v6_AE_kadrlar.jpg'])
    for t in (2.0, 118.0):
        subprocess.run([FF, '-v', 'error', '-y', '-ss', str(t), '-i', final, '-frames:v', '1', '-vf', 'scale=1280:-1', OUT + '/Olma_v6_AE_t%03d.jpg' % int(t)])
    subprocess.run(['open', '-a', 'QuickTime Player', final])
else:
    R['mp4'] = 'YARATILMADI'
json.dump(R, open(OUT + '/Olma_v6_AE.json', 'w'), ensure_ascii=False, indent=1)
print('OK olma_ae', {k: R.get(k) for k in ('ae_rc', 'ae_seconds', 'lufs_ae', 'true_peak_ae', 'loudnorm', 'lufs_final', 'true_peak_final', 'final_path')}, R.get('ffprobe_final', ''), R['build_log'][-600:])
