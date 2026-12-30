shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* Lightning: a band broken at every size, with forks, that leaps to another shape some fifteen times a second. The whole of it is one mesh; CUSTOM0: how far along its own thread, which side, which thread (0 the stem), a number by lot. */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 P = vec4(0.,0.,0.,.06);     // from; half as wide as its heart
instance uniform vec4 Q = vec4(0.,3.,0.,.10);     // to; how far it wanders, a part of its length
instance uniform vec4 K = vec4(1.,15.,1.,0.);     // its own number; new shapes a second; how much of the forks; runs out from its beginning in so many seconds
varying vec2 q; varying float vW; varying flat float vB;
float saw(float s,float n,float seed){ float x=s*n, i=floor(x); return mix(h1(i+seed*17.3+n*3.1),h1(i+1.+seed*17.3+n*3.1),fract(x))*2.-1.; }
float path(float s,float seed){ return saw(s,4.,seed)*.52+saw(s,9.,seed+1.)*.30+saw(s,21.,seed+2.)*.17+saw(s,47.,seed+3.)*.10; }
void vertex(){
	vec4 a=CUSTOM0; float T=age(), st=floor(T*K.y), seed=h1(st*.713+K.x)*91.; vec3 d=Q.xyz-P.xyz; float L=length(d); d/=max(L,.001); vec3 x=normalize(cross(d,abs(d.y)>.9?vec3(1.,0.,0.):vec3(0.,1.,0.))), y=cross(d,x);
	float amp=Q.w*L, id=a.z, s=K.w>0.?min(a.x,T/K.w):a.x; vec3 p, p2; float w=1.;
	#define STEM(S) (P.xyz+d*L*(S)+(x*path((S),seed)+y*path((S),seed+40.))*amp*smoothstep(0.,.10,(S))*smoothstep(1.,.90,(S)))
	if(id<.5){ p=STEM(s); p2=STEM(s+.012); w=mix(1.,.72,s); vB=1.; }
	else { float s0=.08+.80*h1(id*3.7+seed), l=(.12+.24*h1(id*9.1+seed))*L*(1.-.5*s0); float g=h1(id*5.3+seed)*PI2; vec3 o=normalize(d*(.75+.5*h1(id+seed))+(x*cos(g)+y*sin(g))*.95);
		#define FORK(S) (STEM(s0)+o*l*(S)+(x*path((S),seed+id*7.)+y*path((S),seed+id*7.+20.))*l*.22*smoothstep(0.,.15,(S)))
		p=FORK(s); p2=FORK(s+.05); w=.55*(1.-s)*step(h1(id*13.+seed),K.z)+.0001; vB=.6; }
	float u=when.y>0.?T/when.y:.2;
	if(dead()) VERTEX=vec3(0.,0.,9.);
	else { vec3 e=(MODELVIEW_MATRIX*vec4(p,1.)).xyz, f=(MODELVIEW_MATRIX*vec4(p2,1.)).xyz; vec3 n=normalize(cross(f-e,-e)+vec3(1e-6)); float wide=max(P.w,-e.z*.0022)*w; vW=wide; VERTEX=e+n*a.y*wide*7.; }
	q=vec2(s,a.y);
}
void fragment(){
	float T=age(), st=floor(T*K.y), u=when.y>0.?T/when.y:.2, y=abs(q.y)*7.; float beat=.62+.38*h1(st*3.3+K.x*7.); if(when.y>0.) beat*=st<1.5?1.25:1.-smoothstep(.45,1.,u);
	float core=smoothstep(1.25,.55,y), halo=exp(-y*y*.13)*.42+exp(-y*y*.9)*.45; float d=max(core,halo*smoothstep(7.,5.,y))*vB; float v=max(core,halo*.62);
	d=clamp(d*beat*going()*near(VERTEX.z),0.,1.); PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*d*c2.a; ALPHA=d*c2.a*(1.-c1.a)*mix(.35,1.,core);
}
