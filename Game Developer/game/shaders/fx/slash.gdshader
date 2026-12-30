shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled;
/* A stroke of the brush bent into an arc that lies in its own level (x, z), +z ahead: cleaves, claws, whirling steel. The head runs, the tail thins out behind it. UV: x along, y from the inner side to the edge. */
#include "res://shaders/fx/fx.gdshaderinc"
uniform sampler2D streak : repeat_enable, filter_linear_mipmap;
instance uniform vec4 S = vec4(-1.4,1.4,1.,2.);   // from this angle to that (0 ahead, along +x positive), inner and outer radius
instance uniform vec4 Y = vec4(0.,.55,.5,0.);     // how high it climbs on its way (m), which part of its life the head runs, how long the tail is (0..1 of the way), how much its edge stands up (m)
instance uniform vec4 Z = vec4(0.,1.,0.,0.);      // its own number; how it widens over its life; 1: a crescent, thin at both ends; how much fire eats it
varying float vH;
void vertex(){
	if(dead()) VERTEX=vec3(0.);
	else { float u=clamp(part01(),0.,1.), a=mix(S.x,S.y,UV.x), e=mix(1.,Z.y,1.-sq(1.-u)), r=mix(S.z,S.w,UV.y)*e; if(Z.z>.5) r=mix(S.w,S.z,(1.-UV.y)*sin(UV.x*PI))*e; VERTEX=vec3(sin(a)*r,Y.x*(UV.x-.5)+Y.w*UV.y*UV.y,cos(a)*r); }
	float u=part01(); vH=clamp(u/max(Y.y,.01),0.,1.); vH=1.-pow(max(1.-vH,0.),1.8);
}
void fragment(){
	float u=part01(), h=vH*(1.+Y.z), x=UV.x, back=(h-x-.045*sq(1.-UV.y)-.05*smoothstep(.80,1.,UV.y))/max(Y.z,.01); float on=smoothstep(0.,.07,back)*smoothstep(1.,.25,back); vec2 s=texture(streak,vec2(1.-back*.8,UV.y*.9+.05+Z.x)).rg; float n=texture(noise,vec2(x*2.2+Z.x,UV.y*.4+Z.x)).g;
	float edge=smoothstep(.70,.93,UV.y)*smoothstep(1.,.965,UV.y), in_=smoothstep(0.,.75,UV.y)*smoothstep(1.,.96,UV.y); float d=on*(in_*(.22+.95*s.g*s.g)+edge*.95); d*=mix(1.,smoothstep(u*1.2-.25,u*1.2+.1,n),Z.w); if(Z.z>.5) d*=smoothstep(0.,.10,x)*smoothstep(1.,.90,x);
	float v=clamp(edge*.95*(1.-back*.5)+s.r*.75*in_*(1.-back*.45)+smoothstep(.12,.0,back)*.35,0.,1.);
	d=clamp(d*(1.-smoothstep(.70,1.,u))*going()*near(VERTEX.z)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.12),0.,1.); PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(v)*d*c2.a; ALPHA=d*c2.a*(1.-lit());
}
