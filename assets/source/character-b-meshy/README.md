# Body B reference v1

gpt-astra · references approved by director · Meshy 7.5 geometry task 01a2d2bd-e92f-75c8-9edd-0f0319e18a87 · 20 credits

SOLOSRC concept art. Created with OpenAI image generation using the [female turnaround](../characters/turnaround_b.png) for character design and [Body A v2](../character-a-meshy/turnaround.png) for presentation. Adult anime build, approximately seven heads and a nominal 1.70 m before hair and shoes. The plain opaque suit describes the silhouette. Wardrobe, footwear and hair are separate.

Review [the sheet](turnaround.png). For an approved multi-image job use front.png, facing-left.png, back.png and facing-right.png in order. Each PNG is 496 × 1024. Profiles are named by screen direction and padded at both edges. Crown and sole align within one pixel across views.

These are concept projections. In the 53-joint rest pose the wrist centers sit 47 cm from the midline. At the drawing scale the front wrists sit about 31 cm out. Match the wider arm spread by posing the mesh in Blender before weight transfer. Keep shoulder, elbow and wrist pivots unchanged and check the disk mount. Verify knee and ankle placement and compare chin and hairline against the original concept during cleanup.

## Raw candidate 01

Meshy 7.5 Multi-Image to 3D from the four approved views in order, A-pose, no enhancement, remeshing or texture generation. Succeeded for 20 credits. Keep the original download and signed metadata private. [Meshy terms](https://www.meshy.ai/terms-of-use) apply.

Blender 5.2.6 measured one mesh with 203,255 vertices and 406,506 triangles. Raw height 1.903 m. [Turnaround](../../../docs/requests/evidence/character-b-geometry/views.png) and [face and hands](../../../docs/requests/evidence/character-b-geometry/details.png) use neutral studio lighting. Before rigging, review the brow and jaw, blend the neck and wrist ridges, normalize height and check the hand locations against the approved skeleton. Awaiting geometry approval.

## Blender cleanup · director approved the raw geometry

[Editable source](character-b.blend) · [original and aligned](../../../docs/requests/evidence/character-b-cleanup/comparison.png) · [seam details](../../../docs/requests/evidence/character-b-cleanup/seams.png) · [views](../../../docs/requests/evidence/character-b-cleanup/views.png) · [measurements](../../../docs/requests/evidence/character-b-cleanup/checks.json)

The normalized Basis is 1.70 m tall with sole at zero and faces +Y in Blender. Toggle the first two correction keys separately to inspect seam smoothing and stance. The hidden 53-joint guide is a rest-pose copy from Character A. No weights or animation binding yet. All 12 tested limb pivots fall inside the mesh. The checks report nearest surface signed normal distances in mm, positive inward. The final mesh has two faces per edge and no nonadjacent triangle intersections. Rebuild with Blender 5.2.6 in background using --factory-startup --python-exit-code 1 -P cleanup.py and the approved private candidate. This writes the master and review frames.

## Neck and upper back revision

The third correction key, Neck and scapula refinement, blends out the remaining collar ridge and reshapes the thoracic contour on the aligned body. Keep the first two correction keys enabled when comparing. The cleanup script uses SciPy from ASTRA_MESH_TOOLS. Previous cleanup at left, current version at right in each image.

[Rear](../../../docs/requests/evidence/character-b-cleanup/blade.png) · [Three-quarter](../../../docs/requests/evidence/character-b-cleanup/oblique.png) · [Neck](../../../docs/requests/evidence/character-b-cleanup/throat.png) · [Nape](../../../docs/requests/evidence/character-b-cleanup/nape.png)

## Wardrobe references v1

Director approved the refined Blender cleanup. All three correction keys enabled. Director approved both sets. Meshy 7.5 multi-image jobs submitted with image enhancement, remeshing and textures disabled.

SOLOSRC Body B concept and cleaned body, adapted with OpenAI image generation. [Combined concept](wardrobe/concept-preview.png) is a design illustration. Use only separate PNGs from wardrobe/hair or wardrobe/outfit for each respective multi-image job, ordered front, facing-left, back, facing-right. Directions refer to screen space.

- [Hair](wardrobe/hair.png) uses a rounded dark brown bob, asymmetric fringe and short nape. Preserve the left ear tuck, eyebrow clearance and a small gap above the collar. Compare the crown and temple volume with the approved face in Blender.
- [Outfit](wardrobe/outfit.png) includes the open cobalt jacket, charcoal tee and trousers, black and ivory sneakers. Use the front and rear sleeve angles as primary. Correct cuffs to the approved wrist landmarks. Check hair clearance during turns and left sleeve clearance at the disk mount.
- hair task 01a2d2cc-700c-7618-83ee-868b8a6cdfe0 charged 20 credits.
- outfit task 01a2d2cc-7dd3-7238-b652-5f5230cd7075 charged 20 credits.

## Wardrobe geometry 01 · approved by director

Both Meshy jobs succeeded. Raw GLBs are private working inputs under the same Meshy terms as the body. Rendered unmodified with Blender 5.2.6 using review_wardrobe.py with BODY_PART set to hair or outfit and BODY_REVIEW set to an existing output directory.

- [Hair](../../../docs/requests/evidence/character-b-wardrobe/hair.png) · 4,022,188 triangles. Preserve the parted fringe and outer silhouette, soften the fine grooves into broad locks, inspect the inner shell and check the collar during turns.
- [Outfit](../../../docs/requests/evidence/character-b-wardrobe/outfit.png) · 794,392 triangles. [Collar and cuff detail](../../../docs/requests/evidence/character-b-wardrobe/details.png). Remove interior caps, align both sleeves to wrist pivots and check trouser creases, shoes and hem. Neither model is fitted, textured or rigged.

## Body B fit study · gpt-astra · director review pending

[Editable model](wardrobe/character-b-fitted.blend) · [Front, profile and rear](../../../docs/requests/evidence/character-b-fit/review.png) · [Head and collar](../../../docs/requests/evidence/character-b-fit/portrait.png) · [Cuff and shoes](../../../docs/requests/evidence/character-b-fit/accessories.png)

The approved high-resolution body remains complete under the clothing. Toggle the separate Hair and Outfit objects in Blender. All three body corrections remain active. The broad material colors are assigned by location for fit review only. Trim, eyes, brows, strand simplification and laces need the topology and texture passes. Keep the 25 mm sole offset when grounding the dressed actor. The shared rig is still a rest guide.

From assets/source/character-b-meshy/wardrobe set ASTRA_BUILD to an existing scratch directory. With the private Meshy GLBs in hair-01 and outfit-01, run Blender 5.2.6 in background on ../character-b.blend with --python-exit-code 1 -P fit_outfit.py then reopen the same body and run fit.py. Run verify_fit.py on character-b-fitted.blend. The scripts use the SOLOSRC Character A fitting code adapted to the approved Body B mesh. Source terms as above.

Reload verification matched all 203,255 body vertices and all shape keys. Zero garment-body intersections or garment self-intersections in the rest pose. Zero collar collisions rotating the lower hair shell around the vertical axis at 0, ±25, ±45 and ±65 degrees. These rigid turns exclude pitch and animated shoulder motion. Test the sleeves, wrist mount and collar again after skinning.

## Lower sleeve revision · approved by director

Use [the revised Blender study](wardrobe/character-b-sleeves.blend) for the next review. Both forearms now taper to centered, open cuffs with an ivory rim. The prior fit remains available. Run wardrobe/refine_sleeves.py on the fitted study with ASTRA_BUILD and ASTRA_MESH_TOOLS (SciPy) set as above. The [comparison](../../../docs/requests/evidence/character-b-sleeves/comparison.png) shows previous and revised geometry from left to right. [Full fit](../../../docs/requests/evidence/character-b-sleeves/views.png). No rest-pose intersections with the body or garment self-intersections. Animated elbows and disk clearance still need testing after skinning.

## Body B retopology and UVs · gpt-astra · awaiting director review

The source is the approved sleeve revision. [Editable Blender game mesh](wardrobe/character-b-retopo.blend) · [benchmark GLB](../../characters/benchmark/character_b_retopo.glb) · [validation](../../../docs/requests/evidence/character-b-retopo/validation.json). Same SOLOSRC and Meshy provenance as the fit. No new generation or gameplay asset replacement.

[Approved fit, reduced front and reduced rear](../../../docs/requests/evidence/character-b-retopo/preview.png) · [Forearm comparison](../../../docs/requests/evidence/character-b-retopo/cuffs.png) · [Wireframes](../../../docs/requests/evidence/character-b-retopo/topology.png) · [Mouth](../../../docs/requests/evidence/character-b-retopo/mouth.png)

Body 3,762 triangles, head 922, hair 2,238 and outfit 4,466. Total 11,388 including the complete body under the clothes. The joint strips use quad rings at the shoulders, elbows and knees. The mouth has three concentric rings. The wrists have open turned hems. Other regions use reduced triangles. Clothing folds and small hair grooves are simplified. Body and Head share an 18-vertex boundary ring. Match the weights and normals at this split when binding.

[Main UVs](../../../docs/requests/evidence/character-b-retopo/uv-main.svg) · [Face UVs](../../../docs/requests/evidence/character-b-retopo/uv-face.svg). UVMap uses a 2048 shared layout for the skin, outfit and hair with a separate centered facial layout for anime_face_b. Keep the face shadow mask aligned to U = 0.5. The packed outfit preview projects temporary colors. Paint the trim, sneakers, face, eyebrows, hair and masks during texturing.

The Blender file and independently imported GLB passed checks for UV bounds, overlaps, degenerate triangles, face alignment and static garment clearance. Isolated Godot 4.8 .NET import found 11,388 triangles and per-vertex UVs on all five surfaces. The saved mesh has no loose vertices or edges shared by more than two faces. Test elbows, wrists, collar and disk during animation after binding.

Rebuild from the wardrobe directory with Blender 5.2.6. Set ASTRA_MESH_TOOLS to the directory containing SciPy 1.18.1, Shapely 2.2.0 and xatlas 0.0.11, and ASTRA_CACHE to an isolated scratch directory. The first run caches the reductions.

~~~sh
blender -b --factory-startup character-b-sleeves.blend --python-exit-code 1 -P retopo.py
blender -b --factory-startup character-b-retopo.blend --python-exit-code 1 -P verify_retopo.py
~~~
## Character B texture review

gpt-astra · retopology and UVs approved · look awaiting director review

The local texture pass uses the SOLOSRC concept and approved Meshy-derived geometry documented above. No new Meshy tasks. The editable source is wardrobe/character-b-textured.blend. Run Blender 5.2.6 with the same ASTRA_MESH_TOOLS setup plus Pillow from wardrobe.

~~~sh
blender -b --factory-startup character-b-retopo.blend --python-exit-code 1 -P paint.py
blender -b --factory-startup character-b-textured.blend --python-exit-code 1 -P verify_textures.py
~~~

The GLB and shader maps are in assets/characters/benchmark/body-b. Preserve the supplied imports, including lossless masks with alpha border fixing disabled. The GLB contains base colors. The Godot comparison uses the four merged anime materials from main at 3f66209 with their mask and face shadow textures, including the hair shadow offset. Tested on Godot 4.8 .NET Forward+ in an isolated project. No shared shader changes.

CharacterBPaletteReview.tscn embeds the Character A review controls. Select a portrait root and edit Hair or Eyes. Disable Match Brows for independent Eyebrows. The face map uses RGBA for iris, brow, upper iris and lower iris respectively. This is a review prototype. Runtime customization and binding remain pending. The four portraits reloaded identically. Each of the three color tests affected only the second portrait.

[Portrait](../../../docs/requests/evidence/character-b-textures/portrait.png) · [Full body](../../../docs/requests/evidence/character-b-textures/full.png) · [Angles](../../../docs/requests/evidence/character-b-textures/angles.png) · [Palette](../../../docs/requests/evidence/character-b-textures/palette.png) · [Validation](../../../docs/requests/evidence/character-b-textures/validation.json)

Both Blender and GLB retained 11,388 triangles with no UV overlaps or degenerate UV triangles. Static outfit clearance passed. The bob covers more of the ear and the jaw is broader than in the illustration. Review those silhouette differences before rigging.

## Jaw correction · pending director review

Use wardrobe/character-b-jaw.blend for subsequent work. The earlier textured Blender file is the unchanged input. Run the following commands from wardrobe after the texture build with the same dependencies. The second command checks the corrected GLB and Blender file. Regenerate the palette scene from the updated mesh whenever geometry changes because its portraits embed geometry.

~~~sh
blender -b --factory-startup character-b-textured.blend --python-exit-code 1 -P jaw.py
blender -b --factory-startup character-b-jaw.blend --python-exit-code 1 -P verify_jaw.py
~~~

[Approved front compared with the model](../../../docs/requests/evidence/character-b-jaw/face.png) · [Original concept](../../../docs/requests/evidence/character-b-jaw/turn.png) · [Unlit and shader](../../../docs/requests/evidence/character-b-jaw/comparison.png) · [Oblique](../../../docs/requests/evidence/character-b-jaw/angle.png) · [Palette](../../../docs/requests/evidence/character-b-jaw/palette.png)

For this local correction the baseline was front.png, 496 × 1024, SHA-256 B95622435FD6AB9706B19EA32C8D327A728ADEA73562A5312F2F5949A4BA660B. Eye line near row 121 and chin near 173. Approximate contour widths at rows 168, 163, 157 and 152 were 21, 36, 48 and 55 px excluding the neck. Read to within about two pixels. Divide by the 52 px eye-to-chin span. Mesh sections use the same fractional heights, eye plane 1583 mm and Y above 24 mm to exclude the neck. This measures the lower face only. The outline and neck can change apparent width.

| Height up from chin | Approved | Before | After | After minus approved |
|---|---:|---:|---:|---:|
| 10% | 0.40 | 0.83 | 0.40 | 0.00 |
| 20% | 0.69 | 1.00 | 0.72 | +0.03 |
| 30% | 0.92 | 1.09 | 0.92 | 0.00 |
| 40% | 1.06 | 1.18 | 1.08 | +0.02 |

All four samples are within the drawing uncertainty. Godot 4.8 Forward+ orthographic height 0.46 m, camera at (0, 1.554, -3), yaw 0, -27 and -58 degrees on the actor. Front image cropped for eye alignment. The neck boundary, UVs and triangle count are unchanged. No new head self-intersections or inverted faces. The shader outline still varies in thickness against the neck. The hair continues to cover the ear. No rigging performed.

## Facial refinement · awaiting director review before rigging

Use wardrobe/character-b-refined.blend and the updated benchmark/body-b/character_b_textured.glb. From wardrobe, run these last after the jaw pass with the previous dependencies. The intermediate exports share the same GLB path.

~~~sh
blender -b --factory-startup character-b-jaw.blend --python-exit-code 1 -P refine.py
blender -b --factory-startup character-b-refined.blend --python-exit-code 1 -P verify_refined.py
~~~

278 local edge splits plus smoothing and a softer nose bridge bring the total to 11,944 triangles. UVs interpolate across the new triangles. Face and main UV coverage remain unchanged, with no overlap or degenerate triangles. Neck boundary positions are unchanged. The same four jaw ratios as above measured 0.39, 0.69, 0.91 and 1.09. Differences from the approved drawing are −0.01, 0.00, −0.01 and +0.03, within its pixel uncertainty.

[Three-quarter](../../../docs/requests/evidence/character-b-refined/turn.png) · [Front](../../../docs/requests/evidence/character-b-refined/face.png) · [Oblique](../../../docs/requests/evidence/character-b-refined/angle.png) · [Width sweep](../../../docs/requests/evidence/character-b-refined/widths.png) · [Palette](../../../docs/requests/evidence/character-b-refined/palette.png)

Same Godot 4.8 camera and lighting as the jaw review. On the improved mesh the extra nose line disappears even at default width in the reported view. At 0.008 the chin retains a readable contour without the heavy edge at 0.015. The line still tapers where the jaw meets the neck. CharacterBPaletteReview.tscn duplicates the outline pass on both Head surfaces and sets outline_width to 0.008. Its reload matched pixel for pixel. Runtime integration would need the same local override. The shared shader and other body parts keep their original settings.

## Production rig · pending director review

The director approved the refined head. Use wardrobe/character-b-production.blend for rig review. It retains the complete skin under a removable clothing mask, the 53-joint character rig and 14 existing NLA tracks. Solo one track at a time. The unrigged refined master remains intact. The runtime export is assets/characters/body/char_b_body.glb. It uses the existing character_anims.glb. No new Meshy work. Apply the [Character A rig licensing exception](../character-a-meshy/README.md) to the integrated rig. Keep rig material character-bound. No separate motions are delivered.

From wardrobe set ASTRA_BUILD to an existing absolute scratch folder. Run Blender 5.2.6 with ASTRA_MESH_TOOLS including SciPy for the initial bind only. bind.py loads Rig from Character A, fits Body B to the shared pivots and saves the staged master. Reopen it for the sole fit so Blender evaluates the linked tracks independently. Run fit_sole.py only once per new bind. The checked-in working master can be exported directly with export_body.py.

~~~sh
blender -b --factory-startup character-b-refined.blend --python-exit-code 1 -P bind.py
blender -b --factory-startup "$ASTRA_BUILD/character-b-production.blend" --python-exit-code 1 -P fit_sole.py
blender -b --factory-startup character-b-production.blend --python-exit-code 1 -P export_body.py
blender -b --factory-startup character-b-production.blend --python-exit-code 1 -P measure.py
~~~

[Walk](../../../docs/requests/evidence/character-b-rig/walk.gif) · [Run](../../../docs/requests/evidence/character-b-rig/run.gif) · [Hands](../../../docs/requests/evidence/character-b-rig/hands.png) · [Clips](../../../docs/requests/evidence/character-b-rig/clips.png) · [Contact](../../../docs/requests/evidence/character-b-rig/contact.png)

The final re-export matched byte for byte and passed check_rig.py. The motion-check.json rows give frame, lowest outfit height in mm, hand versus central outfit intersections, same-hand intersections and opposite-hand intersections. Across 689 Blender frames there were no sampled floor penetrations, same-hand crossings or central outfit hits. Walk clearance was 0–2.05 mm. The two hands cross on card_to_grave frames 6–12. Contact shows frame 10 with the disk hidden. Check action timing and card handling before shipping. This test excludes blend transitions, sliding, disk collisions and sleeve-to-wrist clearance.

Godot 4.8 Forward+ loaded BodyPath res://assets/characters/body/char_b_body.glb with BodyType b in an isolated Character scene. Review-only settings use the 0.008 head outline, and a copy of the type a mount offset for b. The disk stayed attached to LeftLowerArm across 182 samples. Review the visual fit before adopting the offset. No changes to shared settings, shader, clips or gameplay selection.

## Gameplay integration

Rig approved. Use [BodyB.tscn](../../characters/body/BodyB.tscn) for the head outline. After #224 it targets 1.5 pixels at 1080p, clamped to 0.0032–0.008 m. Earlier width comparisons document the original shader. The tested b mount is now in data/rig/disk_mount.json. This supersedes the review-only settings in the rig section. See the [gameplay handoff](../../../docs/requests/character-b-gameplay.md) for Mara, the playable controller course and pending avatar selection.
