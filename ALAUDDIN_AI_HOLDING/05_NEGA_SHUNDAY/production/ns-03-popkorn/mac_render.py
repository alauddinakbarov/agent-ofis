# Mac navbati (python): NS03 popkorn kadrlarini Blender Cycles (Metal GPU) bilan 1080x1920 render qiladi.
# Ishga tushirish (navbat skripti): git fetch + `git show FETCH_HEAD:<path>` bilan shu faylni o'qib exec qiladi.
# Ish papkasi ~/AgentOfis/nega/ns03v2 (holding klonining ishchi daraxtiga tegmaydi). Fayl o'chirmaydi.
# env: NS_SHOTS="S1,S3" (bo'sh = hammasi), NS_TEST=1 (faqat sinov kadrlari), NS_SAMPLES (standart 16 (OIDN denoise)).
import subprocess, os, json, time, shutil
try: subprocess.Popen(['caffeinate', '-ims', '-w', str(os.getpid())])  # uzun render paytida Mac uxlamasin
except Exception as ex: print('caffeinate', ex)
H = os.path.expanduser('~'); D = H + '/AgentOfis/holding'; W = H + '/AgentOfis/nega/ns03v2'
BR = 'FETCH_HEAD';  # Mac klonida origin/<branch> kuzatuvchi ref yo'q
P = 'ALAUDDIN_AI_HOLDING/05_NEGA_SHUNDAY/production/ns-03-popkorn/'
B = '/Applications/Blender.app/Contents/MacOS/Blender'
FF = next((x for x in (shutil.which('ffmpeg'), H + '/homebrew/bin/ffmpeg', '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
FP = FF[:-6] + 'ffprobe' if FF.endswith('ffmpeg') else 'ffprobe'
OUT = os.environ.get('AGENT_OUT', W + '/out'); os.makedirs(W + '/renders', exist_ok=True); os.makedirs(OUT, exist_ok=True)
subprocess.run(['git', '-C', D, 'fetch', 'origin', 'claude/project-thread-4j78ye'], check=True)
for f in ('ns05.py', 'shots.json', 'build_ae.py', 'overlay.json'):
    r = subprocess.run(['git', '-C', D, 'show', BR + ':' + P + f], capture_output=True)
    assert r.returncode == 0, 'git show xato: ' + f + ' ' + r.stderr.decode()[:200]
    open(W + '/' + f, 'wb').write(r.stdout)
for f in ('mix_03.flac',):
    r = subprocess.run(['git', '-C', D, 'show', BR + ':' + P + 'assets/' + f], capture_output=True)
    assert r.returncode == 0, 'git show xato: ' + f
    os.makedirs(W + '/assets', exist_ok=True); open(W + '/assets/' + f, 'wb').write(r.stdout)
SH = json.load(open(W + '/shots.json'))['shots']
want = [s for s in os.environ.get('NS_SHOTS', '').split(',') if s]
env = dict(os.environ, NS_HERE=W, NS_CYCLES='1', NS_GPU='1', NS_SAMPLES=os.environ.get('NS_SAMPLES', '16'))
log = open(OUT + '/ns03_render_log.txt', 'a')
def run(args):
    t0 = time.time()
    r = subprocess.run([B, '-b', '--factory-startup', '--python', W + '/ns05.py', '--'] + args, capture_output=True, text=True, env=env, cwd=W)
    lines = [l for l in r.stdout.splitlines() if 'DONE' in l or 'Error' in l or 'GPU' in l or 'Traceback' in l]
    msg = '%s %s rc=%d %.0fs %s %s' % (time.strftime('%H:%M'), ' '.join(args), r.returncode, time.time() - t0, lines[-4:], r.stderr[-400:] if r.returncode else '')
    print(msg); log.write(msg + '\n'); log.flush(); return r.returncode
if os.environ.get('NS_TEST'):
    for s in ('S1', 'S5', 'S23'):
        run([s, W + '/test', 'stillfull'])
        for fn in os.listdir(W + '/test'):
            if fn.endswith('.png'): shutil.copy(W + '/test/' + fn, OUT + '/' + fn)
else:
    for s in SH:
        k = s['shot']
        if want and k not in want: continue
        d = W + '/renders/' + k
        if not os.environ.get('NS_FORCE') and os.path.isdir(d) and len([f for f in os.listdir(d) if f.endswith('.png')]) >= s['frames']:
            print(k, 'bor'); continue
        run([k, W + '/renders', 'full'])
    # kontakt varag'i (ffmpeg; Mac python'da PIL yo'q): har tayyor kadrning o'rta kadri
    try:
        import tempfile
        td = tempfile.mkdtemp(); n = 0
        for s in SH:
            p = '%s/renders/%s/f_%04d.png' % (W, s['shot'], max(1, s['frames'] // 2))
            if os.path.exists(p): n += 1; shutil.copy(p, '%s/%03d.png' % (td, n))
        if n:
            subprocess.run([FF, '-y', '-v', 'error', '-framerate', '1', '-i', td + '/%03d.png', '-vf', 'scale=216:384,tile=7x5', '-frames:v', '1', OUT + '/ns03_kadrlar.jpg'], check=True)
    except Exception as ex: print('sheet', ex)

# ---- After Effects montaj (NS_AE=1): jsx yaratish -> AE (osascript DoScript, uzun timeout) -> natija AGENT_OUT ga ----
if os.environ.get('NS_AE'):
    import glob
    missing = [s['shot'] for s in SH if len(glob.glob('%s/renders/%s/f_*.png' % (W, s['shot']))) < s['frames']]
    if missing:
        print('AE to\'xtatildi, renderi to\'liq emas:', missing); log.write('AE skip, missing %s\n' % missing)
    else:
        os.makedirs(W + '/ae', exist_ok=True); os.makedirs(W + '/out', exist_ok=True)
        jsx = W + '/ae/NS03_popkorn.jsx'
        subprocess.run([FF, '-y', '-v', 'error', '-i', W + '/assets/mix_03.flac', '-c:a', 'pcm_s16le', '-ar', '48000', W + '/assets/mix_03.wav'], check=True)
        subprocess.run(['python3', W + '/build_ae.py', W + '/overlay.json', jsx, W], check=True)
        app = 'Adobe After Effects 2027'  # "Render Engine" ilovasida DoScript yo'q
        try: os.remove(W + '/ae/build_log.txt')
        except Exception: pass
        t0 = time.time()
        osa = 'with timeout of 7200 seconds\ntell application "%s" to DoScript "$.evalFile(' % app + "'" + jsx + "'" + ')"\nend timeout'
        r = subprocess.run(['osascript', '-e', osa], capture_output=True, text=True, timeout=7300)
        bl = open(W + '/ae/build_log.txt').read() if os.path.exists(W + '/ae/build_log.txt') else ''
        msg = 'AE %s rc=%d %.0fs %s | %s' % (app, r.returncode, time.time() - t0, r.stderr[-300:], bl[-600:])
        print(msg); log.write(msg + '\n'); log.flush()
        mp4 = W + '/out/NS03_popkorn.mp4'
        if os.path.exists(mp4):
            shutil.copy(mp4, OUT + '/NS03_popkorn_AE.mp4')
            subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-vf', 'select=not(mod(n\\,60)),scale=216:-1,tile=7x4', '-frames:v', '1', OUT + '/NS03_AE_kadrlar.jpg'])
            pr = subprocess.run([FP, '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'compact', mp4], capture_output=True, text=True).stdout
            print(pr); log.write(pr + '\n')
