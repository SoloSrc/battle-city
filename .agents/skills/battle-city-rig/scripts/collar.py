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
def coords(o=obj):
 bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices])*1000
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)

# Fit the clavicle contour on the shared cage using the full lift, in millimetres.
ids=np.array([94,734,8,509,55,736,60])
assert all(((e==i).any(1)&(e==j).any(1)).any() for i,j in zip(ids,ids[1:]))
assert sc.timeline_markers['LIFT'].frame==1 and 'ridge_pass' not in rig
keys=obj.data.shape_keys.key_blocks
names=['Lift '+str(a)+' | LeftUpperArm' for a in (32,54,72)]
mirror=np.array([np.linalg.norm(q-q[i]*[-1,1,1],axis=1).argmin() for i in ids])
assert np.max(abs(q[mirror]-q[ids]*[-1,1,1]))<.02
def error(p):
 # Excess height of each interior point above the chord between its neighbours.
 x,z=p[:,0],p[:,2]
 assert np.min(np.diff(x))>0
 return np.max(abs(z[1:-1]-(z[:-2]+np.diff(x)[:-1]*(z[2:]-z[:-2])/(x[2:]-x[:-2]))))
samples=[];targets=[];before=[]
for j in range(1,21):
 sc.frame_set(j+1)
 p=coords()[ids];before.append(error(p))
 target=p.copy()
 for _ in range(6):
  x,z=target[:,0],target[:,2]
  u=(x[1:-1]-x[:-2])/(x[2:]-x[:-2])
  target[1:-1,2]+=.58*(z[:-2]*(1-u)+z[2:]*u-z[1:-1])
  target[1:-1,0]+=.21*((x[:-2]+x[2:])/2-x[1:-1])
 # Fade out near rest and anchor the shoulder cap at the upper arm.
 diff=(target-p)*smooth(j/10)
 diff[-2]*=.95
 samples.append([keys[n].value for n in names])
 for k,i in enumerate(ids):
  mat=np.zeros((3,3))
  for v in obj.data.vertices[i].groups:
   bone=P.get(obj.vertex_groups[v.group].name)
   if bone:mat+=v.weight*np.array((bone.matrix@bone.bone.matrix_local.inverted()).to_3x3())
  diff[k]=np.linalg.solve(mat,diff[k])
 targets.append(diff.ravel())
delta=np.linalg.lstsq(samples,targets,rcond=None)[0].reshape(3,len(ids),3)
def apply(rig,obj):
 ks=obj.data.shape_keys.key_blocks
 for side,indices,s in [('Left',ids,1),('Right',mirror,-1)]:
  for name,diff in zip(names,delta):
   k=ks[name.replace('Left',side)]
   for i,v in zip(indices,diff):k.data[i].co+=Vector(v*[s,1,1])*.001
 rig['ridge_pass']=1
 ks.id_data.update_tag()
apply(rig,obj)
after=[]
for j in range(1,21):
 sc.frame_set(j+1)
 p=coords()
 after.append(max(error(p[ids]),error(p[mirror]*[-1,1,1])))
info("peak offset, mm",before[-1],after[-1])
assert max(after[9:])<1.0, "Inspect upper collar silhouette"
(D/'collar-audit.json').write_text(json.dumps(dict(vertices=ids.tolist(),mirror=mirror.tolist(),frames=list(range(2,22)),before_mm=before,after_mm=after),indent=2))
sc.frame_set(1)
assert np.max(abs(coords()-q))<.001

f=Path(bpy.data.filepath)
assert f.name.endswith('-deformation.blend')
neutral=f.with_name(f.name.replace('-deformation','-skinned'))
assert neutral.is_file()
bpy.ops.wm.save_as_mainfile(filepath=str(f))
bpy.ops.wm.open_mainfile(filepath=str(neutral))
sc=bpy.context.scene
obj=next(o for o in sc.objects if o.type=='MESH' and o.data.shape_keys)
assert 'ridge_pass' not in sc.objects['Rig']
apply(sc.objects['Rig'],obj)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(neutral))
