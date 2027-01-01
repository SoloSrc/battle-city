from pathlib import Path
import bpy, numpy as np, json, struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).resolve()==root.parent/'character-b.blend'
body=bpy.data.objects['Body B']
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def read(seq,key,dtype,w):
    a=np.empty(len(seq)*w,dtype=dtype)
    seq.foreach_get(key,a)
    return a.reshape(-1,w)
bm=body.evaluated_get(dg).data
B=read(bm.vertices,'co','f',3).astype(float)
F=read(bm.loops,'vertex_index','i',1).reshape(-1,3)
def load(name):
    raw=(root/(name+'-01')/'model.glb').read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    info=json.loads(raw[20:20+size])
    def get(i,d):
        a=info['accessors'][i]
        offset=28+size+info['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,d,a['count']*(3 if d=='f' else 1),offset).reshape(-1,3)
    pr=info['meshes'][0]['primitives'][0]
    v=get(pr['attributes']['POSITION'],'f')[:,[0,2,1]]*[-1.,1.,1.]
    v[:,2]-=v[:,2].min()
    return v,get(pr['indices'],'i')
C,T=load('outfit')
C*=1.48/np.ptp(C[:,2])
H,U=load('hair')
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def ramp(a,b,v):return smooth((v-a)/(b-a))
def compact(q,t,mask):
    idx,f=np.unique(t[mask].flatten(),return_inverse=True)
    return q[idx].copy(),f.reshape(-1,3).astype('i'),idx
import os
cache=Path(os.environ['ASTRA_BUILD'])
data=np.load(cache/'coat.npz')
C,T,x,y,z,a,arm,d=[data[key] for key in ('C','T','x','y','z','a','arm','d')]
tree=BVHTree.FromPolygons(B.tolist(),F.tolist(),all_triangles=True)
H*=np.array([.142,.148,.140])
H+=[0,-.017,1.474]
# tuck back edge up at the nape
H[:,2]+=.014*ramp(-.025,-.095,H[:,1])*ramp(1.57,1.485,H[:,2])
inside=np.zeros(len(H),bool)
for i in np.flatnonzero((abs(H[:,0])<.096)&(H[:,2]<1.701)&(H[:,1]>-.110)&(H[:,1]<.098)):
    pt=H[i]
    hit,normal,_,distance=tree.find_nearest(pt)
    if distance>.002 and (Vector(pt)-hit).dot(normal)<0:
        inside[i]=True
print('FIT removed hair vertices',inside.sum(),flush=True)
H,U,_=compact(H,U,~inside[U].any(1))
print('HAIR',len(H),len(U),flush=True)

def mat(name,colour):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*colour,1)

    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*colour,1)
    bs.inputs['Roughness'].default_value=.65
    bs.inputs['Specular IOR Level'].default_value=.24
    return m
def build(name,P,Q,mats,slots=None):
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(P))
    mesh.vertices.foreach_set('co',P.astype('f').ravel())
    mesh.loops.add(Q.size)
    mesh.loops.foreach_set('vertex_index',Q.astype('i').ravel())
    mesh.polygons.add(len(Q))
    mesh.polygons.foreach_set('loop_start',np.arange(0,Q.size,3,dtype='i'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(Q),bool))
    for m in mats:mesh.materials.append(m)
    if slots is not None:mesh.polygons.foreach_set('material_index',slots.astype('i'))
    mesh.update(calc_edges=True)
    o=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(o)
    return o
body.data.materials.clear();body.data.materials.append(mat('Skin | study',(.69,.405,.225)))
blue=mat('Jacket | cobalt',(.027,.064,.19))
tee=mat('Shirt | graphite',(.032,.032,.042))
pants=mat('Trousers',(.039,.04,.051))
shoe=mat('Sneaker',(.025,.024,.031))
ivory=mat('Trim | ivory',(.88,.81,.65))
# Temporary material studies from the garment landmarks, before production UVs.
front=ramp(-.043,.08,y)
hem=1.036-.006*front
opening=np.interp(z,[1.02,1.14,1.25,1.36,1.43,1.48],[.059,.052,.048,.041,.034,.032])
shirt=(a<opening)&(y>.0)
slots=np.zeros(len(C),dtype=int)
slots[((z<hem)|shirt)&(arm<.5)]=1
slots[(z<.958)&(arm<.5)]=2
slots[z<.092]=3
slots[(z<.033)|((z<.080)&((y>.09)|((y>-.086)&(y<-.033))))]=4
slots[(arm>.5)&(d>-.563)]=4
slots[(arm<.5)&(z>=hem)&(z<hem+.010)&(~shirt)]=4
slots[(z>hem)&(a>=opening)&(a<opening+.009)&(y>.0)]=4
slots[z>1.47-.019*ramp(-.095,.02,y)]=4
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_cavity=False

outfit=build('Character B | Outfit',C,T,[blue,tee,pants,shoe,ivory],np.median(slots[T],axis=1))
hair=build('Character B | Hair',H,U,[mat('Hair | espresso',(.047,.024,.017))])
cam=scene.camera
scene.cycles.samples=10
cloth_tree=BVHTree.FromPolygons(C.tolist(),T.tolist(),all_triangles=True)
bottom,bt,_=compact(H,U,(H[U,2].min(1)<1.51))
collisions=cloth_tree.overlap(BVHTree.FromPolygons(bottom.tolist(),bt.tolist(),all_triangles=True))
print('FIT hair vs collar',len(collisions),'outfit vs body',len(cloth_tree.overlap(tree)),flush=True)

out=root.parents[3]/'docs/requests/evidence/character-b-fit'
out.mkdir(parents=True,exist_ok=True)
def render(name,target,ang,width,w,h):
    cam.location=Vector(target)+Vector(ang).normalized()*3
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

render('cuff',(.469,0,.928),(.24,1,-.36),.29,620,620)
render('shoes',(0,0,.064),(-.4,1,.25),.54,880,460)
render('profile',(0,0,.86),(-1,.1,0),1.9,540,1200)
render('back',(0,0,.86),(.35,-1,.08),1.9,880,1200)
render('detail',(0,0,1.515),(.45,1,.03),.56,920,920)
render('front',(0,0,.86),(0,1,0),1.9,880,1200)
bpy.ops.object.select_all(action='DESELECT')
outfit.select_set(True)
bpy.context.view_layer.objects.active=outfit
scene.render.filepath='//review.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_location=(0,0,.86)
        space.region_3d.view_distance=2.65
        space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        space.region_3d.view_perspective='ORTHO'
        space.shading.color_type='MATERIAL'
        space.overlay.show_overlays=False
print('FIT final',len(T),len(U),'sole',C[:,2].min(),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-b-fitted.blend'),compress=True)
