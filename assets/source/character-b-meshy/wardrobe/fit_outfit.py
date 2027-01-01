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

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def ramp(a,b,v):return smooth((v-a)/(b-a))
import os
cache=Path(os.environ['ASTRA_BUILD'])
x,y,z=C.T.copy()
a=abs(x)
sg=np.sign(x)
arm=ramp(.106,.181,a)*ramp(.70,.82,z)*ramp(.128,.178,a+.52*(z-1.225))
d=.54*a-.84*z
r=np.hypot(.84*a+.54*z-.810,y+.015)
keep=~(((a>.299)&(d>-.593)&(r<.031))|((z>1.365)&(np.hypot(x,y+.041)<.049)))
# Move sleeves into the common rest pose, matching cuff and elbow positions.
leg=ramp(.91,.68,z)*ramp(.0,.06,a)
foot=ramp(.22,.10,z)
C[:,0]+=sg*((1-arm)*(leg*np.interp(z,[0,.14,.32,.5,.65,.8],[-.043,-.036,-.024,-.002,.001,.006])+.010*ramp(.04,.135,a)*(1-leg))+arm*np.interp(z,[.90,1.0,1.16,1.24,1.35,1.42],[.089,.085,.071,.052,.028,.012]))
C[:,1]+=(1-arm)*(np.interp(z,[0,.11,.31,.48,.70,.85,.96,1.08,1.25,1.36,1.42,1.48],[.064,.062,.047,.045,.028,.010,.005,.022,.024,.026,.013,.009])+(y+.03)*(.068+.07*foot))+arm*np.interp(z,[.90,1.05,1.21,1.33,1.42],[.025,.039,.053,.052,.016])
C[:,2]+=(1-arm)*np.interp(z,[0,.1,.55,.78,1.03,1.29,1.41,1.48],[-.025,-.004,.0,-.021,.0,.009,.002,-.006])+arm*np.interp(z,[.90,1.08,1.23,1.35,1.42],[.025,.01,.002,.005,.002])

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
print('BODY',len(tree.overlap(BVHTree.FromPolygons(C.tolist(),T.tolist(),all_triangles=True))),flush=True)
np.savez(cache/'coat.npz',C=C,T=T,x=x,y=y,z=z,a=a,arm=arm,d=d)
