shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* The band behind what flies, or behind a blade: a strip bent through the places it has been (a: x, y, z and when; b: the blade's point, for blades). It dies by itself: each point has its own age. UV: x 0 the oldest, 1 the head. */
#include "res://shaders/fx/fx.gdshaderinc"
uniform sampler2D streak : repeat_enable, filter_linear_mipmap;
uniform vec4 a[32]; uniform vec4 b[32]; uniform int n = 2; uniform bool blade = false;
instance uniform vec4 K = vec4(0.,.3,.4,0.);      // kind: 0 fire, 1 smooth light, 2 crackling, 3 steel, 4 smoke, 5 an arc that stands and then burns away from where it began, 6 a strip of night sky with stars in it; half as wide; lives so long (s); its own number
varying vec2 q; varying float vK; varying float vL;
/* a.w: when it was there; b.w: how many metres it had gone, so that the drawing stays where it is in the air */
vec4 at(int i){ return a[clamp(i,0,n-1)]; }
vec4 bt(int i){ return b[clamp(i,0,n-1)]; }
vec4 cr(vec4 p,vec4 q0,vec4 r,vec4 s,float t){ return .5*(2.*q0+(r-p)*t+(2.*p-5.*q0+4.*r-s)*t*t+(3.*q0-p-3.*r+s)*t*t*t); }
float there(float x){ return abs(fract(x*.5)*2.-1.); }      // there and back: the streaks do not join on to themselves
void vertex(){
	float f=UV.x*float(max(n-1,1)); int i=min(int(f),max(n-2,0)); float t=f-float(i); vec4 p=cr(at(i-1),at(i),at(i+1),at(i+2),t), w=cr(at(i-1),at(i),at(i+1),at(i+2),min(t+.06,1.1)); vK=clamp((fxT-p.w)/K.z,0.,1.); q=vec2(UV.x,UV.y*2.-1.); vL=mix(bt(i).w,bt(i+1).w,t);
	if(n<2||fxT>when.w+when.z+K.z) VERTEX=vec3(0.,0.,9.);
	else if(blade){ vec4 e=cr(bt(i-1),bt(i),bt(i+1),bt(i+2),t); vec3 v=(VIEW_MATRIX*vec4(p.xyz,1.)).xyz, x=(VIEW_MATRIX*vec4(e.xyz,1.)).xyz, x2=(VIEW_MATRIX*vec4(cr(bt(i-1),bt(i),bt(i+1),bt(i+2),min(t+.06,1.1)).xyz,1.)).xyz; vec3 y=mix(v,x,UV.y); vec2 g=normalize((x2-x).xy+vec2(1e-5,0.)), c=vec2(-g.y,g.x); float has=abs(dot((x-v).xy,c)); y.xy+=c*(UV.y-.5)*max(K.y*(1.-vK)-has,0.)*sign(dot((x-v).xy,c)+1e-5); y.z+=.03; VERTEX=y; }
	else { vec3 v=(VIEW_MATRIX*vec4(p.xyz,1.)).xyz, x=(VIEW_MATRIX*vec4(w.xyz,1.)).xyz; vec3 c=normalize(cross(x-v,-v)+vec3(1e-6)); float wide=K.y*(K.x>4.5?mix(1.,.8,vK):K.x>3.5?mix(1.,2.2,vK):(1.-vK*.75)); wide*=min(1.,bt(n-1).w/(K.y*4.))*smoothstep(-.02,.12,UV.x); if(K.x>5.5) wide*=mix(.10,1.,smoothstep(0.,3.2,bt(n-1).w-vL)); if(K.x<1.5||K.x>3.5) wide*=sqrt(max(1.-sq(1.-clamp((bt(n-1).w-vL)/K.y,0.,1.)),0.));      // a round head
		 VERTEX=v+c*q.y*wide; }
}
void fragment(){
	float y=abs(q.y), T=fxT, d, v, o=1.-vK; int k=int(K.x+.5); vec2 w=vec2(vL*.26,q.y*max(K.y,.12)*.5+K.w);
	if(k==0){ float e=texture(noise,w*vec2(.55,1.)+vec2(T*.5,0.)).g*.62+texture(noise,w*vec2(1.2,2.1)+vec2(T*.9,.3)).r*.5; float bd=1.-y*y-vK*.95+(e-.5)*1.3; d=smoothstep(.0,.35,bd); v=clamp(bd*.85*(.55+.6*o),0.,1.); }
	else if(k==1){ float e=texture(noise,w*vec2(.4,1.)+vec2(T*.7,0.)).b; d=(exp(-y*y*14.)*.9+exp(-y*y*3.)*.45*(.4+e))*smoothstep(1.,.7,y)*o*o; v=d*1.05; }
	else if(k==2){ float st=floor(T*18.), j=(texture(noise,vec2(vL*.35+h1(st),.2)).r-.5)*1.5+(texture(noise,vec2(vL*1.1+h1(st+3.),.6)).r-.5)*.7; float x=abs(q.y-j*.75); d=(exp(-x*x*160.)+exp(-x*x*18.)*.42+exp(-y*y*4.)*.18)*o*smoothstep(1.,.8,y); v=d; }
	else if(k==3){ float e=blade?UV.y:1.-y; vec2 s=texture(streak,vec2(1.-vK*.7,UV.y*.9+K.w)).rg; float edge=smoothstep(.80,.95,e)*smoothstep(1.,.98,e); d=o*o*(smoothstep(0.,.7,e)*(.15+.8*s.g)+edge*.9); d*=smoothstep(1.,.985,e); v=edge*.9+s.r*.6; }
	else if(k==5){      // threads of light drawn along it, bright within, deep at the rim (it must stand before a pale sky), frayed at its edges; it burns away from where it began
		float a1=texture(streak,vec2(there(vL*.045-T*.05),q.y*.36+.5+K.w)).r, a2=texture(streak,vec2(there(vL*.10-T*.16),q.y*.21+.3+K.w*2.)).g, g=texture(noise,w*vec2(1.3,1.7)+vec2(T*.12,T*.05)).g, eat=smoothstep(.55,1.,vK), th=clamp(a1*.9+a2*.7,0.,1.3);
		float body=exp(-y*y*2.6)*smoothstep(1.,.62,y+(1.-th)*.30), core=exp(-sq((q.y-.16*sin(vL*1.7+K.w*9.))*3.6)); d=body*(.30+.75*th)+core*.55; d*=smoothstep(eat*1.45-.40,eat*1.45-.02,g*.62+th*.30+.10*(1.-y)); v=.10+.42*th*body+.62*core*(.6+.6*a2)+.35*eat*(1.-eat)*4.*g; }
	else if(k==6){ float a1=texture(noise,vec2(vL*.05-T*.07,q.y*.22+K.w)).g, a2=texture(noise,vec2(vL*.12-T*.16,q.y*.40+K.w*2.)).r, th=smoothstep(.75,1.25,a1+a2), edge=smoothstep(1.,.55,y+(a2-.5)*.5), out_=pow(o,.8);
		vec2 g=vec2(vL,q.y*K.y+7.)*5.5, c=floor(g), f=fract(g)-.5; float h=h1(c.x*1.7+c.y*37.3), st=step(.84,h)*exp(-dot(f,f)*(60.+90.*fract(h*31.)))*(.55+.45*sin(T*(3.+h*5.)+h*40.));
		float rim=exp(-sq((y-.60)*6.))*.5; d=clamp(edge*(.62+.38*th)+st,0.,1.)*out_; v=.06+.30*th*(1.-y*.6)+rim*(.35+.4*a1)+st*1.1; }
	else { float e=texture(noise,w*vec2(.6,1.)+vec2(T*.2,0.)).r*.6+texture(noise,w*vec2(1.3,2.)).g*.45; float bd=(1.-y*y)*(1.-vK*.6)+(e-.62)*1.2-vK*.35; d=smoothstep(0.,.5,bd)*.8*o; v=.25+.6*e*(1.-.5*q.y); }
	if(k==0||k==1||k==5) v+=.35*smoothstep(.75,1.,q.x)*(1.-y); d*=smoothstep(0.,.06,q.x);
	d=clamp(d*near(VERTEX.z)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.12),0.,1.); PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*d*c2.a; ALPHA=d*c2.a*(1.-lit());
}
