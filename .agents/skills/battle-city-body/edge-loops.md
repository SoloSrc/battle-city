# Edge-loop reference and validation

## Plan before editing

Use the director's visual map for the requested structure. Where none is supplied, search online for the region plus "retopology", "edge flow", "quad loops" and a relevant movement. Inspect the actual diagram or wireframe at readable scale. Use another angle to resolve occluded paths. A beauty render, muscle chart, text description or tutorial title alone cannot establish the route. Record source and view. Respect permissions when saving images.

Trace each functional strip on the reference first. Mark start and end landmarks, direction, neighboring strips, turns, poles (vertices where the usual four-edge pattern changes), closures and intended terminations. Identify which edges cross a bend and which follow a crease. Use anatomical plates to locate the underlying structures. Adapt density to the model and respect locked hand geometry. Explain differences in route or spacing.

## Validate on the saved mesh

1. Place the actual reference beside a matched wireframe from the reopened Blender mesh. Match camera direction, pose and landmarks. Inspect both sides, including inside bends and the back of joints. Label unavailable views honestly.
2. Trace the same routes by selecting connected edges or face strips on the mesh before applying diagnostic colors. For an edge loop follow successive edges through the intended vertices. For a quad strip cross each face through its opposite edge. Verify each pair shares that edge, check both rails, and confirm the expected closure or endpoint. Inspect transitions at poles explicitly. A diagonal jump across a vertex, an unexplained turn or an early stop fails the comparison.
3. Compare direction, spacing, number of supporting rows, changes in density and pole placement against the diagram. Check the uncolored surface with cavity shading on and off. Inspect neutral, intermediate and extreme movement, watching for a ridge, dent, stretching or volume loss on either side of the joint. Record which motions were actually tested.
4. If the route differs, correct the mesh connections and repeat. If only spacing differs, redistribute vertices and recheck both rails. Verify neighboring anatomy, silhouette and deformation after either change. Record outstanding differences even when all automated checks pass.

## Director's head example

Use the supplied front and profile Head Topology diagram as the routing guide when available. Locate an equivalent diagram if the original is unavailable. The previous model is a comparison subject, never its own target.

- Blue follows the facial contour under the chin, up in front of each ear through the temples and across the crown. Verify a continuous return to the start across both halves.
- Turquoise follows the underside of the jaw in parallel and turns up beneath each ear. Check the separation from the throat and the spacing below the lobe.
- Red descends diagonally from behind each ear toward the front of the neck at the clavicle. Check its slope in profile and convergence in front.

Trace the chin, mandibular angle, ear attachment and throat independently in clay. A colored band cannot establish that the jaw separates from the neck. Inspect the open mouth as well as the closed mouth.

## Review record

For each row in review.tsv record the anatomical figure in source, the approved drawing in character_reference and the loop diagram in loop_reference. Write anatomy_check for landmark and motion correspondence, loop_check for the expected versus observed path and landmark_check for the measured differences and decision. Identify missing views or untested motion in limitation. Record finding and decision as before.

Provide paths relative to the review directory for evidence (surface or motion), loop_evidence (matched topology comparison) and landmark_evidence (annotated measurements). A combined sheet can serve multiple fields if it contains all checks. If a reference cannot be used or a landmark is hidden, document the gap, use an honest partial comparison and keep its status unresolved. Continue independent regions. Never substitute fabricated measurements or a model render for a missing reference.
