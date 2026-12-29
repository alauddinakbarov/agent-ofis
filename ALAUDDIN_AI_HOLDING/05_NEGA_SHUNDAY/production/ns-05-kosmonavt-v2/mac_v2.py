# Mac navbati (python): NS05 v2 — K4 grafikni Blender'da render qiladi, AI kadrlardan plates.mp4 yig'adi (build_plates.py),
# keyin After Effects (build_ae_v2.py) bilan grafika + ovoz qo'shib render qiladi; aerender zaxira. Ish papkasi ~/AgentOfis/nega/ns05v2.
# env: NS_STEP=all|k4|plates|ae (standart all). Fayl o'chirmaydi (qayta ishga tushganda mavjud natijadan foydalanadi).
import subprocess, os, json, time, shutil, glob
try: subprocess.Popen(['caffeinate', '-ims', '-w', str(os.getpid())])
except Exception as ex: print('caffeinate', ex)
H = os.path.expanduser('~'); D = H + '/AgentOfis/holding'; W = H + '/AgentOfis/nega/ns05v2'
BR = 'FETCH_HEAD'
P = 'ALAUDDIN_AI_HOLDING/05_NEGA_SHUNDAY/production/ns-05-kosmonavt-v2/'
B = '/Applications/Blender.app/Contents/MacOS/Blender'
FF = next((x for x in (shutil.which('ffmpeg'), H + '/homebrew/bin/ffmpeg', '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
FP = FF[:-6] + 'ffprobe' if FF.endswith('ffmpeg') else 'ffprobe'
os.environ['PATH'] = os.path.dirname(FF) + ':' + os.environ.get('PATH', '')
OUT = os.environ.get('AGENT_OUT', W + '/out'); os.makedirs(W + '/renders', exist_ok=True); os.makedirs(OUT, exist_ok=True)
STEP = os.environ.get('NS_STEP', 'all')
subprocess.run(['git', '-C', D, 'fetch', 'origin', 'claude/project-thread-4j78ye'], check=True)
for f in ['ns08.py', 'shots.json', 'assets/human.json', 'clips.json', 'build_plates.py', 'overlay.json', 'build_ae_v2.py', 'assets/mix_05v2.flac']:
    r = subprocess.run(['git', '-C', D, 'show', BR + ':' + P + f], capture_output=True)
    assert r.returncode == 0, 'git show xato: ' + f + ' ' + r.stderr.decode()[:200]
    os.makedirs(os.path.dirname(W + '/' + f), exist_ok=True); open(W + '/' + f, 'wb').write(r.stdout)
SH = json.load(open(W + '/shots.json'))['shots']
log = open(OUT + '/ns05v2_log.txt', 'a')
def L(m): print(m, flush=True); log.write(m + '\n'); log.flush()
if STEP in ('all', 'k4'):
    n = [s for s in SH if s['shot'] == 'K4'][0]['frames']
    if len(glob.glob(W + '/renders/K4/f_*.png')) < n:
        env = dict(os.environ, NS_HERE=W, NS_CYCLES='1', NS_GPU='1', NS_SAMPLES='24')
        t0 = time.time(); r = subprocess.run([B, '-b', '--factory-startup', '--python', W + '/ns08.py', '--', 'K4', W + '/renders', 'full'], capture_output=True, text=True, env=env, cwd=W)
        L('K4 rc=%d %.0fs %s' % (r.returncode, time.time() - t0, r.stderr[-300:] if r.returncode else ''))
if STEP in ('all', 'plates'):
    t0 = time.time(); r = subprocess.run(['python3', W + '/build_plates.py', W], capture_output=True, text=True)
    L('plates rc=%d %.0fs %s %s' % (r.returncode, time.time() - t0, r.stdout[-400:], r.stderr[-800:]))
    if os.path.exists(W + '/plates.mp4'):
        subprocess.run([FF, '-y', '-v', 'error', '-i', W + '/plates.mp4', '-vf', 'select=not(mod(n\\,60)),scale=216:-1,tile=8x4', '-frames:v', '1', OUT + '/ns05v2_plates_kadrlar.jpg'])
if STEP in ('all', 'ae') and os.path.exists(W + '/plates.mp4'):
    if True:
        os.makedirs(W + '/ae', exist_ok=True); os.makedirs(W + '/out', exist_ok=True)
        jsx = W + '/ae/NS05_kosmonavt.jsx'
        subprocess.run([FF, '-y', '-v', 'error', '-i', W + '/assets/mix_05v2.flac', '-c:a', 'pcm_s16le', '-ar', '48000', W + '/assets/mix_05v2.wav'], check=True)
        subprocess.run(['python3', W + '/build_ae_v2.py', W + '/overlay.json', jsx, W], check=True)
        app = 'Adobe After Effects 2027'  # "Render Engine" ilovasida DoScript yo'q
        try: os.remove(W + '/ae/build_log.txt')
        except Exception: pass
        cr = subprocess.run(['pgrep', '-f', 'AdobeCrashReport'], capture_output=True, text=True).stdout.strip()
        if cr:  # AE avvalgi ishdan crash holatida qolgan: navbat ketma-ket, AE hozir hech kimniki emas
            for pat in ['AdobeCrashReport', 'Adobe After Effects 2027.app/Contents/MacOS']:
                subprocess.run(['pkill', '-9', '-f', pat])
            time.sleep(15); print('AE crash holatidan tozalandi'); log.write('AE crash cleared\n')
        t0 = time.time()
        osa = 'with timeout of 7200 seconds\ntell application "%s" to DoScript "$.evalFile(' % app + "'" + jsx + "'" + ')"\nend timeout'
        r = subprocess.run(['osascript', '-e', osa], capture_output=True, text=True, timeout=7300)
        bl = open(W + '/ae/build_log.txt').read() if os.path.exists(W + '/ae/build_log.txt') else ''
        msg = 'AE %s rc=%d %.0fs %s | %s' % (app, r.returncode, time.time() - t0, r.stderr[-300:], bl[-600:])
        L(msg)
        mp4 = W + '/out/NS05_kosmonavt.mp4'
        aep = W + '/ae/NS05_kosmonavt.aep'
        if not os.path.exists(mp4) and os.path.exists(aep):  # zaxira: aerender CLI bilan
            AER = '/Applications/Adobe After Effects 2027/aerender'
            t1 = time.time()
            ra = subprocess.run([AER, '-project', aep, '-comp', 'NS05_kosmonavt', '-output', mp4, '-continueOnMissingFootage'], capture_output=True, text=True, timeout=7000)
            m2 = 'aerender rc=%d %.0fs exists=%s\n%s\n%s' % (ra.returncode, time.time() - t1, os.path.exists(mp4), ra.stdout[-1500:], ra.stderr[-500:])
            L(m2)
        if os.path.exists(mp4):
            shutil.copy(mp4, OUT + '/NS05_kosmonavt_AE.mp4')
            subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-vf', 'select=not(mod(n\\,60)),scale=216:-1,tile=7x4', '-frames:v', '1', OUT + '/NS05_AE_kadrlar.jpg'])
            pr = subprocess.run([FP, '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'compact', mp4], capture_output=True, text=True).stdout
            L(pr)
