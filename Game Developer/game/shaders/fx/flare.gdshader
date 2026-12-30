shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
/* One card that looks at the eye. F.x says what it is: 0 a halo, 1 the flash of a blow (rays), 2 a ball of living power, 3 a painted burst of fire that is eaten from within, 4 a broken ring in the air,
   5 a whirl drawn inward, 6 a crescent, 7 a ball of water or slime */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 F = vec4(0.,1.,1.,0.);      // kind, half its size at first, at last, how fast it turns
instance uniform vec4 G = vec4(0.,0.,1.,0.);      // its own number; brought so far to the eye (m); drawn out upward; how many rays / arms
varying vec2 q; varying flat float u; varying flat float vB;
void vertex(){
	u=part01(); vB=0.; if(dead()) VERTEX=vec3(0.,0.,9.);
	else { float k=length(MODEL_MATRIX[0].xyz), e=1.-pow(1.-clamp(u,0.,1.),3.), s=(when.y>0.?mix(F.y,F.z,e):F.y*mix(.4,1.,coming(.25))*(1.+.05*sin(age()*5.3+G.x*9.)))*k; vec3 v=(MODELVIEW_MATRIX*vec4(0.,0.,0.,1.)).xyz; v+=normalize(-v)*min(G.y,-v.z*.5); q=vec2(UV.x*2.-1.,1.-UV.y*2.); v.xy+=q*vec2(1.,G.z)*s; VERTEX=v; vB=(when.y>0.?.7:.92)*max(way(MODEL_MATRIX[3].xyz,s*.4,INV_VIEW_MATRIX[3].xyz),fills(s,-v.z))*smoothstep(.7,1.6,s); }
}
void fragment(){
	float r=length(q), a=atan(q.y,q.x), T=age(), d=0., v=0., fade=when.y>0.?1.-smoothstep(.35,1.,u):1.; int K=int(F.x+.5);
	vec2 p=rot(F.w*T+G.x*PI2)*q; float pa=atan(p.y,p.x)/PI2;
	if(K==0){ d=exp(-r*r*5.5)*.70+exp(-r*r*24.)*.30; d*=smoothstep(1.,.65,r); v=d*.9; if(when.y>0.) fade=(1.-u)*(1.-u); }
	else if(K==1){ float n=max(G.w,5.), i=0.; float ray=pow(max(textureLod(noise,vec2(pa*n*.13+G.x,.37+G.x*3.),0.).b,0.),1.5)*1.3+pow(max(textureLod(noise,vec2(pa*n*.31+G.x*2.,.71),0.).r,0.),3.)*.8; float l=mix(.30,1.05,clamp(ray,0.,1.)); d=smoothstep(l,l*.12,r)*smoothstep(1.,.7,r); d=max(d*d*1.15,exp(-r*r*20.)*1.4); v=d*1.05; fade=when.y>0.?1.-smoothstep(.15,1.,u):1.; }
	else if(K==2){ float w=1.-smoothstep(.0,1.,r); vec2 s=p*(.30+.22*r*r); float n=texture(noise,s+vec2(T*.21,-T*.13)+G.x).b, m=texture(noise,s*1.7-vec2(T*.17,T*.29)).b; float edge=.62+.10*texture(noise,vec2(pa*1.+G.x,T*.35)).r; float body=smoothstep(edge,edge-.16,r); float rim=exp(-sq((r-edge+.08)/.075)); d=max(body,exp(-r*r*3.8)*.55*smoothstep(1.,.7,r)); v=body*(.24+.62*n*m*1.8)+rim*.42+exp(-r*r*14.)*.85; if(r>edge) v=min(v,.38*d+rim*.4); }
	else if(K==3){ float e=clamp(u,0.,1.), n=texture(noise,p*.30+G.x-vec2(0.,e*.12)).g*.60+texture(noise,p*.62+G.x*2.).r*.55; float edge=.92-.55*(1.-n)*(.4+.6*e); float body=smoothstep(edge,edge-.22,r); float hole=smoothstep(e*1.35-.42,e*1.35-.10,n*.75+r*.35); d=body*hole; v=clamp((1.12-e*.95)*(1.18-r*.85)*(.45+.85*n),0.,1.); fade=1.-smoothstep(.72,1.,u); }
	else if(K==4){ float n=texture(noise,vec2(pa*2.+G.x,.2+G.x)).r; float w=mix(.16,.035,u); d=exp(-sq((r-.80-.05*(n-.5))/w))*smoothstep(.22,.55,n+.35*(1.-u)); d+=.18*smoothstep(.2,.8,r)*smoothstep(.86,.78,r)*(1.-u); v=d*.85; fade=1.-smoothstep(.3,1.,u); }
	else if(K==5){ float n=max(G.w,3.), w=a*n+r*9.-T*7.; float arm=smoothstep(.15,1.,sin(w)*.5+.5)*texture(noise,vec2(pa*2.,r*.5+T*.6)).r*1.5; d=arm*smoothstep(1.,.55,r)*smoothstep(.05,.25,r); v=d*(1.1-r); d+=exp(-r*r*30.); v+=exp(-r*r*40.); fade=when.y>0.?smoothstep(0.,.15,u)*(1.-smoothstep(.6,1.,u)):1.; }
	else if(K==6){ float o=length(p-vec2(.26,0.)); d=smoothstep(.86,.80,r)*smoothstep(.68,.80,o); v=d*(.45+.6*smoothstep(.4,.86,r)); }
	else { float n=texture(noise,p*.22+vec2(T*.10,T*.16)+G.x).r-.5, ed=.74+n*.18; d=smoothstep(ed,ed-.05,r); float rim=smoothstep(ed-.30,ed-.02,r); v=.22+.45*rim+.9*exp(-dot(q-vec2(-.24,.30),q-vec2(-.24,.30))*40.)+.25*texture(noise,p*.4-vec2(0.,T*.2)).b; d*=.80+.2*rim; }
	d*=fade*going()*coming(.2)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.35)*near(VERTEX.z); d=clamp(d,0.,1.)*(1.-vB);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*d*c2.a; ALPHA=d*c2.a*(1.-lit())*(K==0?.12:K==1?.4:K==4?.6:1.);
}
