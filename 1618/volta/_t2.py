clean()
M, body, wheels = build_exterior()
G = build_internals(M)
w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.35,0.38,0.42,1)
s = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun','SUN')); bpy.context.scene.collection.objects.link(s); s.rotation_euler=(0.7,0.2,0.6); s.data.energy=3
print('ok', len(bpy.data.objects), {k: len(v) for k, v in G.items()})
