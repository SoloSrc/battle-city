"""Blender 5.2.6. Refine the jaw review mesh, preserving its face projection."""
import os,bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==root/'character-b-jaw.blend'
dest=Path(os.environ.get('BODY_B_OUTPUT',root.parents[2]/'characters/benchmark/body-b'))
m=bpy.data.objects['Head'].data
bm=bmesh.new()
bm.from_mesh(m)
edges=[]
for e in bm.edges:
    x,y,z=(e.verts[0].co+e.verts[1].co)*500
    if 1478<z<1585 and y>10 and abs(x)<69 and e.calc_length()>.010:
        edges.append(e)
print('splits',len(edges))
bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True,use_single_edge=True)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(m)
bm.free()
m.update()
def positions():return np.array([v.co[:] for v in m.vertices])*1000
old=positions()
faces=np.array([t.vertices[:] for t in m.loop_triangles])
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
x,y,z=old.T
w=ramp(1462,1496,z)*ramp(1586,1550,z)*ramp(19,39,y)*ramp(73,60,abs(x))
w*=1-.85*ramp(20,6,abs(x))*ramp(1510,1490,z)
adj=np.zeros((len(x),len(x)))
for a,b,c in faces:
    for i,j in [(a,b),(b,c),(c,a)]:adj[i,j]=adj[j,i]=1
adj/=np.maximum(1,np.linalg.norm(old[:,None]-old[None,:],axis=2))
adj/=adj.sum(1)[:,None]
pts=old.copy()
for _ in range(11):
    d=adj@pts-pts
    pts+=.53*w[:,None]*d
pts[:,2]-=2.1*ramp(1520,1490,z)*ramp(26,55,y)
pts[:,1]+=w*(1.9+1.2*ramp(30,0,abs(x)))
# Keep the nose and lips on the planar UV projection. Shape a soft bridge.
center=ramp(32,14,abs(x))*ramp(1498,1511,z)*ramp(1584,1563,z)*ramp(45,65,y)
pts[:,0]+=center*(x-pts[:,0])
pts[:,2]+=center*(z-pts[:,2])
ridge=81-.026*x*x+13*np.exp(-(x/10)**2-((z-1550)/13)**2)
weight=center*ramp(1517,1536,z)*ramp(1573,1557,z)
pts[:,1]+=weight*(ridge-pts[:,1])
for v,p in zip(m.vertices,pts):
    if w[v.index]:v.co=p*.001
m.update()
new=positions()
print('head triangles',len(faces),len(set(tuple(sorted(t)) for t in faces)))
assert np.array_equal(old[old[:,2]<1460],new[old[:,2]<1460])
def check(points):
    t=BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)
    return {(i,j) for i,j in t.overlap(t) if i<j and not set(faces[i]).intersection(faces[j])}
assert not check(new)-check(old)
def normals(points):
    a,b,c=points[faces].transpose(1,0,2)
    return np.cross(b-a,c-a)
assert ((normals(old)*normals(new)).sum(1)>0).all()
assert len(faces)==len(set(tuple(sorted(t)) for t in faces)) and len(faces)<=1534
assert np.max(np.linalg.norm(old-new,axis=1))<12
# Measure the frontal jaw along the visible underside, excluding neck and ears.
for label,pts in [('before',old),('after',new)]:
    ring=pts[(pts[:,1]>24)&(pts[:,2]<1550)]
    chin=ring[:,2].min()
    edges=pts[np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])]
    widths=[]
    for h in [.1,.2,.3,.4]:
        a,b=edges.transpose(1,0,2)
        height=chin+h*(1583-chin)
        ok=(a[:,2]<height)&(b[:,2]>=height)
        d=b[ok]-a[ok]
        section=a[ok]+d*((height-a[ok,2])/d[:,2])[:,None]
        # Include cuts through triangle interiors at the depth threshold.
        cross=[]
        for tri in pts[faces]:
            if tri[:,1].min()>24 or tri[:,1].max()<24:continue
            mat=np.vstack([tri[:,1:].T,np.ones(3)])
            if abs(np.linalg.det(mat))<1e-8:continue
            weights=np.linalg.solve(mat,[24,height,1])
            if weights.min()>=0:cross.append(weights@tri[:,0])
        widths.append(round(float(np.ptp(np.r_[section[section[:,1]>24,0],cross])/(1583-chin)),2))
    print(label,chin,widths)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.context.scene.objects:
    if obj.type=='MESH':obj.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-b-refined.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(dest/'character_b_textured.glb'),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
