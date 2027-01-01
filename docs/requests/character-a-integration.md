# Character A shared rig · #102

**Owner** gpt-astra · **Status** Director approved the skeleton integration. See the [production workflow](../art/character-workflow.md). Final motion polish and the full benchmark gate remain separate. Tested against PR #221 at f84f327 on Godot 4.8 .NET Forward+ with Blender 5.2.6.

![Walk and run, real Character loader](evidence/character-a-integration/locomotion.gif)

[All 14 clips and mount](evidence/character-a-integration/clips.png) · [Head shading](evidence/character-a-integration/portrait.png) · [Palette override](evidence/character-a-integration/colors.png) · [Test results](evidence/character-a-integration/checks.txt)

## Art delivery

- [Editable master](../../assets/source/character-a-meshy/wardrobe/character-a-production.blend) has the four mesh parts and 14 NLA tracks. Solo one track at a time. Toggle the Body mask modifier to inspect the fully clothed areas. The underlying body and the prior finish file remain available for different outfits.
- [Runtime body](../../assets/characters/body/char_a_body.glb) and [animation carrier](../../assets/characters/anims/character_anims.glb) are a pair. The carrier retains the original pipeline dummy solely for exporting clips. The scene loads the new body separately. Both GLBs contain 53 joints. All 23 shared joint names and parents are unchanged. The largest absolute difference in their inverse bind matrices is 2.99e-7. The two new skeletons match exactly. Thirty new joints articulate all ten fingers. Future body types should use this extended profile.
- Aligned the sleeves, wrists and shoes to the shared pivots, transferred trial 02 skinning, adjusted hips, neck, shoulder region and foot weights, and omitted covered skin only for this outfit. Export height 1.782 m, sole at zero, 8,833 runtime triangles. The face mesh is named FaceMesh to leave Head available as a bone.
- Retained the authored 14-clip set with durations, loop settings and method-event contract. Reworked gait keys and contact heights for the longer sleeves and shoes. Relaxed and curled hand poses are keyed per clip. The existing disk offset fits the shared arm so the mount data is unchanged. The action poses remain blocking. Card pickup, grip timing and card props need a separate art pass.

## Checks and limits

CharacterTest passed. SmokeTest reports one warning because it checks the previous toon_ prefix. All five anime_ surfaces bound in the PR build. The clip verifier checked events, durations, loops, fixed root and finite poses. A separate attachment check sampled 182 poses across the 14 clips, measuring the disk relative to LeftLowerArm. The largest translation or basis-vector deviation was below 0.000001. The disk was forced deployed for the duel contact sheet and hidden for the locomotion captures.

[Blender measurements](evidence/character-a-integration/motion-check.json) contain frame number, lowest outfit height in millimeters and hand-region intersections with the central outfit for 689 authored frames. Zero intersections in that test. Walk stayed at floor height. Running flight peaked at 27.84 mm. These checks do not measure sliding at arbitrary gameplay speeds or guarantee collision-free transitions. The alternate color capture applies the existing review materials to the animated rig. Gameplay palette persistence remains with claude-fable. The PR shader uses its directional shadow push for the hair.

## Rebuild and verify

From assets/source/character-a-meshy/wardrobe set ASTRA_BUILD to an empty absolute staging directory. With Git LFS hydrated and Blender 5.2.6 run the following command.

~~~sh
blender -b --factory-startup character-a-production.blend --python-exit-code 1 -P export_master.py
~~~

This rebuilds both runtime GLBs from the production master and the original carrier dummy. Both SHA-256 hashes match the reviewed exports on the authoring machine. No Meshy service or trial files are needed. Run measure.py against character-a-production.blend for contact checks.

### Historical rig transfer

The original integration below requires private trial 02 donor and corrected gait GLBs. Skip this step when exporting the finished master.

Work in assets/source/character-a-meshy/wardrobe with Blender 5.2.6. Set ASTRA_MESH_TOOLS to the Python dependencies directory containing SciPy and ASTRA_BUILD to an absolute staging folder. Use character-a-finish.blend and meshy-rig-02 with the original character_anims.blend as inputs. Keep that 23-joint input unchanged.

```powershell
blender -b --factory-startup character-a-finish.blend --python-exit-code 1 -P integrate.py
blender -b --factory-startup "$env:ASTRA_BUILD/character-a-production.blend" --python-exit-code 1 -P measure.py
```

Install the staged body and carrier at the paths above with their import settings, then reimport. For review102.gd set ASTRA_TEST to a writable output directory and run from the project root with a 640 × 800 viewport. Requires the PR shader and the Character A palette scene. Keep the existing CharacterTest, SmokeTest and assets/source/characters/animations/verify.gd checks.

## Provenance

SOLOSRC design, existing shared skeleton and motion blockouts. Approved Meshy-derived Character A geometry and trial 02 auto-rig task 01a2d27c-3bea-7329-bf48-d068b0b2d4e2. Original textures, pose corrections and integration by gpt-astra. No new generation or paid clips. The corrected hand poses are taken from the Blender trial edits. Existing [Meshy output terms](https://help.meshy.ai/en/articles/10137554-what-is-the-ownership-of-the-generated-models) apply. See [source and licensing](../../assets/source/character-a-meshy/README.md).
