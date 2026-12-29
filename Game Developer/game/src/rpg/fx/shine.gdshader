shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Everything of light the role-playing kit lays in the world (src/rpg/shine.gd). way: 0 a ring that runs out over the ground, 1 a pool that swells and dies, 2 a pillar round him, 3 a crescent that sweeps,
// 4 the thin light over a thing on the ground, 5 a ball, 6 a streak behind what flies, 7 the ring round a place that is about to be struck, 8 the cut of a blade, 9 the ring of a blunt blow.  age: 0 to 1, but for 4 and 5, where it is seconds.
uniform vec4 hue : source_color = vec4(1.0, 0.8, 0.4, 1.0);
uniform float age = 0.0;
uniform float power = 1.0;
uniform int way = 0;

void fragment() {
	float x = UV.x;
	float y = UV.y;
	float a = 0.0;
	float core = 0.0;                       // how much of it is nearly white
	if (way == 0) {
		float out_ = 1.0 - pow(1.0 - age, 3.0);
		float d = y - out_ * 0.94;
		float w = mix(0.16, 0.045, age);
		a = smoothstep(w, 0.0, abs(d));
		core = a * a;
		a += (d < 0.0 ? exp(d * 7.0) : 0.0) * 0.45 * (0.7 + 0.3 * sin(x * TAU * 18.0 + age * 5.0));
		a *= pow(1.0 - age, 1.3);
	} else if (way == 1) {
		float up = smoothstep(0.0, 0.16, age) * (1.0 - smoothstep(0.35, 1.0, age));
		a = (1.0 - smoothstep(0.55, 1.0, y)) * (0.45 + 0.55 * smoothstep(0.35, 0.9, y));
		a *= 0.75 + 0.25 * sin(x * TAU * 9.0 + y * 9.0 - age * 16.0);
		core = smoothstep(0.5, 0.0, y) * up;
		a = (a + core * 0.6) * up;
	} else if (way == 2) {
		float up = smoothstep(0.0, 0.12, age) * (1.0 - smoothstep(0.45, 1.0, age));
		float h = 1.0 - y;                  // 0 at the ground
		a = pow(1.0 - h, 1.7) * (0.55 + 0.45 * sin(x * TAU * 11.0 + sin(h * 6.0) * 0.8)) * up;
		a *= 0.7 + 0.3 * sin((h * 3.0 - age * 5.0) * TAU);
		core = pow(1.0 - h, 6.0) * up * 0.6;
	} else if (way == 3) {
		float head = age * 1.35;
		float d = head - x;
		a = d > 0.0 ? exp(-d * 5.0) : smoothstep(-0.05, 0.0, d);
		float edge = smoothstep(0.0, 0.75, y) * (1.0 - smoothstep(0.93, 1.0, y));
		a *= edge * edge * (1.0 - smoothstep(0.7, 1.0, age));
		core = a * smoothstep(0.75, 0.93, y);
	} else if (way == 4) {
		float h = 1.0 - y;
		a = (1.0 - smoothstep(0.0, 0.5, abs(x - 0.5))) * pow(1.0 - h, 1.4) * smoothstep(0.0, 0.05, h) * (0.80 + 0.20 * sin(age * 2.6));
		a *= a;
		core = a * (1.0 - smoothstep(0.0, 0.14, abs(x - 0.5)));
	} else if (way == 5) {
		float d = length(UV - vec2(0.5)) * 2.0;
		a = pow(max(0.0, 1.0 - d), 2.0);
		core = smoothstep(0.45, 0.0, d);
	} else if (way == 6) {
		float d = abs(x - 0.5) * 2.0;
		a = pow(1.0 - d, 2.0) * pow(1.0 - y, 1.5);
		core = pow(1.0 - d, 5.0) * pow(1.0 - y, 3.0);
	} else if (way == 8) {
		float bow = (y - 0.36) - 0.30 * (4.0 * x * (1.0 - x) - 0.5);      // it is bent a little, as a swing is
		float thick = 0.30 * pow(max(0.0, sin(x * PI)), 0.75) * (1.0 - 0.75 * smoothstep(0.15, 1.0, age));
		float d = abs(bow) / max(0.001, thick);
		a = (1.0 - smoothstep(0.35, 1.0, d)) * smoothstep(-0.10, 0.05, 0.62 + age * 6.0 - x);
		core = 1.0 - smoothstep(0.0, 0.55, d);
		a *= 1.0 - smoothstep(0.35, 1.0, age);
	} else if (way == 9) {
		float d = length(UV - vec2(0.5)) * 2.0;
		float r = 0.35 + 0.55 * (1.0 - pow(1.0 - age, 2.0));
		a = (1.0 - smoothstep(0.0, mix(0.22, 0.06, age), abs(d - r))) * (1.0 - age) + max(0.0, 0.5 - d) * 1.4 * (1.0 - smoothstep(0.0, 0.4, age));
		core = a * a;
	} else {
		float d = abs(y - 0.93);
		a = smoothstep(0.05, 0.0, d) + (1.0 - smoothstep(0.0, 0.93, y)) * 0.0 + smoothstep(age, age - 0.12, y) * 0.30 * step(y, 0.93);
	}
	vec3 c = mix(hue.rgb, vec3(1.0, 0.98, 0.94), clamp(core, 0.0, 1.0) * 0.75);
	ALBEDO = c * power;
	ALPHA = clamp(a * hue.a, 0.0, 1.0);
}
