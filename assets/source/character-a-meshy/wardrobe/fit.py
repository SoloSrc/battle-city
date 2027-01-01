from pathlib import Path
import bpy, numpy as np, json, struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).resolve()==root.parent/'character-a.blend'
body=bpy.context.object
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
C*=1.7/np.ptp(C[:,2])
H,U=load('hair')
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def ramp(a,b,v):return smooth((v-a)/(b-a))
x,y,z=C.T.copy()
a=np.abs(x)
sg=np.sign(x)
arm=ramp(.124,.17,a)*ramp(.675,.76,z)*ramp(.139,.185,a+.45*(z-1.23))
# Wrist termination plane under each cuff.
d=.54*(a-.35)-.84*(z-.960)+.05*y
hands=(a>.26)&(z<1.15)&(d>-.013)
# Open the collar following the inside of the high stand.
r=np.hypot(x,(y+.046)*.95)
head=(z>1.502)|((z>1.402)&(r<.046+.010*ramp(-.09,-.04,y)))|((z>1.468)&(y>.005)&(a<.042))
keep=~(hands|head)
# Fit the shoes over the feet and match individual limb axes.
leg=ramp(.91,.70,z)
foot=ramp(.215,.09,z)
torso=1-arm
C[:,0]+=sg*(torso*((.010*ramp(1.44,1.20,z)+.013*ramp(1.2,1.41,z))*ramp(.00,.11,a)*(1-leg)+leg*ramp(0,.06,a)*(-.013+.10*(a-.119)))+arm*np.interp(z,[.93,1.04,1.17,1.25,1.36,1.44],[.052,.045,.032,.036,.019,.005]))
C[:,1]+=torso*(np.interp(z,[0,.12,.24,.42,.65,.94,1.17,1.32,1.44,1.5],[.001,-.007,-.01,-.011,-.008,-.016,-.014,-.013,-.003,0])+(y+.033)*(.105+.08*foot))+arm*np.interp(z,[.93,1.05,1.22,1.33,1.43],[.031,.019,.009,-.006,-.011])
C[:,2]+=torso*np.interp(z,[0,.11,.4,.76,1.,1.3,1.41,1.48,1.51],[-.023,0,0,-.018,0,.008,.007,-.003,-.006])+arm*np.interp(z,[.93,1.08,1.22,1.35,1.44],[-.030,-.012,0,.009,.005])
# Even clearance over close fitting areas. Blend displacements along garment edges.
def compact(q,t,mask):
    idx,f=np.unique(t[mask].flatten(),return_inverse=True)
    return q[idx].copy(),f.reshape(-1,3).astype('i'),idx
def largest(t):
    # Remove detached slivers at the three cut lines.
    parent=np.arange(t.max()+1)
    i,j=t.ravel(),t[:,[1,2,0]].ravel()
    while True:
        a,b=parent[i],parent[j]
        m=a!=b
        if not m.any():break
        i,j=i[m],j[m]
        np.minimum.at(parent,np.maximum(a[m],b[m]),np.minimum(a[m],b[m]))
        while np.any(parent[parent]!=parent):parent=parent[parent]
    labels=parent[t[:,0]]
    print('FIT islands',len(np.unique(labels)))
    return labels==np.bincount(labels).argmax()
T=T[keep[T].all(1)]
C,T,idx=compact(C,T,largest(T))
x,y,z,a,arm,d,r=[v[idx] for v in (x,y,z,a,arm,d,r)]
tree=BVHTree.FromPolygons(B.tolist(),F.tolist(),all_triangles=True)
# Evaluate a continuous displacement field so nearby folds move together.
def field(vertices,step,margin):
    q=vertices/step
    floor=np.floor(q).astype('i')
    frac=q-floor
    index=floor@[1048576,1024,1]
    keys,inv=np.unique((index[:,None]+np.array([0,1,1024,1025,1048576,1048577,1049600,1049601])).ravel(),return_inverse=True)
    ids=inv.reshape(-1,8)
    samples=np.column_stack(((keys+524288)//1048576,((keys+512)//1024+512)%1024-512,(keys+512)%1024-512))*step
    delta=np.zeros_like(samples)
    for i,pt in enumerate(samples):
        hit,nrm,_,dist=tree.find_nearest(pt)
        if (Vector(pt)-hit).dot(nrm)<0:dist=-dist
        if dist<margin:
            delta[i]=np.array(nrm)*(step*.78*np.tanh((margin-dist)/(step*.78)))
    # Blend between the eight lattice corners.
    values=delta[ids]
    for dim in [2,1,0]:
        values=values[:,::2]+(values[:,1::2]-values[:,::2])*frac[:,None,dim,None]
    return values[:,0]
before=C.copy()
active=np.arange(len(C))
for step in [.018,.015,.012,.010,.008,.006,.005,.004]:
    disp=field(C[active],step,.004)
    C[active]+=disp*.86
    print('FIT',step,len(active),abs(disp).max(),flush=True)
    active=active[np.linalg.norm(disp,axis=1)>0]
    if not len(active):break
# Smooth only the adjustment field, preserving existing creases and hems.
flow=C-before
pairs=np.stack([T.ravel(),T[:,[1,2,0]].ravel()])
rows,cols=np.concatenate([pairs,pairs[::-1]],axis=1)
count=np.bincount(rows)
for _ in range(15):
    avg=np.column_stack([np.bincount(rows,flow[cols,j]) for j in range(3)])/count[:,None]
    flow=.34*flow+.66*avg
C=before+flow
for step in (.006,.004,.003):
    sel=np.flatnonzero(np.linalg.norm(flow,axis=1)>.00001)
    C[sel]+=.80*field(C[sel],step,.002)
def overlaps(q,t):
    tree=BVHTree.FromPolygons(q.astype('f').tolist(),t.tolist(),all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and set(t[i]).isdisjoint(t[j])]
def relax(q,sel,steps):
    ed=np.stack([T.ravel(),T[:,[1,2,0]].ravel()])
    i,j=np.concatenate([ed,ed[::-1]],axis=1)
    for _ in range(2):
        sel=np.unique(np.r_[sel,j[np.isin(i,sel)]])
    ok=np.isin(i,sel)
    i,j=np.searchsorted(sel,i[ok]),j[ok]
    count=np.bincount(i)
    for _ in range(steps):
        avg=np.column_stack([np.bincount(i,q[j,k]) for k in range(3)])/count[:,None]
        q[sel]+=.52*(avg-q[sel])
for n in range(8):
    bad=overlaps(C,T)
    print('FIT bad',len(bad),flush=True)
    if not bad: break
    relax(C,np.unique(T[np.array(bad).ravel()]),6+n*4)
# Front is +Y. Hair positioned relative to the scalp, clear of eyebrows.
H*=np.array([.15,.156,.148])
H+=[0,-.032,1.489]
# Remove deeply buried surfaces while retaining a small root overlap at the scalp.
def clip_hair():
    inside=np.zeros(len(H),bool)
    for i in np.flatnonzero((abs(H[:,0])<.096)&(H[:,2]<1.7)&(H[:,1]>-.131)&(H[:,1]<.083)):
        pt=H[i]
        hit,normal,_,distance=tree.find_nearest(pt)
        if distance>.003 and (Vector(pt)-hit).dot(normal)<0:
            inside[i]=True
    print('FIT removed hair vertices',inside.sum(),flush=True)
    return compact(H,U,~inside[U].all(1))[:2]
H,U=clip_hair()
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
body.data.materials[0]=mat('Skin | study',(.69,.405,.225))
blue=mat('Jacket | cobalt',(.027,.064,.19))
tee=mat('Shirt | graphite',(.032,.032,.042))
pants=mat('Trousers',(.039,.04,.051))
shoe=mat('Sneaker',(.025,.024,.031))
ivory=mat('Trim | ivory',(.88,.81,.65))
# Temporary material studies from the garment landmarks, before production UVs.
front=ramp(-.043,.08,y)
hem=1.073-.015*front-.006*front*ramp(.118,.057,a)
opening=np.interp(z,[1.05,1.16,1.28,1.36,1.44,1.50],[.057,.049,.039,.036,.032,.029])
lapel=np.interp(z,[1.05,1.12,1.2,1.24,1.28,1.32,1.36,1.38,1.4,1.42,1.45,1.5],[.099,.096,.091,.085,.080,.069,.053,.040,.032,.01,.009,.008])
shirt=((a<opening-.004)|((a<opening+.005)&(y<lapel)))&(y>-.015)
slots=np.zeros(len(C),dtype=int)
slots[((z<hem)|shirt)&(arm<.5)]=1
slots[(z<.967)&(arm<.5)]=2
slots[z<.076]=3
slots[(z<.035)|((z<.074)&((y>.094)|((y>-.069)&(y<-.012))))]=4
slots[(arm>.5)&(d>-.030)]=4
slots[(arm<.5)&(z>=hem)&(z<hem+.011)&(~shirt)]=4
slots[(z>1.05)&(a>=opening-.004)&(a<opening+.010)&(y>=lapel)]=4
slots[z>1.486-.013*front]=4
outfit=build('Character A | Outfit',C,T,[blue,tee,pants,shoe,ivory],np.median(slots[T],axis=1))
hair=build('Character A | Hair',H,U,[mat('Hair | espresso',(.047,.024,.017))])
cam=scene.camera
scene.cycles.samples=10
def check(Q,V,label):
    accel=BVHTree.FromPolygons(Q.tolist(),V.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in accel.overlap(accel) if i<j and set(V[i]).isdisjoint(V[j])]
    print('FIT',label,'self',len(hits),'vs body',len(tree.overlap(accel)),flush=True)
    assert not hits and not tree.overlap(accel)

    return accel
cloth_tree=check(C,T,'outfit')
bottom,bt,_=compact(H,U,(H[U,2].min(1)<1.52))
collisions=cloth_tree.overlap(BVHTree.FromPolygons(bottom.tolist(),bt.tolist(),all_triangles=True))
print('FIT hair vs collar',len(collisions),flush=True)
assert not collisions

out=root.parents[3]/'docs/requests/evidence/character-a-fit'
out.mkdir(parents=True,exist_ok=True)
def render(name,target,ang,width,w,h):
    cam.location=Vector(target)+Vector(ang).normalized()*3
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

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
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-a-fitted.blend'),compress=True)
