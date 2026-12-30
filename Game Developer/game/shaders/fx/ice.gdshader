shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
/* Crystals: faces, a light within, a rim. They shoot up one after the other out of the ground and go to glittering dust. CUSTOM0: the foot of its crystal, and a number by lot. */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 S = vec4(.18,.25,0.,.8);      // how quickly one grows (s), spread over so long (s); 1: it does not grow, it is there; how it glows within
varying vec3 vP; varying flat float vN; varying float vT;
void vertex(){
	if(dead()) VERTEX=vec3(0.);
	else { vec3 f=CUSTOM0.xyz; float t=(age()-CUSTOM0.w*S.y)/S.x, g=clamp(t,0.,1.); g=S.z>.5?1.:1.-pow(max(1.-g,0.),3.)+.14*sin(g*PI)*(1.-g); vT=length(VERTEX-f); vP=VERTEX; vN=CUSTOM0.w; VERTEX=f+(VERTEX-f)*g; }
}
void fragment(){
	float u=part01(), f=1.-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.,1.); vec3 n=(INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz; float s=texture(noise,vP.xy*.35+vP.zy*.22+vN*3.).b, c=texture(noise,vP.xz*.9+vP.y*.5+vN).g;
	float gone=max(when.y>0.?smoothstep(.70,1.,u):0.,smoothstep(when.w,when.w+when.z,fxT)); if(c*.8+.1<gone*1.05) discard;
	float v=.24+.26*n.y+.14*n.x+pow(max(f,0.),2.2)*.62+s*s*.30*S.w+clamp(vT*.22,0.,.25); v+=smoothstep(.10,.0,c*.8+.1-gone*1.05)*step(.001,gone)*.7;
	ALBEDO=ramp(clamp(v,0.,1.));
}
