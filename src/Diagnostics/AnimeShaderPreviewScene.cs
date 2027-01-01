using System;
using System.Globalization;
using BattleCity.Rendering;
using Godot;

namespace BattleCity.Diagnostics;

/// <summary>
/// Preview of the anime character shader (#105): one sphere per surface kind — skin,
/// face, hair, cloth — under a single sun, so the ramp, the face shadow map, the hair
/// band and the rim can be tuned on the shared materials without a character. The face
/// sphere uses a stand-in map (a plain ramp across U) until the artist delivers one.
/// `-- --fringe` adds a hair cap over the skin sphere and a floor, for the hair shadow.
/// `-- --lines` paints stand-in inner lines on the cloth sphere and `-- --distance &lt;metres&gt;`
/// moves the camera, both for the outline pass (#106).
/// `-- --sun-yaw &lt;degrees&gt;` turns the sun about the spheres (0 = from the camera);
/// `-- --capture &lt;file&gt;` saves one PNG and quits.
/// </summary>
public partial class AnimeShaderPreviewScene : Node3D
{
    private const int SettleFrames = 30;
    private const float Spacing = 1.3f;

    private static readonly Color[] _colours =
    {
        new("#E8B796"), // skin
        new("#E8B796"), // face
        new("#3A3F5C"), // hair
        new("#3565A9"), // cloth (direction.md player accent)
    };

    private string? _capturePath;
    private bool _lines;
    private int _frame;

    public override void _Ready()
    {
        string[] args = OS.GetCmdlineUserArgs();
        float yaw = 35f;
        int yawArg = Array.IndexOf(args, "--sun-yaw");
        if (yawArg >= 0 && yawArg + 1 < args.Length)
        {
            yaw = float.Parse(args[yawArg + 1], CultureInfo.InvariantCulture);
        }

        int capture = Array.IndexOf(args, "--capture");
        if (capture >= 0 && capture + 1 < args.Length)
        {
            _capturePath = args[capture + 1];
        }

        _lines = Array.IndexOf(args, "--lines") >= 0;
        bool fringe = Array.IndexOf(args, "--fringe") >= 0;
        AnimeSurface[] kinds = Enum.GetValues<AnimeSurface>();
        for (int i = 0; i < kinds.Length; i++)
        {
            AddSphere(kinds[i], _colours[i], (i - (kinds.Length - 1) / 2f) * Spacing);
        }

        int pushArg = Array.IndexOf(args, "--shadow-push");
        float? push = pushArg >= 0 && pushArg + 1 < args.Length ? float.Parse(args[pushArg + 1], CultureInfo.InvariantCulture) : null;
        if (fringe)
        {
            AddFringe(push);
        }

        var sun = new DirectionalLight3D { Name = "Sun", LightEnergy = 1.0f, ShadowEnabled = fringe };
        AddChild(sun);
        SunShadows.Configure(sun);
        sun.RotationDegrees = new Vector3(-35f, yaw, 0f);

        var environment = new Godot.Environment
        {
            BackgroundMode = Godot.Environment.BGMode.Color,
            BackgroundColor = new Color("#8FA3B8"),
            AmbientLightSource = Godot.Environment.AmbientSource.Color,
            AmbientLightColor = Colors.White,
            AmbientLightEnergy = 0.35f,
        };
        AddChild(new WorldEnvironment { Environment = environment });

        var camera = new Camera3D { Name = "Camera", Fov = 35f, Current = true };
        AddChild(camera);
        int distanceArg = Array.IndexOf(args, "--distance");
        float distance = distanceArg >= 0 && distanceArg + 1 < args.Length ? float.Parse(args[distanceArg + 1], CultureInfo.InvariantCulture) : 6.5f;
        camera.Position = new Vector3(0f, 0.3f, distance);
        camera.LookAt(Vector3.Zero, Vector3.Up);
    }

    public override void _Process(double delta)
    {
        if (_capturePath is null || ++_frame != SettleFrames)
        {
            return;
        }

        GetViewport().GetTexture().GetImage().SavePng(_capturePath);
        GD.Print($"AnimeShaderPreview: captured {_capturePath}");
        GetTree().Quit();
    }

    private void AddSphere(AnimeSurface kind, Color colour, float x)
    {
        ShaderMaterial? shared = AnimeMaterials.Base(kind);
        if (shared is null)
        {
            GD.PushError($"AnimeShaderPreview: no material for {kind}");
            return;
        }

        var material = (ShaderMaterial)shared.Duplicate();
        material.SetShaderParameter(AnimeParameters.Albedo, colour);
        if (kind == AnimeSurface.Face)
        {
            material.SetShaderParameter(AnimeParameters.FaceShadowTexture, StandInFaceMap());
        }

        if (_lines && kind == AnimeSurface.Cloth)
        {
            material.SetShaderParameter(AnimeParameters.LinesTexture, StandInLines());
        }

        var sphere = new MeshInstance3D
        {
            Name = kind.ToString(),
            Mesh = new SphereMesh { Radius = 0.5f, Height = 1.0f, RadialSegments = 64, Rings = 32 },
            MaterialOverride = material,
            Position = new Vector3(x, 0f, 0f),
            // The spheres face the camera the way a character faces the viewer: forward is -Z.
            RotationDegrees = new Vector3(0f, 180f, 0f),
        };
        AddChild(sphere);
    }

    /// <summary>
    /// A hair cap over the skin sphere and a floor under it (`-- --fringe`): the case of a fringe
    /// throwing its shadow across the face. `-- --shadow-push &lt;metres&gt;` overrides the hair material's
    /// shadow_push (0 shows the streak); the shadow on the floor must stay either way.
    /// </summary>
    private void AddFringe(float? push)
    {
        var head = GetNode<MeshInstance3D>(nameof(AnimeSurface.Skin));
        var material = (ShaderMaterial)AnimeMaterials.Base(AnimeSurface.Hair)!.Duplicate();
        material.SetShaderParameter(AnimeParameters.Albedo, _colours[(int)AnimeSurface.Hair]);
        if (push is not null)
        {
            material.SetShaderParameter(AnimeParameters.ShadowPush, push.Value);
        }
        AddChild(new MeshInstance3D
        {
            Name = "Fringe",
            Mesh = new SphereMesh { Radius = 0.56f, Height = 0.56f, IsHemisphere = true, RadialSegments = 64, Rings = 16 },
            MaterialOverride = material,
            Position = head.Position + new Vector3(0f, 0.1f, 0.1f),
        });

        var floor = new StandardMaterial3D { AlbedoColor = new Color("#9AA0AC") };
        AddChild(new MeshInstance3D
        {
            Name = "Floor",
            Mesh = new PlaneMesh { Size = new Vector2(12f, 6f) },
            MaterialOverride = floor,
            Position = new Vector3(0f, -0.5f, 0f),
        });
    }

    /// <summary>Three painted lines around the sphere (`-- --lines`), standing in for seams and folds.</summary>
    private static ImageTexture StandInLines()
    {
        const int size = 256;
        Image image = Image.CreateEmpty(size, size, true, Image.Format.L8);
        image.Fill(Colors.Black);
        foreach (int row in new[] { 96, 128, 160 })
        {
            image.FillRect(new Rect2I(0, row - 1, size, 3), Colors.White);
        }

        image.GenerateMipmaps();
        return ImageTexture.CreateFromImage(image);
    }

    /// <summary>A ramp across U, asymmetric on purpose so the mirrored sample is visible when the sun changes side.</summary>
    private static ImageTexture StandInFaceMap()
    {
        const int size = 64;
        Image image = Image.CreateEmpty(size, size, false, Image.Format.L8);
        for (int x = 0; x < size; x++)
        {
            float value = x / (size - 1f);
            for (int y = 0; y < size; y++)
            {
                image.SetPixel(x, y, new Color(value, value, value));
            }
        }

        return ImageTexture.CreateFromImage(image);
    }
}
