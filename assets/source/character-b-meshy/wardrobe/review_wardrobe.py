import bpy, os, math
from pathlib import Path
from mathutils import Vector
part=os.environ["BODY_PART"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(__file__).parent/(part+'-01/model.glb')))
s=bpy.context.scene
objs=[o for o in s.objects if o.type=='MESH']
pts=[o.matrix_world@Vector(p) for o in objs for p in o.bound_box]
lo,hi=[Vector([f(v[i] for v in pts) for i in range(3)]) for f in (min,max)]
c=(lo+hi)*.5
h=hi.z-lo.z
print('RAW',len(objs),sum(len(o.data.vertices) for o in objs),sum(len(o.data.loop_triangles) for o in objs),lo,hi)
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO'
sh.studio_light='paint.sl'
sh.color_type='SINGLE'
sh.single_color=(.36,.39,.44)
sh.show_specular_highlight=False
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.curvature_ridge_factor=1.1
sh.curvature_valley_factor=1.35
s.render.film_transparent=True
s.view_settings.view_transform='Standard'
s.render.resolution_percentage=100
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.type='ORTHO'
def render(name,angle,w=620,height=1080,scale=1.075,x=0,z=0,tilt=0):
    d=Vector((math.sin(math.radians(angle)),-math.cos(math.radians(angle)),tilt)).normalized()
    cam.location=c+h*Vector((x,0,z))+d*h*3
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale*h
    s.render.resolution_x=w
    s.render.resolution_y=height
    s.render.filepath=str(Path(os.environ['BODY_REVIEW'])/(part+'-'+name+'.png'))
    bpy.ops.render.render(write_still=True)

if part=='hair':
    size=max(hi-lo)*1.18/h
    for label,angle,tilt in [('front',0,0),('side',85,0),('rear',180,0),('under',-22,-.88)]:
        render(label,angle,720,720,size,tilt=tilt)
else:
    render('front',0,740,1080)
    render('side',90,420,1080)
    render('rear',180,740,1080)
    render('collar',35,680,620,.48,z=.32,tilt=.46)
    render('cuffs',-14,680,620,.34,x=-.253,z=.11,tilt=-.62)
