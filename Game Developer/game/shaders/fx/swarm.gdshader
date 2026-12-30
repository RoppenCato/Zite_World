shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* Many small shapes round one place: a burst, a gathering, an orbit, a rain, embers that rise. One mesh of loose cards (CUSTOM0: four numbers by lot); where each is follows from its age. */
#include "res://shaders/fx/fx.gdshaderinc"
#include "res://shaders/fx/sprite.gdshaderinc"
instance uniform vec4 A = vec4(0.,1.,0.,0.);        // from how far, to how far, how high it rises over its life, how it falls (m/s2)
instance uniform vec4 B = vec4(0.,0.,2.,0.);        // how far it turns round (radians), how high apart they begin, how it goes (2: out quickly, then slow; -2: slowly, then in), how it wavers (m)
instance uniform vec4 C = vec4(.1,.0,0.,0.);        // size at first, at last, how drawn out along its way, how it spins
instance uniform vec4 D = vec4(0.,1.,1.,0.);        // which shape, how many kinds from there, ball (1) or disc (0), how far apart in time they are born (0..1)
instance uniform vec4 J = vec4(0.,1.,0.,0.);        // the way they are thrown, and how much only that way (0..1)
vec3 where(vec3 r,float u,float life){
	float z=r.x*2.-1., a=r.y*PI2; vec3 d=vec3(sqrt(max(1.-z*z,0.))*vec2(cos(a),sin(a)),z).xzy; d.y*=D.z; d=normalize(d+vec3(1e-4)); if(D.z<.01) d=vec3(cos(a),0.,sin(a));
	if(J.w>0.) d=normalize(mix(d,normalize(J.xyz),J.w));
	float e=B.z>0.?1.-pow(max(1.-u,0.),B.z):pow(max(u,0.),-B.z), k=.45+.75*r.z; if(B.z<0.) k=.7+.5*r.z;
	vec3 p=d*(B.z>0.?A.x+(A.y-A.x)*e*k:mix(A.x*k,A.y,e)); p.y+=A.z*u*(.6+.8*r.y)+(r.x-.5)*B.y;
	p.xz=rot(B.x*u*(.7+.6*r.z))*p.xz;
	p+=B.w*u*vec3(sin(u*9.+r.x*40.),sin(u*7.+r.y*40.)*.6,cos(u*8.+r.z*40.));
	return p;
}
void vertex(){
	vec4 r=CUSTOM0; float L=abs(when.y)*(.62+.38*r.w), t=age()-r.z*D.w*(when.y>0.?abs(when.y)*.62:abs(when.y)*1.3); float n=0.;
	if(when.y<=0.){ n=floor(t/L); if(when.x+(t-fract(t/L)*L)>when.w) t=-1.; else if(t>0.) t=fract(t/L)*L; }
	float u=t/L; vec3 q=h3(r.x*91.+r.y*37.+n*3.1);
	if(t<0.||u>=1.||fxT>when.w+when.z+L){ VERTEX=vec3(0.,0.,9.); vA=0.; }
	else {
		vec3 p=(MODEL_MATRIX*vec4(where(q,u,L),1.)).xyz, p2=(MODEL_MATRIX*vec4(where(q,min(u+.02,1.),L),1.)).xyz; float g=A.w*.5; p.y-=g*t*t; p2.y-=g*(t+.02*L)*(t+.02*L);
		float fl=land(p.xz)+.05; if(A.w>0.&&MODEL_MATRIX[3].y>fl-.5) p.y=max(p.y,fl);
		vec3 v=(VIEW_MATRIX*vec4(p,1.)).xyz, w=(VIEW_MATRIX*vec4(p2,1.)).xyz; float k=length(MODEL_MATRIX[0].xyz);
		float s=mix(C.x,C.y,u)*(.6+.8*q.z)*k; s=max(s,-v.z*.0011);
		if(D.x>3.5&&D.x<5.5){ float lift=fl+s*.55-p.y; if(lift>0.&&lift<s*1.6) v+=(VIEW_MATRIX*vec4(0.,lift,0.,0.)).xyz; }      // smoke lies on the ground, it is not cut off by it
		 vec2 c=UV*2.-1.; c.y=-c.y;
		if(C.z>0.){ vec2 d=w.xy-v.xy; float l=length(d); d=l>1e-5?d/l:vec2(0.,1.); c=vec2(c.x,c.y*(1.+C.z*min(l/(.02*L)*.12,3.))); c=vec2(d.y,-d.x)*c.x+d*c.y; }
		else c=rot(q.x*PI2*step(.001,abs(C.w))+C.w*t*(q.y-.3))*c;
		v.xy+=c*s; VERTEX=v; float b=s>.25?way(p,s*.6,INV_VIEW_MATRIX[3].xyz)*smoothstep(.25,.6,s):0.; vA=smoothstep(0.,.10,u)*(1.-smoothstep(.62,1.,u)); if(when.y>0.&&D.w<.01) vA=1.-smoothstep(.55,1.,u); vA*=1.-.8*b; if(D.x>3.5&&D.x<5.5) vA*=1.-.7*fills(s,-v.z);
	}
	vU=UV; vS=D.x+floor(q.y*D.y*.999); vK=u; vN=q.z;
}
void fragment(){ vec3 c; float a; paint(SCREEN_UV,VERTEX,INV_PROJECTION_MATRIX,c,a); if(vS>3.5&&vS<5.5){ float k=low((INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz); c*=k; a*=k; } PREMUL_ALPHA_FACTOR=1.; ALBEDO=c; ALPHA=a; }
