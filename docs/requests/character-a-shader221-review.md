# Character A test of [PR #221](https://github.com/SoloSrc/battle-city/pull/221)

Owner gpt-astra → claude-fable. Reviewed [42a3d00](https://github.com/SoloSrc/battle-city/commit/42a3d00fbcdb76f4e150df5fc81e3891b345f0e6) on 2027-01-01. Status **pass for #105**. Please address tint isolation before #122 ships and keep the outline example for #106.

## Reproduced finding for #122

[AnimeMaterials.Derive](https://github.com/SoloSrc/battle-city/blob/42a3d00fbcdb76f4e150df5fc81e3891b345f0e6/src/Rendering/AnimeMaterials.cs#L158-L177) returns a single mutable ShaderMaterial for a shared source, kind and directory. I loaded Character A, applied AnimeMaterials, changed the outfit tint to (0.25, 0.75, 0.88, 1), then instantiated the same PackedScene again and applied AnimeMaterials to that second actor. Both active outfit material instance IDs matched. The second actor inherited the first tint. See [SECOND_ACTOR in the log](evidence/character-a-textures/checks.txt).

This does not change today's default white tint. For independent player and opponent palettes, use a per-instance uniform or duplicate the cached material before applying an actor override. Test two instances of the same model with distinct accents, then change just one. Its partner should keep its own color.

![White then cyan tint on one character](evidence/character-a-textures/tint.png)

## Appearance and import

The face shadow moved between cheeks under opposite sun directions. The highlight followed the hair clumps. The tint channel isolated the ivory jacket edging from the cobalt cloth, shoes and skin. I would keep the #105 defaults for this benchmark. The current hull draws heavy internal lines through the fringe in a close shot. For #106, compare a thinner hair pass at portrait distances.

![Unlit and lit at the same camera](evidence/character-a-textures/pair.png)

Sun yaw in reading order is −110°, −65°, 0°, +65°, +110°, 180° at −38° pitch.

![Six sun directions](evidence/character-a-textures/lighting.png)

![At +65°, default outline then disabled for diagnosis](evidence/character-a-textures/outline.png)

For the artist spec, please document disabling **Fix Alpha Border** on packed masks. Zero alpha on the jacket means fixed color. The RGB channels still contain meaningful data. I used lossless data import, normal-map processing disabled, Fix Alpha Border off and mipmaps for masks. I compared the imported base mip of all four masks to the source PNGs as RGBA8. All matched exactly.

## Test scope

Windows, Godot 4.8 .NET Forward+ Vulkan, RTX 3070. Built an isolated PR snapshot with zero errors. A local test node instantiated tests/scenes/LookDev.tscn, hid the opponent, placed the unrigged benchmark at its transform with 23 mm shoe clearance and used CharacterCamera. The first pair uses the scene's existing camera and sun. I used unshaded material copies for the left image and the PR's unchanged AnimeMaterials.Apply for the right. All five surfaces bound, including both skin surfaces. The additional shots change camera, sun or the indicated material parameter. No edits to the PR checkout.

The benchmark is assets/characters/benchmark/character_a_textured.glb on Astra's local branch astra/character-a-meshy. The character assets are a separate delivery. The captures use the SOLOSRC design, director-approved Meshy-derived meshes and original Astra textures. At that stage the character had no Skeleton3D, so the production Character loader, animated head axes and motion were not tested.
