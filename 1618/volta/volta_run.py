# Live Blender: model + sahna + animatsiya, labels.json, .blend saqlash
import os
WD = os.path.expanduser('~/AgentOfis/1618/volta'); os.makedirs(WD, exist_ok=True)
M, G, car = build_all()
environment(M)
explode(G)
drive(car, G['wheels'])
cam, tgt = camera()
lights_anim(M)
render_setup()
labels_export(cam, WD + '/labels.json')
bpy.ops.wm.save_as_mainfile(filepath=WD + '/volta_v1.blend')
print('VOLTA ok', len(D.objects))
