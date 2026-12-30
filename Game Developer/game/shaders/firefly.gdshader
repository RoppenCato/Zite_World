shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// A firefly by him (src/combat/brews.gd): a small hot body and its glow, turned to the eye. Custom data: x how bright now, y its colour.

varying float lit;
varying vec3 hue;

void vertex() {
	lit = INSTANCE_CUSTOM.x;
	hue = mix(vec3(1.0, 0.78, 0.26), vec3(0.78, 1.0, 0.36), INSTANCE_CUSTOM.y * 0.8);
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float body = smoothstep(0.20, 0.10, d);
	float glow = pow(max(0.0, 1.0 - d), 2.6);
	ALBEDO = (mix(hue, vec3(1.0, 1.0, 0.85), body) * body * 1.5 + hue * glow * 0.8) * lit;
	ALPHA = 1.0;
}
