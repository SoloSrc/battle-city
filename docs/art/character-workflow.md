# Battle City character production

Use [body](../../.agents/skills/battle-city-body/SKILL.md), [hair](../../.agents/skills/battle-city-hair/SKILL.md) or [outfit](../../.agents/skills/battle-city-outfit/SKILL.md) independently. For a full character start with the body, fit both components, then finish and test the assembled variant. Color-only changes start with the [palette prototype](../requests/character-a-colors.md).

## Before making assets

Read AGENTS.md, TEAM and roadmap. Check the artist worktree, current asset brief and approvals. Verify Git LFS, Blender glTF export, Godot version and the actual open file. Start a new variant directory under assets/source. Keep A intact. Record the concept, target skeleton, dimensions, source license, requested variations, review stage and any approved spend. Confirm which body and outfit combinations must fit. Reuse existing approvals and outputs.

## Meshy handoff

1. Show separate inputs and a contact sheet before spending credits. Use an agreed pose, identical framing, flat background, no labels or shadows on the subject. Compare silhouette and profile direction. [A's history](../../assets/source/character-a-meshy/README.md) includes the selected second sheet and separate hair and wardrobe references. A dressed reference can help preserve volume when detached clothing fails. Extract only the garment.
2. Check the installed CLI with `meshy --help`, the chosen subcommand's help, `meshy balance get` and [current API pricing](https://docs.meshy.ai/en/api/pricing). Quote per-job and total cost. Submit only the authorized inputs, settings and quantity. Record the task ID immediately and query that task on timeout. Do not resubmit blindly. Download to private scratch space. Keep API keys, signed links and CLI metadata out of Git.
3. Review a neutral turntable and wireframe before cleanup. Check disconnected pieces, scale, orientation, doubled surfaces and hard seams. Keep raw sources separate from Blender edits. Reconcile actual credits and record provenance. Verify [model rights](https://help.meshy.ai/en/articles/16102098-can-i-use-meshy-assets-commercially) and [rig and library restrictions](https://help.meshy.ai/en/articles/900000394-animation-library-motion-and-ai-identifiers-what-your-license-covers) before distribution.

## Blender and Godot

A's scripts under assets/source/character-a-meshy are worked examples. They depend on A's coordinates, paths, vertex selections and object names. Copy to a variant workspace, replace those assumptions and assert the destination before running. Never overwrite the approved production pair with an intermediate export. Use cleanup.py, wardrobe/fit.py and retopo.py as geometry references, then paint.py, likeness.py, finish.py and colors.py for maps. See [rig integration](../requests/character-a-integration.md) for staging and tests.

- Preserve complete geometry in the editable master. Check silhouette, normals, seams, finger separation, UV islands and bleed at gameplay resolution. Save before and after images for each correction.
- Keep the production skeleton compatible with the carrier, including finger joints, fixed Root, scale, rest transforms and event timings. Use FaceMesh for facial geometry to avoid a Head name collision. Reuse material slots and masks from the current runtime body. Make matching import presets and commit Godot sidecars.
- Stage a fresh import with the real Character scene. Compare the concept, unlit and shaded actor at matched camera angles. Check head turns, wrist bends, floor contact, clothing, disk attachment and two differently colored actors. Use CharacterTest, PlayerTest, SmokeTest and the animation verifier with the project's fixed FPS. Record exact builds, warnings and coverage limits.
- Give the director a comparison and recommendation. Retain editable sources, review evidence, license notes and a path to rebuild. Coordinate changes to shared shaders, animation events, equipment handling and saved palettes with claude-fable.
