import bpy,os,json,math,hashlib
import numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
O=Path(os.environ['ASTRA_BUILD'])
sc=bpy.context.scene
obj=next(o for o in sc.objects if o.type=='MESH' and o.data.shape_keys)
dg=bpy.context.evaluated_depsgraph_get()
m=obj.evaluated_get(dg).data
q=np.array([tuple(obj.matrix_world@v.co) for v in m.vertices])*1000
e=np.array([a.vertices[:] for a in m.edges])
def info(*a):print('INFO_',*a)

from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent
if D.name=='rig-study':D=D.parent/'skin-study'
D.mkdir(exist_ok=True)
rig=sc.objects['Rig'];A=rig.data;P=rig.pose.bones
bpy.context.preferences.filepaths.save_version=0
def coords(o=obj):
 bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices])*1000
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)

rig.hide_set(False)
def rotate(name,axis,angle,local=False):
 b=P[name];v=Vector(axis)
 if not local:v=b.bone.matrix_local.to_3x3().transposed()@v
 b.rotation_quaternion=b.rotation_quaternion@Quaternion(v,math.radians(angle))
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def pose(test,f):
 for b in P:
  if 'Twist' in b.name:continue
  b.rotation_mode='QUATERNION';b.rotation_quaternion=(1,0,0,0);b.location=(0,0,0)
 for s,sign in [('Left',1),('Right',-1)]:
  def rot(n,ax,ang,l=False):rotate(s+n,ax,f*ang,l)
  if test=='lift':
   rot('Shoulder',Y,-sign*24)
   rot('UpperArm',Y,-sign*72)
   rot('LowerArm',X,-20,True)
  if test=='bend':
   rot('UpperArm',Y,sign*14)
   rot('LowerArm',X,-110,True)
  if test=='reach':
   rot('Shoulder',Z,-sign*14)
   rot('UpperArm',X,-78)
   rot('LowerArm',X,-25,True)
  if test in ('curl','grip'):
   rot('ThumbMetacarpal',Y,sign*19)
   if test=='grip':rot('Hand',Y,sign*65,True)
   for k,n in enumerate(['Index','Middle','Ring','Little']):
    for j,label in enumerate(['Proximal','Intermediate','Distal']):
     rot(n+label,X,sign*([44,63,36][j]+k*1.2),True)
   for n,a in zip(['Metacarpal','Proximal','Distal'],[-10,7,12]):rot('Thumb'+n,X,a,True)
  if test=='twist':
   rot('Hand',Y,sign*80,True)
  if test=='wrist':rot('Hand',X,sign*45,True)
  if test=='step' and sign==1:
   rot('UpperLeg',X,-75)
   rot('LowerLeg',X,86)
   rot('Foot',X,12)
  if test=='knee' and sign==1:
   rot('LowerLeg',X,112)
   rotate(s+'Foot',X,-min(f*112,27)*(1-smooth((f-.245)/.35)))
  if test=='squat':
   rot('UpperLeg',X,-52)
   rot('LowerLeg',X,83)
   rot('Foot',X,-31)
  if test=='toes':
   rot('Foot',X,32);rot('Toes',X,-32)
 if test=='torso':
  for n in ['Spine','Chest','UpperChest']:
   rotate(n,X,9*f);rotate(n,Z,12*f)
  rotate('Neck',Z,-18*f);rotate('Head',Z,-22*f)
 if test in ('squat','toes'):
  bpy.context.view_layer.update()
  joint='LeftFoot' if test=='squat' else 'LeftToes'
  p=P[joint]
  P['Root'].location=P['Root'].bone.matrix_local.to_3x3().transposed()@(p.bone.head_local-p.head)
 bpy.context.view_layer.update()
tests='lift reach bend twist wrist curl grip torso step knee squat toes'.split()

tests+=['face']
keys=obj.data.shape_keys.key_blocks
express=['Mouth open','Blink.L','Blink.R']
def state(test,f):
 pose(test,f)
 for k in express:
  keys[k].value=(f if k=='Mouth open' else smooth((f-.38)/.39)) if test=='face' else 0
 if test=='face':
  rotate('Head',Z,math.radians(-18*f));rotate('Neck',X,math.radians(-7*f))
  for s in ('Left','Right'):rotate(s+'Eye',Z,math.radians(10*f))
 if test in ('squat','toes','step'):
  low=coords()[:,2].min()
  P['Root'].location+=P['Root'].bone.matrix_local.to_3x3().transposed()@Vector((0,0,-low/1000))
 bpy.context.view_layer.update()
sc.frame_start=1;sc.frame_end=len(tests)*48;sc.render.fps=24
for i,n in enumerate(tests):
 start=1+i*48
 sc.timeline_markers.new(n.upper(),frame=start)
 for j in list(range(21))+[27]+list(range(28,48)):
  f=smooth(min(j,47-j)/20)
  state(n,f)
  for b in P:
   if 'Twist' not in b.name:b.keyframe_insert(data_path='rotation_quaternion',frame=start+j,group=b.name)
  P['Root'].keyframe_insert(data_path='location',frame=start+j,group='Root')
  for k in express:keys[k].keyframe_insert(data_path='value',frame=start+j)
rig.animation_data.action.name='Rig | Joint range review'
obj.data.shape_keys.animation_data.action.name='Rig | Expression review'
for action in [rig.animation_data.action,obj.data.shape_keys.animation_data.action]:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for curve in bag.fcurves:
     for point in curve.keyframe_points:point.interpolation='LINEAR'
sc.frame_set(1)
rig.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(D/(Path(bpy.data.filepath).name.replace('-skinned','-deformation'))))
info('saved',sc.frame_end)
