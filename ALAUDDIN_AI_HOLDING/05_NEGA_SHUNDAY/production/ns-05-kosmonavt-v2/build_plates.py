"""NS05 v2: barcha kadrlarni bitta 1080x1920 30 fps plates.mp4 ga yig'adi (AE shu ustiga grafika qo'yadi).
Manbalar clips.json: AI video (url), AI rasm (url, sekin zoom/pan), K4 = Blender PNG (renders/K4), LOGO = qog'oz fon.
python3 build_plates.py WORKDIR   (ffmpeg kerak; Mac va bulutda ishlaydi)"""
import json, os, subprocess, sys, shutil, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1] if len(sys.argv) > 1 else HERE
FF = next((x for x in (shutil.which('ffmpeg'), os.path.expanduser('~/homebrew/bin/ffmpeg'), '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
C = json.load(open(os.path.join(W, 'clips.json'))); SH = json.load(open(os.path.join(W, 'shots.json')))['shots']
SRC = os.path.join(W, 'src'); SEG = os.path.join(W, 'seg'); os.makedirs(SRC, exist_ok=True); os.makedirs(SEG, exist_ok=True)
def get(url, path):
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=300) as r, open(path + '.part', 'wb') as f: shutil.copyfileobj(r, f)
        os.replace(path + '.part', path)
    return path
def ff(args): subprocess.run([FF, '-y', '-v', 'error'] + args, check=True)
ENC = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', '30', '-an']
FIT = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1'
lst = []
for s in SH:
    k, n = s['shot'], s['frames']; out = os.path.join(SEG, '%s.mp4' % k)
    if k in C['use']:
        src, off = C['use'][k]; cl = C['clips'][src]
        p = get(cl['url'], os.path.join(SRC, src + '.mp4'))
        ff(['-ss', '%.3f' % off, '-i', p, '-vf', FIT + ',fps=30', '-frames:v', str(n)] + ENC + [out])
    elif k in C['stills']:
        st = C['stills'][k]; p = get(st['url'], os.path.join(SRC, k + '.png'))
        z0, z1 = st['zoom']; px, py = st['pan']
        # 2x o'lchamda zoompan (silliq), keyin 1080x1920
        zp = ("scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,"
              "zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)+{px}*on/{n}':y='ih/2-(ih/zoom/2)+{py}*on/{n}':d={n}:s=1080x1920:fps=30").format(z0=z0, z1=z1, n=n, px=px * 2, py=py * 2)
        ff(['-loop', '1', '-i', p, '-vf', zp, '-frames:v', str(n)] + ENC + [out])
    elif k == 'K4':
        ff(['-framerate', '30', '-i', os.path.join(W, 'renders', 'K4', 'f_%04d.png'), '-vf', FIT, '-frames:v', str(n)] + ENC + [out])
    else:  # LOGO: qog'oz fon
        ff(['-f', 'lavfi', '-i', 'color=c=0xFAF8F3:s=1080x1920:r=30', '-frames:v', str(n)] + ENC + [out])
    lst.append("file '%s'" % out); print(k, n, 'ok', flush=True)
open(os.path.join(SEG, 'list.txt'), 'w').write('\n'.join(lst) + '\n')
ff(['-f', 'concat', '-safe', '0', '-i', os.path.join(SEG, 'list.txt'), '-c', 'copy', os.path.join(W, 'plates.mp4')])
print('plates', os.path.join(W, 'plates.mp4'))
