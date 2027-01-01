---
name: battle-city-hair
description: Model, fit or revise modular anime hairstyles for Battle City characters in Blender and Godot, including silhouette, hairline, tint and face shadow checks. Use for hair geometry and materials, not base anatomy.
---

# Build Character Hair

Follow [the common workflow](../../../docs/art/character-workflow.md). Load a copy of the approved head, ears, scalp and any high collar for the intended body. Record crown, temple, fringe and nape landmarks. Keep the approved face unchanged.

1. Design the front fringe, side locks and rear mass across four matching views. Draw the part on the same anatomical side in each view. Provide a fitted overlay for review and isolated hair-only views for generation. Keep background contrast high even for dark hair. Exclude skin, brows, ears and bust geometry from the generated part.
2. Compare the existing cap with the requested silhouette. Reuse it for small changes. For a new shape, follow the shared credit check. Delete any generated head shell. Fit the roots to the skull in Blender, give clumps volume and keep tips readable at gameplay distance. Inspect forehead space against the concept at the same focal length. Check back, profile, high angle, and a head turn with the tallest collar.
3. For short hair weight to Head and verify the hairline stays fixed. For long locks test neck and shoulder contact through run, turn and duel poses. If extra bones or physics are needed, document the dependency for Fable before changing the rig.
4. Use broad grouped light and dark shapes. Check unlit hair for wood-like grain before changing shader settings. Preserve the neutral tint map and dedicated hair mask. Compare brown, light and saturated swatches alongside a second actor. Verify eyebrow linking and override independently.
5. Compare unlit and PR #221 or its merged shader under side light. For cheek streaks isolate hair casting and inspect the face shadow map. Preserve shadows on clothing and ground. Use the existing selective treatment where available. Report a missing shader feature to Fable. Save the separate hair source, fit notes per body and matched captures.
