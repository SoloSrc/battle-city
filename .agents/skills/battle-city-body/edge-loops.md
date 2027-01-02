# Edge-loop reference and validation

## Plan before editing

Use the director's visual map for the requested structure. Where none is supplied, search online for the region plus "retopology", "edge flow", "quad loops" and a relevant movement. Inspect the actual diagram or wireframe at readable scale. Use another angle to resolve occluded paths. A beauty render, muscle chart, text description or tutorial title alone cannot establish the route. Record source and view. Respect permissions when saving images.

Use a crop that resolves individual edges where they turn. A whole-body map can locate a feature. If you cannot follow both rails through the turn, find a closer breakdown or another angle. Apply the same test to the anatomical illustration. A label on a nearby muscle cannot locate a joint crease, ear attachment or bony prominence.

Trace each functional strip on the reference first. Mark start and end landmarks, direction, neighboring strips, turns, poles (vertices where the usual four-edge pattern changes), closures and intended terminations. Identify which edges cross a bend and which follow a crease. Use anatomical plates to locate the underlying structures. Preserve these relationships when changing density. Respect locked hand geometry.

Keep the prefilled feature names in `routes.tsv`. Add rows for distinct rails, sides and views. Fill in `part`, `feature`, `view`, `reference_crop` and `expected` before construction. Use short, ordered landmark and action labels separated by `>`. Include the distinguishing turn or junction between the endpoints. For a closed route use the very same start label again at the end. Add rows when adjacent strips take different paths. Preserve this plan through revisions. If a better view changes the interpretation, cite it and explain the change in `loop_check`. Never rewrite the target to fit the mesh.

The facial contour and crown, lid margin, lip surround and iris boundary require complete closed traces. Use extra views to expose the far side. A profile alone cannot demonstrate closure. Neighboring paths may share a segment. Give each distinct feature in a region its own trace. Reversing an entire rail or starting elsewhere on the same loop still counts as the same path.

## Posterior pelvis

Use the director's [colored body map](https://i.pinimg.com/originals/20/5e/69/205e69b11082e6da8a4ee98a132c2699.png) in rear view. Follow the lower red band on each side, then inspect how neighboring rows nest inside it and converge toward the cleft. Check the return into the thigh from below and in rear three-quarter view. The small rear crop alone cannot establish hidden endpoints or exact pole valences.

| Trace | Ordered events in the visible rear segment |
| --- | --- |
| Reference | outer hip > descend around lateral volume > turn under gluteal fold > approach cleft |
| Failing candidate | outer hip > cross back nearly horizontally > meet center seam |

The candidate misses the underfold turn even if every edge connects and the side depth matches. Show the first divergence on the pair. Preserve the patch border, lay in the fold and adjacent arcs, redirect the incoming pelvis rows and reconnect the thigh. Inspect both sides again. Simply bending a row cannot introduce a missing junction.

## Validate on the saved mesh

1. Match camera direction, pose, landmarks, framing and scale. Prepare a readable reference crop and a separate crop of the reopened mesh. Inspect both sides, including inside bends and the back of joints. Show the same route on each, with unmarked wire available underneath. A candidate-only sheet or a link to a general diagram cannot serve as the pair.
2. Trace the same routes by selecting connected edges or face strips on the mesh before applying diagnostic colors. For an edge loop follow successive edges through the intended vertices. For a quad strip cross each face through its opposite edge. Verify each pair shares that edge, check both rails, and confirm the expected closure or endpoint. Inspect transitions at poles explicitly. A diagonal jump across a vertex, an unexplained turn or an early stop fails the comparison.
3. Compare direction, spacing, number of supporting rows, changes in density and pole placement against the diagram. Check the uncolored surface with cavity shading on and off. Inspect neutral, intermediate and extreme movement, watching for a ridge, dent, stretching or volume loss on either side of the joint. Record which motions were actually tested.
4. Independently follow the mesh from the corresponding start. Record `observed` using the same labels for events that actually occur. Write the real turn or termination where it diverges. Do not jump to a neighboring row to complete the expected path. Record the evaluated mesh object name in `object` and the ordered, space-separated vertex IDs of one continuous rail in `trace`. For a closed loop repeat its first ID at the end. For a strip check both rails and record the second on another row. Split an intentional corner between different loops into separate traces. Identify side and angle in `view`.
5. If the route differs, correct the mesh connections and repeat. If only spacing differs, redistribute vertices and recheck both rails. Verify neighboring anatomy, silhouette and deformation after either change. Record the first divergence and remedy even when all automated checks pass.

## Head and neck

Start with the director's map or a readable equivalent showing the face, ear, cranium and neck together. Inspect front, both profiles, both three-quarter views and rear. Pair each with the corresponding reference view where available. Inspect the uninterrupted head wire at full size with eyes and strips hidden, then restore them. Independently trace these paths before filling the intervening surface.

| Region | What the wire must demonstrate |
| --- | --- |
| Orbit and forehead | Lid rings turn at both canthi. Outer support rows turn into the brow, temple, nasal root and cheek as shown. Identify where the flow changes. Reject a small eye insert that funnels into a rectangular forehead grid. |
| Nose, muzzle and cheek | Follow the alar turn, the mouth surround through the commissures, and the adjacent cheek rows toward the lateral orbit and ear. Reject horizontal rows cutting through a required surround or a fan collapsing into the corner. |
| Jaw and throat | Trace both the contour and the separate under-jaw return through the angle. A path assembled by turning across an ordinary quad corner at the chin or temple does not establish a loop. |
| Ear and skull | Follow the root surround into the temple, jaw and mastoid area. Check spacing above and below the lobe and over the occiput. Reject a dense circular insert fed by a narrow bundle of stretched rows. |
| Cranium and neck | Trace the crown return, nape and diagonal descent toward the clavicle. Inspect how density changes behind the ear. Horizontal skull tiers and a stack of neck rings cannot replace a required diagonal. |

Use the supplied front and profile Head Topology diagram as the routing guide when available. Locate an equivalent diagram if the original is unavailable. The previous model is a comparison subject, never its own target.

- Blue follows the facial contour under the chin, up in front of each ear through the temples and across the crown. Verify a continuous return to the start across both halves.
- Turquoise follows the underside of the jaw in parallel and turns up beneath each ear. Check the separation from the throat and the spacing below the lobe.
- Red descends diagonally from behind each ear toward the front of the neck at the clavicle. Check its slope in profile and convergence in front.

Trace the chin, mandibular angle, ear attachment and throat independently in clay. A colored band cannot establish that the jaw separates from the neck. Inspect the open mouth as well as the closed mouth.

## Review record

For each row in review.tsv record the anatomical figure in source, the approved drawing in character_reference and the loop diagram in loop_reference. Write anatomy_check for landmark and motion correspondence, loop_check for the expected versus observed path and landmark_check for the measured differences and decision. Identify missing views or untested motion in limitation. Record finding and decision as before.

Use paths relative to OUT for `evidence` (surface or motion), `landmark_evidence` (annotated measurements), `mesh_crop` and `reference_crop`. Where copying a reference is restricted, use a permitted direct HTTPS image URL for the reference and verify the image loads. Keep source credits and respect redistribution rights.

Run `python scripts/prepare.py --pairs OUT` to build the side-by-side pages named in `loop_evidence`. Open the pages and inspect the pictures before assigning `status` in `review.tsv`. If an image is missing, unreadable or too small to trace, the comparison remains open. The checker compares the literal event labels in order, verifies the traced edges against evaluated polygons and rejects a jump to an adjacent row at a regular vertex. It checks the supplied Blender file against the audit hash. It cannot see the pictures, verify external images or confirm that the traced edges represent the named anatomy.

- `open` — evidence or a required view is missing. Identify the gap in `limitation`.
- `rework` — any reference route, silhouette, attachment or motion test fails. Identify the first failure in `finding` and the correction in `decision`. Rebuild and retest.
- `pass` — all planned paths correspond, including neighboring turns and pole placement, and the independent visual, landmark and movement checks hold for the requested scope.

The least resolved check governs the row. Keep earlier logs intact. For a legacy review, create the new files in a fresh OUT and retrace affected regions before assigning verdicts.
