// Anime character shader (issue #105): the shading the benchmark character is
// judged under. Two-step ramp with a coloured shade, an artist mask texture, a
// face shadow map, a hair highlight band and a rim light. One shader, four
// material resources in shaders/materials/ (anime_skin, anime_face, anime_hair,
// anime_cloth) that turn the face map and the hair band on and carry the
// numbers; src/Rendering/AnimeMaterials.cs derives one copy per glTF material
// named anime_<kind>_*. The artist's textures and every parameter are specified
// in shaders/anime-character-spec.md. Forward+ only.
shader_type spatial;
render_mode cull_back, depth_draw_opaque;

group_uniforms surface;
// Base colour; multiplies albedo_texture. Copied from the glTF material.
uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D albedo_texture : source_color, hint_default_white, filter_linear_mipmap;
// Appearance tint (skin tone, hair colour, accent colour), applied where the
// masks texture's alpha is 1. White leaves the texture as painted.
uniform vec4 tint : source_color = vec4(1.0);
// R shade mask, G highlight mask, B rim mask, A tint mask. Linear data, not colour.
uniform sampler2D masks_texture : hint_default_white, filter_linear_mipmap;

group_uniforms lines;
// Painted inner lines (issue #106): R of the lines texture is how much of the
// pixel is line. Lines take line_color and ignore light, like the outline.
uniform sampler2D lines_texture : hint_default_black, filter_linear_mipmap;
uniform vec4 line_color : source_color = vec4(0.161, 0.2, 0.267, 1.0);

group_uniforms ramp;
// n·l at which the surface turns from shade to lit (-1 to 1). 0 is the
// geometric terminator; positive values give more shade.
uniform float lit_threshold : hint_range(-1.0, 1.0) = 0.05;
// Half-width of the blend between the two steps; 0 is a hard edge.
uniform float ramp_softness : hint_range(0.0, 0.5) = 0.015;
// Colour the base is multiplied by in shade. Warm for skin, cool for cloth.
uniform vec4 shade_color : source_color = vec4(0.62, 0.64, 0.82, 1.0);
// How much cast shadows from the sun darken the surface into shade.
uniform float shadow_strength : hint_range(0.0, 1.0) = 1.0;

group_uniforms shadow_casting;
// Metres this surface is moved away from the sun while the sun's shadow map is
// drawn. On hair it drops the fringe's shadow behind the face, and the shadow
// still reaches the shoulders and the ground. 0 leaves the shadow where it is.
uniform float shadow_push : hint_range(0.0, 0.5, 0.005) = 0.0;

group_uniforms face;
// Replaces the normal-based ramp with the painted face shadow map.
uniform bool use_face_shadow_map = false;
uniform sampler2D face_shadow_texture : hint_default_white, filter_linear, repeat_disable;
uniform float face_softness : hint_range(0.0, 0.2) = 0.01;
// World-space head axes, set per instance by the engine from the Head bone.
// Left at zero, the mesh's own forward (-Z) and right (+X) are used.
instance uniform vec3 head_forward = vec3(0.0);
instance uniform vec3 head_right = vec3(0.0);

group_uniforms highlight;
// The band across the hair ("angel ring"), masked by the masks texture's G.
uniform bool use_hair_highlight = false;
uniform vec4 highlight_color : source_color = vec4(1.0, 0.97, 0.90, 1.0);
uniform float highlight_strength : hint_range(0.0, 2.0) = 0.6;
// Where the band sits: the up component of the normal it follows, from the
// crown (1) to the hair line at the widest point of the head (0).
uniform float highlight_height : hint_range(-1.0, 1.0) = 0.45;
// Half-thickness of the band and the softness of its edges, in the same unit.
uniform float highlight_width : hint_range(0.0, 0.5) = 0.05;
uniform float highlight_softness : hint_range(0.0, 0.2) = 0.01;
// How far the band slides up and down as the view and the light move; 0 pins it.
uniform float highlight_follow : hint_range(0.0, 1.0) = 0.3;

group_uniforms rim;
// Thin lift along the silhouette on the lit side, masked by the masks texture's B.
uniform vec4 rim_color : source_color = vec4(1.0, 0.98, 0.92, 1.0);
uniform float rim_strength : hint_range(0.0, 2.0) = 0.25;
uniform float rim_width : hint_range(0.0, 1.0) = 0.2;
uniform float rim_softness : hint_range(0.0, 0.3) = 0.04;

// Head axes in view space, for the face map and the hair band.
varying vec3 v_forward;
varying vec3 v_right;
varying vec3 v_up;
// Mask and face map samples, read in fragment() and used per light.
varying vec3 v_masks;
varying vec2 v_face;
varying float v_line;

void vertex() {
	if (IN_SHADOW_PASS && shadow_push > 0.0) {
		VERTEX += (inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, -shadow_push, 0.0)).xyz;
	}

	vec3 forward = length(head_forward) > 0.001 ? head_forward : -MODEL_MATRIX[2].xyz;
	vec3 right = length(head_right) > 0.001 ? head_right : MODEL_MATRIX[0].xyz;
	forward = normalize(forward);
	right = normalize(right);
	v_forward = (VIEW_MATRIX * vec4(forward, 0.0)).xyz;
	v_right = (VIEW_MATRIX * vec4(right, 0.0)).xyz;
	v_up = (VIEW_MATRIX * vec4(cross(right, forward), 0.0)).xyz;
}

void fragment() {
	vec4 tex = texture(albedo_texture, UV);
	vec4 masks = texture(masks_texture, UV);
	v_line = texture(lines_texture, UV).r;
	// A line pixel has no surface colour left to light; its colour is emitted.
	ALBEDO = albedo.rgb * tex.rgb * mix(vec3(1.0), tint.rgb, masks.a) * (1.0 - v_line);
	EMISSION = line_color.rgb * v_line;
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	SPECULAR = 0.0;
	v_masks = masks.rgb;
	// The map is painted for light from the character's left; the mirrored
	// sample serves light from the right.
	v_face = vec2(
		texture(face_shadow_texture, UV).r,
		texture(face_shadow_texture, vec2(1.0 - UV.x, UV.y)).r);
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float lit = smoothstep(lit_threshold - ramp_softness, lit_threshold + ramp_softness, ndl);

	if (use_face_shadow_map) {
		// Light direction around the head, flattened onto its horizontal plane:
		// 0 = straight ahead of the face, 1 = straight behind.
		vec2 around = vec2(dot(LIGHT, normalize(v_right)), dot(LIGHT, normalize(v_forward)));
		around = normalize(around + vec2(0.0, 0.0001));
		float turn = acos(clamp(around.y, -1.0, 1.0)) / PI;
		float map = around.x > 0.0 ? v_face.y : v_face.x;
		lit = smoothstep(turn - face_softness, turn + face_softness, map);
	}

	lit *= v_masks.r;
	float reach = ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		// The sun's cast shadow pushes the surface into shade; it never goes darker.
		lit *= mix(1.0, ATTENUATION, shadow_strength);
		reach = 1.0;
	}

	// LIGHT_COLOR carries energy × PI, so / PI makes the lit step match a
	// Lambert surface facing the same light.
	vec3 light = LIGHT_COLOR / PI * reach;
	DIFFUSE_LIGHT += mix(shade_color.rgb, vec3(1.0), lit) * light;

	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = smoothstep(1.0 - rim_width, 1.0 - rim_width + rim_softness + 0.0001, 1.0 - facing);
	SPECULAR_LIGHT += (1.0 - v_line) * rim * lit * v_masks.b * rim_strength * rim_color.rgb * light;

	if (use_hair_highlight) {
		// A ring at a fixed height of the head: the band follows the normals whose
		// up component equals highlight_height, and slides with the half vector
		// so it moves a little as the camera or the light does.
		vec3 up = normalize(v_up);
		vec3 half_dir = normalize(VIEW + LIGHT);
		float centre = highlight_height + highlight_follow * (dot(half_dir, up) - 0.5);
		float offset = abs(dot(NORMAL, up) - centre);
		float band = 1.0 - smoothstep(highlight_width, highlight_width + highlight_softness + 0.0001, offset);
		// Fades out towards the silhouette, where the rim takes over.
		band *= smoothstep(0.1, 0.4, facing);
		SPECULAR_LIGHT += (1.0 - v_line) * band * lit * v_masks.g * highlight_strength * highlight_color.rgb * light;
	}
}
