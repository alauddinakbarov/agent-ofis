# Mac navbati (python): v4 kadrlarini Blender Cycles (Metal GPU) bilan 1080x1920 render qiladi.
# Ishga tushirish (navbat skripti): git fetch + `git show origin/<branch>:<path>` bilan shu faylni o'qib exec qiladi.
# Ish papkasi ~/AgentOfis/nega/ns01v4 (holding klonining ishchi daraxtiga tegmaydi). Fayl o'chirmaydi.
# env: NS_SHOTS="S1,S3" (bo'sh = hammasi), NS_TEST=1 (faqat sinov kadrlari), NS_SAMPLES (standart 32).
import subprocess, os, json, time, shutil
H = os.path.expanduser('~'); D = H + '/AgentOfis/holding'; W = H + '/AgentOfis/nega/ns01v4'
BR = 'origin/claude/project-thread-dam6du'; P = 'ALAUDDIN_AI_HOLDING/05_NEGA_SHUNDAY/production/ns-pilot-01-muz/v4/'
B = '/Applications/Blender.app/Contents/MacOS/Blender'
OUT = os.environ.get('AGENT_OUT', W + '/out'); os.makedirs(W + '/renders', exist_ok=True); os.makedirs(OUT, exist_ok=True)
subprocess.run(['git', '-C', D, 'fetch', 'origin', 'claude/project-thread-dam6du'], check=True)
for f in ('ns04.py', 'shots_v4.json', 'build_ae4.py', 'timing_v4.json'):
    r = subprocess.run(['git', '-C', D, 'show', BR + ':' + P + f], capture_output=True)
    if r.returncode == 0: open(W + '/' + f, 'wb').write(r.stdout)
for f in ('mix_v4.flac',):
    r = subprocess.run(['git', '-C', D, 'show', BR + ':' + P + 'assets/' + f], capture_output=True)
    if r.returncode == 0: os.makedirs(W + '/assets', exist_ok=True); open(W + '/assets/' + f, 'wb').write(r.stdout)
SH = json.load(open(W + '/shots_v4.json'))['shots']
want = [s for s in os.environ.get('NS_SHOTS', '').split(',') if s]
env = dict(os.environ, NS_HERE=W, NS_CYCLES='1', NS_GPU='1', NS_SAMPLES=os.environ.get('NS_SAMPLES', '32'))
log = open(OUT + '/ns_v4_render_log.txt', 'a')
def run(args):
    t0 = time.time()
    r = subprocess.run([B, '-b', '--factory-startup', '--python', W + '/ns04.py', '--'] + args, capture_output=True, text=True, env=env, cwd=W)
    lines = [l for l in r.stdout.splitlines() if 'DONE' in l or 'Error' in l or 'GPU' in l or 'Traceback' in l]
    msg = '%s %s rc=%d %.0fs %s %s' % (time.strftime('%H:%M'), ' '.join(args), r.returncode, time.time() - t0, lines[-4:], r.stderr[-400:] if r.returncode else '')
    print(msg); log.write(msg + '\n'); log.flush(); return r.returncode
if os.environ.get('NS_TEST'):
    for s in ('S1', 'S3'):
        run([s, W + '/test', 'stillfull'])
        for fn in os.listdir(W + '/test'):
            if fn.endswith('.png'): shutil.copy(W + '/test/' + fn, OUT + '/' + fn)
else:
    for s in SH:
        k = s['shot']
        if want and k not in want: continue
        d = W + '/renders/' + k
        if os.path.isdir(d) and len([f for f in os.listdir(d) if f.endswith('.png')]) >= s['frames']:
            print(k, 'bor'); continue
        run([k, W + '/renders', 'full'])
    # kontakt varag'i: har kadrning o'rta kadri (QC uchun)
    try:
        from PIL import Image
        ims = []
        for s in SH:
            p = '%s/renders/%s/f_%04d.png' % (W, s['shot'], max(1, s['frames'] // 2))
            if os.path.exists(p): ims.append(Image.open(p).resize((216, 384)))
        sheet = Image.new('RGB', (216 * 7, 384 * ((len(ims) + 6) // 7)), 'white')
        for i, im in enumerate(ims): sheet.paste(im, (216 * (i % 7), 384 * (i // 7)))
        sheet.save(OUT + '/ns_v4_kadrlar.jpg', quality=85)
    except Exception as ex: print('sheet', ex)
