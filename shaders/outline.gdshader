// Inverted-hull outline (issues #27, #106): the second pass of the toon and
// anime character materials. The mesh is drawn again with front faces culled
// and every vertex pushed outwards on screen, so the back faces show as a
// contour around the silhouette. The push is measured in pixels, so the line
// keeps its weight as the camera moves; two limits in metres stop it from
// vanishing on a close-up or swallowing a distant object. Colour, weight and
// limits are per material resource (shaders/materials/outline*.tres).
// Hard-edged meshes (kit cubes) show small gaps at the corners; smooth-shaded
// characters and props are continuous.
shader_type spatial;
render_mode cull_front, unshaded, depth_draw_opaque, shadows_disabled;

// direction.md palette: outline / dark fabric #293344.
uniform vec4 outline_color : source_color = vec4(0.161, 0.2, 0.267, 1.0);
// Line weight in pixels of a 1080-pixel-high picture; it scales with the
// window, so the line is the same fraction of the picture at any resolution.
uniform float width_px : hint_range(0.0, 8.0, 0.1) = 2.0;
// Limits on the weight in metres. Below min_width the line would be too thin
// for the object (close-ups): it then grows on screen as the camera closes in.
// Above max_width it would be too fat for the object (far away): it then thins.
uniform float min_width : hint_range(0.0, 0.05, 0.0005) = 0.004;
uniform float max_width : hint_range(0.0, 0.2, 0.001) = 0.03;
// Moves the hull away from the camera by this many metres. The silhouette
// line stays; lines inside the shape (between hair clumps, in folds) hide
// behind the surface in front of them.
uniform float depth_push : hint_range(0.0, 0.1, 0.001) = 0.0;

// Height of the reference picture for width_px.
const float REFERENCE_HEIGHT = 1080.0;

void vertex() {
	if (IN_SHADOW_PASS) {
		// The hull is a contour, not a solid: it must not cast. Left in the shadow
		// map it also undoes shadow_push on the pass it outlines (issue #105).
		VERTEX = vec3(0.0);
	} else {
		vec3 view_pos = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 view_normal = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);

		// Metres covered by one reference pixel at this vertex. A perspective
		// camera spreads with depth; an orthogonal one does not.
		bool perspective = PROJECTION_MATRIX[3][3] == 0.0;
		float depth = perspective ? max(-view_pos.z, 0.05) : 1.0;
		float metres_per_px = 2.0 * depth / (abs(PROJECTION_MATRIX[1][1]) * REFERENCE_HEIGHT);
		float width = clamp(width_px * metres_per_px, min(min_width, max_width), max_width);

		// Push across the screen, not along the normal: a normal leaning towards
		// or away from the camera would otherwise give a thinner line.
		vec2 across = view_normal.xy / max(length(view_normal.xy), 0.5);
		view_pos.xy += across * width;
		view_pos.z -= depth_push;
		POSITION = PROJECTION_MATRIX * vec4(view_pos, 1.0);
	}
}

void fragment() {
	ALBEDO = outline_color.rgb;
}
