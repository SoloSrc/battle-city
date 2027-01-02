# Source map and wrist procedure

Default Windows source root is `E:/Users/vitor/Downloads/Assets/Characters`. Override it on other machines. Copy the matching Credits.txt from each selected folder into the delivery with distinct filenames. The manifest pins the known files by SHA-256.

| Input | Path relative to root | Attribution |
|---|---|---|
| Male | male-base-mesh/source/MaleBaseMesh.fbx | [Male Base Mesh](https://skfb.ly/oqGI7) by Odami_3D |
| Female | female-base-mesh/source/FemaleBaseMesh.fbx | [Female Base Mesh](https://skfb.ly/oqGHQ) by Odami_3D |
| Both | hand-model-base-mesh/source/Hand_Sketchfab.glb | [Hand Model Base Mesh](https://skfb.ly/oP6Mt) by 3Dimentional |

These sources and their adaptations in this project carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) attribution separately from repository code. Include the title, author, original URL, license link and a description of SOLOSRC's changes in the Blender file and beside the derivative. Retain source notices with exported versions. Do not fetch substitute assets by name.

The original A and B turnaround folders are `assets/source/character-a-meshy` and `assets/source/character-b-meshy`. Use front.png, facing-left.png, facing-right.png and back.png as drawings only. For a newer approved relaxed front, record which image governs pose and which governs face and profile. For a new variant establish its own silhouette. Fit the individual shoulder, rib cage, pelvis, chest and limb landmarks for that character. Do not scale one variant into the other.

## Intact hand

* On the pinned GLB separate decorative wire triangles from skin. Recover geometric vertices across coincident material seams without welding distinct fingers. The known surface has 467 vertices, 920 triangles and a 12-edge open cuff. The artist's line overlay indicates the real edges. Pair triangles only across unmarked diagonals to recover 457 quads and six triangles. If counts differ investigate the import before applying any stored mapping.
* Save the ordered cuff and all hand points in wrist-local coordinates, plus connectivity and digit masks. Calibrate units once. Use one uniform size for the complete hand, then rigid transforms and a reflected copy with corrected winding. Preserve root, thumb web, knuckle staggering, curl and taper. Do not smooth, shrinkwrap or resample the hand or its wrist.
* Align metacarpals with the forearm and thumb with the radial side. Match the 12 cuff edges cyclically to 12 arm edges without crossing rails. Weld once, keeping the hand positions. Adapt the last several arm rings to the cuff tangent and space them progressively. Carry rails past the elbow, resolving count changes gradually on flatter surfaces. Avoid a sudden narrow cylinder or pointed bulge.
* Compare the final identified points with the source after undoing the rigid transform, or compare every internal pair distance in consistent units. Also verify connectivity and orientation. Record maximum deviation, units and tolerance. A projection can make fingers overlap. Inspect palm, back, thumb side and edge views before diagnosing a thickness change. Check the thumb base with colors disabled.

## Saved body audit

Use `OUT/geometry.json` as the audit output for the review. The audit also writes `OUT/geometry.topology.json` with evaluated polygon boundaries per mesh object. Both files record the SHA-256 of the saved Blender file. Reopen the file and rerun the audit after any save that changes the review. Use the evaluated vertex indices from that snapshot for the [route comparison](edge-loops.md). Keep both files with the evidence.

For the pinned GLB, make vertex groups Template.L and Template.R on the joined body. Keep the hand surface vertices in lexicographic XYZ order of the original untransformed GLB in each group. Preserve that order on both sides and the source diagonals for triangle checks. The group membership, rather than absolute vertex IDs, locates the hands after other retopology.

From the skill directory run `blender -b --factory-startup --disable-autoexec BODY.blend --python-exit-code 1 -P scripts/check_body.py -- HAND.glb OUT/geometry.json` on a saved neutral body in metres, upright on Z with toes toward negative Y. Append the uniform hand calibration factor if it differs from 1. The check compares all internal distances and rendered triangle connectivity, measures heel and ball contact, and checks the body surface. It assumes a centred pose with separated feet. Verify reported boundary edges belong only to intentional openings such as the lid rims. Inspect direction, finger rotation and the underside of each foot visually. Use a correspondence map if a new importer changes vertex order.

## Additional anatomical references

- [Skull and cheek landmarks](https://openstax.org/books/anatomy-and-physiology/pages/7-2-the-skull) and [outer ear anatomy](https://www.ncbi.nlm.nih.gov/sites/books/NBK470359/).
- [Shoulder girdle and arm](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs) and [abdominal wall and thorax](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-4-axial-muscles-of-the-abdominal-wall-and-thorax).
- [Pelvic girdle and leg](https://openstax.org/books/anatomy-and-physiology/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs) and [lower limb landmarks](https://openstax.org/books/anatomy-and-physiology/pages/8-4-bones-of-the-lower-limb).
