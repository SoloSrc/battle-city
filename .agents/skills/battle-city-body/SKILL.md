---
name: battle-city-body
description: Create or revise a Battle City base body such as Body B, including proportions, four-view Meshy references, Blender cleanup, skinning and shared-rig validation. For hair or clothing alone use the matching component skill.
---

# Build Character Bodies

Read [the common workflow](../../../docs/art/character-workflow.md) first. Use the shared skeleton as a measuring guide before drawing. Read the Character A integration note for the actual delivered dimensions.

1. Agree on height, age presentation, facial identity and silhouette. For Body B design female proportions from the approved concept. Draw a new contour around the shoulder, ribcage, waist, pelvis and limb landmarks. Compare front and profile overlays against the shared joint centers. Avoid globally scaling A or shifting pivots to fit a silhouette. Flag impossible reach or joint alignment for the director and Fable before generating.
2. Make a clean four-view turnaround in a plain fitted opaque suit with covered feet, bald head, visible ears, relaxed A-pose, palms forward and five separated fingers. Exclude accessories, hair, shoes and costume. Use a level camera, aligned floor and crown, flat neutral light. Supply separate front, screen-left profile, back and screen-right profile images plus a contact sheet. Check the profiles agree on eye line, chin projection, elbow and ankle heights.
3. After reference and spend approval, send the four separate files in that order as one multi-image job. For A the starting settings were Meshy 7.5, A-pose, enhancement, generation-time remesh and textures off. Check current support. Inspect raw geometry from every side before simplifying. Preserve a copy. Normalize scale and origin, rebuild fused digits, smooth suit ridges around neck and wrists, retain eyelids and mouth planes. Verify jaw taper against the original before hair obscures it.
4. Fit the approved components before final topology. Keep the complete body in the master. Preserve elbow, wrist, shoulder, groin and knee deformation loops. Separate face UVs and color masks. Compare bare silhouette, clothed unlit and shaded turnarounds.
5. Use the shared rig in a staging file. If testing Meshy auto-rig, enable finger bones, validate thumb orientation and curl and transfer weights onto the project hierarchy. Inspect shoulders and hips in extreme poses. Keep the disk on LeftLowerArm. Test relaxed walk and curled run hands in profile. Never run A's coordinate-specific integration on B unchanged.
6. Run `python .agents/skills/battle-city-body/scripts/check_rig.py path/to/body.glb assets/characters/anims/character_anims.glb` from the repository root. Resolve hierarchy and bind differences before gameplay tests. The script checks skeleton compatibility only. Complete the common visual tests and report unresolved fit issues.
