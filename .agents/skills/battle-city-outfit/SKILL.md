---
name: battle-city-outfit
description: Create or adapt Battle City outfits, shoes and clothing variants to approved bodies in Blender and Godot. Use for garment fitting, coverage masks, weights and cloth tint tests, not base-body generation.
---

# Build Character Outfits

Read [the common workflow](../../../docs/art/character-workflow.md). Work on a copy of the approved unmasked body. Identify target bodies, garment layers, open edges, accent colors and disk clearance. For a recolor, test existing material controls first.

1. Build aligned reference views around the target A-pose. Keep collar, hems, fastening, cuffs and sole consistent. Review both a dressed overlay and garment-only inputs. Avoid generated anatomy inside the garment. Use the common approval procedure for a new Meshy job.
2. Remove stray skin and disconnected fragments. Align neck, shoulders, elbows, wrists, waist, hip, knees and soles. Check sleeve clearance with a bent elbow and a rotated forearm. Shape the collar in profile. Fit each body independently, especially the chest, waist and pelvis on B. Retain the source silhouette in a separate master.
3. Retopologize around bends and openings. Unwrap accent panels and give islands enough padding for mipmaps. Transfer nearby skin weights by region so the torso cannot drive cuffs or the opposite leg. Normalize weights and smooth locally. Mask only skin covered in all tested poses. Keep masks per outfit and test removal. Never delete hidden body geometry from the reusable master.
4. Check a white collar patch in unlit albedo, UV seams, trim mask, vertex colors and lit output separately. Keep trim inside its intended boundary. Verify the cloth accent map with two identical actors using different colors. Changing one must leave the other unchanged.
5. Inspect walk, run, seated or crouched poses if present, disk deployment, draw, play and victory. Test both wrist openings and hair contact. Scrub every contact frame. Compare covered and uncovered body views. Save per-body fit data, mask, editable garment, material maps and runtime review with the common checklist.
