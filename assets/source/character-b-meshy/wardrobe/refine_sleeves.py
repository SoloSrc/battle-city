"""Replace both distal jacket sleeves on the fitted Body B study. Run in Blender."""
import bpy, os, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).resolve()==root/'character-b-fitted.blend'
cache=Path(os.environ['ASTRA_BUILD'])
s=bpy.context.scene
cam=s.camera
o=bpy.data.objects['Character B | Outfit']
body=bpy.data.objects['Body B']
def coords(o):
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 a=np.empty(len(m.vertices)*3,'f')
 m.vertices.foreach_get('co',a)
 return a.reshape(-1,3)*1000
def render(name,side,direction):
 t=Vector((side*.406,0,1.016))
 cam.location=t+Vector(direction).normalized()*3
 cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=.443
 s.render.resolution_x=490;s.render.resolution_y=490
 s.render.filepath=str(cache/(name+'.png'))
 bpy.ops.render.render(write_still=True)
def shots(prefix):
 for side,label in [(1,'L'),(-1,'R')]:
    for i,dr in enumerate([(0,1,0),(0,-1,0),(.95*side,.25,-.91),(side,.12,.6)]):
        render(prefix+label+str(i),side,dr)

def read(seq,key,n):
 a=np.empty(len(seq)*n,'i');seq.foreach_get(key,a)
 return a.reshape(-1,n)
def fit(v,f,slots,side):
 origin=np.array([470*side,0.,930])
 axis=np.array([.545*side,0,-.838]);axis/=np.linalg.norm(axis)
 lateral=np.array([.838*side,0,.545]);lateral/=np.linalg.norm(lateral)
 front=np.array([0.,1.,0.])
 t=(v-origin)@axis
 r=(v-origin)@lateral
 cut=-218.
 remove=(t>cut)&(abs(r)<120)&(abs(v[:,1])<120)
 cross=remove[f].any(1)&~remove[f].all(1)
 keep=~remove[f].any(1)
 verts=list(v)
 triangles=[];colours=[];cuts={}
 def split(i,j):
    key=tuple(sorted((i,j)))
    if key not in cuts:
        assert (t[i]-cut)*(t[j]-cut)<=0
        cuts[key]=len(verts)
        verts.append(v[i]+(v[j]-v[i])*((cut-t[i])/(t[j]-t[i])))
    return cuts[key]
 boundary={}
 for face in f[cross]:
    poly=[]
    for i,j in zip(face,face[[1,2,0]]):
        if not remove[i]:poly.append(i)
        if remove[i]!=remove[j]:poly.append(split(i,j))
    for i,j in zip(poly,poly[1:]+poly[:1]):
        if min(i,j)>=len(v):boundary[j]=i
    for j in range(2,len(poly)):
        triangles.append([poly[0],poly[j-1],poly[j]]);colours.append(0)
 ring=[next(iter(boundary))]
 while boundary[ring[-1]]!=ring[0]:
    ring.append(boundary[ring[-1]])
    assert len(ring)<=len(boundary)
 assert len(ring)==len(boundary)==len(cuts)
 q=np.asarray([verts[i] for i in ring])-origin
 u=q@lateral+20
 w=q[:,1]
 angle=np.unwrap(np.arctan2(w/50,u/62))
 direction=np.sign(angle[-1]-angle[0])
 exact=angle[0]+direction*np.arange(len(ring))*2*np.pi/len(ring)
 print('EDGE',len(ring),np.min(np.diff(angle)*direction),np.max(abs(angle-exact)))
 # transition from the original folds to an even cloth taper
 from scipy.interpolate import PchipInterpolator
 profiles=PchipInterpolator([-218,-194,-165,-125,-75,-35,-12,0],
  [[-20,0,62,50],[-14,0,58,50],[-9,-1,53,49],[-6,-3,49,46],[-3,-5,44,42],[-2,-5,41,39],[-2,-4,40,38],[-2,-4,40,38]])
 def smooth(z):
    z=np.clip(z,0,1);return z*z*(3-2*z)
 for height,extra,slot in [(h,0,0) for h in range(-216,-15,3)]+[(-13,0,0),(-11,0,0),(-10.5,.45,4),(-9,.65,4),(-4,.65,4),(-3,0,4),(-3,-1.6,4),(-4,-2.3,4),(-11,-2.3,4),(-15,-2.3,0)]:
    cx,cy,rx,ry=profiles(height)
    blend=smooth((height-cut)/73)
    theta=angle+blend*(exact-angle)
    fold=1.3*np.sin(3*theta+.025*height)*np.sin(np.pi*(height+218)/215)**2
    X=cx+(rx+extra+fold)*np.cos(theta)+(1-blend)*(u-62*np.cos(angle))
    Y=cy+(ry+extra+fold)*np.sin(theta)+(1-blend)*(w-50*np.sin(angle))
    loop=list(range(len(verts),len(verts)+len(ring)))
    verts.extend(origin+height*axis+X[:,None]*lateral+Y[:,None]*front)
    for j in range(len(loop)):
        triangles.extend([[ring[j-1],ring[j],loop[j]],[ring[j-1],loop[j],loop[j-1]]])
        colours.extend([slot,slot])
    ring=loop
 faces=np.vstack((f[keep],triangles))
 idx,inv=np.unique(faces.ravel(),return_inverse=True)
 return np.asarray(verts)[idx],inv.reshape(-1,3),np.r_[slots[keep],colours]
import sys
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
v=coords(o).astype(float)
f=read(o.data.loops,'vertex_index',1).reshape(-1,3)
slots=read(o.data.polygons,'material_index',1).ravel()
for side in (1,-1):v,f,slots=fit(v,f,slots,side)
# Blend only the joined edges of the sleeves. Preserve cuff piping and elbow folds.
t=.545*(abs(v[:,0])-470)-.838*(v[:,2]-930)
r=.838*(abs(v[:,0])-470)+.545*(v[:,2]-930)
mask=np.clip(1-((t+218)/48)**2,0,1)**2*(abs(r)<108)
ids=np.flatnonzero(mask>0)
rows,cols=f.ravel(),f[:,[1,2,0]].ravel()
ok=mask[rows]>0
rows,cols=np.searchsorted(ids,rows[ok]),cols[ok]
cnt=np.bincount(rows)[:,None]
for _ in range(52):
    avg=np.column_stack([np.bincount(rows,v[cols,j]) for j in range(3)])/cnt
    v[ids]+=.58*mask[ids,None]*(avg-v[ids])
m=bpy.data.meshes.new('Jacket and outfit | revised sleeves')
m.vertices.add(len(v));m.vertices.foreach_set('co',(v*.001).astype('f').ravel())
m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').ravel())
m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
for mat in o.data.materials:m.materials.append(mat)
m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
m.polygons.foreach_set('material_index',slots.astype('i'))
m.update(calc_edges=True)
o.data=m
bpy.context.view_layer.update()
acc=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
hits=acc.overlap(BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get()))
bad=[(i,j) for i,j in acc.overlap(acc) if i<j and set(f[i]).isdisjoint(f[j])]
print('CHECK',len(hits),len(bad),[v[f[i]].mean(0) for i,j in bad[:3]],flush=True)
bpy.data.objects['Character B | Hair'].hide_render=True
shots('new')
bpy.data.objects['Character B | Hair'].hide_render=False
assert not hits and not bad

out=root.parents[3]/'docs/requests/evidence/character-b-sleeves'
out.mkdir(parents=True,exist_ok=True)
def full(name,direction):
    t=Vector((0,0,.86))
    cam.location=t+Vector(direction).normalized()*3
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=1.9
    s.render.resolution_x=880;s.render.resolution_y=1200
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
full('back',(.35,-1,.08))
full('front',(0,1,0))
s.render.filepath='//review.png'
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-b-sleeves.blend'),compress=True)
