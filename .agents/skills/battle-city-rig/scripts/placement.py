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
from mathutils.bvhtree import BVHTree
import struct
D=Path(bpy.data.filepath).parent
rig=sc.objects['Rig'];A=rig.data
assert np.array_equal(q,np.load(O/'land.npz')['q'])
assert not any(o.find_armature() or any(mod.type=='ARMATURE' for mod in o.modifiers) for o in sc.objects if o.type=='MESH')
assert not set(obj.vertex_groups.keys()) & set(A.bones.keys())
assert not rig.animation_data and not rig.parent
g=Path('assets/characters/anims/character_anims.glb').read_bytes()
doc=json.loads(g[20:20+struct.unpack_from('<I',g,12)[0]])
nodes=doc['nodes']; ids=doc['skins'][0]['joints']
ref={nodes[i]['name']:next((nodes[j]['name'] for j in ids if i in nodes[j].get('children',[])),None) for i in ids}
assert len(ref)==53
for n,par in ref.items():
 b=A.bones[n];assert (b.parent.name if b.parent else None)==par
extra=set(A.bones.keys())-ref.keys()
assert len(extra)==5 and not any(A.bones[n].use_deform for n in extra)
BV=BVHTree.FromPolygons(q.tolist(),[list(f.vertices) for f in m.polygons])
def inside(p):
 votes=[]
 for axis in [(1,.03,.06),(-1,.05,-.02),(.03,1,.07),(.03,-1,.08),(.053,.078,-1)]:
  d=Vector(axis).normalized()
  hit,normal,idx,t=BV.ray_cast(p,d)
  votes.append(hit is not None and normal.dot(d)>0)
 return sum(votes)>=3
bones={};outside=[];sym=[]
for b in A.bones:
 n=b.name
 h,t=b.head_local*1000,b.tail_local*1000
 assert b.length>.005 and abs(b.matrix_local.to_3x3().determinant()-1)<1e-5
 if n.startswith('Left'):
  r=A.bones[n.replace('Left','Right')]
  for a,c in [(h,r.head_local*1000),(t,r.tail_local*1000)]:sym.append((Vector((-a.x,a.y,a.z))-c).length)
 if n.endswith('Eye'):
  center=sc.objects['Globe.'+n[0]].matrix_world.translation*1000
  assert (center-h).length<.001 and (t-h).normalized().y<-.999
 elif n!='Root':
  miss=[i for i in range(11) if not inside(h.lerp(t,i/10))]
  if miss:outside.append((n,miss))
 bones[n]=dict(head=list(h),tail=list(t),parent=b.parent.name if b.parent else None,group=b.collections[0].name,connected=b.use_connect,deform=b.use_deform,axis=list(b.matrix_local.to_3x3().col[0]))
info('outside',outside)
info('max reflection error',max(sym))
info('groups',set(x['group'] for x in bones.values()))
info('angles',*[round(math.degrees(A.bones['Left'+a].matrix_local.to_3x3().col[1].angle(A.bones['Left'+b].matrix_local.to_3x3().col[1])),2) for a,b in [('UpperArm','LowerArm'),('UpperLeg','LowerLeg')]])
info('deform groups',obj.vertex_groups.keys())
(D/'placement-audit.json').write_text(json.dumps(dict(units='mm',rest='A pose',matches_name_parent=len(ref),extras=sorted(extra),symmetry_mm=max(sym),outside=outside,bones=bones),indent=2))




assert not outside and max(sym)<.001
