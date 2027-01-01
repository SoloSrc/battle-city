# Character A motion review

gpt-astra · astra/character-a-delivery · victory polish deferred by director. Dialogue and idle remain review candidates.

The director authorized all four Meshy animation tasks on finger rig 01a2d27c-3bea-7329-bf48-d068b0b2d4e2. Each succeeded for 3 credits. The balance went from 1,530 to 1,518. Raw animation inputs and trial exports stay local. The following reproduction steps require those private files. No runtime replacements.

| Meshy action | Task | Source frames at 30 fps (intervals) | Trial |
|---|---|---:|---:|
| 314 Talk with Right Hand Open | 01a2d2a3-7ed2-774a-92c8-0ff01c7b7cd8 | 112 | 3 s |
| 56 Stand and Chat | 01a2d2a3-8460-77ab-9887-280bfc81eb77 | 155 | 3 s |
| 403 Victory Fist Pump | 01a2d2a3-8122-73fa-acff-1ebc677cf73d | 45 | 2.5 s |
| 338 Short Breathe and Look Around | 01a2d2a3-82bf-77ac-8559-14d44c62ff5e | 235 | 4 s |

## Next art pass

Keep the existing win clip in production. Revisit the fist closure and overall victory pose later. Preserve the revised disk-arm trial for comparison.

Start with draw_card. Check contact with the deck at frame 12 of 24, then finger grip and clearance as the card leaves the disk. Follow with play_card release at frame 15 of 27 and card_to_grave at frame 9 of 18. These are the existing 30 fps [animation events](character-animation-set.md). Keep gameplay event handling with claude-fable.

## Godot review

The existing clip is on the left. The trials use planted production legs and locally posed fingers. Dialogue opens the palm and mirrors 56 to use the right hand. Victory now lifts the shoulder and elbow, with a three-frame forearm delay before settling into duel stance. The Blender file opens on trial_403. Set the scene end to 90 for dialogue or 120 for idle. Idle compresses a longer look-around into the existing slot. Consider it for occasional use.

![Talk, 314, 56](evidence/character-a-motions/dialogue.gif)

![Win and 403](evidence/character-a-motions/victory-revised.gif)

![Idle and 338](evidence/character-a-motions/idle.gif)

## Reproduction

From assets/source/character-a-meshy/wardrobe run Blender 5.2.6 on character-a-production.blend with -P motion-trial/retarget.py. The four numbered GLBs are Meshy inputs. The outputs are shortlist.blend and shortlist.glb. Solo one trial NLA track at a time. Run measure_trial.py on the trial blend with ASTRA_BUILD pointing to an existing output folder. Across 379 samples the lowest outfit point stayed on the floor and the selected hand triangles had zero intersections with the central outfit. This check excludes the disk and outer sleeve regions.

For the isolated Godot 4.8 review use the integrated Character A from this branch with PR #221 shader f84f327. Copy shortlist.glb and motions.gd to the staging project root. Import the GLB, set ASTRA_MOTIONS to an existing frame directory and run Godot with --windowed --resolution 480x520 --script res://motions.gd. The script adds tracks to the scene instance in memory and samples at 18 fps.
