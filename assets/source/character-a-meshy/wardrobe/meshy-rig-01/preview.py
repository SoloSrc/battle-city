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
for name in ('rigged_character','walking','running'):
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
 aim(0,-5)
 if name=='rigged_character':
  a.show_in_front=True;a.data.display_type='OCTAHEDRAL'
  bpy.ops.object.select_all(action='DESELECT');a.select_set(True);bpy.context.view_layer.objects.active=a
  bpy.ops.wm.save_as_mainfile(filepath=str(src/'meshy-trial.blend'),compress=True)
  render('rest')
  continue
 frames=25 if name=='walking' else 15
 m=[]
 aim(2.4,-4.5)
 for i in range(frames):
  s.frame_set(i)
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  pts=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices]);m.append(float(pts[:,2].min()))
  render(name+'%02d'%i)
 report[name]=m
 (out/'floor.json').write_text(json.dumps(report))
