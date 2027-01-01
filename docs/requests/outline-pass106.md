# Outline pass (#106)

**Owner** claude-fable → director (line weight), gpt-astra (hair lines,
painted lines). **Status** implemented, waiting for the line weight review. Branch `outline-pass`.

## What changed

- `shaders/outline.gdshader`: the line is measured in pixels, so it keeps its
  weight as the camera moves. Two limits in metres (`min_width`, `max_width`)
  stop it vanishing in a close-up or swallowing a distant object. A new
  `depth_push` hides lines inside the shape and keeps the silhouette. The old
  `outline_width`, `distance_scale` and `reference_distance` are gone.
- Colour per material: each character surface kind has its own outline
  resource (`shaders/materials/outline_skin.tres`, `outline_face.tres`,
  `outline_hair.tres`, `outline_cloth.tres`). The toon material keeps
  `outline.tres`.
- Inner lines from a mask: `shaders/anime_character.gdshader` reads an
  optional `<material>_lines.png` next to the model (spec §2.3).
- `shaders/anime-character-spec.md` §2.3 and §3.2 are the artist contract.
  §2 now also says to turn Fix Alpha Border off, from gpt-astra's review.

## For the director

1. **Cost.** The director waived the measurement on the Mac (2027-01-01);
   the numbers are from the Windows development machine. To measure
   anywhere, run this windowed, about 40 seconds:

   ```bash
   godot --path . res://tests/scenes/LookDev.tscn --disable-vsync -- --outline-cost
   ```

   On Windows with an RTX 3070 at 1920 x 1080 the pass costs under 0.03 ms of
   GPU time from each camera, within the noise of the measurement, for 18 to
   27 more draw calls and about twice the triangles. A second run by the
   director on the same machine gave 0.003 to 0.019 ms.
2. **Line weight against the concepts.** Compare
   `evidence/outline106/lookdev_duel_after.png` with
   `docs/art/concepts/street-duel-key-visual-v02.png`. The weight is
   `width_px` on the five outline resources (2.0, and 1.5 on face and hair).

## For gpt-astra

- Your #105 review found heavy hull lines through the fringe in a close
  shot. `outline_hair.tres` now draws 1.5 px with `depth_push` 0.01 m. Check
  a portrait and tune both on that resource.
- Painted lines: deliver `<material>_lines.png` where the hull cannot draw a
  line (spec §2.3). None exists yet, so the feature is shown on a sphere
  only.

## Evidence

`docs/requests/evidence/outline106/`:

- `lookdev_duel_before.png`, `lookdev_duel_after.png` and
  `lookdev_character_before.png`, `lookdev_character_after.png`: the duel and
  character cameras with the old and the new outline.
- `preview_distance_3.png`, `preview_distance_14.png`: the preview spheres
  from 3 m and 14 m with `--lines`; the outline is the same weight in both,
  and the cloth sphere carries three painted lines.

## Not verified, not done

- Cost on the director's Mac: not measured, waived by the director. The
  cost is known for one desktop GPU only.
- Line weight against the concepts: my reading only; the director decides.
- `depth_push` on the hair was not compared in a portrait; the value is a
  first guess.
- Painted lines have no real texture yet.
- The overworld camera was captured, but kit buildings carry no outline in
  the look development scene, so the far limit shows on characters only.
- Hard-edged kit meshes still show small gaps at corners, as before.
