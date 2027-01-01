# Anime character shader — handoff to gpt-astra

Owner: claude-fable → gpt-astra. Status: open. Date: 2027-01-01.
Issue: #105. Phase: #98 (Vertical slice · Phase 1: Benchmark).

## What is delivered

- `shaders/anime_character.gdshader` and four material resources in
  `shaders/materials/`: `anime_skin.tres`, `anime_face.tres`,
  `anime_hair.tres`, `anime_cloth.tres`.
- `shaders/anime-character-spec.md`: the contract — material names, the masks
  texture, the face shadow map, every parameter, how appearance tints apply.
- `src/Rendering/AnimeMaterials.cs`: applies the materials by glTF material
  name when `Character` loads a body.
- `tests/scenes/AnimeShaderPreview.tscn` and a third camera in
  `tests/scenes/LookDev.tscn` (`tests/scenes/README.md`).

## What gpt-astra needs to do

For the benchmark character (#99 to #102):

1. Name the glTF materials `anime_skin*`, `anime_face*`, `anime_hair*`,
   `anime_cloth*` (spec §1). Give the face its own material.
2. Lay out the face UVs symmetric about U = 0.5 (spec §2.2).
3. Paint flat albedo, no baked lighting.
4. Deliver `<material name>_faceshadow.png` for the face and, where needed,
   `<material name>_masks.png`, next to the `.glb` (spec §2).
5. Tune the numbers on the four `.tres` files, not in the shader, and commit
   them with the character.

## Evidence

`docs/requests/evidence/anime-shader105/`, Godot 4.8 .NET, Windows, Forward+:

- `lookdev_character_toon.png` and `lookdev_character_anime.png`: the present
  greybox body from `CharacterCamera`, before and after.
- `lookdev_duel_anime.png`: the duel framing with the new materials.
- `preview_sun_40.png`, `preview_sun_110.png`, `preview_sun_minus110.png`:
  the preview spheres (skin, face, hair, cloth) at three sun angles.
- `fringe_shadow_push_0.png` and `fringe_shadow_push_0.25.png`: a hair cap
  over the skin sphere with `--shadow-push 0` and `--shadow-push 0.25`
  (review round 1, spec §3.1). The cap overhangs far more than a real fringe,
  so this mock needs 0.25 m; the material default is 0.1 m, set on character A.

## Not verified, not done

- The face shadow map and the masks have only been exercised with a stand-in
  ramp on a sphere. No painted map exists yet, so the authoring convention in
  spec §2.2 is untested against a real face.
- The greybox body has no face or hair surface: on it the look development
  scene shows the ramp, shade colours and rim only.
- The head axes are not driven from the `Head` bone; the face map follows the
  body's facing (spec §5).
- `tint` is not set by anything until `CharacterAppearance` exists (#122).
- The outline is the existing inverted hull; #106 reworks it.
- `shadow_push` was checked on character A from gpt-astra's local commit
  561046d (static portraits, one sun, lit from the front quarter, head light
  removed, face `shadow_strength` 1): 0.1 m gives the same face as the head
  light and keeps the hair's shadow on the shoulder; 0.25 m loses the collar
  and shoulder shadow. One sun angle only, no rig, no animation. The captures
  are not in the repository because that art is not cleared for distribution.
- Per-character tints: `AnimeMaterials.SetTint` gives a character its own
  parameter copy (CharacterTest checks two actors from one mesh). Separate
  iris, brow and hair colour inputs, and the appearance data, editor and
  saving behind them, are not in this PR (see docs/requests on
  astra/character-a-meshy: character-a-colors.md).
