import math
"""Body B high-resolution cleanup. Run in Blender 5.2.6 on the approved raw candidate."""
import bpy, numpy as np, hashlib, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
src=root/'candidate-01/model.glb'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='8cbf189e10398d4494ecf93e1760ad955886f199f5f14576b829d55e568db8bd'
out=root.parents[2]/'docs/requests/evidence/character-b-cleanup'
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
s=bpy.context.scene
obj=bpy.context.object
obj.name='Body B'
mesh=obj.data
if mesh.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
def arr(seq,key,n,dtype=np.int32):
    a=np.empty(len(seq)*n,dtype=dtype)
    seq.foreach_get(key,a)
    return a.reshape(-1,n)
p=arr(mesh.vertices,'co',3,np.float32).astype(float)*[-1,-1,1]
p[:,2]-=p[:,2].min()
p*=1700/p[:,2].max()
x,y,z=p.T
a=abs(x)
tri=arr(mesh.loops,'vertex_index',1).reshape(-1,3)
edges=arr(mesh.edges,'vertices',2)
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def relax(v,mask,n):
    ids=np.flatnonzero(mask>0)
    r,k=np.concatenate([edges,edges[:,::-1]]).T
    use=mask[r]>0
    r,k=np.searchsorted(ids,r[use]),k[use]
    count=np.bincount(r)[:,None]
    q=v.copy()
    for _ in range(n):
        avg=np.stack([np.bincount(r,q[k,i]) for i in range(3)],1)/count
        q[ids]+=.54*mask[ids,None]*(avg-q[ids])
    return q
neck=smooth((1509-z)/10)*smooth((z-1417)/22)*smooth((1489-z-.33*y)/16)*smooth((34-y)/13)*smooth((69-a)/16)
d=.52*(a-400)-.854*(z-940)
wrist=smooth((d+77)/59)*smooth((42-d)/47)*smooth((a-318)/27)
clean=relax(relax(p,neck,490),wrist,165)
# Smooth falloff through deltoid and upper arm. Carry the hand as a rigid unit.
aligned=clean.copy()
along=.54*(a-151)-.842*(z-1360)
weight=smooth((1460-z)/50)*smooth((a-86-82*smooth((1260-z)/216))/98)*smooth((z-620)/80)
upper=smooth((along+60)/387)
lower=smooth((along-240)/210)
aligned[:,0]+=np.sign(x)*weight*(22+50*upper+13*lower)
aligned[:,1]+=weight*(31+4*upper-20*lower)
aligned[:,2]-=weight*(7*upper-1*lower)
leg=smooth((890-z)/340)*smooth((300-a)/95)
aligned[:,1]+=leg*(35+18*smooth((480-z)/330))
aligned[:,0]-=np.sign(x)*leg*(25*smooth((530-z)/376)-3*smooth((z-260)/200))
previous=aligned.copy()
# Fit a gently domed thorax using the lower ribs and upper trapezius as boundaries.
X,Y,Z=aligned.T
U=abs(X)

def curve(t,values):
    i=np.clip((t-1180)/20,0,len(values)-1.001)
    j=i.astype(int)
    f=i-j
    a,b,c,d=[np.array(values)[np.clip(j+k,0,len(values)-1)] for k in (-1,0,1,2)]
    return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
depth=curve(Z,[70,76,82,88,94.5,101,107,111.5,114,114.5,112,106.6,96.5])
curveX=.00083*U**2+.000000054*U**4
blade=7*np.exp(-((U-67)/42)**2-((Z-1314)/63)**2)
target=-depth+curveX-blade+1.4*np.exp(-(U/18)**2-((Z-1320)/69)**2)
mask=smooth((Z-1200)/73)*smooth((1410-Z)/75)*smooth((155-U)/57)*smooth((-Y-28)/41)
aligned[:,1]+=mask*(target-Y)
# Smooth local surface shape using quadratic patches fitted in the tangent plane.
import os,sys
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
from scipy.spatial import cKDTree
def patches(v,mask,radius):
    A,B,C=v[tri].transpose(1,0,2)
    normals=np.cross(B-A,C-A)
    vn=np.stack([np.bincount(tri.ravel(),np.repeat(n,3)) for n in normals.T],1)
    vn/=np.linalg.norm(vn,axis=1)[:,None]
    tree=cKDTree(v)
    dst=v.copy()
    for i in np.flatnonzero(mask>.0001):
        idx=np.asarray(tree.query_ball_point(v[i],radius))
        n=vn[i]
        u=np.cross(n,[0,0,1] if abs(n[2])<.85 else [0,1,0])
        u/=np.linalg.norm(u)
        t=np.cross(n,u)
        D=(v[idx]-v[i])/radius
        x1,x2,h=D@u,D@t,D@n
        W=np.maximum(1-(D*D).sum(1),0)**3 * smooth((vn[idx]@n-.35)/.45)
        M=np.stack([np.ones(len(idx)),x1,x2,x1*x1,x2*x2,x1*x2],axis=1)
        P=M.T*W
        offset=np.linalg.solve(P@M+np.eye(6)*1e-7,P@h)[0]
        dst[i]+=mask[i]*n*offset*radius
    return dst
area=smooth((Z-1350)/59)*smooth((1540-Z)/23)*smooth((135-U)/50)*smooth((43-Y)/27)*smooth((1500-Z+smooth((-Y-4)/46)*60)/22)
back=smooth((Z-1170)/67)*smooth((1450-Z)/43)*smooth((138-U)/45)*smooth((-Y-66)/30)
for size in (26,36):
    aligned=patches(aligned,area,size)
aligned=patches(aligned,back,42)
# Verify against the actual rest transforms, without binding the high poly source.
with bpy.data.libraries.load(str(root.parent/'character-a-meshy/wardrobe/character-a-production.blend')) as (_,data):
    data.objects=['Rig']
rig=data.objects[0]
s.collection.objects.link(rig)
rig.animation_data_clear()
rig.data.pose_position='REST'
rig.show_in_front=True
rig.data.display_type='STICK'
rig.hide_render=True
rig.name='Shared rig | reference only'
assert len(rig.data.bones)==53
mesh.vertices.foreach_set('co',(p*.001).astype('f').ravel())
mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=bool))
mesh.update()
obj.shape_key_add(name='Basis')
keys=[]
for name,q in [('Neck and wrist seams',clean),('Shared A-pose and stance',p+previous-clean),('Neck and scapula refinement',p+aligned-previous)]:
    k=obj.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',(q*.001).astype('f').ravel())
    k.value=1
    keys.append(k)
obj.active_shape_key_index=0
A,B,C=aligned[tri].transpose(1,0,2)
n=np.cross(B-A,C-A)
assert np.linalg.norm(n,axis=1).min()>1e-9
e=arr(mesh.loops,'edge_index',1).ravel()
assert np.all(np.bincount(e)==2)
tree=BVHTree.FromPolygons((aligned*.001).tolist(),tri.tolist(),all_triangles=True)
hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
print('HITS',len(hits),aligned[tri[hits[0][0]]] if hits else '')
assert not hits
report={'vertices':len(p),'triangles':len(tri),'intersections':len(hits),'height_mm':float(np.ptp(aligned[:,2])),'inside':{}}
for side in ('Left','Right'):
    for joint in ('UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot'):
        name=side+joint
        pt=rig.data.bones[name].head_local
        surface,normal,_,distance=tree.find_nearest(pt)
        value=round((surface-pt).dot(normal)*1000,2)
        print('PIVOT',name,value)
        report['inside'][name]=value
for sign in (-1,1):
    hand=(sign*x>320)&(d>45)
    assert np.ptp((aligned-p)[hand],axis=0).max()<1e-6
assert np.allclose(aligned[(z>1510)&(y>10)],p[(z>1510)&(y>10)])
(out/'checks.json').write_text(json.dumps(report,indent=2))
c=Vector((0,0,.85))
h=1.7
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO'
sh.studio_light='paint.sl'
sh.color_type='SINGLE'
sh.single_color=(.36,.39,.44)
sh.show_specular_highlight=False
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.curvature_ridge_factor=1.1
sh.curvature_valley_factor=1.35
s.render.film_transparent=True
s.view_settings.view_transform='Standard'
s.render.resolution_percentage=100
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.type='ORTHO'
def render(name,angle,w=620,height=1080,scale=1.075,x=0,z=0):
    d=Vector((-math.sin(math.radians(angle)),math.cos(math.radians(angle)),0))
    cam.location=c+h*Vector((x,0,z))+d*h*3
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale*h
    s.render.resolution_x=w
    s.render.resolution_y=height
    s.render.filepath=str(Path(out)/(name+'.png'))
    bpy.ops.render.render(write_still=True)

for state in (0,1):
    keys[2].value=state
    render('blade'+str(state),180,780,520,.344,0,.266)
    render('oblique'+str(state),140,640,540,.307,0,.267)
    render('throat'+str(state),50,660,490,.117,0,.36)
    render('nape'+str(state),127,660,490,.138,0,.36)
for state in (0,1):
    keys[2].value=state
    keys[0].value=state
    keys[1].value=0
    render('neck'+str(state),38,520,400,.152,0,.36)
    render('wrist'+str(state),5,520,400,.125,.226,.053)
    render('other'+str(state),-10,520,400,.125,-.226,.053)
    keys[1].value=state
    render('body'+str(state),0,820,1120)
render('profile',90,410,1120)
render('rear',180,820,1120)
render('front',0,820,1120)
rig.hide_set(True)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
bpy.ops.outliner.orphans_purge(do_recursive=True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.region_3d.view_location=(0,0,.85)
        sp.region_3d.view_distance=2.55
        sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        sp.region_3d.view_perspective='ORTHO'
        sp.overlay.show_overlays=False
s.render.filepath='//review.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-b.blend'),compress=True)
