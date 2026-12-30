shader_type canvas_item;
// The cloud over what he has not walked, on the great map (src/ui/map_page.gd). It lies on the land and drifts a little, and its edge is torn by its own shape. On the page of a land it hides the
// ground; on the world the lands keep their colours, a little quieter, with clouds lying on parts of them, and it lifts from the land under the pointer. Owner: Vera.
uniform sampler2D hidden : repeat_disable, filter_linear;      // white: he has not been there; the whole land
uniform sampler2D under : repeat_disable, filter_linear;       // white: the land under the pointer
uniform sampler2D cloud : repeat_enable, filter_linear_mipmap; // red: how thick, green: how it is lit
uniform vec4 see = vec4(-1536.0, -1536.0, 3072.0, 3072.0);     // the piece of the land on the glass: x, z, wide, high, in metres
uniform float wide = 3072.0;
uniform float cells = 96.0;
uniform float much = 0.94;
uniform float thin = 0.0;                                      // 1: the land he is in; the ground can be guessed between the puffs
uniform float world = 0.0;                                     // 1: the world's page
uniform float lift = 0.0;                                      // how far it has lifted from the land under the pointer
uniform vec3 lit : source_color = vec3(1.0, 0.985, 0.955);
uniform vec3 dim : source_color = vec3(0.60, 0.67, 0.84);
uniform vec3 quiet : source_color = vec3(0.34, 0.38, 0.56);

// Between the squares without corners.
float soft(sampler2D t, vec2 p) {
	p = p * cells - 0.5;
	vec2 i = floor(p), f = p - i;
	vec2 a = f * f, b = a * f;
	vec2 w0 = (1.0 - f) * (1.0 - f) * (1.0 - f) / 6.0, w3 = b / 6.0;
	vec2 w1 = (4.0 - 6.0 * a + 3.0 * b) / 6.0, w2 = 1.0 - w0 - w1 - w3;
	vec2 g0 = w0 + w1, g1 = w2 + w3;
	vec2 h0 = (i - 1.0 + w1 / g0 + 0.5) / cells, h1 = (i + 1.0 + w3 / g1 + 0.5) / cells;
	return (texture(t, h0).r * g0.x + texture(t, vec2(h1.x, h0.y)).r * g1.x) * g0.y + (texture(t, vec2(h0.x, h1.y)).r * g0.x + texture(t, h1).r * g1.x) * g1.y;
}

void fragment() {
	vec2 m = see.xy + UV * see.zw;
	vec2 p = m / wide + 0.5;
	float k = mix(1.0, 1.7, world);      // from farther off the puffs are larger on the land
	vec2 far = texture(cloud, m / (1250.0 * k) + TIME * vec2(0.0032, 0.0010)).rg;
	vec2 near = texture(cloud, m / (470.0 * k) + vec2(0.37, 0.11) + TIME * vec2(-0.0022, 0.0034)).rg;
	float n = far.r * 0.66 + near.r * 0.34;
	float light = smoothstep(0.24, 0.78, far.g * 0.58 + near.g * 0.42);
	vec2 e = min(p, 1.0 - p);
	vec2 rim = smoothstep(vec2(-0.034), vec2(0.004), e + (n - 0.5) * 0.24);      // past the edge of the world it goes on a little, and is torn there: the painted peaks stand out over it
	float h = soft(hidden, p) * rim.x * rim.y;
	float page = smoothstep(0.34, 0.74, h + (n - 0.5) * 0.7);
	float edge = 1.0 - smoothstep(0.03, 0.20, min(e.x, e.y));      // more of it lies round the edges of the world
	float up = 1.0 - lift * smoothstep(0.35, 0.65, soft(under, p));
	float seen = smoothstep(0.35, 0.65, h) * up;
	float parts = smoothstep(0.0, 0.17, n - mix(0.60, 0.40, edge)) * seen;
	float body = mix(0.30, 0.74, smoothstep(0.24, 0.62, n));
	float whole = mix(page * much, parts * 0.90, world);
	float a = mix(whole, page * body, thin);
	float still = world * seen * smoothstep(-0.03, 0.02, min(e.x, e.y)) * 0.15;      // the quieter colour under the clouds
	vec3 c = mix(dim, lit, light * smoothstep(0.0, 0.75, whole));      // thin at its edge, and there in shade
	float all = a + still * (1.0 - a);
	COLOR = vec4((c * a + quiet * still * (1.0 - a)) / max(all, 0.001), all * COLOR.a);
}
