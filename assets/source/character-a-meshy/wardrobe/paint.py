"""Paint Character A on the approved #100 UVs. Blender 5.2.6 / Pillow / scipy."""
import bpy,sys,os,math
from pathlib import Path
import numpy as np
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
from PIL import Image,ImageDraw,ImageColor
from scipy.ndimage import distance_transform_edt,gaussian_filter
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==root/'character-a-retopo.blend'
dest=root.parents[2]/'characters/benchmark'
art=root/'textures'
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
def mask(name,vals):
    write(vals,dest/('anime_'+name+'_a_masks.png'))
skin='F3CDA9'
# Facial illustration. Bezier control points are in frontal millimetres
# relative to the face UV landmark at Z = 1.566 m.
def face():
    S=3072
    image=Image.new('RGB',(S,S),'#'+skin)
    tint=Image.new('L',(S,S),255)
    s=1
    def point(x,y):return ((.5+s*x*.005)*S,(.51-y*.0038)*S)
    def path(c,start,*parts,width=0,skin_tint=False):
        pts=[start]
        for seg in parts:
            if len(seg)==2:pts.append(seg);continue
            a,b=pts[-1]
            cx,cy,dx,dy,ex,ey=seg
            for t in np.linspace(0,1,28)[1:]:
                u=1-t
                pts.append((u**3*a+3*u*u*t*cx+3*u*t*t*dx+t**3*ex,u**3*b+3*u*u*t*cy+3*u*t*t*dy+t**3*ey))
        for target,color in [(image,'#'+c),(tint,255 if skin_tint else 0)]:
            d=ImageDraw.Draw(target)
            if width:d.line([point(*p) for p in pts],fill=color,width=round(width*S*.005),joint='curve')
            else:d.polygon([point(*p) for p in pts],fill=color)
    def oval(c,x,y,rx,ry):
        a,b=point(x-rx,y+ry);d,e=point(x+rx,y-ry)
        for target,color in [(image,'#'+c),(tint,0)]:
            ImageDraw.Draw(target).ellipse((min(a,d),b,max(a,d),e),fill=color)
    for s in (-1,1):
        # Tapered brows, upper lid crease and warm lower lash.
        path('35231F',(10,7),(17,8,37,22,53,19),(43,26,19,15,9,11))
        path('B57B64',(12,1),(20,7,37,13,47,10),(35,11,23,6,12,0),skin_tint=True)
        path('593932',(12,-10),(20,4,34,5,48,5),(46,-10,40,-17,31,-17),(21,-17,17,-14,12,-10))
        path('FFF7EE',(12,-10),(19,2,33,5,46,4),(45,-8,40,-15.7,31,-16),(22,-16,17,-13,12,-10))
        oval('24191C',28.6,-5.3,9.7,11.6)
        oval('73402B',28.6,-5.6,8.1,10.0)
        path('CA813A',(21,-7),(23,-16,33,-19,36.5,-7),(33,-12,25,-12,21,-7))
        path('462624',(20.4,-4),(25,-1,32,-1,36.8,-4),(37,9,19,9,20.4,-4))
        oval('1E151A',28.6,-4.4,4.4,8.1)
        oval('FFFDF7',28.6-4.7*s,-1.4,2.25,2.7)
        oval('FEE6A7',28.6+4.8*s,-11.6,1.15,1.2)
        path('281D20',(10,-11),(17,5,33,7,46,7),(48,7,51,8,53,10),(50,4,47,3,44,2),(26,4,18,-4,10,-11))
        path('402720',(44,3),(46,-2,44,-7,41,-10),(45,-8,48,-2,49,5))
        path('B77F69',(20,-18),(24,-20,32,-21,36,-19),width=.46,skin_tint=True)
        path('D18B70',(35,-25),(38,-21),width=.49,skin_tint=True)
        path('D18B70',(39,-25),(42,-21),width=.49,skin_tint=True)
    s=1
    path('A76752',(-1,-23),(-2,-29,-3,-31,-4,-33),(-2,-36,1,-36,3,-35),(-2,-34),skin_tint=True)
    path('814631',(-5,-35),(-3,-36,-1,-37,1,-36),width=.62)
    path('6B392F',(-18,-65),(-13,-63,-6,-62.6,0,-63.2),(6,-62.6,13,-63,18,-65),(10,-64.9,3,-64.6,0,-64.8),(-8,-64.6,-14,-64.6,-18,-65))
    path('C8856D',(-6,-69),(0,-70,3,-70,7,-69),width=.62,skin_tint=True)
    write(image.resize((1024,1024),Image.Resampling.LANCZOS),art/'face.png')
    y,x=np.indices((512,512))+.5
    x=(x/512-.5)/.005
    z=(.51-y/512)/.0038
    shade=1-.68*ramp(12+6*np.sin(.15*x),28+6*np.sin(.15*x),z)
    shade*=1-.36*ramp(-75,-91,z)
    masks=np.zeros((512,512,4),'f')
    masks[:,:,0]=255*shade
    masks[:,:,3]=np.asarray(tint.resize((512,512),Image.Resampling.LANCZOS))
    mask('face',masks)
    # Subject-left illumination. A narrow nose cast, cheek wedge and jaw falloff.
    g=.505+.34*np.tanh(x/48)
    g-=.135*np.exp(-((x+6+.21*(z+32))/7)**2-((z+28)/15)**2)
    g+=.122*np.exp(-((x+26)/18)**2-((z+28)/13)**2)
    g-=.105*ramp(-54,-95,z)+.11*ramp(13,50,z)
    write(255*np.clip(g,.025,.97),dest/'anime_face_a_faceshadow.png')
face()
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
def paint(name):
    (x,y,z),uv,save=surface(name)
    a=np.abs(x)
    one=np.ones_like(x)
    zero=0*one
    if name=='skin':
        rgb=fill(skin,len(x))
        ears=ramp(69,84,a)*ramp(1520,1540,z)*ramp(1599,1570,z)
        rgb=blend(rgb,'DE9979',ears*.64)
        fingers=ramp(395,450,a)*ramp(895,785,z)
        rgb=blend(rgb,'F0AC91',fingers*.36)
        red=1-.68*ramp(1425,1460,z)*ramp(1495,1470,z)-.28*fingers
        save(rgb,np.stack([red,zero,.38*one,one],1)*255)
    if name=='hair':
        angle=np.arctan2(x,y+32)+.002*(z-1630)
        line=np.sin(32*angle+1.2*np.sin(9*angle))
        streak=ramp(.935,.99,line)*ramp(1530,1600,z)*ramp(1740,1690,z)
        rgb=blend(fill('48332C',len(x)),'362520',streak*.8)
        rgb=blend(rgb,'634537',ramp(.94,1,np.sin(51*angle))*ramp(1570,1620,z)*ramp(1710,1670,z)*.5)
        band=ramp(1575,1640,z)*ramp(1750,1705,z)*(.24+.63*ramp(-.5,.35,np.cos(15*angle)))*(1-streak)
        save(rgb,np.stack([.54+.46*ramp(1510,1615,z),.22*band,.24*one,one],1)*255)
    if name=='cloth':
        img=np.array(Image.open(root/'outfit-preview.png').convert('RGB'))[uv].astype(float)
        pal=np.array([[.027,.064,.19],[.032,.032,.042],[.039,.04,.051],[.025,.024,.031],[.88,.81,.65]])
        ix=np.argmin(np.linalg.norm(img[:,None,:]-255*(1.055*pal**(1/2.4)-.055),axis=2),axis=1)
        rgb=np.array([col(c) for c in ['345495','343238','393841','302B2B','FFF1D5']])[ix].astype(float)
        # Stabilize the projected trim in surface space, including across UV seams.
        from scipy.spatial import cKDTree
        xyz=np.column_stack([x,y,z])
        detail=(z>880)&((ix==4)|(y>0)&(a<86)|(z>1450)|((z<1100)&(z>1030))|((a>310)&(z<1000)))
        near=cKDTree(xyz)
        dist,nb=near.query(xyz[detail],k=32,distance_upper_bound=7)
        palette_ix=np.r_[ix,0][nb]
        w=np.exp(-.5*(dist/3.1)**2)
        score=np.column_stack([(w*(palette_ix==k)).sum(1) for k in [0,1,2,3,4]])
        trim=zero.copy()
        trim[detail]=ramp(.32,.59,score[:,4]/w.sum(1))
        cats=score[:,:4].argmax(1)
        ix[detail]=cats
        rgb[detail]=np.array([col(c) for c in ['345495','343238','393841','302B2B']])[cats]
        rgb=blend(rgb,'FFF1D5',trim)
        jacket=(ix==0)&(trim<.2)
        def rule(t,w=1.15):return ramp(w+.85,w-.35,abs(t))
        # Twin welt pockets, lapel stitching and the rear panel seam.
        pocket=(z-1146+.59*(a-89))
        panel=rule(pocket,1.6)*ramp(72,75,a)*ramp(119,116,a)*(y>15)
        edge=rule(a-(68-.077*(z-1100)),.73)*(y>34)*(z>1085)*(z<1390)
        back=(y<-80)*rule(x,1.1)
        rgb=blend(rgb,'1A305C',jacket*np.maximum.reduce([panel,edge,back]))
        rgb=blend(rgb,'5476B1',jacket*rule(pocket+4,1.25)*(a>74)*(a<117)*(y>15))
        rgb=blend(rgb,'25252F',((ix==2)&(y>0)&(z>818))*rule(a-9,1.1))
        # Light sole, toe caps, eyelets and crossing laces.
        foot=z<60
        lace=foot&(y>19)&(y<109)&(z>25)&(abs(a-160-.13*y)<29)
        rgb=blend(rgb,'F9EAD5',lace*rule((y+.20*(a-166))%13-6,2.1))
        rgb=blend(rgb,'EFE2CB',foot*rule(z-3,1.2))
        # Sleeve seam, shoulder yoke and paired topstitch on side of trousers.
        seam=rule(a-170-.12*(1340-z),.98)*ramp(1230,1260,z)*ramp(1410,1380,z)
        rgb=blend(rgb,'253F72',jacket*seam*.79)
        welt=rule(y+48,1.0)*ramp(110,149,a)
        rgb=blend(rgb,'242433',welt*(ix==2)*.74)
        rgb=blend(rgb,'43434D',(ix==2)*rule(y+43,.84)*ramp(110,149,a))
        rgb=blend(rgb,'22212B',((ix==2)&(z>832)&(a>85)&(a<142)&(y>10))*rule(z-958+.98*(a-91),1.7))
        red=one-.48*((ix==1)&(z>1050))*ramp(18,50,a)-.27*((ix==2)&(z>930))
        save(rgb,np.stack([red,zero,np.where(jacket,.44,.23),trim],axis=1)*255)
for kind in ['skin','hair','cloth']:paint(kind)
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
bpy.ops.wm.save_as_mainfile(filepath=str(root/'character-a-textured.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(dest/'character_a_textured.glb'),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
