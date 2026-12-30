shader_type spatial;
render_mode unshaded, blend_add, shadows_disabled, depth_draw_never;
// Laid over a piece that springs out of a body (src/combat/drops.gd): it shines in the colour of its rarity by itself, whatever the sun does; strongest at its edges, so that it stands out from leaves behind it.
uniform vec3 hue : source_color = vec3(1.0);
instance uniform float much = 1.0;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.4);
	ALBEDO = hue * (0.07 + 0.80 * rim) * much;
	ALPHA = 1.0;
}
