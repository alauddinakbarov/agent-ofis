# Mac navbati (python): AE natijasidan Instagram nusxasi (H.264 high, ~5 Mbit/s, AAC 192k, faststart) yasaydi,
# AGENT_OUT ga qo'yadi va bulut tekshiruvi uchun shu branchga deliver/ papkasiga push qiladi (vaqtinchalik worktree, ishchi daraxtga tegmaydi).
import subprocess, os, shutil, tempfile
H = os.path.expanduser('~'); D = H + '/AgentOfis/holding'; W = H + '/AgentOfis/nega/ns03'
BR = 'claude/project-thread-4j78ye'; P = 'ALAUDDIN_AI_HOLDING/05_NEGA_SHUNDAY/production/ns-03-popkorn/deliver/'
FF = next((x for x in (shutil.which('ffmpeg'), H + '/AgentOfis/tools/bin/ffmpeg', '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg') if x and os.path.exists(x)), 'ffmpeg')
OUT = os.environ.get('AGENT_OUT', W + '/out')
src = W + '/out/NS03_popkorn.mp4'; ig = W + '/out/NS03_popkorn_instagram.mp4'
subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                '-b:v', '4.5M', '-maxrate', '5M', '-bufsize', '10M', '-r', '30', '-g', '60', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                '-movflags', '+faststart', ig], check=True)
print('ig bytes', os.path.getsize(ig)); shutil.copy(ig, OUT + '/NS03_popkorn_instagram.mp4')
wt = tempfile.mkdtemp() + '/wt'
subprocess.run(['git', '-C', D, 'fetch', 'origin', BR], check=True)
subprocess.run(['git', '-C', D, 'worktree', 'add', '--detach', wt, 'FETCH_HEAD'], check=True)
try:
    os.makedirs(wt + '/' + P, exist_ok=True); shutil.copy(ig, wt + '/' + P + 'NS03_popkorn_instagram.mp4')
    subprocess.run(['git', '-C', wt, 'add', P], check=True)
    subprocess.run(['git', '-C', wt, '-c', 'user.name=Agent Ofis Mac', '-c', 'user.email=mac@agentofis.local', 'commit', '-m', 'NS03: AE yakuniy Instagram nusxasi (QC uchun)'], check=True)
    r = subprocess.run(['git', '-C', wt, 'push', 'origin', 'HEAD:refs/heads/' + BR], capture_output=True, text=True)
    print('push rc', r.returncode, r.stdout[-300:], r.stderr[-500:])
finally:
    subprocess.run(['git', '-C', D, 'worktree', 'remove', '--force', wt])
