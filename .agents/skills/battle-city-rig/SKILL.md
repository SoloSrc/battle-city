---
name: battle-city-rig
description: Fit or revise the local Blender skeleton, skin weights, joint volume corrections and movement tests for an approved Battle City body. Use after battle-city-body for Body A, Body B or another compatible cage, including finger curls, pinching or loss of volume during animation.
---

# Rig and inspect a Battle City body

Read the project instructions, TEAM and roadmap. Work only in the artist branch. Preserve the approved unrigged file, expression keys, source credits and authored anatomy. Use Blender in background mode with auto-execution disabled. No paid service, gameplay export or external publication is part of this pass.

## Rebuild from the approved binding

Use Blender 5.2 with bundled NumPy. From the worktree root set ASTRA_BUILD to a fresh absolute scratch directory. Set RIG_OUTPUT to a fresh output directory. STAGE below is the target body file, e.g. assets/source/body-b-study/body-b.blend. Run these commands with absolute paths or from the worktree root, using this skill's scripts directory for S.

1. For reproducible results use the frozen pre-collar profile below. To extract a new baseline from a pre-collar donor only, run `blender -b --factory-startup --disable-autoexec assets/source/body-a-study/skin-study/body-a-skinned.blend --python-exit-code 1 -P S/profile.py`. This extracts only the approved skeleton specification, vertex correspondence, influence table and driven shape deltas. Alternatively copy [the frozen profile](assets/profile.npz) to ASTRA_BUILD/profile.npz. It contains the approved Body A joint data, correspondence cage, weights and 92 corrections, including 30 digit channels. See [attribution](assets/sources.md). Keep this CC BY 4.0 data with the credited sources. Never read a playback pose as neutral.
2. Run `blender -b --factory-startup --disable-autoexec STAGE --python-exit-code 1 -P S/fit.py`. Run S/placement.py on the generated *-skeleton.blend from the repository root. Check placement.json and placement-audit.json. The test checks the 53 shared names against the GLB carrier, mirrors and 11 surface samples per non-root bone using five ray directions. Eye guides use the actual globe pivots because the sockets are open. Review the skeleton views after rendering. Confirm mirror symmetry, bend direction and globe centers. Refit any outliers using target landmarks. If the connectivity check fails, stop automatic transfer and use the manual procedure below. Do not reorder the approved mesh.
3. Run S/animate.py on the generated *-skinned.blend with the same Blender flags. Run S/collar.py once on the new *-deformation.blend in scratch. This updates the paired neutral and animated files together. Reopen *-deformation.blend separately for S/audit.py, S/fingers.py, S/views.py and S/movie.py. Run `python S/review.py` with Pillow and NumPy available. On systems without Windows Segoe UI Semibold, set RIG_FONT to an installed TrueType font path. Leave RIG_SHOTS unset for a complete render. Keep the three Blender stages, placement data, review HTML, sheets and audits together. Check generated labels, names and paths after each variant change.
4. Inspect the actual images. Improve the fit in the script or a reproducible variant patch and repeat from the unmodified source until the checks below pass. Give the director one combined review unless they request intermediate approval.

## Matching a new cage

fit.py uses the approved control cage in vertex order, including the expected expression names and separate Globe and Glint objects. It fits pivots from local displacement, copies deform weights after checking connectivity and adjusts corrective vectors using a regularized fit to neighboring vertices. Body B has a separate hip correction at 75 degrees, identified by the body-b filename. It reconciles the high-step fold with the donor in the target joint frame. A first-pass transfer caused anterior overlaps in 14 frames. Recheck this area on any new proportions. The reference recipe is a starting point for other variants. Adapt camera placement, titles and credits when using other sources.

## Placement and manual fallback

Use meters, Z up, negative Y forward, anatomical left at positive X. Start from the shared 53 names and parents in the approved placement.json. Keep the ground root, six central links, two forearm twist helpers, eyes and guide jaw. Use bone collections. Keep LeftLowerArm available for attachments. Preserve local X flexion and check roll on both sides. Place pivots inside the shoulder cap, elbow loop, wrist cuff, hip socket, knee, ankle and ball. Use digit ring centers for 3 bones per digit including the thumb base. Keep the original cuff and hand cross sections. Center eyes on the globes and parent glints with them, brows to head. Keep the jaw inactive while the mouth key moves the lips.

If rebuilding weights, normalize at most four deform influences per vertex. Restrict blending to adjacent anatomical regions and individual digit loops. Let twist helpers follow 55% of local hand roll. Test linear skinning first. Preserve Volume alone did not solve the approved study's thin calf. Avoid broad parent influence on the calf and forearm. Drive local corrective keys by signed swing-twist angles. Solve the desired displacement in posed space, then transform it back through the inverse blended rotation at each vertex. Interpolate across adjacent angles. Keep the neutral contribution zero. On inner bends allow tissue to slide along the limb while restoring depth. On outer bends distribute stretch. Use the approved profile's angles and driver expressions as the starting point.

## Required review

- Compare reopened neutral positions with the target to 0.001 mm. Check normalized weights, valid drivers without trusted scripts, original expression keys, and paired pivots. Test every integer frame for nonadjacent face intersections and floor penetration. Keep ratios for edges longer than 2 mm. Ratios flag regions for inspection. They cannot certify a good silhouette.
- Scrub the full arc and return. Compare matching orthographic views with corrections off and on. Inspect shoulder lift for a collar spike, forward reach for axillary stretch, elbow at 38/72/94/110 degrees and knee at 40/78/98/112 degrees. Check thickness near the crease and farther along both segments. Check the upper thigh for a dip below the pelvis at intermediate high steps, then review full lift and squat. Inspect ankle roll, ball, heel contact, spine, neck, eyes and mouth.
- Inspect wrist flexion and roll, each digit pair independently and all together, then combined grip and twist. Keep all 30 finger channels. Review from multiple angles with distinct finger colors. Partial grasp does not validate full fist or prop clearance.
- Deliver front, side, three-quarter and back placement and weight views, synchronized motion comparison, digit detail and test limits. Record CC BY changes and original source links. These Blender drivers need baking or equivalent runtime implementation before Godot verification.

## Attachment and forearm regression checks

Preserve the original Glint children under each Globe. Reparent only the globe to the eye bone, preserving world space. Check both highlights per eye on every frame and inspect the heel raise against a light background. A stale parent transform once placed eye highlights under the arches while the body mesh passed the floor check.

Inspect the inner and outer forearm contours at intermediate elbow flexion and peak. On Body B, distribute the elbow correction along the forearm axis to avoid a bump around 57 mm from the pivot. Keep the cuff, fingers and rest positions unchanged.

## Rib cage during shoulder lift

Compare the outer ribs at rest, horizontal arms and peak lift in front and three-quarter views. Check depth in profile. On Body B the arm weights pulled the rib wall outward by 20 mm per side. Keep the rib wall primarily weighted to Chest and UpperChest and fade the lift and reach shapes there. Retain a gradual transition at the axilla. Verify the shoulder silhouette and forward reach again. Compare with the previous binding because disabling driven shapes alone does not undo weight changes.


## Collar silhouette regression

Keep the supplied pre-collar profile unchanged. Each body needs an independent fit. Run collar.py after animation generation and before frame validation. Use only the shared ordered cage and original lift exercise. Sample the full forward sweep, relax the projected clavicle ridge, invert the local skinning transforms and fit the three lift shapes together. Keep neck, upper arm endpoints and neutral positions fixed. Check collar-audit.json for each side's maximum local vertical deviation from the chord between adjacent points. Require under 1 mm over samples 10 through 20. Check matched front and oblique renders for peaks or indentations on both sides at intermediate and full elevation. Verify that solving the outline has preserved the rib contour, then repeat the full audit. Regenerate from the frozen profile for another fit.
