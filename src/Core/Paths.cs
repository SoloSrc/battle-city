namespace BattleCity.Core;

/// <summary>
/// Every <c>res://</c> path used from code is written here once (architecture.md §3).
/// </summary>
public static class Paths
{
    public const string BootScene = "res://scenes/Boot.tscn";
    public const string DataRoot = "res://data";
    public const string CardsData = "res://data/cards";
    public const string DecksData = "res://data/decks";
    public const string DuelistsData = "res://data/duelists.json";
    public const string ShopData = "res://data/shop.json";
    public const string TuningData = "res://data/tuning.json";
    public const string AvatarData = "res://data/avatar.json";
    public const string DiskMountData = "res://data/rig/disk_mount.json";
    public const string AnimationEventsData = "res://data/rig/animation_events.json";
    public const string CharacterScene = "res://scenes/characters/Character.tscn";
    public const string PlayerScene = "res://scenes/characters/Player.tscn";
    public const string DuelDiskScene = "res://scenes/characters/DuelDisk.tscn";
    public const string CameraRigScene = "res://scenes/world/CameraRig.tscn";
    public const string CameraBoundsScene = "res://scenes/world/CameraBounds.tscn";
    public const string WorldScenes = "res://scenes/world";
    public const string DistrictScene = "res://levels/district/District.tscn";
    public const string InteriorScenes = "res://levels/district/interiors/";
    public const string StartRoomScene = InteriorScenes + "StartRoom.tscn";
    public const string ShopInteriorScene = InteriorScenes + "ShopInterior.tscn";

    // Shared materials (issue #27, shaders/README.md).
    public const string ToonMaterial = "res://shaders/materials/toon.tres";
    public const string OutlineMaterial = "res://shaders/materials/outline.tres";

    /// <summary>The shared anime character material of a surface kind (issue #105, shaders/anime-character-spec.md).</summary>
    public static string AnimeMaterial(Rendering.AnimeSurface kind) =>
        $"res://shaders/materials/anime_{kind.ToString().ToLowerInvariant()}.tres";

    public const string HologramPlayerMaterial = "res://shaders/materials/hologram_player.tres";
    public const string HologramOpponentMaterial = "res://shaders/materials/hologram_opponent.tres";
    public const string CardFrames = "res://assets/cards/frames";
    public const string CardBack = CardFrames + "/card_back.png";
    public const string CardIcons = "res://assets/cards/icons";
    public const string LocalCardArt = "res://local-card-art";
    public const string CardArt = "res://assets/cards/art";

    // Duel effect scenes and cues (systems.md §6.4, GDD §8; issue #64). Owned by gpt-astra.
    public const string VfxRoot = "res://vfx";
    public const string DuelSfx = "res://assets/audio/sfx";

    // Pipeline smoke-test deliverables (asset-list.md §0). Owned by gpt-astra.
    public const string SmokeTestScene = "res://tests/scenes/SmokeTest.tscn";
    public const string CharacterTestScene = "res://tests/scenes/CharacterTest.tscn";
    public const string PlayerTestScene = "res://tests/scenes/PlayerTest.tscn";
    public const string CameraFramingScene = "res://tests/scenes/CameraFraming.tscn";
    public const string MarkersTestScene = "res://tests/scenes/MarkersTest.tscn";
    public const string DistrictTestScene = "res://tests/scenes/DistrictTest.tscn";
    public const string DuelStagingTestScene = "res://tests/scenes/DuelStagingTest.tscn";
    public const string DuelUiTestScene = "res://tests/scenes/DuelUiTest.tscn";
    public const string SmokeCube = "res://assets/kit/kit_test_cube_1m.glb";
    public const string SmokeCharacterBody = "res://assets/characters/body/char_a_body.glb";
    public const string CharacterAnims = "res://assets/characters/anims/character_anims.glb";
    public const string DuelDiskModel = "res://assets/props/prop_duel_disk.glb";
}
