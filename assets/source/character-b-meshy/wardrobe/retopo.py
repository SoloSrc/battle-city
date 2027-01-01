"""Character B game mesh. Run from the wardrobe directory on the fitted scene."""
import bpy,bmesh,os,sys,math,json,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
import xatlas,shapely
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==root/'character-b-sleeves.blend'
out=root.parents[3]/'docs/requests/evidence/character-b-retopo'
out.mkdir(exist_ok=True,parents=True)
cache=Path(os.environ['ASTRA_CACHE'])
cache.mkdir(exist_ok=True)
scene=bpy.context.scene
for o in list(scene.objects):
    if o.type=='ARMATURE':bpy.data.objects.remove(o,do_unlink=True)
def log(*s):print(*s,flush=True)
def read(seq,key,w=3,typ='f'):
    a=np.empty(len(seq)*w,dtype=typ)
    seq.foreach_get(key,a)
    return a.reshape(-1,w)
def arrays(m):
    return read(m.vertices,'co').astype(float),read(m.loops,'vertex_index',1,'i').reshape(-1,3)
def activate(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
data={}
for name,n in [('Body',4150),('Outfit',4200),('Hair',2350)]:
    obj=bpy.data.objects['Body B' if name=='Body' else 'Character B | '+name]
    activate(obj)
    if name=='Body':bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    q,t=arrays(obj.data)
    slots=read(obj.data.polygons,'material_index',1,'i').ravel()
    path=cache/('v2'+name+str(n)+hashlib.sha256(q.tobytes()).hexdigest()[:10]+'.npz')
    if not path.exists():
        mod=obj.modifiers.new('Silhouette','DECIMATE')
        mod.ratio=n/len(t)
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        v,f=arrays(obj.data)
        np.savez(path,v=v,f=f)
    record=np.load(path)
    v,f=record['v'],record['f']
    data[name]=(q,t,slots,v,f)
    log(name,len(v),len(f),np.histogram(v[:,2],[0,.75,1,1.4,1.46,2])[0])
    bpy.data.objects.remove(obj,do_unlink=True)
def mesh(name,V,F):
    m=bpy.data.meshes.new(name)
    m.from_pydata(V,[],F)
    bm=bmesh.new()
    bm.from_mesh(m)
    bpy.data.meshes.remove(m)
    return bm
def cycle(edges):
    adj=defaultdict(list)
    for e in edges:
        for v in e.verts:adj[v].append(e.other_vert(v))
    assert all(len(row)==2 for row in adj.values()),Counter(map(len,adj.values()))
    ring=[next(iter(adj))]
    for _ in range(len(adj)-1):
        ring.append(next(i for i in adj[ring[-1]] if i not in ring))
    return ring
def cut(bm,center,normal,limit):
    # Select a connected plane section, excluding the trunk and opposite limb.
    org=Vector(center);axis=Vector(normal)
    bm.verts.index_update();bm.edges.index_update();bm.faces.index_update()
    side={v:axis.dot(v.co-org) for v in bm.verts}
    pool={e for e in bm.edges if side[e.verts[0]]*side[e.verts[1]]<=0 and (e.verts[0].co-org).length<limit}
    visited=set()
    wave={min(pool,key=lambda e:(e.verts[0].co-org).length)}
    while wave:
        visited.update(wave)
        wave={i for e in wave for f in e.link_faces for i in f.edges if i in pool}-visited
    geom=set(visited)|{f for e in visited for f in e.link_faces}|{v for e in visited for v in e.verts}
    res=bmesh.ops.bisect_plane(bm,geom=sorted(geom,key=lambda x:(type(x).__name__,x.index)),dist=1e-6,plane_co=org,plane_no=axis)
    edges={e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge)}
    ring=cycle(sorted(edges,key=lambda e:min(v.index for v in e.verts)))
    bmesh.ops.remove_doubles(bm,verts=ring,dist=.009)
    ring=[p for p in ring if p.is_valid]
    return ring
def region(start,bounds):
    stop={frozenset((v,r[i-1])) for r in bounds for i,v in enumerate(r)}
    part=set()
    wave={start}
    while wave:
        part.update(wave)
        wave={k for f in wave for e in f.edges if frozenset(e.verts) not in stop for k in e.link_faces}-part
    return part
def link(bm,A,B):
    # Bridge irregular cut edges to ordered sections without T junctions.
    i,j=0,0
    while i<len(A) or j<len(B):
        a,b=A[i%len(A)],B[j%len(B)]
        c,d=A[(i+1)%len(A)],B[(j+1)%len(B)]
        if j==len(B) or (i<len(A) and (c.co-b.co).length_squared<(d.co-a.co).length_squared):
            bm.faces.new((a,c,b));i+=1
        else:
            bm.faces.new((a,d,b));j+=1
def order(ring,origin,u,v):
    def ang(p):return math.atan2((p.co-origin).dot(v),(p.co-origin).dot(u))
    if sum(math.sin(ang(p)-ang(ring[i-1])) for i,p in enumerate(ring))<0:ring.reverse()
    k=min(range(len(ring)),key=lambda j:abs(ang(ring[j])))
    return ring[k:]+ring[:k]
def tube(bm,surface,sign,arm,cloth,groups):
    if arm:
        # Shoulder cap to cuff. Multiple supporting sections on each side of the elbow.
        axis=Vector((sign*.56,0,-.828)).normalized()
        base=Vector((sign*.224,-.010,1.272))
        levels=[0,.018,.044,.085,.126,.151,.177,.199,.232,.275,.325,.371,.393]
        depth=[-.01,-.01,-.009,-.005,-.002,0,0,0,-.001,-.004,-.005,-.005,-.004]
        count=12 if cloth else 10
    else:
        axis=Vector((sign*.008,0,-1)).normalized()
        base=Vector((sign*.108,.004,.702))
        levels=[0,.046,.115,.177,.209,.231,.254,.28,.326,.373,.402]
        depth=[.004,.006,.003,0,-.004,-.009,-.012,-.015,-.019,-.021,-.019]
        count=14 if cloth else 12
    v=Vector((0,1,0));u=axis.cross(v).normalized()
    def origin(i):
        pt=base+axis*levels[i];pt.y=depth[i];return pt
    point=Vector((sign*.169,-.005,1.340)) if arm else base
    direction=Vector((sign*.999,0,-.025)) if arm else axis
    start=cut(bm,point,direction,.20)
    cuff=arm and cloth
    end=[] if cuff else cut(bm,origin(-1),axis,.20)
    part=region(next(f for f in start[0].link_faces if (f.calc_center_median()-point).dot(direction)>0),[start,end])
    assert len(part)<1400 and (cuff or any(f in part for f in end[0].link_faces)),(arm,len(part))
    bmesh.ops.delete(bm,geom=list(part),context='FACES')
    rings=[]
    for i in range(1,len(levels)-1):
        ring=[]
        for a in np.arange(count)*2*math.pi/count:
            ray=u*math.cos(a)+v*math.sin(a)
            hit=surface.ray_cast(origin(i),ray,.15)[0]
            assert hit is not None,(arm,i,a,origin(i))
            ring.append(bm.verts.new(hit))
        rings.append(ring)
    if arm:
        # Blend the shoulder from the vertical armhole to the oblique upper arm.
        initial=order(start,point,direction.cross(v),v)
        angle=np.unwrap([math.atan2((p.co-point).dot(v),(p.co-point).dot(direction.cross(v))) for p in initial])
        coords=np.array([p.co[:] for p in initial])
        child=np.array([p.co[:] for p in rings[0]])
        start_pts=np.stack([np.interp(np.arange(count)*2*math.pi/count,angle,c,period=2*math.pi) for c in coords.T],axis=1)
        for fac in [.73,.46,.22]:
            contour=[]
            for p in start_pts*(1-fac)+child*fac:
                hit=surface.find_nearest(p)[0]
                contour.append(bm.verts.new(Vector(p).lerp(hit,.60)))
            rings.insert(0,contour)
    if cuff:
        # Open wrist with a narrow turned hem matching the approved sleeve revision.
        axis2=Vector((sign*.545,0,-.838)).normalized()
        radial=axis2.cross(v).normalized()
        for station,extra in [(-.023,0),(-.011,0),(-.003,.00045),(-.003,-.002),(-.014,-.002)]:
            center=Vector((sign*.470,-.004,.930))+station*axis2-sign*.002*radial
            rings.append([bm.verts.new(center+radial*((.040+extra)*math.cos(theta))+v*((.038+extra)*math.sin(theta))) for theta in np.arange(count)*2*math.pi/count])
    for r,s in zip(rings,rings[1:]):
        for j in range(count):bm.faces.new((r[j-1],r[j],s[j],s[j-1]))
    link(bm,order(start,point,direction.cross(v),v),rings[0])
    if not cuff:link(bm,rings[-1],order(end,origin(-1),u,v))
    side='L' if sign>0 else 'R'
    if arm:groups['Shoulder.'+side]=rings[:3]
    groups[('Arm' if arm else 'Leg')+'.'+side]=rings
    groups[('Elbow.' if arm else 'Knee.')+side]=rings[8:11] if arm else rings[3:7]
def stats(bm):
    return (len(bm.verts),sum(len(f.verts)-2 for f in bm.faces),sum(e.is_boundary for e in bm.edges))
parts={}
for name,(q,t,s,v,f) in data.items():
    bm=mesh(name,v,f)
    groups={}
    if name!='Hair':
        surface=BVHTree.FromPolygons(q.tolist(),t.tolist(),all_triangles=True)
        for sign in [-1,1]:
            for arm in [True,False]:
                tube(bm,surface,sign,arm,name=='Outfit',groups)
                log(name,sign,arm,stats(bm))
    parts[name]=(bm,groups)
bm,groups=parts['Body']
q,t=data['Body'][:2]
surface=BVHTree.FromPolygons(q.tolist(),t.tolist(),all_triangles=True)
def anterior(x,z):
    hit=surface.ray_cast(Vector((x,.19,z)),Vector((0,-1,0)),.176)[0]
    return hit
# Rebuild the face from orthographic samples with a constrained lip boundary.
rim=cut(bm,(0,.030,1.565),(0,1,0),.146)
patch=region(max((f for f in bm.faces if f.calc_center_median().z>1.47),key=lambda f:f.calc_center_median().y),[rim])
log('patch',len(patch),len(rim))
bmesh.ops.delete(bm,geom=list(patch),context='FACES')
rings=[]
for rx,rz in [(.026,.011),(.019,.0055),(.015,.002)]:
    ring=[]
    for a in np.arange(16)*math.pi/8:
        ring.append(bm.verts.new(anterior(rx*math.cos(a),1.518+rz*math.sin(a)-.001*math.cos(a)**2)))
    rings.append(ring)
def border(r):return [(v.co.x,v.co.z) for v in r]
area=shapely.Polygon(border(rim),[border(rings[0])])
assert area.is_valid
pts=[]
for z in [1.485,1.493,1.502,1.51,1.52,1.529,1.536,1.542,1.55,1.557,1.566,1.574,1.582,1.591,1.604,1.617,1.631,1.648,1.661]:
    xs=[0,.009,.019,.034,.048,.061,.071]
    if 1.52<z<1.564:xs+=[.004,.013]
    for x in xs+[-i for i in xs if i]:
        p=shapely.Point(x,z)
        if not area.contains(p) or p.distance(area.boundary)<.003:continue
        hit=anterior(x,z)
        if hit and hit.y>.030:pts.append(bm.verts.new(hit))
from mathutils.geometry import delaunay_2d_cdt
vs=rim+rings[0]+pts
edges=[(idx,idx-1 if idx!=first else last-1) for first,last in [(0,len(rim)),(len(rim),len(rim)+16)] for idx in range(first,last)]
points,_,faces,ids,_,_=delaunay_2d_cdt([Vector(v) for v in border(vs)],edges,[],0,1e-7)
for inds in faces:
    if area.contains(shapely.Point(np.mean([points[i][:] for i in inds],axis=0))):
        bm.faces.new([vs[ids[i][0]] for i in inds])
for r,s in zip(rings,rings[1:]):
    for j in range(16):bm.faces.new((r[j-1],r[j],s[j],s[j-1]))
for j in range(8):
    bm.faces.new(tuple(dict.fromkeys(rings[-1][k] for k in (j,j+1,-j-1,-j))))
groups['Mouth']=rings
faceverts=set(vs+rings[1]+rings[2])
neck=cut(bm,(0,-.05,1.448),(0,0,1),.15)
for b,g in parts.values():
    structured={p for key in ('Arm.L','Arm.R','Leg.L','Leg.R','Mouth') for row in g.get(key,[]) for p in row}
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3 and not all(v in structured for v in f.verts)])
upper=region(max(bm.faces,key=lambda f:f.calc_center_median().z),[neck])
log('neck',len(neck),len(upper),stats(bm))
def clean(bm):
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    bm.verts.index_update()
    bm.faces.index_update()
def coords(bm):
    clean(bm)
    p=np.array([v.co[:] for v in bm.verts])
    tri=np.array([[l.vert.index for l in f] for f in bm.calc_loop_triangles()])
    return p,tri
def hits(bm):
    p,t=coords(bm)
    tree=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    bad=[(i,j) for i,j in tree.overlap(tree) if i<j and set(t[i]).isdisjoint(t[j])]
    return tree,p,t,bad
base,p,tr,bad=hits(bm)
if bad:log('badhits',len(bad),p[tr[np.array(bad)[:4,0],0]])
cloth=parts['Outfit'][0]
for _ in range(48):
    tree,p,tr,bad=hits(cloth)
    if not bad:break
    affected=set(tr[np.array(bad).ravel()].ravel())
    bmesh.ops.smooth_vert(cloth,verts=[v for v in cloth.verts if v.index in affected and abs(v.co.x)<.1],factor=.38,use_axis_x=True,use_axis_y=True,use_axis_z=True)
tree,p,tr,bad=hits(cloth)
if bad: log('outfit folds',np.round(p[tr[np.array(bad)[:,0]]].mean(1)*1000).astype(int).tolist())
pairs=tree.overlap(base)
log('clip',len(pairs),'self',len(bad))
if pairs:log(p[tr[np.array(pairs)[:,0],0]][:6])
hair=parts['Hair'][0]
for rep in range(70):
    ht,hp,hf,bad=hits(hair)
    if not bad:break
    vs=set(hf[np.array(bad).ravel()].ravel())
    if rep>4 and rep%3==0:
        close=[v for v in hair.verts if v.index in vs]
        bmesh.ops.remove_doubles(hair,verts=close,dist=min(.005,.00035*rep))
        bmesh.ops.delete(hair,geom=[e for e in hair.edges if not e.link_faces],context='EDGES')
        continue
    bmesh.ops.smooth_vert(hair,verts=[v for v in hair.verts if v.index in vs],factor=.48,use_axis_x=True,use_axis_y=True,use_axis_z=True)
# Restore local manifold patches where clumps met during simplification.
for attempt in range(9):
    ht,hp,hf,bad=hits(hair)
    defects={v for v in hair.verts if not v.is_manifold or v.is_boundary}
    if bad: defects.update(v for v in hair.verts if v.index in set(hf[np.array(bad).ravel()].ravel()))
    log('repair',attempt,len(defects),len(bad),len(hair.faces))
    if not defects:break
    if attempt==0:
        defects={v for v in defects if not v.is_manifold}
    if defects:bmesh.ops.delete(hair,geom=list(defects),context='VERTS')
    bmesh.ops.holes_fill(hair,edges=[e for e in hair.edges if e.is_boundary],sides=0)
    bmesh.ops.triangulate(hair,faces=[f for f in hair.faces if len(f.verts)>3])
assert not defects
log('hair',len(bad),'vs collar',len(ht.overlap(tree)))
log("groups",sum(stats(b)[1] for b,g in parts.values()))
assert not bad and not pairs and not ht.overlap(tree)
assert not hits(bm)[3] and not hits(cloth)[3]
# One shared 2048 atlas. Limbs occupy straight strips and face mapping is symmetric.
atlas=xatlas.Atlas()
geom=[]
uv={}
strips=0
for name,(b,g) in parts.items():
    clean(b)
    for label,rs in g.items():
        if not label.startswith(('Arm','Leg')):continue
        x0=.006+(strips%4)*.248
        y0=.006+(strips//4)*.176
        strips+=1
        n=len(rs[0])
        # Seam at the back.
        seam=round(n*.75)
        p=np.array([[v.co[:] for v in row] for row in rs])
        size=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).sum(axis=1)
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2).mean(axis=1))]
        for i,(r,s) in enumerate(zip(rs,rs[1:])):
            for j in range(n):
                k=(j+seam)%n
                vs=(r[k],r[(k+1)%n],s[(k+1)%n],s[k])
                f=b.faces.get(vs)
                for v0,(a,h) in zip(vs,[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]):
                    uv[name,f.index,v0.index]=(x0+.228*length[a]/length[-1],y0+.078+(h/n-.5)*size[a]*.263)
    if name=='Body':
        for f in upper:
            if all(v in faceverts for v in f.verts):
                for v in f.verts:uv[name,f.index,v.index]=(.5-v.co.x*5.,.49+(v.co.z-1.566)*3.8)
    tris=[t for t in b.calc_loop_triangles() if (name,t[0].face.index,t[0].vert.index) not in uv]
    assert all(len(t[0].face.verts)==3 for t in tris)
    p=np.array([v.co[:] for v in b.verts],dtype='f')
    indices=np.array([[l.vert.index for l in t] for t in tris],dtype=np.uint32)
    keep,idx=np.unique(indices.ravel(),return_inverse=True)
    if name=='Hair':hair_atlas=xatlas.Atlas()
    (hair_atlas if name=='Hair' else atlas).add_mesh(p[keep],idx.reshape(-1,3).astype(np.uint32))
    geom.append((name,tris))
po=xatlas.PackOptions()
po.resolution=1536
po.padding=5
po.rotate_charts=True
atlas.generate(pack_options=po)
po.resolution=800
hair_atlas.generate(pack_options=po)
log('atlas',atlas.width,atlas.height,atlas.chart_count)
for mi,(name,tris) in enumerate(geom):
    src=hair_atlas if name=='Hair' else atlas
    remap,ids,xy=src[0 if name=='Hair' else mi]
    width,loc=(.327,[.668,.66]) if name=='Hair' else (.65,[.005,.34])
    coord=xy[ids]*np.array([src.width,src.height])*width/max(src.width,src.height)+loc
    for t,triuv in zip(tris,coord):
        for loop,pt in zip(t,triuv):
            uv[name,loop.face.index,loop.vert.index]=pt
def validate_uv():
    islands=defaultdict(list)
    for name,(b,g) in parts.items():
        for t in b.calc_loop_triangles():
            f=t[0].face
            key='face' if name=='Body' and f in upper and all(v in faceverts for v in f.verts) else 'main'
            islands[key].append((name,f.index,[uv[name,f.index,l.vert.index] for l in t]))
    rejects=[]
    for key,cells in islands.items():
        xy=np.array([t for _,_,t in cells]).astype('f')
        polygons=shapely.polygons(xy)
        i,j=shapely.STRtree(polygons).query(polygons)
        select=i<j
        i,j=i[select],j[select]
        bad=shapely.area(shapely.intersection(polygons[i],polygons[j]))>1e-13
        small=np.where(shapely.area(polygons)<1e-12)[0]
        log(key,'bounds',xy.min((0,1)),xy.max((0,1)),'overlaps',bad.sum(),'zero',len(small),'coverage',shapely.area(polygons).sum())
        assert xy.min()>=0 and xy.max()<=1
        for pos in set(i[bad])|set(small):rejects.append(cells[pos][:2])
    return rejects
rejects=validate_uv()
log('rejects',rejects[:5])
# Isolate any folded chart tips in the reserved strip with metric local maps.
for ii,(name,idx) in enumerate(sorted(rejects)):
    b=parts[name][0];b.faces.ensure_lookup_table()
    f=b.faces[idx]
    assert len(f.verts)==3
    P=np.array([v.co[:] for v in f.verts])
    e=P[1]-P[0];e/=np.linalg.norm(e)
    xy=(P-P[0])@np.stack((e,np.cross(f.normal[:],e))).T
    xy-=xy.min(0)
    pts=xy*min(.32,.05/xy.max())+[.68+.06*(ii%5),.355+.06*(ii//5)]
    for v,pt in zip(f.verts,pts):uv[name,idx,v.index]=pt
assert not validate_uv()
def material(name,c):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*c,1)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.7
    bs.inputs['Specular IOR Level'].default_value=.2
    return m
skin=material('anime_skin_b',(.69,.405,.225))
face=material('anime_face_b',(.69,.405,.225))
hairmat=material('anime_hair_b',(.047,.024,.017))
clothmats=[material('anime_cloth_'+n,c) for n,c in zip(['jacket','tee','pants','shoe','trim'],[(.027,.064,.19),(.032,.032,.042),(.039,.04,.051),(.025,.024,.031),(.88,.81,.65)])]
q,t,slots=data['Outfit'][:3]
locator=cKDTree(q[t].mean(1))
objects=[]
def make(name,title,faces,mats):
    b,g=parts[name]
    used=sorted({v for f in faces for v in f.verts},key=lambda v:v.index)
    index={v:i for i,v in enumerate(used)}
    mesh=bpy.data.meshes.new(title)
    mesh.from_pydata([v.co[:] for v in used],[],[[index[v] for v in f.verts] for f in faces])
    for m in mats:mesh.materials.append(m)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    layer=mesh.uv_layers.new(name='UVMap')
    points=np.array([uv[name,f.index,v.index] for f in faces for v in f.verts],dtype='f')
    layer.data.foreach_set('uv',points.ravel())
    if name=='Body' and title=='Head':
        for p,f in zip(mesh.polygons,faces):p.material_index=int(all(v in faceverts for v in f.verts))
    if name=='Outfit':
        centers=np.array([f.calc_center_median()[:] for f in faces])
        inds=locator.query(centers,k=5)[1]
        ids=np.array([np.bincount(slots[i]).argmax() for i in inds],dtype='i')
        mesh.polygons.foreach_set('material_index',ids)
    mesh.update()
    # Mark the seams stored in UVMap for future editing.
    ends=defaultdict(set)
    for l in mesh.loops:
        ends[l.edge_index,l.vertex_index].add(tuple(points[l.index]))
    for p in mesh.polygons:
        ids=list(p.loop_indices)
        for i,k in enumerate(ids):
            a=mesh.loops[k];j=ids[i-1]
            ends[mesh.loops[j].edge_index,a.vertex_index].add(tuple(points[k]))
    for (i,j),vals in ends.items():
        if len(vals)>1:mesh.edges[i].use_seam=True
    o=bpy.data.objects.new(title,mesh)
    scene.collection.objects.link(o)
    objects.append(o)
    for lab,rows in g.items():
        if lab.startswith(('Leg','Arm')):continue
        ids=[index[p] for r in rows for p in r if p in index]
        if ids:o.vertex_groups.new(name=lab).add(ids,1,'REPLACE')
    return o
make('Body','Body',[f for f in bm.faces if f not in upper],[skin])
make('Body','Head',[f for f in bm.faces if f in upper],[skin,face])
make('Hair','Hair',list(hair.faces),[hairmat])
make('Outfit','Outfit',list(cloth.faces),clothmats)
for o in objects:log('object',o.name,len(o.data.loop_triangles),len(o.data.vertices))
assert sum(len(o.data.loop_triangles) for o in objects)<=12000
# Reproject the fitting palette, without lights or AO, onto the new UVs.
import zlib,struct
from scipy.ndimage import distance_transform_edt
def png(path,rgb):
    def chunk(key,b):
        return struct.pack('>I',len(b))+key+b+struct.pack('>I',zlib.crc32(key+b))
    h,w=rgb.shape[:2]
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in rgb[::-1])))+chunk(b'IEND',b''))
def project(obj):
    mesh=obj.data
    V=read(mesh.vertices,'co')
    S=2048
    tex=np.full((S,S),-1,dtype='i')
    coords=read(mesh.uv_layers.active.data,'uv',2)*S-.5
    for tri in mesh.loop_triangles:
        a=coords[list(tri.loops)].astype(float)
        x0,y0=np.ceil(a.min(0)).astype(int)
        x1,y1=np.floor(a.max(0)).astype(int)
        y,x=np.mgrid[y0:y1+1,x0:x1+1]
        samples=np.stack([x.ravel(),y.ravel()],axis=1)
        if not len(samples):continue
        w=(samples-a[2])@np.linalg.inv(a[:2]-a[2])
        w=np.c_[w,1-w.sum(1)]
        ok=w.min(1)>=0
        pos=w[ok]@V[list(tri.vertices)]
        if len(pos):
            x,y=samples[ok].T
            tex[y,x]=slots[locator.query(pos)[1]]
    ix=distance_transform_edt(tex<0,return_distances=False,return_indices=True)
    palette=np.array([m.diffuse_color[:3] for m in clothmats])
    rgb=(255*(1.055*palette**(1/2.4)-.055)).round().astype('uint8')
    path=root/'outfit-preview.png'
    png(path,rgb[tex[tuple(ix)]])
    im=bpy.data.images.load(str(path))
    im.pack()
    m=material('anime_cloth_b',(.027,.064,.19))
    node=m.node_tree.nodes.new('ShaderNodeTexImage')
    node.location=(-400,250)
    node.image=im
    m.node_tree.links.new(node.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    mesh.materials.clear()
    mesh.materials.append(m)
    for p in mesh.polygons:p.material_index=0
project(objects[-1])
cam=scene.camera
def view(target,ang,width,w,h):
    cam.location=Vector(target)+Vector(ang).normalized()*3
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    scene.render.resolution_x=w
    scene.render.resolution_y=h
def shot(name):
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def front():
    view((0,0,.866),(0,1,0),1.91,840,1200)
front()
scene.render.filepath='//character-b-preview.png'
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='TEXTURE'
        space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        space.region_3d.view_location=(0,0,.87)
        space.region_3d.view_distance=2.65
        space.region_3d.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-b-retopo.blend'),compress=True)
export=root.parents[2]/'characters/benchmark/character_b_retopo.glb'
export.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.export_scene.gltf(filepath=str(export),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
front()
scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_cavity=False
scene.cycles.samples=8
shot('front')
view((0,0,.866),(.65,-1,.07),1.91,840,1200)
shot('back')
view((0,0,1.55),(.35,1,.04),.52,720,720)
shot('head')
view((.405,0,1.02),(0,1,0),.443,490,490)
shot('sleeve')
def flat(name,c):
    m=material(name,c)
    nodes=m.node_tree.nodes
    n=nodes.new('ShaderNodeEmission')
    n.inputs[0].default_value=(*c,1)
    m.node_tree.links.new(n.outputs[0],nodes['Material Output'].inputs['Surface'])
    return m
paper=flat('Paper',(.93,.95,1))
ink=flat('Ink',(.008,.018,.035))
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.engine='CYCLES'
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Wire study')
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
for obj in objects:
    for slot in obj.material_slots:slot.material=ink
front()
shot('silhouette')
view((0,0,.866),(-1,0,0),1.91,480,1200)
shot('side')
def wire(o):
    for slot in o.material_slots:slot.material=paper
    curve=bpy.data.curves.new('Edges','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=.00050 if o.name not in ('Head','Hair') else .00034
    curve.bevel_resolution=0
    curve.materials.append(ink)
    for e in o.data.edges:
        s=curve.splines.new('POLY')
        s.points.add(1)
        for p,i in zip(s.points,e.vertices):
            v=o.data.vertices[i]
            p.co=(*(v.co+v.normal*.0002),1)
    overlay=bpy.data.objects.new('Lines',curve)
    scene.collection.objects.link(overlay)
    return overlay
wires=[wire(o) for o in objects]
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.21,.28,1)
view((0,0,.866),(0,1,0),1.91,1400,2000)
shot('wire')
for o in objects[2:]+wires[2:]:o.hide_render=True
shot('base-wire')
view((0,.035,1.536),(.05,1,0),.226,800,800)
shot('mouth')
