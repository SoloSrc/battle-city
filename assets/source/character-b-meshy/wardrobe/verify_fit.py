import bpy,numpy as np
from pathlib import Path
scene=bpy.context.scene
def snapshot():
    o=bpy.data.objects['Body B']
    dg=bpy.context.evaluated_depsgraph_get()
    m=o.evaluated_get(dg).data
    data=np.empty(3*len(m.vertices),dtype='f')
    m.vertices.foreach_get('co',data)
    return data,o.matrix_world.copy(),[(k.name,k.value) for k in o.data.shape_keys.key_blocks]
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def mesh(name):
    o=bpy.data.objects['Character B | '+name]
    v=np.empty(3*len(o.data.vertices),dtype='f')
    o.data.vertices.foreach_get('co',v)
    f=np.empty(len(o.data.loops),dtype='i')
    o.data.loops.foreach_get('vertex_index',f)
    return v.reshape(-1,3),f.reshape(-1,3)
def region(v,f,keep):
    idx,t=np.unique(f[keep].flatten(),return_inverse=True)
    return v[idx],t.reshape(-1,3)
v,f=mesh('Outfit')
v,f=region(v,f,v[f,2].max(1)>1.395)
collar=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
h,t=mesh('Hair')
h,t=region(h,t,h[t,2].min(1)<1.54)
for a in [-65,-45,-25,0,25,45,65]:
    turn=np.asarray(Matrix.Rotation(np.deg2rad(a),3,'Z'))
    q=h@turn.T
    hits=collar.overlap(BVHTree.FromPolygons(q.tolist(),t.tolist(),all_triangles=True))
    print('TURN',a,len(hits),q[t[hits[0][1]]].mean(0) if hits else '')

a,ma,ka=snapshot()
for obj in scene.objects:
    if obj.type=='MESH':
        print(obj.name,len(obj.data.polygons),obj.dimensions[:])
        if obj.name!='Body B':obj.hide_set(True)
bpy.context.view_layer.update()
assert np.array_equal(a,snapshot()[0])
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd().parent/'character-b.blend'))
b,mb,kb=snapshot()
assert np.array_equal(a,b) and ma==mb and ka==kb
print('MATCH',ka,len(a)//3)
