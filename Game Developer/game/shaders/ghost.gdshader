shader_type spatial;
render_mode unshaded, blend_add, depth_draw_opaque, cull_back, shadows_disabled;
/* the ghosts of the Ancestors, and he himself as he blinks (src/combat/called.gd): a body of light, brightest at its rim, thinning toward its feet. show: 0 gone, 1 there */
uniform vec3 hue : source_color = vec3(.55,.80,1.);
uniform float show = 1.;
global uniform float w_time;
varying vec3 vL;
void vertex(){ vL=VERTEX; }
void fragment(){
	float rim=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),1.6);
	float low=smoothstep(-.1,.9,vL.y), wave=.85+.15*sin(vL.y*9.-w_time*4.);
	ALBEDO=hue*(.22+1.25*rim)*wave*low;
	ALPHA=clamp(show,0.,1.);
}
