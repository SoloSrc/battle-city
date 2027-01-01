"""Run on the staged B master once, immediately after bind.py."""
import bpy,os,math,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
out=Path(os.environ['ASTRA_BUILD'])
assert Path(bpy.data.filepath)==out/'character-b-production.blend'
arm=bpy.data.objects['Rig']
scene=bpy.context.scene
# Fit sole bevel to the existing planted frames without editing shared keys.
shoe=bpy.data.objects['Outfit']
ids=[v.index for v in shoe.data.vertices if v.co.z<.060]
weights=np.zeros((len(ids),len(arm.data.bones)))
for i,j in enumerate(ids):
    for g in shoe.data.vertices[j].groups:
        weights[i,arm.data.bones.find(shoe.vertex_groups[g.group].name)]=g.weight
lift=np.zeros(len(ids))
deps=bpy.context.evaluated_depsgraph_get()
for track in arm.animation_data.nla_tracks:
    if track.name not in ('walk','run','turn_l','turn_r'):continue
    for t in arm.animation_data.nla_tracks:t.mute=t!=track

    frames=round(track.strips[0].frame_end)
    for f in range(frames+1):
        scene.frame_set(f)
        evaluated=shoe.evaluated_get(deps).data
        height=np.array([evaluated.vertices[i].co.z for i in ids])
        vertical=weights@np.array([(arm.pose.bones[b.name].matrix@b.matrix_local.inverted())[2][2] for b in arm.data.bones])
        target=.028*max(0,-math.sin(f/frames*math.tau*2))**2 if track.name=='run' else 0
        lift=np.maximum(lift,(target-height)/np.maximum(.1,vertical))
    print(track.name,lift.max(),height.min(),vertical.min())
assert lift.max()<.013
print('Sole fit mm',lift.max()*1000)
for j,dz in zip(ids,lift):shoe.data.vertices[j].co.z+=dz
shoe.data.update()
for t in arm.animation_data.nla_tracks:t.mute=t.name!='idle'
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'character-b-production.blend'),compress=True)
exec((here/'export_body.py').read_text(encoding='utf-8'),{'__file__':str(here/'export_body.py')})
