"""Character A, local short-list study. Run on character-a-production.blend."""
import bpy,math,os
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
src=Path(__file__).resolve().parent
assert Path(bpy.data.filepath)==src.parent/'character-a-production.blend'
scene=bpy.context.scene
arm=bpy.data.objects['Rig']
bones=arm.pose.bones
def upd():bpy.context.view_layer.update()
def norm(v):return v.normalized()
def axes(v,n):
 y=norm(v);x=norm(y.cross(n))
 return Matrix((x,y,x.cross(y))).transposed()
def smooth(a,b,t):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def rest(n):return bones[n].bone.matrix_local.to_3x3()
def pose(n):return bones[n].matrix.to_3x3()
def orient(n,R):
 p=bones[n].parent.name
 bones[n].rotation_quaternion=(rest(n).inverted()@rest(p)@pose(p).inverted()@R).to_quaternion()
 upd()
def direct(n,vector):
 b=bones[n].bone
 orient(n,(b.tail_local-b.head_local).rotation_difference(vector).to_matrix()@rest(n))
def grab(clip):
 for t in arm.animation_data.nla_tracks:t.mute=t.name!=clip
 scene.frame_set(0);upd()
 return {b.name:(b.matrix_basis.to_quaternion(),b.location.copy()) for b in bones}
idle=grab('idle');duel=grab('duel_idle');fist=grab('run')
arm.animation_data_clear()
for b in bones:b.rotation_mode='QUATERNION'
arm.animation_data_create()
actions=[]
for num,count in [(314,90),(56,90),(403,75),(338,120)]:
 before=set(scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(src/(str(num)+'.glb')),bone_heuristic='BLENDER')
 added=set(scene.objects)-before
 d=next(o for o in added if o.type=='ARMATURE')
 length=d.animation_data.action.frame_range[1]
 def db(n):return d.pose.bones['mixamorig:'+n]
 # Reflect across Y to map the right-hand gesture to the game right hand.
 # Chat uses the opposite arm, so turn it around Z instead.
 M=Matrix.Diagonal((-1 if num==56 else 1,-1,1))
 def delta(n):return M@db(n).matrix.to_3x3()@db(n).bone.matrix_local.to_3x3().inverted()@M
 win=num==403
 start=duel if win else idle
 samples=[]
 for i in range(count+1):
  u=i/count
  time=(min(1,max(0,(u-.1)/.78)) if win else u)*length
  scene.frame_set(int(time),subframe=time-int(time))
  for b in bones:
   b.rotation_quaternion,b.location=start[b.name]
  upd()
  gain=smooth(0,.16,u)*smooth(1,.80,u) if win else 1
  # Additive spine movement. Keep planted legs and limit roll under the disk.
  for n,source,g in [('Spine','Spine',.22),('Chest','Spine1',.40),('UpperChest','Spine2',.52),('Neck','Neck',.55),('Head','Head',.78)]:
   g*=gain*(.40 if num==56 else .65 if num==338 else .86 if num==314 else 1)
   if win:g*=.24
   R=(delta(source)@rest(n)).to_quaternion()
   orient(n,pose(n).to_quaternion().slerp(R,g).to_matrix())
  for side,sgn in [('Left',1),('Right',-1)]:
   if win and side=='Left':
    # Animate the mounted arm in rig space. The forearm trails the shoulder.
    def beat(lag):
     f=i-lag
     return (-.32*smooth(0,11,f)+1.32*smooth(11,24,f)
             -1.27*smooth(24,36,f)+.41*smooth(36,46,f)-.14*smooth(46,66,f))
    a=beat(0);e=beat(1.5);h=beat(3)
    def rot(axis,deg):return Matrix.Rotation(math.radians(deg),3,axis)
    S,U,L=[pose(k) for k in ('LeftShoulder','LeftUpperArm','LeftLowerArm')]
    orient('LeftShoulder',rot('Y',-10*a)@rot('Z',6*a)@S)
    orient('LeftUpperArm',rot('Z',14*e)@rot('Y',-19*e)@U)
    orient('LeftLowerArm',rot('Z',18*h)@rot('Y',-7*h)@rot('X',13*h)@L)
    continue
   prefix=('Left' if sgn<0 else 'Right') if num==56 else side
   upper=side+'UpperArm';lower=side+'LowerArm';hand=side+'Hand'
   shoulder,elbow,wrist=[M@db(prefix+j).head for j in ('Arm','ForeArm','Hand')]
   v=norm(elbow-shoulder);w=norm(wrist-elbow)
   active=smooth(-.17,.12,(wrist-shoulder).z+.33)
   if win:
    active=1
    v.z+=.38*gain*smooth(-.32,.02,(wrist-shoulder).z)
   v.x=sgn*max(.24 if not win else .18,v.x*sgn)
   w.x=sgn*max(.06-.62*active,w.x*sgn)
   for n,ray in [(upper,v),(lower,w)]:
    keep=bones[n].rotation_quaternion.copy()
    direct(n,ray)
    bones[n].rotation_quaternion=keep.slerp(bones[n].rotation_quaternion,gain)
    upd()
   # Keep palms inward at rest, turn the speaking palm upward with the gesture.
   direction=norm(bones[hand].head-bones[lower].head)
   anchor=norm(bones[hand].bone.head_local-bones[lower].bone.head_local)
   normal=Vector((-sgn,.18,0))
   openamt=active if side=='Right' and num in (314,56) else 0
   aim=norm(direction+Vector((-sgn*.04,.018,0)))
   palm=normal.lerp(Vector((-.25*sgn,-.06,1)),.86*openamt)
   final=axes(aim,palm)@axes(anchor,Vector((-sgn,.2,0))).inverted()@rest(hand)
   orient(hand,final)
   bones[hand].rotation_quaternion=start[hand][0].slerp(bones[hand].rotation_quaternion,gain)
   for b in bones:
    if b.name.startswith(side) and any(k in b.name for k in ['Thumb','Index','Middle','Ring','Little']):
     q=start[b.name][0]
     if win:q=q.slerp(fist[b.name][0],gain)
     elif openamt:q=q.slerp(Quaternion(),.43*openamt)
     b.rotation_quaternion=q
  upd()
  samples.append({b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in bones})
 if not win:
  for i in range(7):
   for n,(q,l) in samples[-1-i].items():
    samples[-1-i][n]=(q.slerp(samples[0][n][0],smooth(6,0,i)),l)
 for o in added:bpy.data.objects.remove(o,do_unlink=True)
 ac=bpy.data.actions.new('trial_'+str(num))
 arm.animation_data.action=ac
 prev={}
 for i,values in enumerate(samples):
  for n,(q,l) in values.items():
   if n in prev and q.dot(prev[n])<0:q.negate()
   prev[n]=q.copy();b=bones[n];b.rotation_quaternion=q;b.location=l
   b.keyframe_insert('rotation_quaternion',frame=i,group=n)
   b.keyframe_insert('location',frame=i,group=n)
 arm.animation_data.action=None
 tr=arm.animation_data.nla_tracks.new();tr.name=ac.name
 st=tr.strips.new(ac.name,0,ac);st.extrapolation='NOTHING';tr.mute=True
 print('CLIP',num,length,count)
for t in arm.animation_data.nla_tracks:t.mute=False
scene.frame_start=0;scene.frame_end=120;scene.frame_set(0)
bpy.ops.object.select_all(action='DESELECT')
for name in ['Body','Outfit','Hair','FaceMesh','Rig']:bpy.data.objects[name].select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=str(src/'shortlist.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_skins=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
for t in arm.animation_data.nla_tracks:t.mute=t.name!='trial_403'
scene.frame_end=75;scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(src/'shortlist.blend'),compress=True)
