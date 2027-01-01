"""Character A integration. Run on character-a-finish.blend with Blender 5.2.6."""
import bpy,os,sys,math,json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from pathlib import Path
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
from scipy.spatial import cKDTree
here=Path(__file__).resolve().parent
out=Path(os.environ['ASTRA_BUILD'])
assert Path(bpy.data.filepath)==here/'character-a-finish.blend'
scene=bpy.context.scene
original=list(scene.objects)
parts=[o for o in original if o.type=='MESH']
assert len(parts)==4
scene.render.fps=30
bpy.context.preferences.filepaths.save_version=0
def update():bpy.context.view_layer.update()
def select(obs,active):
 bpy.ops.object.select_all(action='DESELECT')
 for ob in obs:ob.select_set(True)
 bpy.context.view_layer.objects.active=active
# Collect the approved finger rotations in the donor's own local axes.
def donor(name):
 before=set(scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(here/'meshy-rig-02'/name),bone_heuristic='BLENDER')
 added=set(scene.objects)-before
 rig=next(o for o in added if o.type=='ARMATURE')
 mesh=max((o for o in added if o.type=='MESH'),key=lambda o:len(o.data.vertices))
 scene.frame_set(0);update()
 return rig,mesh,added
def remove(obs):
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)
poses=[]
for mode in ['walking','running']:
 d,m,added=donor(mode+'-corrected.glb')
 poses.append({b.name.split(':')[-1]:b.matrix_basis.to_quaternion() for b in d.pose.bones})
 remove(added)
d,m,added=donor('rigged_character.glb')
with bpy.data.libraries.load(str(here.parents[1]/'characters/animations/character_anims.blend')) as (lib,load):
 load.objects=['Rig','char_a_body']
arm,carrier=load.objects
for ob in (arm,carrier):scene.collection.objects.link(ob)
arm.data.pose_position='POSE'
for t in arm.animation_data.nla_tracks:t.mute=True
for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
update()
base={b.name:b.matrix_local.copy() for b in arm.data.bones}
assert len(base)==23
def ramp(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def unit(v):return v.normalized()
def axes(D,N):
 D=unit(D);Z=unit(D.cross(N));return Matrix((D,Z.cross(D),Z)).transposed()
def other(s):return 'Right' if s=='Left' else 'Left'
def joint(n):return d.data.bones['mixamorig:'+n]
names={'Spine1':'Chest','Spine2':'UpperChest'}
digits={}
R=Matrix.Rotation(math.pi,3,'Z')
offset=Vector((-.00001776,-.0007869,0))
transforms={}
for s,sgn in [('Left',1),('Right',-1)]:
 old=other(s)
 for a,b in [('Shoulder','Shoulder'),('Arm','UpperArm'),('ForeArm','LowerArm'),('Hand','Hand'),('UpLeg','UpperLeg'),('Leg','LowerLeg'),('Foot','Foot')]: names[old+a]=s+b
 def point(n):return R@joint(old+'Hand'+n).head_local
 wrist=point('')
 D=(point('Middle1')+point('Ring1'))*.5-wrist
 N=-sgn*D.cross(point('Index1')-point('Pinky1'))
 target=base[s+'Hand'].translation
 direction=target-base[s+'LowerArm'].translation
 rot=axes(direction+Vector((0,.014,0)),Vector((-sgn,.20,0)))@axes(D,N).transposed()
 transforms[s]=(target,wrist,rot)
 for digit in ['Thumb','Index','Middle','Ring','Pinky']:
  parent=s+'Hand'
  for j,suffix in enumerate(['Metacarpal' if digit=='Thumb' else 'Proximal','Proximal' if digit=='Thumb' else 'Intermediate','Distal']):
   src=old+'Hand'+digit+str(j+1)
   new=s+('Little' if digit=='Pinky' else digit)+suffix
   names[src]=new
   b=joint(src)
   digits[new]=(src,parent,target+rot@(R@b.head_local-wrist),target+rot@(R@b.tail_local-wrist),rot@R@b.matrix_local.to_3x3())
   parent=new
select([arm],arm)
bpy.ops.object.mode_set(mode='EDIT')
for name,(src,parent,head,tail,mat) in digits.items():
 b=arm.data.edit_bones.new(name);b.head=head;b.tail=tail;b.parent=arm.data.edit_bones[parent]
 b.align_roll(mat.col[2])
bpy.ops.object.mode_set(mode='OBJECT')
assert all(np.allclose(b.matrix_local,base[b.name],atol=1e-6) for b in arm.data.bones if b.name in base)
pts=np.array([(R@v.co+offset)[:] for v in m.data.vertices])
tree=cKDTree(pts)
source=[]
for v in m.data.vertices:
 w={}
 for g in v.groups:
  key=m.vertex_groups[g.group].name.split(':')[-1];key=names.get(key,key)
  if g.weight>1e-5:w[key]=g.weight
 source.append(w)
def mix(a,b,t):return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
for ob in parts:
 groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.data.bones}
 coords=np.array([v.co[:] for v in ob.data.vertices])
 coords[:,2]+=.02336812
 dist,idx=tree.query(coords)
 print('TRANSFER',ob.name,dist.max(),coords.min(0),coords.max(0),pts.min(0),pts.max(0),m.name)
 assert max(dist)<.002
 for v,p,i in zip(ob.data.vertices,coords,idx):
  w=source[i].copy()
  x,y,z=p;sgn=1 if x>0 else -1;s='Left' if sgn>0 else 'Right'
  a=abs(x);co=Vector(p)
  if ob.name=='Hair':w={'Head':1}
  elif ob.name=='Head' or (ob.name=='Body' and z>1.40 and a<.105):
   w=mix({'UpperChest':1},{'Neck':1},ramp(1.40,1.447,z))
   w=mix(w,{'Head':1},ramp(1.455,1.52,z))
  elif z<.70:
   co.x-=sgn*.039*ramp(.55,.12,z)
   co.y+=.042*ramp(.90,.47,z)
   w=mix({s+'UpperLeg':1},{s+'LowerLeg':1},ramp(.596,.426,z))
   w=mix(w,{s+'Foot':1},ramp(.19,.08,z))
   w=mix(w,{s+'Toes':1},ramp(.102,.178,co.y)*ramp(.13,.065,z))
  elif a>.195 and z>.72:
   target,wrist,rot=transforms[s]
   amount=ramp(.20,.32,a)
   # Elbow and cuff corrections blend continuously down the sleeve.
   elbow=Vector((sgn*.055,.020,-.026))
   co=co.lerp(co+elbow,amount)
   co=co.lerp(target+rot@(Vector(p)-wrist),ramp(1.146,1.00,z)*amount)
  if ob.name=='Outfit' and z>1.404 and a<.115:w={'UpperChest':1}
  if z>.73 and z<1.02 and a<.21:
   w=mix(w,{s+'UpperLeg':1},ramp(.926,.74,z)*.66)
  if ob.name=='Outfit' and .97<z<1.12 and a<.18:
   w=mix(w,{'Hips':1},.58*ramp(1.12,1.00,z))
  v.co=co
  best=sorted(((k,t) for k,t in w.items() if t>1e-5),key=lambda pair:-pair[1])[:4]
  total=sum(t for k,t in best);assert total>0
  for k,t in best:groups[k].add([v.index],t/total,'REPLACE')
 ob.data.update();ob.parent=arm
 ob.modifiers.new('Shared humanoid','ARMATURE').object=arm
remove(added)
update()
def export(path,meshes,motion):
 select([arm]+meshes,arm)
 bpy.ops.export_scene.gltf(filepath=str(out/path),export_format='GLB',use_selection=True,export_yup=True,export_skins=True,export_animations=motion,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
# The engine reserves Head for the joint. Keep all source vertices in the
# Blender master but omit fully clothed skin from this outfit's runtime body.
import bmesh
bpy.data.objects['Head'].name='FaceMesh'
skin=bpy.data.objects['Body']
whole=skin.data
skin.data=whole.copy()
bm=bmesh.new();bm.from_mesh(skin.data)
def covered(v):
 x,y,z=v.co
 return not ((z>1.346 and abs(x)<.119) or (abs(x)>.401 and .66<z<1.038))
bmesh.ops.delete(bm,geom=[v for v in bm.verts if covered(v)],context='VERTS')
bm.to_mesh(skin.data);bm.free()
skin.data.update()
print('VISIBLE',len(skin.data.vertices))
export('char_a_body.glb',parts,False)
skin.data=whole
# Non-destructive equivalent for the Blender viewport.
group=skin.vertex_groups.new(name='Visible in school jacket')
group.add([v.index for v in whole.vertices if not covered(v)],1.0,'REPLACE')
mask=skin.modifiers.new('Hide covered skin','MASK')
mask.vertex_group=group.name
skin.modifiers.move(len(skin.modifiers)-1,0)
# Evaluate each clip independently, including its endpoints. Older blocking
# carried transforms from the previously evaluated clip into some first keys.
def point_bone(name,vector):
 b=arm.pose.bones[name];rest=b.bone.matrix_local.to_quaternion()
 q=Vector(b.bone.tail_local-b.bone.head_local).rotation_difference(Vector(vector))@rest
 local=b.parent.matrix.to_quaternion()@b.parent.bone.matrix_local.to_quaternion().inverted()
 b.rotation_euler=(rest.inverted()@local.inverted()@q).to_euler('XYZ',b.rotation_euler)
 b.keyframe_insert('rotation_euler',frame=frame,group=name)
 update()
def cycle(t,keys):
 p=(t%1)*len(keys);i=int(p);u=p-i
 a,b,c,d=[keys[(i+k)%len(keys)] for k in [-1,0,1,2]]
 return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
def gait(t,run):
 for side,sign in [('Left',1),('Right',-1)]:
  phase=(t+(0 if sign==1 else .5))%1
  swing=math.cos(phase*math.tau)
  if run:
   thigh=cycle(phase,[.64,.41,.04,-.27,-.42,-.19,.38,.84])
   shin=cycle(phase,[.21,-.10,-.30,-.58,-1.26,-1.74,-1.12,-.29])
   pitch=cycle(phase,[.04,0,-.08,-.46,-.84,-.99,-.75,-.29])
   upper=-.57*swing-.35
   lower=upper+1.28
  else:
   thigh=cycle(phase,[.39,.32,.11,-.10,-.26,-.14,.28,.48])
   shin=cycle(phase,[.28,.06,-.06,-.23,-.43,-.83,-.50,.01])
   pitch=cycle(phase,[.13,0,0,-.065,-.30,-.47,-.24,.04])
   upper=-.09-.31*swing
   lower=upper+.27
  for segment,angle in [('UpperLeg',thigh),('LowerLeg',shin),('Foot',pitch)]:
   b=arm.pose.bones[side+segment]
   b.rotation_euler=(angle,0,0) if segment=='UpperLeg' else ((shin-thigh,0,0) if segment=='LowerLeg' else (pitch-shin,0,0))
   b.keyframe_insert('rotation_euler',frame=frame,group=b.name)
  update()
  point_bone(side+'UpperArm',(sign*(.30 if run else .17),math.sin(upper),-math.cos(upper)))
  point_bone(side+'LowerArm',(sign*(.135 if run else .055),math.sin(lower),-math.cos(lower)))
  # Align the palm with the forearm and keep its inward roll throughout swing.
  b=arm.pose.bones[side+'Hand'];f=b.parent;D=unit(b.head-f.head)
  origin=base[side+'Hand'].translation-base[side+'LowerArm'].translation
  aim=D+Vector((-sign*.045,.02,0))
  q=axes(aim,Vector((-sign,.18,0)))@axes(origin,Vector((-sign,.20,0))).transposed()
  orient=f.matrix.to_3x3()@base[f.name].to_3x3().inverted()
  H=base[b.name].to_3x3()
  b.rotation_euler=(H.inverted()@orient.inverted()@q@H).to_euler('XYZ',b.rotation_euler)
  b.keyframe_insert('rotation_euler',frame=frame,group=b.name)
# Add local finger curves to copies of the existing 30 fps actions.
carrier.hide_render=True
for track in arm.animation_data.nla_tracks:
 strip=track.strips[0];act=strip.action
 arm.animation_data.action=act
 frames=round(strip.frame_end)
 if track.name in ['turn_l','turn_r','talk','duel_ready']:
  scene.frame_set(1);update()
  for b in arm.pose.bones:
   if b.name in base:b.keyframe_insert('rotation_euler',frame=0,group=b.name)
  if track.name=='talk':
   for b in arm.pose.bones:
    if b.name in base:b.keyframe_insert('rotation_euler',frame=frames,group=b.name)
 for key,(src,*_) in digits.items():
  bone=arm.pose.bones[key];bone.rotation_mode='QUATERNION'
  q=poses[int(track.name in ('run','win'))][src]
  for frame in (0,round(strip.frame_end)):
   bone.rotation_quaternion=q
   bone.keyframe_insert('rotation_quaternion',frame=frame,group=key)
 # Ground the lowest shoe at each sample, retaining run flight.
 hips=arm.pose.bones['Hips']
 sole=next(o for o in parts if o.name=='Outfit')
 ids=[v.index for v in sole.data.vertices if v.co.z<.11]
 for frame in range(round(strip.frame_end)+1):
  scene.frame_set(frame);update()
  if track.name in ("walk","run"):gait(frame/frames,track.name=="run")
  e=sole.evaluated_get(bpy.context.evaluated_depsgraph_get())
  low=min(e.data.vertices[j].co.z for j in ids)
  flight=.028*max(0,-math.sin(frame/frames*math.tau*2))**2 if track.name=='run' else 0
  hips.location.y+=flight-low
  hips.keyframe_insert('location',index=1,frame=frame,group='Hips')
 arm.animation_data.action=None
 print('CLIP',track.name,strip.frame_end)
for t in arm.animation_data.nla_tracks:t.mute=False
scene.frame_set(0)
export('character_anims.glb',[carrier],True)
remove([carrier])
for t in arm.animation_data.nla_tracks:t.mute=t.name!='idle'
scene.frame_set(0);update()
arm.show_in_front=True;arm.data.display_type='STICK'
select([arm],arm)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'character-a-production.blend'),compress=True)
