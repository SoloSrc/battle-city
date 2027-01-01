"""Export from the approved production master without the private rig trials."""
import os
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix

here = Path(__file__).resolve().parent
assert Path(bpy.data.filepath).resolve() == here / "character-a-production.blend"
out = Path(os.environ["ASTRA_BUILD"]).resolve()
assert out.is_dir() and out != here
rig = bpy.data.objects["Rig"]
scene = bpy.context.scene
tracks = rig.animation_data.nla_tracks
assert len(tracks) == 14 and len(rig.data.bones) == 53


def export(filename, parts, animate):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in [rig, *parts]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(
        filepath=str(out / filename), export_format="GLB", use_selection=True,
        export_yup=True, export_skins=True, export_animations=animate,
        export_animation_mode="NLA_TRACKS", export_force_sampling=True,
        export_frame_range=False)


for track in tracks:
    track.mute = True
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
scene.frame_set(0)
skin = bpy.data.objects["Body"]
bpy.context.view_layer.objects.active = skin
skin.modifiers.remove(skin.modifiers["Hide covered skin"])
visible = skin.vertex_groups["Visible in school jacket"]
keep = {v.index for v in skin.data.vertices if any(g.group == visible.index and g.weight > .5 for g in v.groups)}
skin.vertex_groups.remove(visible)
bm = bmesh.new()
bm.from_mesh(skin.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
bm.to_mesh(skin.data)
bm.free()
skin.data.update()
# Preserve the approved GLB subresource name for Godot reimports.
skin.data.name = "Body.004"
export("char_a_body.glb", [skin, *(bpy.data.objects[n] for n in ("FaceMesh", "Hair", "Outfit"))], False)

source = here.parents[1] / "characters/animations/character_anims.blend"
with bpy.data.libraries.load(str(source)) as (_, data):
    data.objects = ["char_a_body"]
dummy = data.objects[0]
scene.collection.objects.link(dummy)
dummy.parent = rig
for modifier in dummy.modifiers:
    if modifier.type == "ARMATURE":
        modifier.object = rig
for track in tracks:
    track.mute = False
scene.frame_set(0)
export("character_anims.glb", [dummy], True)
