frames=range(21)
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
sc.render.engine='BLENDER_WORKBENCH'
sc.render.film_transparent=True
sh=sc.display.shading
sh.light='STUDIO';sh.studio_light='paint.sl'
sh.show_specular_highlight=False;sh.show_cavity=True;sh.cavity_type='WORLD'
sc.display.matcap_ssao_distance=.009;sh.cavity_ridge_factor=0;sh.cavity_valley_factor=.67
sh.show_object_outline=True;sh.object_outline_color=(.11,.15,.18)
sc.display.render_aa='8'
sh.color_type='MATERIAL'
clay=bpy.data.materials.new('Pose review');clay.diffuse_color=(.35,.48,.57,1)
for slot in obj.material_slots:slot.link='OBJECT';slot.material=clay
def render(name,t,center,scale,w,h):
 t=math.radians(t);cam=sc.camera
 cam.location=Vector(center)+Vector((5*math.sin(t),-5*math.cos(t),0))
 cam.rotation_euler=(math.pi/2,0,t);cam.data.ortho_scale=scale
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True)

shots={
'lift':(0,(0,0,1.285),1.62),
'reach':(48,(0,-.13,1.283),1.28),
'bend':(75,(.175,-.09,1.119),.855),
'twist':(62,(.395,-.018,.862),.291),
'wrist':(75,(.392,-.028,.866),.281),
'curl':(13,(.391,-.02,.852),.242),
'grip':(111,(.395,-.023,.86),.251),
'torso':(28,(0,-.07,1.206),1.176),
'step':(80,(0,-.135,.54),1.145),
'knee':(100,(0,.155,.535),1.14),
'squat':(71,(0,0,.86),1.856),
'toes':(90,(.126,-.02,.157),.36),
'face':(29,(0,-.023,1.565),.335)}
for marker in sc.timeline_markers:
 name=marker.name.lower()
 if os.environ.get('RIG_SHOTS') and name not in os.environ['RIG_SHOTS'].split():continue
 t,c,size=shots[name]
 if name in ('twist','wrist','curl','grip'):
  c=tuple(Vector(c)+A.bones['LeftHand'].head_local-Vector((.371,-.012,.917)))
 for slot in obj.material_slots:slot.link='DATA' if name=='face' else 'OBJECT'
 sc.camera.data.clip_end=5.112 if name in ('twist','wrist','curl','grip') else 10
 for j in frames:
  sc.frame_set(marker.frame+j)
  for off in [False,True]:
   for fc in obj.data.shape_keys.animation_data.drivers:
    obj.data.shape_keys.key_blocks[fc.data_path.split('"')[1]].mute=off
   obj.data.shape_keys.update_tag()
   bpy.context.view_layer.update()
   render(('off-' if off else 'motion-')+name+str(j),t,c,size,630,630)
info('done')
