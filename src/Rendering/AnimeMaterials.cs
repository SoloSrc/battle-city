using System;
using System.Collections.Generic;
using BattleCity.Core;
using Godot;

namespace BattleCity.Rendering;

/// <summary>The four surface kinds of the anime character shader; each has one material resource.</summary>
public enum AnimeSurface
{
    Skin,
    Face,
    Hair,
    Cloth,
}

/// <summary>
/// Applies the anime character materials (<c>shaders/materials/anime_*.tres</c>,
/// issue #105) to every mesh surface whose imported material is named
/// <c>anime_skin*</c>, <c>anime_face*</c>, <c>anime_hair*</c> or
/// <c>anime_cloth*</c>. One <see cref="ShaderMaterial"/> is derived per source
/// material, carrying its colour and albedo texture plus the artist's sidecar
/// textures (<c>&lt;material&gt;_masks.png</c>, <c>&lt;material&gt;_faceshadow.png</c>,
/// <c>&lt;material&gt;_lines.png</c>)
/// when they sit next to the model file; every other parameter stays on the
/// shared resource. Derived materials are shared between actors: per-actor values
/// go through <see cref="SetTint"/> or <see cref="Own"/>. The contract for the artist is shaders/anime-character-spec.md.
/// </summary>
public static class AnimeMaterials
{
    public const string Prefix = "anime_";
    public const string MasksSuffix = "_masks.png";
    public const string FaceShadowSuffix = "_faceshadow.png";
    public const string LinesSuffix = "_lines.png";

    private static readonly StringName _kindMeta = "anime_surface";
    private static readonly StringName _ownedMeta = "anime_actor_copy";

    private static readonly Dictionary<AnimeSurface, ShaderMaterial?> _bases = new();
    private static readonly Dictionary<(Material Source, AnimeSurface Kind, string Directory), ShaderMaterial> _derived = new();

    /// <summary>The shared material of a surface kind, loaded on first use; null when the resource is missing.</summary>
    public static ShaderMaterial? Base(AnimeSurface kind)
    {
        if (!_bases.TryGetValue(kind, out ShaderMaterial? material))
        {
            string path = Paths.AnimeMaterial(kind);
            material = ResourceLoader.Exists(path) ? ResourceLoader.Load<ShaderMaterial>(path) : null;
            _bases[kind] = material;
        }

        return material;
    }

    /// <summary>The surface kind a material name asks for, or null when it does not use the anime prefix.</summary>
    public static AnimeSurface? KindOf(string materialName)
    {
        if (!materialName.StartsWith(Prefix, StringComparison.Ordinal))
        {
            return null;
        }

        string rest = materialName[Prefix.Length..];
        foreach (AnimeSurface kind in Enum.GetValues<AnimeSurface>())
        {
            string word = kind.ToString().ToLowerInvariant();
            if (rest == word || rest.StartsWith(word + "_", StringComparison.Ordinal))
            {
                return kind;
            }
        }

        return null;
    }

    /// <summary>
    /// The kind the benchmark preview gives a greybox <c>toon_*</c> material: skin for
    /// <c>toon_skin</c>, cloth for the rest. The greybox body has no separate face or hair surface.
    /// </summary>
    public static AnimeSurface? GreyboxKindOf(string materialName)
    {
        if (!materialName.StartsWith(ToonMaterials.Prefix, StringComparison.Ordinal))
        {
            return null;
        }

        return materialName == "toon_skin" ? AnimeSurface.Skin : AnimeSurface.Cloth;
    }

    /// <summary>True for a material already derived from one of the anime materials.</summary>
    public static bool IsAnime(Material material)
    {
        if (material is not ShaderMaterial shader)
        {
            return false;
        }

        ShaderMaterial? any = Base(AnimeSurface.Skin);
        return any is not null && shader.Shader == any.Shader;
    }

    /// <summary>
    /// Replaces every <c>anime_*</c> surface under <paramref name="root"/> with its derived
    /// material and returns how many surfaces were converted. With
    /// <paramref name="includeGreybox"/>, <c>toon_*</c> surfaces are converted too
    /// (<see cref="GreyboxKindOf"/>), which is how the look development scene shows the
    /// shader on the present body. Sidecar textures are looked up next to
    /// <paramref name="modelPath"/>, or next to the scene file of <paramref name="root"/>.
    /// </summary>
    public static int Apply(Node root, bool includeGreybox = false, string? modelPath = null)
    {
        string directory = (modelPath ?? root.SceneFilePath).GetBaseDir();
        int converted = 0;
        foreach (MeshInstance3D instance in Meshes(root))
        {
            Mesh? mesh = instance.Mesh;
            if (mesh is null)
            {
                continue;
            }

            for (int surface = 0; surface < mesh.GetSurfaceCount(); surface++)
            {
                // The mesh's own material names the surface; an override may already be a toon copy.
                Material? source = mesh.SurfaceGetMaterial(surface);
                Material? active = instance.GetActiveMaterial(surface);
                if (source is null || (active is not null && IsAnime(active)))
                {
                    continue;
                }

                AnimeSurface? kind = KindOf(source.ResourceName);
                if (kind is null && includeGreybox)
                {
                    kind = GreyboxKindOf(source.ResourceName);
                }

                if (kind is null)
                {
                    continue;
                }

                if (Base(kind.Value) is null)
                {
                    GD.PushError($"AnimeMaterials: {Paths.AnimeMaterial(kind.Value)} is missing, {source.ResourceName} stays as it is");
                    continue;
                }

                instance.SetSurfaceOverrideMaterial(surface, Derive(source, kind.Value, directory));
                converted++;
            }
        }

        return converted;
    }

    /// <summary>
    /// The anime material for <paramref name="source"/>: a copy of the shared one of its kind
    /// with the source's colour and albedo texture and any sidecar textures found in
    /// <paramref name="directory"/>. Cached, so the same imported material yields the same copy.
    /// </summary>
    public static ShaderMaterial Derive(Material source, AnimeSurface kind, string directory)
    {
        var key = (source, kind, directory);
        if (_derived.TryGetValue(key, out ShaderMaterial? cached))
        {
            return cached;
        }

        var material = (ShaderMaterial)Base(kind)!.Duplicate();
        material.ResourceName = source.ResourceName;
        if (source is BaseMaterial3D standard)
        {
            material.SetShaderParameter(AnimeParameters.Albedo, standard.AlbedoColor);
            if (standard.AlbedoTexture is not null)
            {
                material.SetShaderParameter(AnimeParameters.AlbedoTexture, standard.AlbedoTexture);
            }
        }

        SetSidecar(material, AnimeParameters.MasksTexture, directory, source.ResourceName + MasksSuffix);
        SetSidecar(material, AnimeParameters.FaceShadowTexture, directory, source.ResourceName + FaceShadowSuffix);
        SetSidecar(material, AnimeParameters.LinesTexture, directory, source.ResourceName + LinesSuffix);
        material.SetMeta(_kindMeta, (int)kind);
        _derived[key] = material;
        return material;
    }

    /// <summary>
    /// Sets the appearance tint of every <paramref name="kind"/> surface under
    /// <paramref name="root"/> and returns how many surfaces took it. See <see cref="Own"/>.
    /// </summary>
    public static int SetTint(Node root, AnimeSurface kind, Color tint)
    {
        List<ShaderMaterial> materials = Own(root, kind);
        foreach (ShaderMaterial material in materials)
        {
            material.SetShaderParameter(AnimeParameters.Tint, tint);
        }

        return materials.Count;
    }

    /// <summary>
    /// The materials of every <paramref name="kind"/> surface under <paramref name="root"/>,
    /// one entry per surface, as copies that belong to this actor alone. Derived materials
    /// are shared by every actor built from the same model, so anything that differs per
    /// actor (the appearance tint) must be set on these and never on what
    /// <see cref="Derive"/> returns. The first call swaps each shared material for a copy;
    /// the copy keeps the same shader and textures, so only the parameter block is new.
    /// </summary>
    public static List<ShaderMaterial> Own(Node root, AnimeSurface kind)
    {
        var owned = new List<ShaderMaterial>();
        var copies = new Dictionary<ShaderMaterial, ShaderMaterial>();
        foreach (MeshInstance3D instance in Meshes(root))
        {
            int count = instance.Mesh?.GetSurfaceCount() ?? 0;
            for (int surface = 0; surface < count; surface++)
            {
                if (instance.GetSurfaceOverrideMaterial(surface) is not ShaderMaterial material
                    || !material.HasMeta(_kindMeta)
                    || material.GetMeta(_kindMeta).AsInt32() != (int)kind)
                {
                    continue;
                }

                if (!material.HasMeta(_ownedMeta))
                {
                    if (!copies.TryGetValue(material, out ShaderMaterial? copy))
                    {
                        copy = (ShaderMaterial)material.Duplicate();
                        copy.SetMeta(_ownedMeta, true);
                        copies[material] = copy;
                    }

                    material = copy;
                    instance.SetSurfaceOverrideMaterial(surface, material);
                }

                owned.Add(material);
            }
        }

        return owned;
    }

    private static void SetSidecar(ShaderMaterial material, string parameter, string directory, string file)
    {
        if (directory.Length == 0)
        {
            return;
        }

        string path = $"{directory}/{file}";
        if (ResourceLoader.Exists(path) && ResourceLoader.Load<Texture2D>(path) is { } texture)
        {
            material.SetShaderParameter(parameter, texture);
        }
    }

    private static IEnumerable<MeshInstance3D> Meshes(Node root)
    {
        var stack = new Stack<Node>();
        stack.Push(root);
        while (stack.Count > 0)
        {
            Node current = stack.Pop();
            if (current is MeshInstance3D instance)
            {
                yield return instance;
            }

            foreach (Node child in current.GetChildren())
            {
                stack.Push(child);
            }
        }
    }
}

/// <summary>Uniform names of <c>shaders/anime_character.gdshader</c> that code sets (the rest are artist tuning).</summary>
public static class AnimeParameters
{
    public const string Albedo = "albedo";
    public const string AlbedoTexture = "albedo_texture";
    public const string Tint = "tint";
    public const string MasksTexture = "masks_texture";
    public const string FaceShadowTexture = "face_shadow_texture";
    public const string LinesTexture = "lines_texture";
    public const string HeadForward = "head_forward";
    public const string HeadRight = "head_right";
    public const string ShadowPush = "shadow_push";
}
