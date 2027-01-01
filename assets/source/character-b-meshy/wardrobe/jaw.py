"""Run from character-b-textured.blend after paint.py. Local coordinates in mm."""
import bpy, math
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==root/'character-b-textured.blend'
dest=root.parents[2]/'characters/benchmark/body-b'
m=bpy.data.objects['Head'].data
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def positions():
    return np.array([v.co[:] for v in m.vertices])*1000
old=positions()
faces=np.array([t.vertices[:] for t in m.loop_triangles])
assert len(faces)==922
for v,(x,y,z) in zip(m.vertices,old):
    a=abs(x)
    weight=ramp(1460,1490,z)*ramp(-23,22,y)*ramp(1550,1520,z)
    if not weight:continue
    # Round the very tip, then steepen the contour toward the ear.
    floor=1483.5+1.8*ramp(13,0,a)+np.interp(a,[0,8,18,30,40,50,62,75],[0,2.6,8,15,23,33,51,71])
    floor+=ramp(58,28,y)*6
    drop=ramp(1509,1493,z)*ramp(29,62,y)*ramp(34,0,a)
    lift=max(floor-z,0)*.94
    dz=weight*(lift-10*drop if floor<=z else lift)
    if y>45 and z<1497:dz=floor-z
    v.co.z=(z+dz)/1000
    v.co.y=(y+weight*drop*(8*ramp(1493,1500,z)-5)+weight*ramp(1508,1488,z)*ramp(50,25,y)*6)/1000
# Fair the chin and underside along the existing loops, locking the UV projection.
for iteration in range(4):
    pts=positions()
    for v,(x,y,z) in zip(m.vertices,old):
        weight=(.055+.33*ramp(0,22,abs(x)))*ramp(1470,1490,z)*ramp(1539,1501,z)*ramp(-10,30,y)
        if not weight:continue
        ids=np.unique(faces[(faces==v.index).any(axis=1)])
        mid=pts[ids].mean(axis=0)
        p=pts[v.index]
        p=p+weight*(mid-p)
        v.co.y=p[1]/1000
        v.co.z=p[2]/1000
m.update()
new=positions()
assert np.array_equal(old[old[:,2]<1460],new[old[:,2]<1460])
def check(points):
    t=BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)
    return {(i,j) for i,j in t.overlap(t) if i<j and not set(faces[i]).intersection(faces[j])}
assert not check(new)-check(old)
def normals(points):
    a,b,c=points[faces].transpose(1,0,2)
    return np.cross(b-a,c-a)
assert ((normals(old)*normals(new)).sum(1)>0).all()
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
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-b-jaw.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(dest/'character_b_textured.glb'),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
