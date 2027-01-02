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

## Ankle targets

Before fitting the lower leg, fill the six rows in `OUT/ankles.tsv`. Use aligned, level front and profile views of the same bare foot and lower leg, at one scale and in the same stance. Align the floor and use a shared vertical span to transfer scale between views. When shoes or a turn obscure the drawing, obtain a comparable bare-foot reference and record what it supplies. Preserve the character's proportions. Leave unresolved targets open.

Measure the horizontal heel-to-longest-toe span in profile. At 20%, 30% and 40% of that span above the floor mark a level guide across both views. Enter the full front width and profile depth at each guide divided by that span as decimal ratios in `width` and `depth`. Enter absolute uncertainty in those same units in `width_error` and `depth_error`. For example a 60 ± 2 px width for a 250 px foot gives 0.24 and 0.008. Cite the images and marked measurements in `source`. Derive uncertainty from the drawing resolution and contour thickness before comparing the candidate. Never widen it to pass a mismatch.

## Required detail views

Include the following paired reference and candidate details for **each side** in the regional evidence and final presentation. Use level orthographic views, neutral clay and visible wire. Keep shape visible without paint or smoothing effects.

- **Wrist.** Show the entire hand and at least the distal third of the forearm. Mark the wrist seam and both outline tangents through it. Include front, profile, palm, back and both edges of the hand. Check that each silhouette continues into the palm without a dogleg, hollow or lump. Inspect the unobstructed outline again with guides hidden. Refit the arm rings or rotate the hand as one unit if either contour breaks.
- **Ankle.** Show the heel through lower calf with all three horizontal guides. Mark the ankle bones individually, the indentations beside the Achilles tendon and the point where the instep begins. Compare the measured ratios from `geometry.json` with the pre-recorded targets. Inspect intervening contours for swelling.
- **Foot.** Keep a single visible floor line through front, rear and profile views. Show the underside with the actual floor faces highlighted and the rest in neutral shading. Mark transverse sections across the heel and ball. Look for two broad support patches per foot and clearance at the medial arch. Inspect the toe box from above. Rebuild a rounded underside locally without flattening the arch or pressing the whole foot downward.

## Saved body audit

Use `OUT/geometry.json` as the audit output for the review. The audit also writes `OUT/geometry.topology.json` with evaluated polygon boundaries per mesh object. Both files record the SHA-256 of the saved Blender file. Reopen the file and rerun the audit after any save that changes the review. Use the evaluated vertex indices from that snapshot for the [route comparison](edge-loops.md). Keep both files with the evidence.

For the pinned GLB, make vertex groups Template.L and Template.R on the joined body. Keep the hand surface vertices in lexicographic XYZ order of the original untransformed GLB in each group. Preserve that order on both sides and the source diagonals for triangle checks. The group membership, rather than absolute vertex IDs, locates the hands after other retopology.

From the skill directory run `blender -b --factory-startup --disable-autoexec BODY.blend --python-exit-code 1 -P scripts/check_body.py -- HAND.glb OUT/geometry.json` on a saved neutral body in metres, upright on Z with toes toward negative Y. Append the uniform hand calibration factor if it differs from 1. The check compares all internal distances and rendered triangle connectivity and checks the body surface. It assumes a centred pose with separated feet. Verify reported boundary edges belong only to intentional openings such as the lid rims. Inspect direction, finger rotation and the underside of each foot visually. Use a correspondence map if a new importer changes vertex order.

These numerical limits are conservative project checks for the neutral pose. The artist must still reject a visible defect inside the limits.

- The wrist check follows 12 rails from the pinned palm across the cuff through two complete arm-side quad bands. It flags turns over 25° on a rail or 15° on the centerline, and a diameter more than 10% outside both neighboring diameters. In `turns_deg` each row ends with the centerline turn. Inspect the next rings toward the elbow too.
- The sole check uses faces with every vertex between −0.01 and 0.1 mm from the floor. It rejects penetration below that tolerance. Measured from the toes toward the heel, face centers at 12–44% of foot length count toward the ball and the last 25% toward the heel. Only the largest edge-connected patch in each zone counts. Each patch must span at least half its local width, extend at least 15% of that width to each side of the midpoint and cover at least 1.5% of local width times foot length. Use the reported vertex IDs to highlight the contact patches. Confirm the location, continuity and shape of both pads visually.
- The ankle check intersects the mesh edges with the three horizontal planes. The final `prepare.py --check` rejects a missing target or any width or depth outside the recorded uncertainty on either side. After any failure, correct the geometry and repeat the audit and visual review.

## Additional anatomical references

- [Skull and cheek landmarks](https://openstax.org/books/anatomy-and-physiology/pages/7-2-the-skull) and [outer ear anatomy](https://www.ncbi.nlm.nih.gov/sites/books/NBK470359/).
- [Shoulder girdle and arm](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs) and [abdominal wall and thorax](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-4-axial-muscles-of-the-abdominal-wall-and-thorax).
- [Pelvic girdle and leg](https://openstax.org/books/anatomy-and-physiology/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs) and [lower limb landmarks](https://openstax.org/books/anatomy-and-physiology/pages/8-4-bones-of-the-lower-limb).
