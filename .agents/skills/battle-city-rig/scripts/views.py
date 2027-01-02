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

def tint(name):
 for key,h in [('Twist','df8c5b'),('Hand','559f94'),('Thumb','ea7958'),('Index','efba45'),('Middle','4abd97'),('Ring','5395df'),('Little','9775cb'),('UpperArm','cf6772'),('LowerArm','5487c6'),('UpperLeg','678cd8'),('LowerLeg','27a398'),('Foot','7c6ab2'),('Toes','eab456'),('Shoulder','ed955b'),('Neck','a27765'),('Head','6996ac'),('Hips','514e92'),('UpperChest','417f92'),('Chest','5eb9b0'),('Spine','3874a0')]:
  if key in name:return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])**2.2
 raise ValueError(name)
attr=obj.data.color_attributes.new(name='Weighted channels',type='FLOAT_COLOR',domain='POINT')
obj.data.color_attributes.active_color=attr
for v in obj.data.vertices:
 rgb=sum(tint(obj.vertex_groups[g.group].name)*g.weight for g in v.groups if obj.vertex_groups[g.group].name in A.bones)
 attr.data[v.index].color=(*rgb,1.)
sh.color_type='VERTEX'
def render(name,t,center,scale,w,h):
 t=math.radians(t);cam=sc.camera
 cam.location=Vector(center)+Vector((5*math.sin(t),-5*math.cos(t),0))
 cam.rotation_euler=(math.pi/2,0,t);cam.data.ortho_scale=scale
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True)

for j,t in enumerate([0,90,35,180]):
 render('weights'+str(j),t,(0,0,.85),1.8,1000,1800)
