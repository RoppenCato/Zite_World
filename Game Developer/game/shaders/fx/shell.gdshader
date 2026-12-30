shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled;
/* Skins of light and wind with a body: W.x: 0 a ward (a ball, a dome), 1 a pillar, 2 a breath (a cone; its mouth at 0, ahead along +z), 3 wind that whirls, 4 a standing wall of fire, 5 a wave of water, 6 a night dome. UV: x round about, y along or up. */
#include "res://shaders/fx/fx.gdshaderinc"
uniform sampler2D streak : repeat_enable, filter_linear_mipmap;
instance uniform vec4 S = vec4(1.,1.,0.,0.);      // its size at first, at last (in its own measure); how it swells and wavers (m); how it twists
instance uniform vec4 W = vec4(0.,1.,1.,0.);      // kind, how fast it flows, how fine its drawing is, its own number
instance uniform vec4 V = vec4(2.,.1,.5,0.);      // how thin its rim is; faded so far at the foot and at the top; eaten away so much
void vertex(){
	if(dead()) VERTEX=vec3(0.);
	else { float u=clamp(part01(),0.,1.), s=when.y>0.?mix(S.x,S.y,1.-pow(max(1.-u,0.),3.)):mix(S.x,S.y,coming(.35)); float T=age(); vec3 p=VERTEX;
		if(W.x>2.5&&W.x<3.5){ float y=UV.y; p.xz*=s*(1.+.10*sin(y*9.-T*7.+W.w*6.)); p.x+=S.z*sin(y*3.+T*2.6)*y; p.z+=S.z*cos(y*2.6+T*3.1)*y; }
		else if(W.x>.5&&W.x<1.5) p.xz*=s;
		else if(W.x>1.5&&W.x<2.5) p*=vec3(1.,1.,s);
		else if(W.x>4.5&&W.x<5.5) p.y*=s*(1.+.10*sin(p.x*1.7+T*4.));
		else p=p*s+NORMAL*S.z*(textureLod(noise,UV*2.+T*.1,0.).r-.5);
		VERTEX=p; }
}
void fragment(){
	float T=age(), u=part01(), f=1.-abs(dot(normalize(NORMAL),normalize(VIEW))), y=UV.y, d, v, fade=when.y>0.?1.-smoothstep(.45,1.,u):1.; int K=int(W.x+.5); vec2 q=vec2(UV.x*W.z,y*W.z*.5);
	float ends=smoothstep(0.,max(V.y,.001),y)*smoothstep(1.,1.-max(V.z,.001),y);
	if(K==0){ float n=texture(noise,q+vec2(T*.03,T*.05)*W.y+W.w).b, c=texture(noise,q*1.7-vec2(0.,T*.04)*W.y+W.w).g; float rim=pow(max(f,0.),V.x), net=smoothstep(.30,.12,c); d=rim*.85+n*n*.40+net*.18+.05; v=rim*.75+n*n*.55+net*.25; }
	else if(K==1){ float n=texture(noise,vec2(UV.x*W.z*2.,y*.30-T*.35*W.y)+W.w).b, m=texture(noise,vec2(UV.x*W.z*5.,y*.08-T*.18*W.y)-W.w).r; float body=pow(max(1.-f,0.),.8); d=(.22+n*m*1.7)*ends*mix(.35,1.,body); v=.20+n*m*1.5+.35*(1.-y)*(1.-y); }
	else if(K==2){ float n=texture(noise,vec2(UV.x*W.z,y*.75-T*1.3*W.y)+W.w).g, m=texture(noise,vec2(UV.x*W.z*2.,y*1.5-T*2.2*W.y)-W.w).r, w=texture(noise,vec2(UV.x*W.z,y*.6-T*1.8*W.y)+.3).b; float e=n*.65+m*.45; d=smoothstep(V.w+y*.62-.10,V.w+y*.62+.22,e)*smoothstep(0.,.05,y)*smoothstep(1.,.80,y)*pow(max(1.-f,0.),.55); v=clamp((1.12-y*.85)*(.35+.6*e)+w*.25,0.,1.); }
	else if(K==3){ float a=UV.x*W.z+S.w*y-T*W.y; vec2 s=texture(streak,vec2(a,y*1.6+W.w)).rg; float n=texture(noise,vec2(a*.5,y*.8+W.w)).r, m=texture(noise,vec2(a*1.0,y*1.4)).b; float band=smoothstep(.42,.70,n+.25*m)*(.5+.6*m); d=(band*.85+s.r*.45)*ends*(1.-smoothstep(.45,.98,f)*.9); v=band*.5+m*.4*band+s.r*.2; }
	else if(K==4){ float n=texture(noise,vec2(UV.x*W.z,y*.45-T*.75*W.y)+W.w).g, m=texture(noise,vec2(UV.x*W.z*2.3,y*.9-T*1.35*W.y)-W.w).r; float e=n*.75+m*.5-y*.95+.12; d=smoothstep(.12,.42,e)*smoothstep(0.,.05,y)*(1.-smoothstep(.55,.97,f)*.85); v=clamp(e*1.15-.15*y,0.,1.); }
	else if(K==5){ float n=texture(noise,vec2(UV.x*W.z,y*.35-T*.45*W.y)+W.w).r, m=texture(noise,vec2(UV.x*W.z*1.8,y*.6-T*.7*W.y)-W.w).b; float foam=smoothstep(.80,.98,y+.30*(n-.5))+smoothstep(.10,.0,y)*.6; d=clamp((.72+.2*n)*ends+foam*.8*ends,0.,1.); v=clamp(.14+.30*y+.45*m*n+foam*.8,0.,1.); }
	else { float n=texture(noise,q*.6+vec2(T*.01,0.)+W.w).b, st=smoothstep(.90,.97,texture(noise,vec2(UV.x*4.,y)*W.z*1.1+W.w).g)*(.6+.4*sin(T*3.+q.x*60.)); d=(.58+V.w)*ends+.2*pow(max(f,0.),V.x); v=n*n*.28+st*.8+pow(max(f,0.),V.x)*.35; }
	if(K<2||K==3||K==4){ /* the half between the eye and its middle is thin: whoever stands in it must be seen */ float mid=(VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.)).z, wide=max(max(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[2].xyz))*S.y,.01); d*=mix(1.12,.22,smoothstep(.05,.45,(VERTEX.z-mid)/wide)); }
	/* nor does a breath, a pillar or a wall hide her or him whom she fights. A breath gives way to her alone, for he who breathes stands behind it; it is dense at the mouth and thin where it lies over the ground */
	if(K==1||K==4||K==5) d*=1.-.85*way((INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz,.15,CAMERA_POSITION_WORLD);
	else if(K==2){ vec3 w=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz; d*=(1.-.9*before(w,w_hero,.45,CAMERA_POSITION_WORLD,.1,1.7))*mix(.95,.45,smoothstep(.02,.40,y))*mix(.6,1.,low(w)); }
	d=clamp(d*fade*going()*coming(.25)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.4)*(K==6?smoothstep(2.,12.,-VERTEX.z):K==0&&when.y>0.?smoothstep(2.,8.,-VERTEX.z):near(VERTEX.z)),0.,1.);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*d*c2.a; ALPHA=d*c2.a*(1.-lit());
}
