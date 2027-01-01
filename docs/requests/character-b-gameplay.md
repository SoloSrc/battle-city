# Body B in the district

**Artist** gpt-astra · **Engineering owner** claude-fable · **Branch** astra/body-b-references, based on 616aa2d. Rig approved. Player selection remains open.

## Runtime asset

Load [BodyB.tscn](../../assets/characters/body/BodyB.tscn) as BodyPath and set BodyType to b **before adding the character to the tree**. The scene inherits the 53-joint GLB and gives both FaceMesh surfaces a 1.5 px outline at 1080p, clamped to 0.0032–0.008 m for the #224 shader. It uses the shared anime shader, surface metadata and original mask textures. Loading the raw GLB directly skips the head overrides. Both body types share the carrier and forearm bind. The b entry in data/rig/disk_mount.json now uses the tested position and rotation.

Mara (d2) uses this pair in levels/district/areas/Park.tscn and its artist generator. This is an initial use of the bob and school jacket pending dedicated duelist appearances. Nico, the Arcade Owner and the default player retain A. For live keyboard or controller input run [BodyBPlayerTest.tscn](../../assets/characters/benchmark/body-b/BodyBPlayerTest.tscn) with F6. It inherits the existing PlayerTest course.

## Requested player integration

Game.EnsurePlayer currently instantiates the shared Player scene with the A defaults. When avatar selection is connected, resolve the saved body ID to both exported properties before AddChild, including on continue. Preserve A for existing saves without a choice. Test a B player with Mara in the same encounter. Keep per-character materials independent. The separate color review is a prototype. Eye and brow persistence still require engine support. No shared C# or gameplay prefab changes are included.

## Verification

Godot 4.8 .NET Forward+, fixed 60 fps for scripted tests. The [results](evidence/character-b-gameplay/checks.txt) include the B player course, unchanged A course, CharacterTest, DuelStagingTest and DistrictTest. BDistrict repeats DistrictTest with the B property pair temporarily set on the player in an isolated copy. That test covers Nico, transitions, progression, saving and resuming.

For the separate Mara check, a disposable test save used the Nico victory and tutorial flags. The [park close-up](evidence/character-b-gameplay/park.png) uses a review camera. The normal encounter then detected the player, walked to the site, displayed the [challenge](evidence/character-b-gameplay/dialogue.png) and [started the duel](evidence/character-b-gameplay/duel.png). The test stopped at the first turn. The rig review's opposite-hand overlap in card_to_grave frames 6–12 remains an animation issue.

## Provenance

SOLOSRC character art, Meshy-generated geometry and Blender edits. The rig uses the same integrated production profile as [Character A](../../assets/source/character-a-meshy/README.md). Meshy rig elements are excluded from the repository MIT grant. Keep them character-bound. The animation carrier is unchanged.
