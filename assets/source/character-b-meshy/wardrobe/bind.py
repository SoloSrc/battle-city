"""Bind the approved B mesh to the existing production carrier. Blender 5.2.6."""
import bpy,os,sys,math
from pathlib import Path
from mathutils import Matrix
import numpy as np
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
from scipy.interpolate import RBFInterpolator
here=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==here/'character-b-refined.blend'
out=Path(os.environ['ASTRA_BUILD'])
scene=bpy.context.scene
scene.render.fps=30
parts=[o for o in scene.objects if o.type=='MESH']
assert len(parts)==4
with bpy.data.libraries.load(str(here.parents[1]/'character-a-meshy/wardrobe/character-a-production.blend')) as (lib,data):
    data.objects=['Rig']
arm=data.objects[0]
scene.collection.objects.link(arm)
assert len(arm.data.bones)==53 and len(arm.animation_data.nla_tracks)==14
for t in arm.animation_data.nla_tracks:t.mute=True
for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
def ramp(a,b,x):
    u=min(1,max(0,(x-a)/(b-a)))
    return u*u*(3-2*u)
def mix(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in sorted(set(a)|set(b))}
def one(k):return {k:1.}
# Hand landmarks in the palm plane, depth, distance along the forearm (mm).
digits={
 'Thumb':[(30,17,25),(44,30,48),(49,36,68),(52,36,88)],
 'Index':[(19,4,84),(23,6,116),(24,7,139),(24,8,159)],
 'Middle':[(-6,-3,85),(-10,-3,118),(-12,-4,141),(-12,-4,162)],
 'Ring':[(-29,-4,80),(-38,-4,109),(-43,-3,131),(-46,-3,146)],
 'Little':[(-49,-6,61),(-63,-7,83),(-70,-8,98),(-75,-7,111)]}
def chain(s,k):
    return [s+k+n for n in (['Metacarpal','Proximal','Distal'] if k=='Thumb' else ['Proximal','Intermediate','Distal'])]
def mapper(s,sign):
    src=[];dst=[]
    for k,landmarks in digits.items():
        bones=[arm.data.bones[n] for n in chain(s,k)]
        for p,b in zip(landmarks,[v.head_local for v in bones]+[bones[-1].tail_local]):
            src.append(p);dst.append(np.array(b)*1000)
    for u,y,d in [(0,0,0),(30,0,0),(-30,0,0),(0,20,0),(0,-20,0),(0,0,-50)]:
        src.append((u,y,d))
        dst.append((sign*(470+.545*d-.838*y),u,930-.838*d-.545*y))
    return RBFInterpolator(np.array(src),np.array(dst),smoothing=55)
maps={s:mapper(s,sign) for s,sign in [('Left',1),('Right',-1)]}
def finger(s,p):
    k=min(digits,key=lambda k:np.linalg.norm(np.array(digits[k])-p,axis=1).min())
    if p[0]>8 and p[2]>45:
        k='Thumb' if p[1]>18 and p[0]>29 else 'Index'
    nodes=digits[k]
    w=one(s+'Hand')
    for i,n in enumerate(chain(s,k)):
        h=nodes[i][2]
        w=mix(w,one(n),ramp(h-(17 if i==0 else 10),h+9,p[2]))
    return mix(mix(w,one(chain(s,k)[0]),.48*ramp(nodes[0][2],nodes[1][2],p[2])),one(s+'Hand'),.25)
def select(obs,active):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs:ob.select_set(True)
    bpy.context.view_layer.objects.active=active
floor=-min(v.co.z for v in bpy.data.objects['Outfit'].data.vertices)*1000
for ob in parts:
    groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.data.bones}
    for v in ob.data.vertices:
        x,y,z=np.array(v.co)*1000
        a=abs(x);sign=1 if x>0 else -1
        s='Left' if sign==1 else 'Right'
        co=np.array([x,y,z+floor])
        h=co[2]
        w=one('Hips')
        if ob.name=='Hair':w=one('Head')
        elif ob.name=='Head' or (ob.name=='Body' and h>1400 and a<112):
            w=mix(one('UpperChest'),one('Neck'),ramp(1400,1447,h))
            w=mix(w,one('Head'),ramp(1455,1510,h))
        elif h<950:
            leg=mix(one(s+'UpperLeg'),one(s+'LowerLeg'),ramp(596,426,h))
            leg=mix(leg,one(s+'Foot'),ramp(190,80,h))
            leg=mix(leg,one(s+'Toes'),ramp(102,178,y)*ramp(130,65,h))
            w=mix(w,leg,ramp(935,752,h)*(.62+.38*ramp(0,63,a)))
        else:
            w=mix(w,one('Spine'),ramp(975,1120,h))
            w=mix(w,one('Chest'),ramp(1090,1210,h))
            w=mix(w,one('UpperChest'),ramp(1190,1340,h))
        if h>730 and a>108 and ob.name in ['Outfit','Body']:
            # Diagonal arm crease separates the jacket from the sleeve.
            t=ramp(118,210,a)*ramp(139,221,a-.48*max(0,1300-h))
            if h<1180:t=ramp(190,275,a)
            fore=ramp(1210,1050,h+.32*(340-a))
            limb=mix(one(s+'UpperArm'),one(s+'LowerArm'),fore)
            limb=mix(limb,one(s+'Shoulder'),.48*ramp(254,143,a)*ramp(1240,1360,h))
            w=mix(w,limb,t)
            co[0]+=sign*14*t*ramp(1370,1160,h)*ramp(946,1115,h)
            if a>355 and h<1080 and ob.name=='Body':
                u=.838*(a-470)+.545*(z-910)
                d=.545*(a-470)-.838*(z-910)
                p=np.array([u,y,d])
                hand=maps[s](p[None])[0]
                # Twist gradually inside the opaque cuff.
                co+=(hand-co)*ramp(-80,5,d)
                w=mix(one(s+'LowerArm'),finger(s,p),ramp(-27,23,d))
        v.co=co*.001
        best=sorted(((k,t) for k,t in w.items() if t>1e-5),key=lambda pair:-pair[1])[:4]
        total=sum(t for k,t in best)
        assert total>0
        for k,t in best:groups[k].add([v.index],float(t/total),'REPLACE')
    ob.data.update()
    ob.parent=arm
    ob.modifiers.new('Shared humanoid','ARMATURE').object=arm
bpy.data.objects['Head'].name='FaceMesh'
skin=bpy.data.objects['Body']
def keep(v):
    x,y,z=v.co
    return (z>1.329 and abs(x)<.123) or (abs(x)>.390 and .65<z<1.048)
group=skin.vertex_groups.new(name='Visible in school jacket')
group.add([v.index for v in skin.data.vertices if keep(v)],1,'REPLACE')
mask=skin.modifiers.new('Hide covered skin','MASK')
mask.vertex_group=group.name
skin.modifiers.move(1,0)
for group in skin.vertex_groups:
    if group.name.endswith(('Distal','Intermediate','Proximal','Metacarpal')):
        assert any(g.group==group.index and g.weight>.02 for v in skin.data.vertices for g in v.groups),group.name
for t in arm.animation_data.nla_tracks:t.mute=t.name!='idle'
scene.frame_set(0)
arm.show_in_front=True
arm.data.display_type='STICK'
select([arm],arm)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'character-b-production.blend'),compress=True)
