shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* What is left behind in the air by whatever moves: one great MultiMesh for the whole game (Fx.mote), each written once when it is born. The twelve numbers of its place are used for something else:
   x: where it began; y: its way (m/s); z: born, lives, size at first; origin: size at last, how it falls (or rises, under 0), how the air holds it */
#define OWN
global uniform float fxT; global uniform sampler2D fxH : filter_linear, repeat_disable; global uniform vec4 fxHB; global uniform vec3 w_side; global uniform vec4 w_sun;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap; uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D sprites : repeat_disable, filter_linear_mipmap;
varying vec2 vU; varying flat vec4 vI; varying flat vec3 vC; varying flat vec2 vL;
float land(vec2 p){ return textureLod(fxH,(p-fxHB.xy)*fxHB.zw,0.).r; }
#include "res://shaders/fx/seen.gdshaderinc"
void vertex(){
	vec3 at=MODEL_MATRIX[0].xyz, go=MODEL_MATRIX[1].xyz, l=MODEL_MATRIX[2].xyz, o=MODEL_MATRIX[3].xyz; float t=fxT-l.x, u=t/max(l.y,.001);
	vI=INSTANCE_CUSTOM; vC=COLOR.rgb; vL=vec2(u,COLOR.a); vU=UV;                                      // custom: which shape, light (1) or paint (0), how drawn out, its own number
	if(t<0.||u>=1.||l.y<=0.) VERTEX=vec3(0.,0.,9.);
	else {
		float n=vI.w, k=max(o.z,.01); vec3 p=at+go*(1.-exp(-k*t))/k; p.y-=o.y*.5*t*t; p+=.10*u*vec3(sin(t*3.+n*40.),sin(t*2.3+n*70.),cos(t*2.7+n*55.));
		if(o.y>0.) p.y=max(p.y,min(at.y,land(p.xz)+.04));
		vec3 v=(VIEW_MATRIX*vec4(p,1.)).xyz, w=mat3(VIEW_MATRIX)*(go*exp(-k*t)-vec3(0.,o.y*t,0.)); float s=max(mix(l.z,o.x,u),-v.z*.0011); vec2 c=vec2(UV.x*2.-1.,1.-UV.y*2.);
		if(vI.z>0.){ float q=length(w.xy); vec2 d=q>1e-4?w.xy/q:vec2(0.,1.); c.y*=1.+vI.z*min(q*.12,3.); c=vec2(d.y,-d.x)*c.x+d*c.y; }
		else { float a=n*6.283+t*(n-.5)*3.; float cs=cos(a), sn=sin(a); c=vec2(cs*c.x-sn*c.y,sn*c.x+cs*c.y); }
		v.xy+=c*s; VERTEX=v; vL.y*=1.-.8*way(p,s*.6,INV_VIEW_MATRIX[3].xyz)*smoothstep(.25,.6,s); if(vI.x>1.5&&vI.x<5.5) vL.y*=1.-.7*fills(s,-v.z);
	}
}
void fragment(){
	float S=vI.x, u=vL.x; vec2 cell=vec2(mod(S,4.),floor(S/4.)), q=textureLod(sprites,(cell+clamp(vU,.01,.99))/4.,textureQueryLod(sprites,vU/4.).x).rg;
	float eats=(S>1.5&&S<5.5)?1.:0., n=textureLod(noise,vU*.32+vI.w*7.3,0.).g, d=q.g*mix(1.,smoothstep(u*1.15-.22,u*1.15+.10,n*.62+q.g*.5),eats);
	vec4 z=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,textureLod(deep,SCREEN_UV,0.).r,1.); d*=smoothstep(0.,.08,u)*(1.-smoothstep(.6,1.,u))*vL.y*clamp((VERTEX.z-z.z/z.w)/(eats>0.?.6:.15),0.,1.)*smoothstep(.5,2.2,-VERTEX.z);
	float v=q.r*mix(1.1,.45,u); vec3 c=mix(vC*vC*.55,vC,smoothstep(.02,.5,v)); c=mix(c,mix(vC,vec3(1.),.72)*1.35,smoothstep(.5,1.,v)*vI.y); if(vI.y<.05) c=vC*(.35+.9*q.r); c*=mix(min(w_side*1.1+w_sun.rgb*.7,vec3(1.1)),vec3(1.),smoothstep(0.,.30,vI.y));      // dust is dark in the evening
	if(S>3.5&&S<5.5) d*=low((INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=c*d; ALPHA=d*(1.-vI.y);
}
