shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* A band between two places that turns its face to the eye. K.x: 0 power flowing, 1 a plain glow (along a blade), 2 a beam that stands and thins upward (loot, a pillar), 3 water, 4 a thread that sags (web, chain), 5 a falling streak */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 P = vec4(0.,0.,0.,.3);      // from, half as wide there
instance uniform vec4 Q = vec4(0.,1.,0.,.3);      // to, and there
instance uniform vec4 K = vec4(0.,1.,0.,0.);      // kind, how fast it flows, how it waves (m), its own number
varying vec2 q; varying flat float len; varying flat float u;
vec3 on(float s){ vec3 p=mix(P.xyz,Q.xyz,s); float T=age(); if(K.z!=0.){ vec3 d=normalize(Q.xyz-P.xyz+vec3(1e-4)), x=normalize(cross(d,abs(d.y)>.9?vec3(1.,0.,0.):vec3(0.,1.,0.))), y=cross(d,x); float e=sin(s*PI); if(K.x>3.5&&K.x<4.5) p.y-=K.z*e; else p+=(x*sin(s*7.+T*5.+K.w*9.)+y*cos(s*6.+T*4.3+K.w*5.))*K.z*e; } return p; }
void vertex(){
	u=part01(); len=distance(P.xyz,Q.xyz); if(dead()) VERTEX=vec3(0.,0.,9.);
	else { float s=UV.x; vec3 a=(MODELVIEW_MATRIX*vec4(on(s),1.)).xyz, b=(MODELVIEW_MATRIX*vec4(on(s+.01),1.)).xyz; vec3 n=normalize(cross(b-a,-a)+vec3(1e-6)); float w=mix(P.w,Q.w,s); if(when.y>0.&&K.x<2.) w*=1.-.6*u; w*=mix(.3,1.,coming(.15)); if(K.x>1.5&&K.x<2.5) w=max(w,-a.z*.0048);      // a pillar is still a pillar from the next hill
		VERTEX=a+n*(UV.y*2.-1.)*w; }
	q=vec2(UV.x,UV.y*2.-1.);
}
void fragment(){
	float T=age()*K.y, x=q.x*len, y=abs(q.y), d=0., v=0., fade=when.y>0.?1.-smoothstep(.45,1.,u):1.; int k=int(K.x+.5);
	float ends=smoothstep(0.,.03+.10/max(len,.1),q.x)*smoothstep(1.,.97-.10/max(len,.1),q.x);
	if(k==0){ float n=texture(noise,vec2(x*.16-T*1.6+K.w,q.y*.20+K.w)).b, m=texture(noise,vec2(x*.31-T*2.7,q.y*.33+.4)).b; float w=.60+.25*n; d=smoothstep(w,w*.35,y); v=d*(.35+.9*n*m*1.5)+exp(-y*y*26.)*.75; d=max(d,exp(-y*y*4.)*.45*smoothstep(1.,.7,y))*ends; }
	else if(k==1){ float n=texture(noise,vec2(x*.4-T*.7,q.y*.2+K.w)).b; d=exp(-y*y*6.)*smoothstep(1.,.7,y)*(.55+.65*n)*smoothstep(0.,.08,q.x)*smoothstep(1.,.86,q.x); v=d*.95; }
	else if(k==2){ float n=texture(noise,vec2(q.y*.35+K.w,x*.045-T*.25)).b, m=texture(noise,vec2(q.y*.8-K.w,x*.02-T*.12)).r; float up=pow(max(1.-q.x,0.),len>12.?.8:1.5)*smoothstep(0.,.02,q.x); d=(exp(-y*y*30.)*.95+exp(-y*y*5.)*.55*(.45+.9*n*m*1.6))*smoothstep(1.,.75,y)*up; v=d*1.05; }
	else if(k==3){ float n=texture(noise,vec2(x*.22-T*2.2,q.y*.35+K.w)).r, m=texture(noise,vec2(x*.10-T*1.5,q.y*.6)).b; float w=.78+.30*(n-.5); d=smoothstep(w,w-.12,y)*ends; v=clamp(.20+.55*smoothstep(w-.35,w-.03,y)+.75*m*n,0.,1.); }
	else if(k==4){ d=exp(-y*y*10.)*smoothstep(1.,.6,y); v=d*.8; }
	else { float w=.9*sqrt(max(q.x,0.))+.001, n=texture(noise,vec2(x*.12-T*2.,q.y*.3+K.w)).g; d=smoothstep(w,w*.2,y)*q.x*q.x*(.5+.8*n); v=d*1.05; }
	d=clamp(d*fade*going()*coming(.12)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.25)*near(VERTEX.z),0.,1.);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*d*c2.a; ALPHA=d*c2.a*(1.-lit());
}
