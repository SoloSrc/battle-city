"""Paint Character A on the approved #100 UVs. Blender 5.2.6 / Pillow / scipy."""
from mathutils import Vector
import bpy,sys,os,math
from pathlib import Path
import numpy as np
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
from PIL import Image,ImageDraw,ImageColor
from scipy.ndimage import distance_transform_edt,gaussian_filter
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==root/'character-a-likeness.blend'
dest=root.parents[2]/'characters/benchmark/finish'
dest.mkdir(exist_ok=True)
art=root/'finish-textures'
art.mkdir(exist_ok=True)
def write(img,path):
    if not isinstance(img,Image.Image):
        img=Image.fromarray(np.clip(img,0,255).astype('uint8'))
    img.save(path)
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def col(rgb):
    return np.array(ImageColor.getrgb('#'+rgb))
def blend(arr,rgb,w):
    return arr+(col(rgb)-arr)*np.clip(w,0,1)[...,None]
def fill(rgb,size):return np.tile(col(rgb),(size,1)).astype('f')
def surface(name):
    size=2048
    which=np.zeros((size,size),bool)
    pos=np.zeros((size,size,3),'f')
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        m=o.data
        vs=np.array([v.co[:] for v in m.vertices])
        for t in m.loop_triangles:
            if m.materials[t.material_index].name!='anime_'+name+'_a':continue
            a=np.array([m.uv_layers.active.data[i].uv[:] for i in t.loops])*size-.5
            x0,y0=np.ceil(a.min(0)).astype(int)
            x1,y1=np.floor(a.max(0)).astype(int)
            y,x=np.mgrid[y0:y1+1,x0:x1+1]
            pairs=np.stack([x.ravel(),y.ravel()],axis=1)
            if not len(pairs):continue
            w=(pairs-a[2])@np.linalg.inv(a[:2]-a[2])
            w=np.c_[w,1-w.sum(1)]
            ok=w.min(1)>=0
            x,y=pairs[ok].T
            which[size-1-y,x]=True
            pos[size-1-y,x]=w[ok]@vs[list(t.vertices)]
    # Extend data outside each chart only for filtering.
    pad=distance_transform_edt(~which,return_distances=False,return_indices=True)
    def output(rgb,rgba):
        for vals,n in [(rgb,3),(rgba,4)]:
            f=np.zeros((size,size,n),'uint8')
            f[which]=np.clip(vals,0,255)
            expanded=f[tuple(pad)]
            if n==3:write(expanded,art/(name+'.png'))
            else:mask(name,expanded)
    return (pos[which]*1000).T,which,output
def mask(name,vals):
    write(vals,dest/('anime_'+name+'_a_masks.png'))
import shutil
prior=root.parents[2]/'characters/benchmark/likeness'
for path in prior.glob('anime_*.png'):
    shutil.copyfile(path,dest/path.name)
for name in ['skin','face']:
    shutil.copyfile(root/'likeness-textures'/(name+'.png'),art/(name+'.png'))
hair=bpy.data.objects['Hair'].data
# Blend individual lock normals with the larger rounded form of the head.
normals=[]
for v in hair.vertices:
    x,y,z=v.co
    dome=Vector((x,(y+.026)*.88,(z-1.598)*.78)).normalized()
    normals.append(v.normal.lerp(dome,.74).normalized())
for p in hair.polygons:p.use_smooth=True
hair.normals_split_custom_set_from_vertices(normals)
hair.update()
(x,y,z),uv,save=surface('hair')
one=np.ones_like(x)
rgb=blend(fill('382827',len(x)),'503C33',ramp(1535,1640,z))
# Short tapered glints in three groups, following the sweep of the fringe.
glow=0*x
for cx,cz,width,height,slope in [(-74,1660,1.5,3,.62),(-69,1659,2.5,5,.58),(-62,1655,3.1,7,.6),
    (-55,1653,1.6,3,.56),(-18,1643,1.8,4,.35),(-11,1645,2.3,6,.32),(-4,1648,1.6,4,.3),
    (35,1648,1.3,3,-.42),(42,1651,2.4,6,-.45),(49,1653,2.1,5,-.5),(55,1654,1.4,3,-.55)]:
    r=((x-cx-slope*(z-cz))/width)**2+((z-cz)/height)**2
    glow=np.maximum(glow,ramp(1.55,0,r)*ramp(12,42,y))
rgb=blend(rgb,'886552',glow*.46)
save(rgb,np.stack([.78+.22*ramp(1530,1620,z),.17*glow,.075*one,one],1)*255)
(x,y,z),uv,save=surface('cloth')
rgb=np.array(Image.open(root/'likeness-textures/cloth.png').convert('RGB'))[uv].astype(float)
maskdata=np.array(Image.open(prior/'anime_cloth_a_masks.png').convert('RGBA'))[uv].astype(float)
# Trace the top of the stand in angular bins on the rasterized UV surface.
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
a=abs(x)
theta=np.arctan2(x,-y-30)
bins=np.rint(np.degrees(theta)*2).astype(int)+360
top=np.zeros(721)
np.maximum.at(top,bins,z)
rim=gaussian_filter1d(maximum_filter1d(top,7),3)[bins]
edge=ramp(3.1,1.35,rim-z)
front=ramp(0,16,y)
# Follow the centre opening from the lapel to the inner corner of the rim.
rail=np.interp(z,[1050,1100,1160,1240,1280,1320,1360,1400,1420,1450,1470],[66,61,55,48,45,42,40,38,36,36.5,37])
trim=np.maximum(edge,ramp(rail+6,rail+4.5,a)*front)
region=((z>1425)&(a<122)&((a>30)|(y<-10)) | ((z>1050)&(a<rail+14)&(a>rail-2)&(y>12)&((rgb[:,2]>90)|(maskdata[:,3]>95))))
t=ramp(1050,1100,z)*region
blue=fill('345495',len(x))
rgb=rgb+(blend(blue,'F5E7CD',trim)-rgb)*t[:,None]
maskdata[:,3]+=t*(trim*255-maskdata[:,3])
maskdata[:,2]+=t*(30-maskdata[:,2])
save(rgb,maskdata)

for name in ('skin','hair','cloth','face'):
    mat=bpy.data.materials['anime_'+name+'_a']
    mat.diffuse_color=(1,1,1,1)
    nodes=mat.node_tree.nodes
    bs=nodes['Principled BSDF']
    sock=bs.inputs['Base Color']
    sock.default_value=(1,1,1,1)
    tex=sock.links[0].from_node if sock.links else nodes.new('ShaderNodeTexImage')
    tex.location=(-410,300)
    tex.image=bpy.data.images.load(str(art/(name+'.png')))
    tex.image.pack()
    mat.node_tree.links.new(tex.outputs['Color'],sock)
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.context.scene.objects:
    if obj.type=='MESH':obj.select_set(True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-a-finish.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(dest/'character_a_finish.glb'),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
