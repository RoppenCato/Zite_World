shader_type canvas_item;
// The bows round him (src/ui/vitals.gd): health and under it rage or mana at his left, his next strike at his right. Glass, a fine line of gold, and light in it. All in units of the glass. After the bows of Robin's survival game.

uniform vec2 box;              // how large this piece of the glass is; he stands in its middle
uniform float r = 110.0;       // how far from him the bow of health runs
uniform float reach = 70.0;    // half as long as it is
uniform vec4 now;              // health, what was his before the blow, power, the strike: 0 to 1
uniform vec4 seen;             // how much is seen of health, of power, of the strike; w: a beat of light on health
uniform vec4 more;             // what shields him, of his health; how brightly the strike is ready; how low he is (0 to 1); w: time
uniform vec3 health : source_color = vec3(0.24, 0.80, 0.42);
uniform vec3 power : source_color = vec3(0.94, 0.33, 0.23);
uniform vec3 strike : source_color = vec3(1.0, 0.94, 0.75);

float grain(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(0.0, 1.0, fract(p));
	vec4 h = fract(sin(vec4(dot(i, vec2(12.99, 78.2)), dot(i + vec2(1, 0), vec2(12.99, 78.2)), dot(i + vec2(0, 1), vec2(12.99, 78.2)), dot(i + 1.0, vec2(12.99, 78.2)))) * 43758.5);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

// q: along the bow (up is more) and across it (outward is more), from its middle. It grows slim to its ends.
float band(vec2 q, float w, float l) {
	float h = w * 0.5 * (1.0 - 0.62 * pow(clamp(abs(q.x) / l, 0.0, 1.0), 2.6));
	return length(vec2(max(abs(q.x) - l + h, 0.0), q.y)) - h;
}

vec4 over(vec4 a, vec4 b) {      // b laid on a
	float o = b.a + a.a * (1.0 - b.a);
	return vec4((b.rgb * b.a + a.rgb * a.a * (1.0 - b.a)) / max(o, 0.0001), o);
}

vec4 bow(vec2 q, float w, float l, float u, float was, float cover, vec3 hue, float lit) {
	float d = band(q, w, l);
	float one = max(fwidth(q.y), 0.4) * 0.8;
	float x = (q.x + l) / (2.0 * l);
	float edge = max(fwidth(x), 0.001);
	float full = smoothstep(edge, -edge, x - u) * step(0.002, u);
	vec4 c = vec4(0.02, 0.03, 0.12, 0.42 * smoothstep(8.0, 0.0, d - 1.0));                 // a breath of night round it, for snow and sky
	c = over(c, vec4(hue * 1.15, (0.30 + 0.35 * lit) * full * smoothstep(9.0, 0.0, d)));      // its light on the air
	c = over(c, vec4(0.05, 0.07, 0.24, 0.92 * smoothstep(one, -one, d - 2.0)));
	c = over(c, vec4(0.96, 0.82, 0.50, 0.85 * smoothstep(one, -one, abs(d - 1.7) - 0.45)));    // the line of gold
	float in_ = smoothstep(one, -one, d);
	float side = clamp(q.y / w + 0.5, 0.0, 1.0);
	c = over(c, vec4(1.0, 0.97, 0.90, 0.75 * in_ * smoothstep(edge, -edge, x - was) * step(0.002, was)));
	float g = grain(vec2(q.x * 0.10 - more.w * 0.5, q.y * 0.5)) - 0.5;      // it moves in there, slowly
	vec3 fill = mix(hue * 0.62, hue * 1.12, smoothstep(0.0, 0.75, side)) * (1.0 + 0.24 * g);
	fill = mix(fill, vec3(1.0), 0.55 * smoothstep(0.24, 0.0, abs(side - 0.72)) * (0.65 + 0.35 * g) + 0.35 * lit);
	c = over(c, vec4(fill, in_ * full));
	c = over(c, vec4(0.82, 0.93, 1.0, 0.95 * in_ * smoothstep(0.62, 0.78, side) * smoothstep(edge, -edge, x - cover) * step(0.002, cover)));
	c = over(c, vec4(1.0, 1.0, 0.94, 0.95 * in_ * smoothstep(1.8, 0.3, abs(x - u) * 2.0 * l) * step(0.006, u) * step(u, 0.994)));      // where it ends
	return c;
}

void fragment() {
	vec2 p = UV * box - box * 0.5;
	float far = length(p) - r;
	vec4 c = vec4(0.0);
	if (p.x < 0.0) {
		float a = -atan(p.y, -p.x) * r;      // it fills from below
		vec3 h = mix(health, vec3(1.0, 0.36, 0.26), more.z);
		vec4 one = bow(vec2(a, far - 4.0), 10.5, reach, now.x, now.y, more.x, h, seen.w);
		vec4 two = bow(vec2(a, far + 9.5), 7.0, reach * 0.90, now.z, 0.0, 0.0, power, 0.0);
		one.a *= seen.x;
		two.a *= seen.y;
		c = over(two, one);
	} else {
		c = bow(vec2(-atan(p.y, p.x) * r, far), 6.5, reach * 0.80, now.w, 0.0, 0.0, strike, more.y);
		c.a *= seen.z;
	}
	COLOR = c;
}
