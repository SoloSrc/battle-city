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
faces=[set(p.vertices) for p in m.polygons]
lengths=lambda pts:np.linalg.norm(pts[e[:,0]]-pts[e[:,1]],axis=1)
base=lengths(q);ok=base>2
def check():
 pts=coords()
 mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 tree=BVHTree.FromPolygons(pts.tolist(),[list(p.vertices) for p in mesh.polygons])
 hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not faces[a]&faces[b]]
 ratio=lengths(pts)[ok]/base[ok]
 return pts,hits,ratio

sc.frame_set(1)
assert np.abs(coords()-np.load(O/'land.npz')['q']).max()<.001
groups={g.index:g.name for g in obj.vertex_groups if g.name in A.bones}
sums=[];count=[]
for v in obj.data.vertices:
 weights=[g.weight for g in v.groups if g.group in groups and g.weight>0]
 sums.append(sum(weights));count.append(len(weights))
assert min(count)>=1 and max(count)<=4 and max(abs(np.array(sums)-1))<1e-6
out=dict(body_vertices=len(q),weighted_bones=len(groups),max_influences=max(count),normalization_error=max(abs(np.array(sums)-1)),frame_count=sc.frame_end,tests={})
def glints():
 mats=[]
 for objname in ['Glint0.L','Glint1.L','Glint0.R','Glint1.R']:
  o=sc.objects[objname];g=sc.objects['Globe.'+objname[-1]]
  assert o.parent==g
  mat=g.matrix_world.inverted()@o.matrix_world
  assert all(.015<(mat@v.co).length<.045 for v in o.data.vertices)
  mats.append(np.array(mat))
 return np.array(mats)
rest_glints=glints()
out['eye_highlights_checked']=4
for mark in sorted(sc.timeline_markers,key=lambda mark:mark.frame):
 n=mark.name.lower()
 bad=[];lo=1;hi=1;zmin=10;tiny=0
 for j in range(48):
  sc.frame_set(mark.frame+j)
  pts,hits,ratio=check()
  assert np.max(abs(glints()-rest_glints))<.00001
  assert all(fc.is_valid for fc in obj.data.shape_keys.animation_data.drivers)
  if j==20:np.save(O/(n+'.npy'),pts)
  if hits:bad.append([j+mark.frame,len(hits),[list(map(int,x)) for x in hits[:2]]])
  if j==20:
   assert np.max(abs(pts-q))>1
   if n=='twist':assert abs(P['LeftForearmTwist'].rotation_euler.y-math.radians(44))<.001
   if n=='face':assert obj.data.shape_keys.key_blocks['Blink.L'].value>.99
  lo=min(lo,float(ratio.min()));hi=max(hi,float(ratio.max()))
  zmin=min(zmin,float(pts[:,2].min()))
  tiny=max(tiny,abs(float(pts[:,2].min())))
 out['tests'][n]=dict(start=mark.frame,end=mark.frame+47,body_intersections=bad,lowest_mm=zmin,ground_error_mm=tiny,min_edge_ratio=lo,max_edge_ratio=hi)
 info(n,len(bad),bad[:2],round(lo,2),round(hi,2),round(tiny,3))
(D/'audit.json').write_text(json.dumps(out,indent=2))

assert not any(t['body_intersections'] or t['ground_error_mm']>.1 for t in out['tests'].values())
