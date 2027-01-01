import bpy,os,numpy as np
from pathlib import Path
src=Path(os.environ['ASTRA_TRIAL'])
out=Path(os.environ['ASTRA_RIG'])
def setup(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(src/(name+'.glb')),bone_heuristic='BLENDER')
 s=bpy.context.scene
 a=next(o for o in s.objects if o.type=='ARMATURE')
 o=next(o for o in s.objects if o.type=='MESH')
 return s,a,o
from mathutils import Vector
import math,json
report={}
from mathutils import Quaternion,Matrix
from math import radians as rad, degrees as deg,cos,pi
def unit(v):return v.normalized()
def axes(d,n):
 d=unit(d);b=unit(d.cross(n))
 return Matrix((d,b.cross(d),b)).transposed().to_quaternion()
def frame(s,t):
 s.frame_set(int(t),subframe=t-int(t))
def correct(s,a,run):
 ac=a.animation_data.action
 curves=ac.layers[0].strips[0].channelbags[0].fcurves
 end=ac.frame_range[1]
 times=sorted(set(k.co.x for c in curves for k in c.keyframe_points))
 for c in list(curves):
  if 'Hand' in c.data_path and c.data_path.endswith('rotation_quaternion'):curves.remove(c)
 for side,sgn in [('Left',1),('Right',-1)]:
  def pb(suffix):return a.pose.bones['mixamorig:'+side+'Hand'+suffix]
  def point(suffix):return pb(suffix).bone.head_local
  h=pb('');f=h.parent
  D=unit((point('Middle1')+point('Ring1'))*.5-point(''))
  N=unit(D.cross(point('Index1')-point('Pinky1')))*sgn
  B=unit(N.cross(D))*sgn
  rest=axes(D,N)
  last={}
  def key(b,q):
   if b.name in last and q.dot(last[b.name])<0:q.negate()
   last[b.name]=q.copy()
   b.rotation_quaternion=q
   b.keyframe_insert('rotation_quaternion',frame=t,group=b.name)
  for t in times:
   frame(s,t)
   swing=cos(2*pi*t/end)*sgn
   arm=unit(h.head-f.head)
   n=Vector((-sgn,-.18 if not run else -.04,0))
   n=unit(n-arm*arm.dot(n))
   aim=unit(arm+n*(.065+.035*swing)+n.cross(arm)*sgn*(.06 if run else -.035))
   desired=axes(aim,n)@rest.inverted()
   parent=f.matrix.to_quaternion()@f.bone.matrix_local.to_quaternion().inverted()
   H=h.bone.matrix_local.to_quaternion()
   key(h,H.inverted()@parent.inverted()@desired@H)
   for idx,digit in enumerate(['Index','Middle','Ring','Pinky','Thumb']):
    b1=pb(digit+'1')
    ray=unit(pb(digit+'3').bone.tail_local-point(digit+'1'))
    if idx<4:
     close=unit(D+B*([.085,.025,-.02,-.09][idx] if not run else [.17,-.015,-.045,-.09][idx]))
     curl=([15+idx*4,27+idx*5,12+idx*2] if not run else [32+idx*3,50+idx*3,20+idx*2])
     curl[0]+=2*swing
     if idx==3:curl=[curl[0]+6,13,9]
     base=ray.rotation_difference(close)
     axis=unit(close.cross(N))
    else:
     close=unit(D+N*(.74 if run else .45)+B*(.38 if run else .24))
     base=ray.rotation_difference(close)
     axis=unit(close.cross(-B))
     curl=[0,12,14 if run else 9]
    for j,angle in enumerate(curl):
     bone=pb(digit+str(j+1));q=bone.bone.matrix_local.to_quaternion()
     rot=Quaternion(axis,rad(angle))
     if j==0:rot=rot@base
     else:rot=base.inverted()@rot@base
     key(bone,q.inverted()@rot@q)
 for c in curves:
  if 'Hand' in c.data_path:
   for k in c.keyframe_points:k.interpolation='LINEAR'
 ac.name='Astra_'+('Run' if run else 'Walk')
 s.frame_start=0;s.frame_end=round(end)-1
 frame(s,0)
 return end

for name in ('walking','running'):
 s,a,o=setup(name)
 s.render.engine='BLENDER_WORKBENCH'
 s.render.resolution_x=448;s.render.resolution_y=584;s.render.resolution_percentage=100
 s.render.film_transparent=False
 s.world=bpy.data.worlds.new('Slate');s.world.color=(.12,.16,.21)
 sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.show_object_outline=True;sh.show_specular_highlight=False
 s.display.render_aa='8'
 s.view_settings.view_transform='Standard'
 for mat in o.data.materials:mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
 bpy.ops.object.camera_add()
 cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=2.04;s.camera=cam
 def aim(x,y):
  target=Vector((0,0,.92))
  cam.location=target+Vector((x,y,.32))
  cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 def render(tag):
  s.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True)
 run=name=='running'
 end=correct(s,a,run)
 from mathutils.bvhtree import BVHTree
 tri=[tuple(p.vertices) for p in o.data.loop_triangles]
 keys=[tuple(round(c,5) for c in v.co) for v in o.data.vertices]
 for side,sign in [('Right',-1),('Left',1)]:
  h=a.pose.bones['mixamorig:'+side+'Hand']
  names=[max(v.groups,key=lambda g:g.weight).group for v in o.data.vertices]
  groups=[o.vertex_groups[i].name.split('Hand')[-1] if side+'Hand' in o.vertex_groups[i].name else '-' for i in names]
  tt=[t for t in tri if any(groups[j]!='-' for j in t)]
  stats=[]
  for i in range(round(end)):
   frame(s,i)
   e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
   tree=BVHTree.FromPolygons([v.co for v in e.data.vertices],tt,all_triangles=True)
   bad=[(groups[tt[x][0]],groups[tt[y][0]]) for x,y in tree.overlap(tree) if x<y and set(keys[j] for j in tt[x]).isdisjoint(keys[j] for j in tt[y])]
   middle=a.pose.bones[h.name+'Middle1'].head
   ring=a.pose.bones[h.name+'Ring1'].head
   stats.append((deg((h.head-h.parent.head).angle((middle+ring)*.5-h.head)),len(bad)))
  print('RESULT',name,side,np.round(np.min(stats,0),2),np.round(np.max(stats,0),2),flush=True)
  report[name+side]=stats
 s.render.resolution_x=512;s.render.resolution_y=668
 for i in range(round(end)):
  frame(s,i)
  aim(2.4,-4.5);cam.data.ortho_scale=2.02
  render(name+'%02d'%i)
  if i in ([0,8,13] if run else [0,6,10]):
   h=a.pose.bones['mixamorig:RightHand']
   target=(h.head+a.pose.bones[h.name+'Middle1'].head)*.5
   cam.location=target+Vector((-3,-1.5,.45))
   cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
   cam.data.ortho_scale=.355
   render(name+'detail'+str(i))
 aim(2.4,-4.5);cam.data.ortho_scale=2.02
 frame(s,0)
 bpy.ops.object.select_all(action='DESELECT')
 a.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=a
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(src/(name+'-corrected.blend')),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(src/(name+'-corrected.glb')),use_selection=True,export_format='GLB',export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_frame_range=False,export_force_sampling=False)
(out/'validation.json').write_text(json.dumps(report,indent=1))
