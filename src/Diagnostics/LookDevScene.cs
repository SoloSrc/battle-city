using System;
using System.Collections.Generic;
using System.Globalization;
using BattleCity.Characters;
using BattleCity.Core;
using BattleCity.Rendering;
using Godot;

namespace BattleCity.Diagnostics;

/// <summary>
/// Look development scene (#97): the district with two cameras matched to the
/// two approved concept paintings, so every art round is judged in the same
/// framing. `-- --capture &lt;dir&gt;` renders one PNG per concept and quits;
/// `tools/lookdev_sidebyside.py` composites them against the concepts.
/// A third camera frames one duelist up close for the character shader (#105): the
/// duelists wear the anime character materials unless `-- --toon` keeps the greybox
/// toon material for comparison. `-- --outline-cost` prints what the outline pass costs
/// from each camera (#106). Interactively, `interact` cycles the cameras.
/// </summary>
public partial class LookDevScene : Node3D
{
    /// <summary>Concept aspect: both paintings are 1672 x 941.</summary>
    private static readonly Vector2I _captureSize = new(1672, 941);

    /// <summary>Window for `-- --outline-cost`: the reference picture of the outline width.</summary>
    private static readonly Vector2I _costSize = new(1920, 1080);

    private static readonly Lazy<Shader?> _outlineShader = new(() => ResourceLoader.Load<ShaderMaterial>(Paths.OutlineMaterial)?.Shader);

    /// <summary>Frames discarded after each switch, then frames averaged, in `-- --outline-cost`.</summary>
    private const int CostWarmFrames = 20;
    private const int CostFrames = 100;

    /// <summary>On/off pairs measured per camera.</summary>
    private const int CostRounds = 5;

    /// <summary>Frames before the first shot, so imports and shadows settle deterministically.</summary>
    private const int SettleFrames = 120;

    /// <summary>Frames between camera switch and capture.</summary>
    private const int SwitchFrames = 10;

    private sealed record Shot(string Camera, string File);

    private static readonly Shot[] _shots =
    {
        new("WorldCamera", "lookdev_world_render.png"),
        new("DuelCamera", "lookdev_duel_render.png"),
        new("CharacterCamera", "lookdev_character_render.png"),
    };

    private string? _captureDir;
    private bool _costMode;
    private int _costStep;
    private int _costFrame;
    private double _gpuMs;
    private double _cpuMs;
    private double _drawCalls;
    private double _primitives;
    private readonly double[] _costGpu = new double[2];
    private readonly double[] _costCpu = new double[2];
    private readonly double[] _costDraws = new double[2];
    private readonly double[] _costPrimitives = new double[2];
    private readonly Dictionary<Material, Material> _outlined = new();
    private int _frame;
    private int _shot;
    private int _current;

    // Matched by eye against the concepts; adjust here when a round drifts.
    private static readonly Vector3 _worldEye = new(45, 29, 96);
    private static readonly Vector3 _worldTarget = new(32, 0, 78);
    private const float WorldFov = 35f;
    private static readonly Vector3 _duelEye = new(25.0f, 1.7f, 83.5f);
    private static readonly Vector3 _duelTarget = new(21.5f, 1.8f, 73.5f);
    private const float DuelFov = 40f;
    private static readonly Vector3 _characterEye = new(24.1f, 1.45f, 77.4f);
    private static readonly Vector3 _characterTarget = new(23.0f, 1.2f, 75.0f);
    private const float CharacterFov = 35f;

    public override void _Ready()
    {
        Aim("WorldCamera", _worldEye, _worldTarget, WorldFov);
        Aim("DuelCamera", _duelEye, _duelTarget, DuelFov);
        Aim("CharacterCamera", _characterEye, _characterTarget, CharacterFov);
        string[] args = OS.GetCmdlineUserArgs();
        bool anime = Array.IndexOf(args, "--toon") < 0;
        foreach (string name in new[] { "Player", "Opponent" })
        {
            var character = GetNodeOrNull<Character>(name);
            character?.PlayState(Character.DuelReadyState);
            character?.Disk?.Deploy();
            if (anime && character is not null)
            {
                // The present body is greybox: its toon_* surfaces stand in for skin and cloth.
                int surfaces = AnimeMaterials.Apply(character, includeGreybox: true, modelPath: character.BodyPath);
                GD.Print($"LookDev: {name} wears the anime character materials on {surfaces} surfaces");
            }
        }

        int capture = Array.IndexOf(args, "--capture");
        if (capture >= 0 && capture + 1 < args.Length)
        {
            _captureDir = args[capture + 1];
            DirAccess.MakeDirRecursiveAbsolute(_captureDir);
            GetWindow().Size = _captureSize;
            GetWindow().Mode = Window.ModeEnum.Windowed;
        }

        if (Array.IndexOf(args, "--outline-cost") >= 0)
        {
            _costMode = true;
            GetWindow().Size = _costSize;
            GetWindow().Mode = Window.ModeEnum.Windowed;
            RenderingServer.ViewportSetMeasureRenderTime(GetViewport().GetViewportRid(), true);
        }

        SetCamera(0);
    }

    public override void _Process(double delta)
    {
        if (_costMode)
        {
            MeasureOutlineCost();
            return;
        }

        if (_captureDir is null)
        {
            return;
        }

        _frame++;
        int due = SettleFrames + _shot * SwitchFrames;
        if (_shot >= _shots.Length || _frame != due)
        {
            return;
        }

        string path = $"{_captureDir}/{_shots[_shot].File}";
        GetViewport().GetTexture().GetImage().SavePng(path);
        GD.Print($"LookDev: captured {path}");
        _shot++;
        if (_shot == _shots.Length)
        {
            GetTree().Quit();
            return;
        }

        SetCamera(_shot);
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (_captureDir is null && @event.IsActionPressed("interact"))
        {
            SetCamera((_current + 1) % _shots.Length);
        }
    }

    /// <summary>
    /// `-- --outline-cost` (#106): for each camera, the average render time with the outline pass and without it,
    /// over <see cref="CostRounds"/> alternating runs of <see cref="CostFrames"/> frames each.
    /// </summary>
    private void MeasureOutlineCost()
    {
        _frame++;
        if (_frame < SettleFrames)
        {
            return;
        }

        if (_frame == SettleFrames)
        {
            CollectOutlined(this);
            GD.Print(FormattableString.Invariant($"LookDev outline cost: {_outlined.Count} materials carry the outline pass, window {GetWindow().Size.X} x {GetWindow().Size.Y}, {RenderingServer.GetVideoAdapterName()}"));
            StartCostStep();
            return;
        }

        _costFrame++;
        if (_costFrame <= CostWarmFrames)
        {
            return;
        }

        Rid viewport = GetViewport().GetViewportRid();
        _gpuMs += RenderingServer.ViewportGetMeasuredRenderTimeGpu(viewport);
        _cpuMs += RenderingServer.ViewportGetMeasuredRenderTimeCpu(viewport) + RenderingServer.GetFrameSetupTimeCpu();
        _drawCalls += RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalDrawCallsInFrame);
        _primitives += RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalPrimitivesInFrame);
        if (_costFrame < CostWarmFrames + CostFrames)
        {
            return;
        }

        // On and off alternate within a camera, so drift in the GPU's clock hits both alike.
        int state = _costStep % 2;
        string camera = _shots[_costStep / (2 * CostRounds)].Camera;
        _costGpu[state] += _gpuMs / CostFrames / CostRounds;
        _costCpu[state] += _cpuMs / CostFrames / CostRounds;
        _costDraws[state] = _drawCalls / CostFrames;
        _costPrimitives[state] = _primitives / CostFrames;
        _costStep++;
        if (_costStep % (2 * CostRounds) == 0)
        {
            for (int i = 0; i < 2; i++)
            {
                GD.Print(FormattableString.Invariant(
                    $"LookDev outline cost: {camera} outlines {(i == 0 ? "on" : "off")}: GPU {_costGpu[i]:F3} ms, CPU {_costCpu[i]:F3} ms, {_costDraws[i]:F0} draw calls, {_costPrimitives[i]:F0} primitives"));
            }

            GD.Print(FormattableString.Invariant(
                $"LookDev outline cost: {camera} outline pass costs {_costGpu[0] - _costGpu[1]:F3} ms GPU, {_costCpu[0] - _costCpu[1]:F3} ms CPU"));
            Array.Clear(_costGpu);
            Array.Clear(_costCpu);
        }

        if (_costStep == _shots.Length * 2 * CostRounds)
        {
            SetOutlines(true);
            GetTree().Quit();
            return;
        }

        StartCostStep();
    }

    private void StartCostStep()
    {
        SetCamera(_costStep / (2 * CostRounds));
        SetOutlines(_costStep % 2 == 0);
        _costFrame = 0;
        _gpuMs = _cpuMs = _drawCalls = _primitives = 0;
    }

    /// <summary>Every material under <paramref name="node"/> whose next pass is an outline, with that pass.</summary>
    private void CollectOutlined(Node node)
    {
        if (node is MeshInstance3D { Mesh: not null } instance)
        {
            for (int surface = 0; surface < instance.Mesh.GetSurfaceCount(); surface++)
            {
                Remember(instance.GetActiveMaterial(surface));
            }
        }
        else if (node is MultiMeshInstance3D { Multimesh.Mesh: not null } multi)
        {
            Remember(multi.MaterialOverride);
            for (int surface = 0; surface < multi.Multimesh.Mesh.GetSurfaceCount(); surface++)
            {
                Remember(multi.Multimesh.Mesh.SurfaceGetMaterial(surface));
            }
        }

        foreach (Node child in node.GetChildren())
        {
            CollectOutlined(child);
        }
    }

    private void Remember(Material? material)
    {
        if (material?.NextPass is ShaderMaterial pass && pass.Shader == _outlineShader.Value)
        {
            _outlined[material] = pass;
        }
    }

    private void SetOutlines(bool on)
    {
        foreach ((Material material, Material pass) in _outlined)
        {
            material.NextPass = on ? pass : null;
        }
    }

    private void Aim(string node, Vector3 eye, Vector3 target, float fov)
    {
        var camera = GetNode<Camera3D>(node);
        camera.Position = eye;
        camera.LookAt(target, Vector3.Up);
        camera.Fov = fov;
    }

    private void SetCamera(int index)
    {
        _current = index;
        GetNode<Camera3D>(_shots[index].Camera).Current = true;
    }
}
