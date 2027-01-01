using System;
using System.Collections.Generic;
using BattleCity.Characters;
using BattleCity.Rendering;
using Godot;

namespace BattleCity.Diagnostics;

/// <summary>
/// Drives Character.tscn through idle → walk → run → duel ready on a frame
/// schedule, moves the body at the matching speed, and checks that the
/// AnimationTree animates the skeleton and that data-injected events fire.
/// Run with <c>--fixed-fps 60</c> headless so the schedule is deterministic.
/// </summary>
public partial class CharacterTestScene : Node3D
{
    private const string FailPrefix = "CharacterTest FAIL";
    private const int WalkFrame = 30;
    private const int RunFrame = 120;
    private const int DuelFrame = 200;
    private const int CheckFrame = 260;
    private const float WalkSpeed = 2.2f;
    private const float RunSpeed = 4.5f;

    [Export]
    public Character? Character { get; set; }

    [Export]
    public Label? ReportLabel { get; set; }

    private readonly List<string> _report = new();
    private readonly List<string> _events = new();
    private int _frame;
    private int _passCount;
    private int _failCount;
    private bool _done;
    private Vector3 _startPosition;
    private bool _poseMoved;

    public override void _Ready()
    {
        if (Character is null)
        {
            Fail("Character not wired");
            _done = true;
            return;
        }

        Character.AnimationEvent += name => _events.Add($"{name}@{Character.CurrentState}");
        Report(Character.HasBody ? "PASS" : "INFO", Character.HasBody ? "body loaded" : "no body delivered, placeholder capsule and profile skeleton");
        Report(Character.HasClips ? "PASS" : "INFO", Character.HasClips ? "clips loaded from the carrier" : "no clips delivered, empty idle");
        Report("INFO", $"clip aliases: {string.Join(", ", Character.ClipAliases)}");
        Report("INFO", $"events injected: {string.Join(", ", Character.InjectedEvents)}");
        Check(Character.Skeleton is not null && Character.Skeleton.FindBone(Character.MountBone) >= 0, "skeleton has LeftLowerArm");
        Check(Character.DuelDiskMount is not null, "DuelDiskMount attached");
        Report(Character.Disk is { IsLoaded: true } ? "PASS" : "INFO",
            Character.Disk is { IsLoaded: true }
                ? $"duel disk loaded, markers {string.Join(", ", Character.Disk.MarkerNames)}"
                : "duel disk prop not delivered");
        CheckTintIsolation();
        _startPosition = Character.GlobalPosition;
    }

    /// <summary>Two actors built from one model: a tint on one must not reach the other (#105 review).</summary>
    private void CheckTintIsolation()
    {
        var mesh = new SphereMesh { Material = new StandardMaterial3D { ResourceName = "anime_cloth_test" } };
        var actors = new Node3D[2];
        var instances = new MeshInstance3D[2];
        for (int i = 0; i < 2; i++)
        {
            actors[i] = new Node3D();
            instances[i] = new MeshInstance3D { Mesh = mesh, Visible = false };
            actors[i].AddChild(instances[i]);
            AddChild(actors[i]);
            AnimeMaterials.Apply(actors[i]);
        }

        var shared = instances[1].GetSurfaceOverrideMaterial(0) as ShaderMaterial;
        Check(shared is not null && shared == instances[0].GetSurfaceOverrideMaterial(0), "two actors from one model share a derived anime material");
        var red = new Color(1f, 0f, 0f);
        int tinted = AnimeMaterials.SetTint(actors[0], AnimeSurface.Cloth, red);
        var own = instances[0].GetSurfaceOverrideMaterial(0) as ShaderMaterial;
        Check(tinted == 1 && own is not null && own.GetShaderParameter(AnimeParameters.Tint).AsColor() == red, "SetTint tints the actor it is given");
        Check(instances[1].GetSurfaceOverrideMaterial(0) == shared && shared?.GetShaderParameter(AnimeParameters.Tint).AsColor() != red,
            "the other actor keeps the shared material, untinted");
        Check(own is not null && own != shared && own.Shader == shared?.Shader, "the tinted copy is the actor's own and keeps the shared shader");
        AnimeMaterials.SetTint(actors[0], AnimeSurface.Cloth, Colors.Blue);
        Check(instances[0].GetSurfaceOverrideMaterial(0) == own, "a second tint reuses the actor's copy");
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_done || Character is null)
        {
            return;
        }

        _frame++;
        float speed = _frame switch
        {
            < WalkFrame => 0.0f,
            < RunFrame => WalkSpeed,
            < DuelFrame => RunSpeed,
            _ => 0.0f,
        };
        Character.SetLocomotion(speed);
        Character.Velocity = -Character.GlobalBasis.Z * speed;
        Character.MoveAndSlide();

        if (_frame == DuelFrame)
        {
            Character.PlayState(Character.DuelReadyState);
            Character.Disk?.Deploy();
        }

        if (!_poseMoved && Character.Skeleton is not null && Character.HasClips)
        {
            for (int bone = 0; bone < Character.Skeleton.GetBoneCount() && !_poseMoved; bone++)
            {
                Quaternion pose = Character.Skeleton.GetBonePoseRotation(bone);
                Quaternion rest = Character.Skeleton.GetBoneRest(bone).Basis.GetRotationQuaternion();
                _poseMoved = !pose.IsEqualApprox(rest);
            }
        }

        if (_frame >= CheckFrame)
        {
            Finish();
        }
    }

    private void Finish()
    {
        ManagedWrappers.Flush();
        _done = true;
        if (Character is null)
        {
            return;
        }

        float travelled = Character.GlobalPosition.DistanceTo(_startPosition);
        float expected = ((RunFrame - WalkFrame) * WalkSpeed + (DuelFrame - RunFrame) * RunSpeed) / 60.0f;
        Check(Mathf.Abs(travelled - expected) < 0.5f, FormattableString.Invariant($"moved {travelled:F2} m over the walk/run schedule (expected {expected:F2})"));
        if (Character.HasClips)
        {
            Check(_poseMoved, "skeleton left rest pose while walking");
            bool footsteps = _events.Exists(e => e.StartsWith(AnimationEvents.FootstepLeft, StringComparison.Ordinal))
                && _events.Exists(e => e.StartsWith(AnimationEvents.FootstepRight, StringComparison.Ordinal));
            Check(footsteps, $"footstep events fired ({_events.Count} events: {string.Join(", ", _events)})");
        }
        else
        {
            Report("INFO", "no clips, pose and event checks skipped");
        }

        Check(Character.CurrentState is Character.DuelReadyState or Character.DuelIdleState,
            $"state after DuelReady travel: {Character.CurrentState}");
        string summary = $"CharacterTest summary: {_passCount} pass, {_failCount} fail";
        GD.Print(summary);
        if (ReportLabel is not null)
        {
            ReportLabel.Text = summary + "\n" + string.Join("\n", _report);
        }
    }

    private void Check(bool ok, string message)
    {
        if (ok)
        {
            _passCount++;
            Report("PASS", message);
        }
        else
        {
            Fail(message);
        }
    }

    private void Fail(string message)
    {
        _failCount++;
        Report("FAIL", message);
        GD.PrintErr($"{FailPrefix}: {message}");
    }

    private void Report(string status, string message)
    {
        _report.Add($"[{status}] {message}");
        GD.Print($"CharacterTest {status}: {message}");
    }
}
