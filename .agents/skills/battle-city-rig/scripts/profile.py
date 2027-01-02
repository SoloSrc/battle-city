import bpy,os,json,math,hashlib
import numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
O=Path(os.environ['ASTRA_BUILD'])
sc=bpy.context.scene
obj=next(o for o in sc.objects if o.type=='MESH' and o.data.shape_keys)
dg=bpy.context.evaluated_depsgraph_get()
m=obj.evaluated_get(dg).data
q=np.array([tuple(obj.matrix_world@v.co) for v in m.vertices])*1000
e=np.array([a.vertices[:] for a in m.edges])
def info(*a):print('INFO_',*a)

from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent
if D.name=='rig-study':D=D.parent/'skin-study'
D.mkdir(exist_ok=True)
rig=sc.objects['Rig'];A=rig.data;P=rig.pose.bones
bpy.context.preferences.filepaths.save_version=0

assert "ridge_pass" not in rig, "Use the bundled profile or a pre-collar donor"
assert rig.animation_data is None or not rig.animation_data.action
keys=obj.data.shape_keys
assert not keys.animation_data.action
bones=[]
for b in A.bones:
 bones.append(dict(name=b.name,parent=b.parent.name if b.parent else None,group=b.collections[0].name,head=list(b.head_local*1000),tail=list(b.tail_local*1000),axis=list(b.matrix_local.to_3x3().col[0]),deform=b.use_deform))
weights=np.zeros((len(q),len(bones)))
for j,b in enumerate(bones):
 g=obj.vertex_groups.get(b['name'])
 if g:
  for v in obj.data.vertices:
   weights[v.index,j]=sum(w.weight for w in v.groups if w.group==g.index)
channels=[];deltas=[]
for fc in keys.animation_data.drivers:
 k=keys.key_blocks[fc.data_path.split('"')[1]]
 v=fc.driver.variables[0];t=v.targets[0]
 assert fc.driver.type=='SCRIPTED' and len(fc.driver.variables)==1
 channels.append([k.name,fc.driver.expression,v.name,t.bone_target,t.transform_type,t.rotation_mode])
 deltas.append([tuple(a.co-b.co) for a,b in zip(k.data,k.relative_key.data)])
assert len(bones)==58 and len(channels)==92
O.mkdir(exist_ok=True,parents=True)
np.savez_compressed(O/'profile.npz',q=q,e=e,bones=json.dumps(bones),weights=weights,channels=json.dumps(channels),delta=np.array(deltas,dtype='f'))
info(len(channels),len(bones))
