# Mac navbati: 10 kadrni diktor vaqtiga moslab (NS_FR) renders4 ga render qiladi, keyin AE montaj (run_build.py).
import subprocess, os, json
H = os.path.expanduser('~') + '/AgentOfis/nega/ns01v2'
B = '/Applications/Blender.app/Contents/MacOS/Blender'
TM = json.load(open(H + '/timing.json'))
for k, (a, b) in TM['shots'].items():
    if os.path.isdir('%s/renders4/%s' % (H, k)) and all(len(os.listdir(os.path.join(H, 'renders4', k, d))) == b - a for d in os.listdir(H + '/renders4/' + k)):
        print(k, 'bor'); continue
    env = dict(os.environ, NS_FR=str(b - a))
    r = subprocess.run([B, '-b', '--factory-startup', '--python-expr',
        "import sys;sys.argv=['x','%s','%s/renders4','full'];exec(open('%s/ns01_v3.py').read())" % (k, H, H)],
        capture_output=True, text=True, env=env)
    print(k, b - a, r.returncode, [l for l in r.stdout.splitlines() if 'DONE' in l or 'Error' in l][-3:], r.stderr[-300:] if r.returncode else '')
exec(open(H + '/ae/run_build.py').read())
