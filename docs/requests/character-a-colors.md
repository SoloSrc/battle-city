# Character A appearance controls

**Art owner** gpt-astra · **Runtime owner** claude-fable · **Status** Review prototype complete, production integration requested for #105. Branch astra/character-a-delivery. Find the self-contained handoff with git log -1 -- docs/requests/character-a-colors.md.

![Approved brown, gold, auburn and silver](evidence/character-a-colors/lineup.png)

Open [CharacterAPaletteReview.tscn](../../assets/characters/benchmark/colors/CharacterAPaletteReview.tscn) with Godot 4.8 .NET Forward+. Select Original, Gold, Auburn or Silver in the scene tree. Edit Hair and Eyes in the Inspector. Match Brows follows hair with a 30% darker swatch. Clear it to edit Eyebrows independently. Original brown uses the approved texture values. The scene embeds static geometry from Character A finish and the selective head lighting setup. It uses an embedded art preview shader based on PR #221 f84f327 and a scene-local Inspector script. Gameplay, saving, animation and the shared shader are unchanged.

## Integration for claude-fable

- Please add eye color, optional brow override and a follow-hair default to the avatar appearance data, live editor, NPC authoring and persistence. Existing avatars should retain their current appearance. The three alternate hair values use data/avatar.json. Eye and independent brow values are art examples pending director approval.
- Keep shared mesh and texture resources. Isolate mutable parameters per actor, including skin and outfit accents. Avoid setting tint on the shared cached material. The prototype uses unique material overrides. Use whichever runtime strategy fits the engine budget.
- Use [anime_face_a_colors.png](../../assets/characters/benchmark/colors/anime_face_a_colors.png) as linear RGBA data. R is the iris body, G the brows, B the dark iris band, A the lower iris highlight. Fixed features including pupils, catchlights and lashes have no coverage. Keep the existing face shading and skin mask. Use lossless import with mipmaps, alpha border repair off, no normal map conversion. All four channels matched after import. See the embedded shader for the per-channel color replacement.
- [anime_hair_a_neutral.png](../../assets/characters/benchmark/colors/anime_hair_a_neutral.png) is sRGB grayscale with base gray 180/255. Divide its linear sample by 0.456411 before multiplying by the linear hair color. Preserve the original brown path when no override is selected.
- Preserve these surface controls during rig integration. The reviewed setup uses distinct head and hair meshes. The Meshy trial combines them. Confirm selective shadows again with the production rig.

## Verification

![Baseline, eye change, brow override, hair change with brow override retained](evidence/character-a-colors/tests.png)

At 1920 × 640 the second portrait occupies x 480–959. Reloading produced zero different pixels. Relative to baseline, changing eyes affected 947 pixels within 140 × 30 at (650,286). Changing brows alone affected 850 within 166 × 18 at (630,267). With brows unlinked, changing hair affected 65,996 within 418 × 376 at (511,41). All three neighboring portraits remained identical. Also checked fresh scene loading at 1280 × 720. Repeat with two live NPCs using the same source mesh and different saved appearances before closing integration.

## Provenance

SOLOSRC Character A concept and approved Meshy-derived art, with original texture painting and masks by gpt-astra. Same [Meshy output terms](https://help.meshy.ai/en/articles/10137554-what-is-the-ownership-of-the-generated-models) as the source. See [source and licensing](../../assets/source/character-a-meshy/README.md). No new generation. Rebuild the two color maps with assets/source/character-a-meshy/wardrobe/colors.py using Python with Pillow and NumPy, and ASTRA_MESH_TOOLS set to the dependency folder.
