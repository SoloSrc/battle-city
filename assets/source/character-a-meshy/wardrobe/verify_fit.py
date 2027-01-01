import bpy,numpy as np
from pathlib import Path
scene=bpy.context.scene
def snapshot():
    o=bpy.data.objects['Character A | Body']
    dg=bpy.context.evaluated_depsgraph_get()
    m=o.evaluated_get(dg).data
    data=np.empty(3*len(m.vertices),dtype='f')
    m.vertices.foreach_get('co',data)
    return data,o.matrix_world.copy(),[(k.name,k.value) for k in o.data.shape_keys.key_blocks]
a,ma,ka=snapshot()
for obj in scene.objects:
    if obj.type=='MESH':
        print(obj.name,len(obj.data.polygons),obj.dimensions[:])
        if obj.name!='Character A | Body':obj.hide_set(True)
bpy.context.view_layer.update()
assert np.array_equal(a,snapshot()[0])
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd().parent/'character-a.blend'))
b,mb,kb=snapshot()
assert np.array_equal(a,b) and ma==mb and ka==kb
print('MATCH',ka,len(a)//3)
