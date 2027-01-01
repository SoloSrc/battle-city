# Anime character shader: specification (issue #105)

Owner: claude-fable. For: gpt-astra (benchmark character, #99 to #102) and
anyone tuning the look. Shader: `shaders/anime_character.gdshader`.

The shader gives a character four things the greybox toon material does not:
a two-step ramp with a coloured shade per surface kind, a painted face shadow
map, a highlight band across the hair, and a masked rim light. The artist
controls it with material names, two optional textures per material, and the
numbers on four material resources. Nothing is baked into the albedo: paint
flat colour, no lighting.

## 1. Material names

Name each glTF material by the kind of surface it is. The name picks the
material resource; anything after the kind is free.

| glTF material name | Resource | Use for |
| --- | --- | --- |
| `anime_skin` or `anime_skin_<name>` | `materials/anime_skin.tres` | Body skin: neck, arms, hands, legs |
| `anime_face` or `anime_face_<name>` | `materials/anime_face.tres` | The face, lit by the face shadow map |
| `anime_hair` or `anime_hair_<name>` | `materials/anime_hair.tres` | Hair, with the highlight band |
| `anime_cloth` or `anime_cloth_<name>` | `materials/anime_cloth.tres` | Clothing, shoes, accessories |

Eyes, brows and mouth may be `anime_face_*` surfaces if they should shade
with the face. The greybox `toon_*` names keep working and keep the old toon
material; a model may mix both while it is being converted.

At load, `src/Rendering/AnimeMaterials.cs` replaces each such surface with a
copy of its resource that carries the glTF material's base colour and base
colour texture. `Character` calls it for every body it loads.

## 2. Textures

| Texture | Delivered as | Colour space | Needed |
| --- | --- | --- | --- |
| Albedo | glTF base colour texture, embedded in the `.glb` as now | sRGB | optional; a flat base colour is enough |
| Masks | `<material name>_masks.png` next to the `.glb` | linear (data) | optional |
| Face shadow map | `<material name>_faceshadow.png` next to the `.glb` | linear (data) | `anime_face` only |

Example: a material `anime_face_a` in `assets/characters/body/char_a.glb`
takes `assets/characters/body/anime_face_a_masks.png` and
`assets/characters/body/anime_face_a_faceshadow.png` when they exist. Both use
the same UV layout as the albedo. A missing file means "white", which is the
neutral value of every channel below.

In the Godot import dock, set every sidecar texture to **Compress: Lossless**,
leave **Normal Map** off, keep **Mipmaps** on and turn **Fix Alpha Border**
off: the masks texture carries data in RGB where alpha is 0, and that option
overwrites it. They are data: do not mark them as colour
textures anywhere in Blender either (Non-Color).

### 2.1 Masks texture (RGBA, 8 bit)

| Channel | Name | 1 (white) | 0 (black) | Paint it for |
| --- | --- | --- | --- | --- |
| R | Shade mask | lights normally | always in shade | Under the chin, inside the collar, under the hair fringe, between fingers, folds that must stay dark whatever the sun does |
| G | Highlight mask | full highlight | no highlight | Hair only: where the band may appear. Break it into strokes here to get the clumped anime highlight instead of a clean ring |
| B | Rim mask | full rim | no rim | Remove the rim from the face front, eyes and small accessories where it reads as noise |
| A | Tint mask | takes the appearance tint | keeps the painted colour | See §4 |

Intermediate values blend. Suggested size: the albedo's size, or half.

### 2.2 Face shadow map (greyscale, 8 bit)

The face is too important for its shading to follow raw normals, so the map
decides which pixels are lit for every direction of the sun around the head.

- One channel (R is read). Same UVs as the face albedo.
- **A pixel's value is the fraction of a half turn up to which it stays lit.**
  The sun starts straight ahead of the face (0) and moves round to straight
  behind the head (1). A pixel is lit while its value is greater than the
  sun's position. So: 1.0 stays lit until the sun is behind the head, 0.5
  goes dark when the sun is exactly side-on, 0.0 is never lit.
- **Paint it for light from the character's own left** (the viewer's right
  when looking at the face). For light from the character's right the shader
  samples the map mirrored in U.
- Because of the mirror, **the face UVs must be symmetric about U = 0.5**:
  the face's centre line on U = 0.5, left and right halves mirror images.
- Only the sun's direction around the head is used; its height is ignored. The
  familiar shapes go here: the triangle of light on the far cheek, the nose
  shadow that flips side, the soft jaw line.
- Gradients must be smooth. A hard step in the map is a shape that pops in at
  one sun angle. 8-bit banding shows as a stepping edge when the sun moves
  slowly; if it is visible, deliver 16-bit PNG.
- 512 x 512 is enough for the benchmark.

The masks texture still applies on the face: R forces shade (eye sockets
under a fringe), B is usually black on the face.

A common way to build the map: paint six to nine black-and-white shadow
shapes for evenly spaced sun angles, then blend them into one gradient with a
distance-field merge. Any method that gives smooth, monotonic gradients works.

Until the engine drives the head axes from the `Head` bone (§5), "ahead" is
the body's facing direction, so the map is correct for a head that looks
where the body faces.

### 2.3 Lines texture (greyscale, 8 bit, optional)

Inner lines the hull cannot draw: seams, folds, the line of the jaw, the
nose. File `<material>_lines.png`, same UVs as the albedo.

- One channel (R is read). **White is line, black is no line**; grey is a
  soft edge. A missing file means no lines.
- A line takes the material's `line_color` (default `#293344`) and ignores
  light, shade, rim and highlight, like the outline.
- Painted lines are in the texture, so unlike the outline they grow and
  shrink with the camera. Paint them about as wide as the outline looks at
  the duel camera.

## 3. Parameters

All numbers live on the four `.tres` files in `shaders/materials/`; the
`.gdshader` defaults are the fallback. Tune the `.tres` in the editor and
commit it. Changing one changes every character.

| Group | Uniform | Default | Meaning |
| --- | --- | --- | --- |
| surface | `albedo` | white | Base colour; set per material from the glTF colour |
| surface | `albedo_texture` | white | Set from the glTF base colour texture |
| surface | `tint` | white | Appearance tint (§4); set by code |
| lines | `lines_texture` | none | Painted inner lines (§2.3); set from the sidecar file |
| lines | `line_color` | `#293344` | Colour of the painted lines |
| surface | `masks_texture` | white | §2.1; set from the sidecar file |
| ramp | `lit_threshold` | 0.05 | n·l where shade turns to lit. 0 is the geometric terminator; raise it for more shade |
| ramp | `ramp_softness` | 0.015 | Half-width of the edge between the two steps; 0 is a hard line |
| ramp | `shade_color` | per kind | The colour the base is multiplied by in shade |
| ramp | `shadow_strength` | 1 | How much cast sun shadows push the surface into shade |
| shadow casting | `shadow_push` | 0 | Metres the surface is moved away from the sun while the sun's shadow map is drawn (§3.1) |
| face | `use_face_shadow_map` | off | On in `anime_face.tres` |
| face | `face_shadow_texture` | white | §2.2; set from the sidecar file |
| face | `face_softness` | 0.01 | Softness of the map's edge |
| highlight | `use_hair_highlight` | off | On in `anime_hair.tres` |
| highlight | `highlight_color` | warm white | Band colour, added on top of the hair colour |
| highlight | `highlight_strength` | 0.6 | Band brightness |
| highlight | `highlight_height` | 0.45 | Where the band sits: 1 is the crown, 0 the widest point of the head |
| highlight | `highlight_width` | 0.05 | Half-thickness of the band |
| highlight | `highlight_softness` | 0.01 | Softness of the band's edges |
| highlight | `highlight_follow` | 0.3 | How far the band slides as the camera and sun move; 0 pins it |
| rim | `rim_color` | warm white | Rim colour |
| rim | `rim_strength` | per kind | Rim brightness; 0 disables |
| rim | `rim_width` | 0.2 | Rim band width |
| rim | `rim_softness` | 0.04 | Softness of the rim's inner edge |

What the four resources override today (first-pass values, yours to tune):

| Resource | `shade_color` | Other overrides |
| --- | --- | --- |
| `anime_skin.tres` | `(0.86, 0.60, 0.58)` warm | `rim_strength` 0.2 |
| `anime_face.tres` | `(0.86, 0.60, 0.58)` warm | face map on, `rim_strength` 0 |
| `anime_hair.tres` | `(0.55, 0.56, 0.78)` cool | hair highlight on, `rim_strength` 0.3, `shadow_push` 0.1 |
| `anime_cloth.tres` | `(0.58, 0.62, 0.84)` cool | `lit_threshold` 0.1, `rim_strength` 0.25 |

Notes on behaviour:

- The lit step equals a Lambert surface facing the sun, so the scene light
  energies used with the toon material still read right. Ambient light is
  added by the environment as usual, which is why shade never goes black.
- The rim and the hair band appear only where the surface is lit.
- The face receives cast shadows like every other surface, so a building or
  an awning shades it. The hair is the exception, handled by §3.1.
- Each resource carries its own outline as its next pass (§3.2).

### 3.1 Hair shadow on the face (`shadow_push`)

A fringe just in front of the forehead throws a long streak across the lit
cheek at three-quarter sun angles (gpt-astra's review of character A, PR
#221). `shadow_push` removes it without a second light: while the sun's
shadow map is drawn, the hair is moved away from the sun by that many
metres. A shadow cast along the sun's direction lands in the same place on
anything farther away than the push, so the ground, and the collar and
shoulders if they are farther than the push, keep the hair's shadow; only
surfaces closer than the push — the head — lose it. Nothing else changes:
the face map, the face's other shadows and every other caster stay active,
and there is no extra shadow pass.

- `anime_hair.tres` sets 0.1 m. On character A, lit from the front quarter,
  that clears the fringe's shadow from the face and keeps the hair's shadow
  on the shoulder; 0.25 m also cleared the face but took the shadow off the
  collar and shoulder. Lower it until
  the streak returns, then add a little; a smaller push keeps more of the
  hair's shadow on the neck and shoulders.
- It applies to the sun only (directional lights). Omni and spot lights are
  not pushed.
- The outline pass no longer casts shadows at all; it used to cast the
  hull's back faces, which would bring the streak back.

### 3.2 Outline (`materials/outline_*.tres`)

Each of the four materials has its own outline resource, so a surface kind
has its own line colour and weight. The line is measured in pixels: it keeps
its weight as the camera moves between the duel and the overworld.

| Parameter | Default | What it does |
| --- | --- | --- |
| `outline_color` | `#293344` | Line colour |
| `width_px` | 2.0 | Weight in pixels of a 1080-pixel-high picture |
| `min_width` | 0.004 m | Thinnest the line gets in metres: in a close-up it grows with the character |
| `max_width` | 0.03 m | Fattest the line gets in metres: far away it thins |
| `depth_push` | 0 m | Hides lines inside the shape and keeps the silhouette |

| Resource | Colour | Other overrides |
| --- | --- | --- |
| `outline_skin.tres` | `(0.36, 0.19, 0.17)` warm dark brown | none |
| `outline_face.tres` | `(0.36, 0.19, 0.17)` warm dark brown | `width_px` 1.5 |
| `outline_hair.tres` | `#293344` | `width_px` 1.5, `depth_push` 0.01 |
| `outline_cloth.tres` | `(0.13, 0.15, 0.24)` dark navy | none |

If the hull still draws heavy lines between hair clumps in a portrait, raise
`depth_push` on `outline_hair.tres` a little at a time; too much also eats
the silhouette where hair overlaps the face.

## 4. Appearance tints

Skin tone, hair colour and accent colour (systems.md §3.1,
`CharacterAppearance`) reach the shader as `tint`, multiplied into the albedo
**where the masks texture's alpha is 1**:

`colour = albedo × albedo_texture × mix(white, tint, masks.A)`

- With no masks texture the whole material is tinted. That suits skin and
  hair: paint them in a neutral light grey (or leave the base colour white)
  and let the tint give the colour.
- For clothing, paint alpha 1 on the trim that takes the accent colour and
  alpha 0 on everything that keeps its painted colour.
- `tint` is white until `CharacterAppearance` exists (#122); until then the
  glTF base colour is what shows.
- Tints are per character. Every character built from the same model shares
  its textures and its shader, and gets its own copy of the material
  parameters the first time code tints it (`AnimeMaterials.SetTint`), so two
  characters from one model can wear different colours.
- One tint per material. Separate colours inside one material (iris and brows
  on the face) are not supported yet.

## 5. What the engine sets

`AnimeMaterials` sets `albedo`, `albedo_texture`, `masks_texture`,
`face_shadow_texture` and `lines_texture` on each derived copy, shared by every character built
from that model, and `tint` on a per-character copy (§4). Two instance uniforms,
`head_forward` and `head_right` (world space), let the face map and the hair
band follow the head; left at zero the shader uses the mesh's own −Z and +X,
which is the body's facing in the rig contract. Driving them from the `Head`
bone each frame is not done yet.

## 6. Where to look

- `tests/scenes/AnimeShaderPreview.tscn`: four spheres, one per kind, under
  one sun. `-- --sun-yaw <degrees>` turns the sun, `-- --capture <file>`
  saves a PNG. The face sphere uses a stand-in map (a plain ramp across U).
- `tests/scenes/LookDev.tscn`: the two duelists wear these materials on the
  present greybox body (`toon_skin` as skin, every other `toon_*` surface as
  cloth, the duel disk included), and a third camera, `CharacterCamera`,
  frames one of them. `-- --toon` keeps the toon material for comparison.
  The greybox body has no face or hair surface and no sidecar textures, so it
  shows the ramp, the shade colours and the rim only.
- Evidence: `docs/requests/evidence/anime-shader105/`.
