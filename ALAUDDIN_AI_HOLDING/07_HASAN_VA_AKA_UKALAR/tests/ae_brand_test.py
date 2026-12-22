# Hasan va aka-ukalar: After Effects brend sinovi (bepul, nashr yo'q, fayl o'chirmaydi).
# mac_navbat python job: git fetch + `git show FETCH_HEAD:<shu fayl>` bilan exec qilinadi.
# AE'da 3840x2160 25fps 4 s comp: fon #FFF4E0, Baloo 2 sarlavha #4A2E1A, Nunito izoh, brend ranglaridagi doiralar.
# AE renderQueue -> H.264 mp4, ffprobe, kadr, brand_check. Natija AGENT_OUT ga.
import subprocess, os, json, time, shutil, glob
H = os.path.expanduser('~'); D = H + '/AgentOfis/holding'; W = H + '/AgentOfis/hasan/ae_test'
OUT = os.environ.get('AGENT_OUT', W + '/out')
for p in (W + '/ae', W + '/out', OUT): os.makedirs(p, exist_ok=True)
FF = next((x for x in (shutil.which('ffmpeg'), H + '/AgentOfis/tools/bin/ffmpeg', H + '/AgentOfis/keyframes/.keyframes/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
FP = FF[:-6] + 'ffprobe'
R = {'ffmpeg': FF}
stamp = time.strftime('%Y%m%d_%H%M%S')
mp4 = '%s/out/hasan_ae_test_%s.mp4' % (W, stamp); aep = '%s/ae/hasan_ae_test_%s.aep' % (W, stamp); blog = '%s/ae/build_log_%s.txt' % (W, stamp)
JSX = r'''
var LOG=[]; function log(s){LOG.push(String(s));}
function C(h){return [parseInt(h.substr(1,2),16)/255,parseInt(h.substr(3,2),16)/255,parseInt(h.substr(5,2),16)/255];}
function pick(fam,styles){ for(var i=0;i<styles.length;i++){ try{var f=app.fonts.getFontsByFamilyNameAndStyleName(fam,styles[i]); if(f&&f.length){return f[0].postScriptName;}}catch(e){log("fontapi "+e);} } return null; }
try{
app.beginSuppressDialogs(); app.newProject();
var BF=pick("Baloo 2",["ExtraBold","Bold","SemiBold","Regular"]); var NF=pick("Nunito",["Bold","SemiBold","Regular"]);
log("font_baloo "+BF); log("font_nunito "+NF);
var comp=app.project.items.addComp("Hasan_AE_test",3840,2160,1,4,25);
var bg=comp.layers.addSolid(C("#FFF4E0"),"fon",3840,2160,1);
var cols=["#4FA3E0","#F4B93E","#6CC04A"]; var xs=[1320,1920,2520];
for(var i=0;i<3;i++){ var s=comp.layers.addShape(); s.name="doira"+i; var g=s.property("Contents").addProperty("ADBE Vector Group");
  var el=g.property("Contents").addProperty("ADBE Vector Shape - Ellipse"); el.property("Size").setValue([420,420]);
  var fl=g.property("Contents").addProperty("ADBE Vector Graphic - Fill"); fl.property("Color").setValue(C(cols[i]));
  var tr=s.property("Transform"); tr.property("Position").setValue([xs[i],1350]);
  tr.property("Scale").setValueAtTime(0.2*i,[0,0]); tr.property("Scale").setValueAtTime(0.2*i+0.6,[100,100]); }
function txt(str,font,size,col,pos){ var t=comp.layers.addText(str); var p=t.property("Source Text"); var d=p.value; d.resetCharStyle();
  if(font) d.font=font; d.fontSize=size; d.fillColor=C(col); d.applyFill=true; d.applyStroke=false; d.justification=ParagraphJustification.CENTER_JUSTIFY; p.setValue(d);
  t.property("Transform").property("Position").setValue(pos); return t; }
var t1=txt("Bu nimadan tayyorlanadi?",BF,220,"#4A2E1A",[1920,620]);
var t2=txt("Hasan va aka-ukalar",NF,120,"#4A2E1A",[1920,1900]);
t1.property("Transform").property("Opacity").setValueAtTime(0,0); t1.property("Transform").property("Opacity").setValueAtTime(0.8,100);
try{ log("used_font_t1 "+t1.property("Source Text").value.font); log("used_font_t2 "+t2.property("Source Text").value.font);}catch(e){}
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
'''.replace('__AEP__', aep).replace('__MP4__', mp4).replace('__LOG__', blog)
jsx = '%s/ae/hasan_ae_test_%s.jsx' % (W, stamp); open(jsx, 'w').write(JSX)
t0 = time.time()
osa = 'with timeout of 1800 seconds\ntell application "Adobe After Effects 2027" to DoScript "$.evalFile(' + "'" + jsx + "'" + ')"\nend timeout'
r = subprocess.run(['osascript', '-e', osa], capture_output=True, text=True, timeout=1900)
R['ae_rc'] = r.returncode; R['ae_seconds'] = round(time.time() - t0); R['ae_stderr'] = r.stderr[-400:]
R['build_log'] = open(blog).read() if os.path.exists(blog) else 'yoq'
if os.path.exists(mp4):
    R['mp4_bytes'] = os.path.getsize(mp4)
    R['ffprobe'] = subprocess.run([FP, '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'compact', mp4], capture_output=True, text=True).stdout
    fr = OUT + '/hasan_ae_test_kadr.png'
    subprocess.run([FF, '-y', '-v', 'error', '-ss', '3', '-i', mp4, '-frames:v', '1', fr])
    subprocess.run([FF, '-y', '-v', 'error', '-i', fr, '-vf', 'scale=1280:-1', OUT + '/hasan_ae_test_kadr_720.jpg'])
    py = H + '/AgentOfis/holding_venv/bin/python'
    bc = subprocess.run([py if os.path.exists(py) else 'python3', D + '/ALAUDDIN_AI_HOLDING/07_HASAN_VA_AKA_UKALAR/.claude/skills/hasan-aka-ukalar-studio/scripts/brand_check.py', fr], capture_output=True, text=True)
    R['brand_check'] = {'rc': bc.returncode, 'out': (bc.stdout + bc.stderr)[-800:]}
    if os.path.getsize(mp4) < 38 * 1024 * 1024: shutil.copy(mp4, OUT + '/hasan_ae_test.mp4')
    else: R['mp4_mac_path'] = mp4
else:
    R['mp4'] = 'YARATILMADI'
json.dump(R, open(OUT + '/hasan_ae_test.json', 'w'), ensure_ascii=False, indent=1)
print('OK hasan_ae_test rc=%s %ss' % (R['ae_rc'], R['ae_seconds']), R.get('ffprobe', ''), R['build_log'][-500:], R.get('brand_check', ''))
