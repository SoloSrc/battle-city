import bpy,os,numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
for n in [314,403,338,56]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(src/(str(n)+'.glb')),bone_heuristic='BLENDER')
 arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 print(n,arm.animation_data.action.name,arm.animation_data.action.frame_range[:],len(arm.data.bones))
 for f in np.linspace(*arm.animation_data.action.frame_range,9):
  bpy.context.scene.frame_set(int(f))
  print(round(f),*(tuple(round(100*x) for x in (arm.matrix_world@arm.pose.bones['mixamorig:'+j].head)) for j in ['Hips','Head','LeftHand','RightHand']))
