shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
// A bubble under water (src/combat/dive.gd), turned to the eye: a bright rim, a glint, hardly anything between.

void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}

void fragment() {
	vec2 q = (UV - 0.5) * 2.0;
	float d = length(q);
	float rim = smoothstep(0.55, 0.9, d) * smoothstep(1.0, 0.93, d);
	float glint = smoothstep(0.28, 0.12, length(q - vec2(-0.36, -0.38)));
	ALBEDO = mix(vec3(0.62, 0.90, 1.0), vec3(1.0), glint);
	ALPHA = clamp(rim * 0.8 + glint * 0.9 + 0.12 * step(d, 0.93), 0.0, 1.0);
}
