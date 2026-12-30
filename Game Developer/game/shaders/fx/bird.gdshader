shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled;
/* A bird of fire: every feather is a band that the shader lays along a beating wing and burns away at its tip. +z ahead, a wing 1 m long. CUSTOM0: what it is (0 wing, 1 tail, 2 body, 3 crest), which side, which feather 0..1, a number. UV: x along it, y across. */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 F = vec4(1.,5.,0.,.7);         // its size, how fast it beats, its wings folded so much (0..1), how far they swing
varying float vN; varying flat float vK;
void vertex(){
	vec4 a=CUSTOM0; float T=age(), s=UV.x, y=UV.y-.5; vN=a.w; vK=a.x; vec3 p;
	if(dead()) p=vec3(0.);
	else if(a.x<.5){ float i=a.z, b=sin(T*F.y)*F.w+.28, b2=sin(T*F.y-.9)*F.w*1.05+.05; float l1=.42, x=i; vec3 root; float up;
		if(x<.45){ root=vec3(cos(b)*l1*x/.45,sin(b)*l1*x/.45,.05*x); up=b; } else { float o=(x-.45)/.55; root=vec3(cos(b)*l1+cos(b2)*.58*o,sin(b)*l1+sin(b2)*.58*o,.05*x-.10*o*o); up=b2; }
		float fan=mix(-1.45,-.18,pow(max(i,0.),1.5)), len=mix(.34,.72,i)*(1.-.45*F.z); vec3 out_=vec3(cos(up),sin(up),0.); vec3 dir=normalize(out_*sin(fan+PI*.5)+vec3(0.,-.34,-1.)*cos(fan+PI*.5)); float bend=s*s*.16*sin(T*F.y-1.6-i); vec3 c=normalize(cross(dir,vec3(0.,.85,-.5))); p=root+dir*s*len+vec3(0.,-bend-.05*s*s,0.)+c*y*mix(.15,.20,i)*(1.-.55*s*s); p.x*=1.-.55*F.z; p.x*=a.y; }
	else if(a.x<1.5){ float o=(a.z-.5)*2.; vec3 c=vec3(o*.05,0.,-.22); float l=1.15-.35*abs(o); p=c+vec3(o*.34*s*l+.05*sin(s*5.-T*4.+o*3.),-.10*s+.10*sin(s*4.2-T*4.6+o*2.)*s,-l*s)+vec3(1.,.25*o,0.)*y*.13*(1.-.35*s)*(1.+.7*smoothstep(.65,.9,s)*(1.-smoothstep(.9,1.,s))); }
	else if(a.x<2.5){ float z=mix(.42,-.30,s), w=.115*sqrt(max(sin(s*PI),0.))*(1.+.5*smoothstep(.2,.55,s)); float an=a.z*PI; p=vec3(cos(an)*y*2.*w,sin(an)*y*2.*w+.05*smoothstep(.30,.0,s)+.03*sin(T*F.y),z); }
	else { float o=(a.z-.5)*2.; vec3 c=vec3(o*.02,.10,.36); p=c+vec3(o*.16*s,.20*s-.05*s*s,-.24*s)+vec3(0.,1.,0.)*y*.045*(1.-s); }
	VERTEX=p*F.x*(when.y>0.?1.:mix(.2,1.,coming(.5)));
}
void fragment(){
	float s=UV.x, y=abs(UV.y-.5)*2., T=age(), n=texture(noise,vec2(s*.35-T*.55,UV.y*.2+vN*5.)).g, m=texture(noise,vec2(s*.8-T*1.1,UV.y*.5+vN*3.)).r; float d, v;
	if(vK<.5||vK>2.5){ float e=1.-y*y-s*s*.75+(n-.5)*1.1*s+(m-.5)*.6*s; d=smoothstep(.0,.28,e)*smoothstep(0.,.06,s); v=clamp(e*.75+.18*(1.-s)+exp(-y*y*40.)*.35*(1.-s*.6),0.,1.); }
	else if(vK<1.5){ float e=1.-y*y-s*.65+(n-.5)*1.0*s+(m-.5)*.5; d=smoothstep(.0,.3,e); float eye=exp(-(sq((s-.82)/.06)+y*y*3.)); v=clamp(e*.75+eye*.7,0.,1.); d=max(d,eye*.9); }
	else { d=smoothstep(1.,.75,y); v=clamp(.62+.4*(1.-y)-.25*n,0.,1.); }
	d=clamp(d*going()*coming(.4)*(when.y>0.?1.-smoothstep(.75,1.,part01()):1.)*near(VERTEX.z),0.,1.); PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(v)*d*c2.a; ALPHA=d*c2.a*(1.-c1.a);
}
