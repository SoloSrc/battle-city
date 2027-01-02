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

D=Path(os.environ['RIG_OUTPUT']);D.mkdir(exist_ok=True,parents=True)
stem=Path(bpy.data.filepath).stem
assert not any(o.type=='ARMATURE' for o in sc.objects)
bpy.context.preferences.filepaths.save_version=0
ref=np.load(O/'profile.npz')
src=ref['q'];assert q.shape==src.shape
def edges(arr):return set(map(tuple,np.sort(arr,axis=1)))
assert edges(e)==edges(ref['e']),"Cage correspondence needs manual mapping"
assert np.max(np.linalg.norm(q-src,axis=1))<160
np.savez(O/'land.npz',q=q,e=e)
(O/'stem.txt').write_text(stem)
bones=json.loads(str(ref['bones']))
def fit(v):
 x,y,z=v
 if z<1:return Vector(v)
 if x<0:
  p=fit((-x,y,z));p.x*=-1;return p
 dist=np.linalg.norm(src-v,axis=1)
 ids=np.argsort(dist)[:(14 if x>340 else 36)]
 if x>340:ids=ids[src[ids,0]>335]
 a=src[ids];b=q[ids]
 w=1/(dist[ids]+4)**2
 d=np.average(b-a,axis=0,weights=w)
 if x==0:d[0]=0
 return Vector(v+d)
A=bpy.data.armatures.new(stem+' placement')
rig=bpy.data.objects.new('Rig',A);sc.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);bpy.context.view_layer.objects.active=rig
rig.show_in_front=True
groups={n:A.collections.new(n) for n in sorted(set(b['group'] for b in bones))}
bpy.ops.object.mode_set(mode='EDIT')
for item in bones:
 name=item['name'];b=A.edit_bones.new(name)
 h,t=map(fit,[item['head'],item['tail']])
 if name.endswith('Eye'):
  h=sc.objects['Globe.'+name[0]].matrix_world.translation*1000;t=h+Vector((0,-21,0))
 b.head=h*.001;b.tail=t*.001
 if item['parent']:
  b.parent=A.edit_bones[item['parent']]
  b.use_connect=(b.parent.tail-b.head).length<1e-6
 b.align_roll(Vector(item['axis']).cross(b.tail-b.head).normalized())
 b.use_deform=item['deform'] and 'Twist' not in name
 groups[item['group']].assign(b)
 item['head']=list(h);item['tail']=list(t)
bpy.ops.object.mode_set(mode='OBJECT')
for b in A.bones:
 b.color.palette='THEME04' if b.name.startswith('Right') else 'THEME03' if b.name.startswith('Left') else 'THEME09'
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  ar.spaces.active.overlay.show_overlays=True
  ar.spaces.active.overlay.show_relationship_lines=False
(D/'placement.json').write_text(json.dumps(bones,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(D/(stem+'-skeleton.blend')))
weights=ref['weights']
for j,item in enumerate(bones):
 if not item['deform']:continue
 name=item['name'];A.bones[name].use_deform=True
 g=obj.vertex_groups.new(name=name);assert g.name==name
 for i in np.flatnonzero(weights[:,j]):g.add([int(i)],float(weights[i,j]),'REPLACE')
def drive(f,expr,var,bone,kind,mode):
 d=f.driver;v=d.variables.new();v.type='TRANSFORMS';v.name=var
 t=v.targets[0];t.id=rig;t.bone_target=bone;t.transform_type=kind;t.transform_space='LOCAL_SPACE';t.rotation_mode=mode
 d.expression=expr
for side in ['Left','Right']:
 p=rig.pose.bones[side+'ForearmTwist'];p.rotation_mode='XYZ'
 drive(p.driver_add('rotation_euler',1),'twist * 0.55','twist',side+'Hand','ROT_Y','SWING_TWIST_Y')
# Estimate the local cage deformation, regularized toward identity in the surface normal direction.
jac=[]
for i,p in enumerate(src):
 ids=np.argsort(np.linalg.norm(src-p,axis=1))[:18]
 a=src[ids]-p;b=q[ids]-q[i]
 jac.append(np.eye(3)+np.linalg.solve(a.T@a+np.eye(3)*max(8,np.sum(a*a)*.09),a.T@(b-a)))
for ch,delta in zip(json.loads(str(ref['channels'])),ref['delta']):
 k=obj.shape_key_add(name=ch[0],from_mix=False)
 vals=np.empty(len(q)*3,dtype='f');k.relative_key.data.foreach_get('co',vals)
 vals+=np.einsum('ij,ijk->ik',delta,jac).ravel()
 k.data.foreach_set('co',vals)
 drive(k.driver_add('value'),*ch[1:])
if stem=='body-b':
 # Reconcile the compressed anterior hip with the approved fold in joint space.
 profile=np.load(O/'profile.npz')
 donor=profile['q'];channels=json.loads(str(profile['channels']))
 def ease(u):
  u=np.clip(u,0,1);return u*u*(3-2*u)
 keys=obj.data.shape_keys.key_blocks
 for side,sign in [('Left',1),('Right',-1)]:
  b=A.bones[side+'UpperLeg']
  w=np.array([sum(g.weight for g in v.groups if g.group==obj.vertex_groups[b.name].index) for v in obj.data.vertices])
  src=np.array(next(t['head'] for t in json.loads(str(profile['bones'])) if t['name']==b.name))
  dst=np.array(b.head_local)*1000
  x,y,z=donor.T
  mask=ease((sign*x+2)/15)*ease((z-655)/114)*ease((1020-z)/85)*ease((85-y)/85)*ease((190-sign*x)/62)
  for ang in [75]:
   rot=np.exp(-1j*math.radians(ang));m=1-w+w*rot
   def yz(t):return t[...,1]+1j*t[...,2]
   ds=np.zeros_like(q);dt=np.zeros_like(q)
   for name,factor in [(f'Hip {ang} | {b.name}',1),('Hip crease | '+side,(ang/75)**3)]:
    ds+=1000*factor*profile['delta'][[t[0] for t in channels].index(name)]
    key=keys[name]
    dt+=1000*factor*np.array([tuple(v.co-u.co) for v,u in zip(key.data,key.relative_key.data)])
   diff=yz(donor+ds-src)*m-yz(q+dt-dst)*m
   diff+=(-9+3j)*ease((-y+9)/80)
   k=keys[f'Hip {ang} | {b.name}']
   delta=mask*diff/m
   for i in np.flatnonzero(mask):
    k.data[i].co.y+=delta[i].real*.001
    k.data[i].co.z+=delta[i].imag*.001
 bpy.context.view_layer.update()
 # Redistribute the forearm contour along its own axis while the elbow flexes.
 for side in ['Left','Right']:
  b=A.bones[side+'LowerArm']
  direction=np.array((b.tail_local-b.head_local).normalized())
  inward=np.cross(direction,np.array(b.matrix_local.to_3x3().col[0]))
  rel=q-np.array(b.head_local)*1000
  h=rel@direction; r=rel@inward
  mask=np.linalg.norm(rel-h[:,None]*direction,axis=1)<58
  ids=np.flatnonzero(mask&(h>10)&(h<190))
  keys=obj.data.shape_keys.key_blocks
  for ang in [38,72,94,110]:
   k=keys[f'Elbow fold {ang} | {b.name}']
   for i in ids:
    amount=np.interp(h[i],[10,23,57,98,156,190],[0,.5,5.7,-2,-1,0] if r[i]<0 else [0,3,1,-2.6,0,0])
    k.data[i].co+=Vector(inward*(amount*.001*min(1,abs(r[i])/34)**2*(ang/110)**1.6))
 # Anchor the rib cage to the thorax. Blend through the axillary transition.
 for side,sign in [('Left',1),('Right',-1)]:
  groups=[obj.vertex_groups[side+n] for n in ['Shoulder','UpperArm']]
  chest=[obj.vertex_groups[n] for n in ['Chest','UpperChest']]
  keys=[k for k in obj.data.shape_keys.key_blocks if k.name.startswith(('Lift ','Reach ')) and side+'UpperArm' in k.name]
  for i,(xx,y,z) in enumerate(q):
   x=sign*xx
   if x<1 or x>138 or z<1100 or z>1350:continue
   atten=.90*(1-ease((x-104)/29))*(1-ease((z-1217-0.49*max(0,-y))/86))
   atten*=1-ease((z-1246)/32)*(1-ease((abs(y)-28)/45))
   if atten<.001:continue
   weights={g.group:g.weight for g in obj.data.vertices[i].groups}
   dest=max(chest,key=lambda a:weights.get(a.index,0))
   if dest.index not in weights:continue
   moved=0
   for src in groups:
    val=weights.get(src.index,0)
    if val>0:
     src.add([i],val*(1-atten),'REPLACE')
     moved+=val*atten
   if moved:dest.add([i],weights[dest.index]+moved,'REPLACE')
   for k in keys:
    k.data[i].co=k.data[i].co.lerp(k.relative_key.data[i].co,atten)
 bpy.context.view_layer.update()
mod=obj.modifiers.new(stem+' binding','ARMATURE');mod.object=rig;mod.use_bone_envelopes=False
for o in sc.objects:
 if o.type!='MESH' or o==obj:continue
 if o.name.startswith('Glint'):
  assert o.parent==sc.objects['Globe.'+o.name[-1]]
  continue
 world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE'
 o.parent_bone=('LeftEye' if o.name.endswith('.L') else 'RightEye') if o.name.startswith(('Globe','Glint')) else 'Head'
 bpy.context.view_layer.update();o.matrix_world=world
rig.hide_set(True);rig.show_in_front=False
bpy.context.view_layer.objects.active=obj
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':ar.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(D/(stem+'-skinned.blend')))
info('fit',stem,len(A.bones))
