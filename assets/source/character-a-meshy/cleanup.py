"""Run in Blender 5.2 with --background --factory-startup --python-exit-code 1 --python cleanup.py."""
import bpy, numpy as np, hashlib
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
out=root.parents[2]/'docs/requests/evidence/character-a-cleanup'
out.mkdir(exist_ok=True,parents=True)
src=root/'candidate-01/model.glb'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='3c8c95deeeceafb4406409757fd83f9608bca7323c91d76ea4ac8c64a08a2dbb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
obj=bpy.context.object
mesh=obj.data
obj.name='Character A | Body'
mesh.name='Candidate 01'
if mesh.has_custom_normals:
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
n=len(mesh.vertices)
def read(seq,key,dtype,w):
    a=np.empty(len(seq)*w,dtype=dtype)
    seq.foreach_get(key,a)
    return a.reshape(-1,w)
# Work in the original glTF axes.
p=read(mesh.vertices,'co',np.float32,3).astype(float)[:,[0,2,1]]*[1,1,-1]
tri=read(mesh.loops,'vertex_index',np.int32,1).reshape(-1,3)
edge=read(mesh.edges,'vertices',np.int32,2)
x,y,z=p.T
u=abs(x)
def soft(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
# Protect the chin and lower face, accounting for the sloped collar.
neck=soft((y-.659)/.027)*soft((.748-y-.29*(z+.10))/.023)*soft((.027-z)/.019)*soft((.076-u)/.015)
d=(u-y)/2**.5
wrist=soft((d-.228)/.034)*soft((.332-d)/.029)*soft((u-.4)/.05)
def relax(points,mask,steps):
    ids=np.flatnonzero(mask>0)
    rows,cols=np.concatenate([edge,edge[:,::-1]]).T
    valid=mask[rows]>0
    rows,cols=np.searchsorted(ids,rows[valid]),cols[valid]
    factor=.52*mask[ids,None]
    count=np.bincount(rows)[:,None]
    q=points.copy()
    for i in range(steps):
        avg=np.stack([np.bincount(rows,q[cols,j]) for j in range(3)],axis=1)/count
        q[ids]+=factor*(avg-q[ids])
    return q
clean=relax(p,neck,95)
clean=relax(clean,wrist,128)
# Close the arm angle toward the shared A-pose, with a gradual shoulder transition.
posed=clean.copy()
a,b,c=clean.T
angle=np.deg2rad(11)*soft((abs(a)-.151)/.116)*soft((abs(a)-.235+.115*soft((b-.07)/.27))/.052)
dx,dy=abs(a)-.192,b-.510
posed[:,0]=np.sign(a)*(.192+dx*np.cos(angle)+dy*np.sin(angle))
posed[:,1]=.510+dy*np.cos(angle)-dx*np.sin(angle)
scale=1.70/np.ptp(y)
def local(v):
    return ((v-[0,min(y),0])[:,[0,2,1]]*[-1,1,1]*scale).astype('f')
mesh.vertices.foreach_set('co',local(p).ravel())
mesh.update()
obj.shape_key_add(name='Basis')
for name,q in [('Collar and cuffs',clean),('A-pose shoulders',p+posed-clean)]:
    k=obj.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',local(q).ravel())
    k.value=1
obj.active_shape_key_index=0
mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=bool))
def normals(v):
    A,B,C=v[tri].transpose(1,0,2)
    return np.cross(B-A,C-A)
assert np.allclose(posed[y<-.07],p[y<-.07])
print('STATS',n,len(tri),'max seam edit in metres',scale*np.max(np.linalg.norm(clean-p,axis=1)),flush=True)
# A flattened ledge may rotate its normals past 90 degrees. Check for
# actual folds via adjacent faces and intersecting non-neighbour triangles.
from mathutils.bvhtree import BVHTree
def validate(q):
    f=normals(q)
    assert np.min(np.linalg.norm(f,axis=1))>1e-12
    f/=np.linalg.norm(f,axis=1)[:,None]
    e=read(mesh.loops,'edge_index',np.int32,1).ravel()
    assert np.all(np.bincount(e)==2)
    pairs=np.argsort(e).reshape(-1,2)//3
    dots=np.sum(f[pairs[:,0]]*f[pairs[:,1]],axis=1)
    tree=BVHTree.FromPolygons(local(q).tolist(),tri.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    print('STATS intersections',len(hits),'min adjacent dot',dots.min(),flush=True)
    assert not hits and dots.min()>-.9
validate(posed)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Studio')

scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.085,.11,.15,1)
mat=bpy.data.materials.new('Studio clay')
mat.diffuse_color=(.35,.45,.55,1)
mat.roughness=.61
mesh.materials.clear()
mesh.materials.append(mat)
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.max_bounces=1
scene.cycles.use_denoising=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def aim(o,at):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size,color in [((2,2.4,3.8),230,1.7,(1,.91,.8)),((-2,1.8,1.6),65,2,(.73,.85,1)),((-.9,-2,2.3),255,1.3,(.75,.91,1))]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.data.energy=power
    light.data.size=size
    light.data.color=color
    aim(light,(0,0,1))
bpy.ops.object.camera_add()
cam=scene.camera=bpy.context.object
cam.data.type='ORTHO'
def view(target,direction,width,w,h):
    t=Vector(local(np.array([target]))[0])
    cam.location=t+Vector(direction).normalized()*3
    aim(cam,t)
    cam.data.ortho_scale=width
    scene.render.resolution_x=w
    scene.render.resolution_y=h
def shot(name):
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
keys=mesh.shape_keys.key_blocks
keys[2].value=0
for state in (0,1):
    keys[1].value=state
    for name,target,ang,width in [('neck',(0,.699,-.035),(.6,1,-.19),.215),('wrist',(.545,.142,.058),(.22,1,.15),.181),('other',(-.545,.142,.058),(-.3,-1,.15),.181)]:
        view(target,ang,width,560,420)
        shot(name+str(state))
keys[2].value=1
view((0,0,0),(0,1,0),1.87,880,1240)
shot('body')
view((0,0,0),(.75,-1,.12),1.87,880,1240)
shot('back')
view((0,0,0),(0,1,0),1.87,880,1240)
# Preserve rigid distances throughout the fingers.
for sign in (-1,1):
    select=(sign*x>.5)&(d>.338)
    dist=lambda v: np.linalg.norm(v[select]-v[select][0],axis=1)
    assert np.max(abs(dist(p)-dist(posed)))<1e-7

bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
scene.render.filepath='//review.png'
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_location=(0,0,.85)
        space.region_3d.view_distance=2.55
        space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        space.region_3d.view_perspective='ORTHO'
        space.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-a.blend'),compress=True)
