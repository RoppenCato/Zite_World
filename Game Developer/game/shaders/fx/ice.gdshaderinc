/* Crystals: faces, a light within, a rim and edges that glitter. They shoot up one after the other out of the ground and go to glittering dust. CUSTOM0: the foot of its crystal, and a number by lot. UV: how far across its face, and how wide that is there, +2 (fx_mesh.gd `edged`).
   What stands between the eye and her, or him whom she has chosen, stays low; as glass it is thin there too. ice.gdshader is solid (wood, steel, stone), glass.gdshader is seen through. */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 S = vec4(.18,.25,0.,.8);      // how quickly one grows (s), spread over so long (s); 1: it does not grow, it is there, .25: it grows round somebody, low before him; how it glows within
varying vec3 vP; varying flat float vN; varying float vT; varying flat float vB;
void vertex(){
	vB=0.; if(dead()) VERTEX=vec3(0.);
	else { vec3 f=CUSTOM0.xyz; float t=(age()-CUSTOM0.w*S.y)/S.x, g=clamp(t,0.,1.); g=S.z>.5?1.:1.-pow(max(1.-g,0.),3.)+.14*sin(g*PI)*(1.-g); vT=length(VERTEX-f); vP=VERTEX; vN=CUSTOM0.w;
		vec3 p=(MODEL_MATRIX*vec4(f,1.)).xyz; float w=.10*length(MODEL_MATRIX[0].xyz); vB=way(p,w,CAMERA_POSITION_WORLD); if(S.z>.1&&S.z<.5) vB=max(vB,before(p,MODEL_MATRIX[3].xyz,.4*length(MODEL_MATRIX[0].xyz),CAMERA_POSITION_WORLD,w,.45));
		if(S.z<.5) g*=mix(1.,.36,vB); VERTEX=f+(VERTEX-f)*g; }
}
void fragment(){
	float u=part01(), f=1.-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.,1.); vec3 n=(INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz; float s=texture(noise,vP.xy*.35+vP.zy*.22+vN*3.).b, c=texture(noise,vP.xz*.9+vP.y*.5+vN).g;
	float gone=max(when.y>0.?smoothstep(.70,1.,u):0.,smoothstep(when.w,when.w+when.z,fxT)); if(c*.8+.1<gone*1.05) discard;
	float v=.24+.26*n.y+.14*n.x+pow(max(f,0.),2.2)*.62+s*s*.30*S.w+clamp(vT*.22,0.,.25); v+=smoothstep(.10,.0,c*.8+.1-gone*1.05)*step(.001,gone)*.7;
#ifdef GLASS
	float e=UV.y>1.5?smoothstep(.80,.97,abs(UV.x)/max(UV.y-2.,.02)):0., shine=smoothstep(.60,.78,texture(noise,vP.xy*.8+vP.zx*.6+vec2(fxT*.07,-fxT*.05)+vN).a);
	v+=e*(.18+.75*shine);
	float a=.40+.16*n.y+.45*f*f+e*(.25+.35*shine)+s*s*.25; a*=mix(1.,.42,vB)*smoothstep(.6,4.5,-VERTEX.z); a=clamp(a,0.,.95);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*a*c2.a; ALPHA=a*c2.a*(1.-.35*e);
#else
	ALBEDO=ramp(clamp(v,0.,1.));
#endif
}
