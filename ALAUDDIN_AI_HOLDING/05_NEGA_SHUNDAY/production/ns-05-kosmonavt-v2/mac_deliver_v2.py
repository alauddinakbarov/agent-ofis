# Mac navbati (python): AE natijasidan Instagram nusxasi (H.264 high, ~4,5 Mbit/s, AAC 192k, faststart) yasaydi va AGENT_OUT ga qo'yadi.
# Bulut QC uchun nusxa 9 MB bo'laklarga bo'linadi (Drive ulagichi 10 MB dan katta faylni yuklamaydi); uzunlik va sha256 chop etiladi.
# Mac klonida git push huquqi yo'q (18-dek saboq) — push qilinmaydi.
import subprocess, os, shutil, hashlib
H = os.path.expanduser('~'); W = H + '/AgentOfis/nega/ns05v2'
FF = next((x for x in (shutil.which('ffmpeg'), H + '/AgentOfis/tools/bin/ffmpeg', '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
OUT = os.environ.get('AGENT_OUT', W + '/out')
src = W + '/out/NS05_kosmonavt.mp4'; ig = W + '/out/NS05_kosmonavt_instagram.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                '-b:v', '4.5M', '-maxrate', '5M', '-bufsize', '10M', '-r', '30', '-g', '60', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                '-movflags', '+faststart', ig], check=True)
d = open(ig, 'rb').read(); n = 9000000
for i in range(0, len(d), n):
    open(os.path.join(OUT, 'ns05v2_ig.part%02d.bin' % (i // n)), 'wb').write(d[i:i + n])
print('ig bytes', len(d), 'sha256', hashlib.sha256(d).hexdigest(), 'parts', (len(d) + n - 1) // n)
