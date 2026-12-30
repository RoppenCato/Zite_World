shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* Fire that stands: cards with a tongue on each, eaten from above by the air that rises through it (after the starter's flame, which was made with care). CUSTOM0: where the card stands (x, z), its own number, how high it is. */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 F = vec4(1.,1.,.0,.0);      // how wide it stands, how tall; bent by the way it goes (world x, z: m)
varying vec2 v0; varying flat float k; varying flat float vB;
void vertex(){
	vec4 a=CUSTOM0; v0=vec2(UV.x,1.-UV.y); k=a.z; vB=0.; if(dead()) VERTEX=vec3(0.,0.,9.);
	else { float g=when.y>0.?smoothstep(0.,.10,part01())*(1.-smoothstep(.6,1.,part01())):coming(.35)*(.25+.75*going()); vec3 c=(MODEL_MATRIX*vec4(a.x*F.x,0.,a.y*F.x,1.)).xyz; float s=length(MODEL_MATRIX[0].xyz); vec3 r=vec3(VIEW_MATRIX[0].x,VIEW_MATRIX[1].x,VIEW_MATRIX[2].x); float h=v0.y; { vec3 eye=INV_VIEW_MATRIX[3].xyz; vB=max(way(c,F.x*.3*s,eye),fills(F.y*.5*s,distance(c,eye))); } g*=1.-.5*vB;
		c+=r*(v0.x-.5)*(.55+.45*a.w)*F.x*1.25*s; c.y+=(h*a.w*F.y*g-.04)*s; c.xz+=F.zw*h*h; VERTEX=(VIEW_MATRIX*vec4(c,1.)).xyz; }
}
void fragment(){
	float y=v0.y, t=age()*(.62+k*.25)+k*9.;
	float n1=texture(noise,vec2(k*3.1+.1,y*.13-t*.42)).r-.5, n2=texture(noise,vec2(v0.x*.17+k*1.7,y*.21-t*.80)).g-.5, n3=texture(noise,vec2(v0.x*.46+k*2.3,y*.40-t*1.45)).r-.5, n4=texture(noise,vec2(v0.x*.95+k*5.1,y*.80-t*2.2)).a-.5;
	float lean=n1*1.3*y+n2*.9*y*y; lean/=1.+.8*abs(lean); float x=(v0.x-.5)*2.+lean, w=.66*pow(max(1.-y,0.),.72)*smoothstep(-.16,.20,y)+.02, d=1.-abs(x)/w;
	float h=d*(1.-.30*y)+(n2*1.5+n3*1.1)*smoothstep(.02,.65,y)+n4*.6*y-.62*y*y; h*=1.-smoothstep(.72,1.,abs(v0.x-.5)*2.); h=min(h,(1.-y)*3.2);
	float ft=smoothstep(.02,.28,y+n2*.12), al=smoothstep(.015,.26,h)*mix(.15,1.,ft)*smoothstep(0.,.08,y)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.10)*near(VERTEX.z);
	float v=clamp(h*mix(1.15,.55,smoothstep(.12,.85,y))*mix(.5,1.,ft),0.,1.); al*=1.-.6*vB; PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(v)*al*c2.a; ALPHA=al*c2.a*(1.-lit());
}
