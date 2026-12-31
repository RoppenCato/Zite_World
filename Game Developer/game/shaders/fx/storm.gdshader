shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled;
/* A round of swords of light that fly about somebody, point ahead, each with a band of light behind it: Bladestorm. One mesh is one round (FxMesh "blades5"): each sword a strip bent along its circle.
   UV: x from the point to the end of the band, y across (1 is the side away from him). CUSTOM0: which of them (0..1), two numbers of its own. */
#include "res://shaders/fx/fx.gdshaderinc"
uniform sampler2D streak : repeat_enable, filter_linear_mipmap;
instance uniform vec4 S = vec4(5.,.6,6.,.5);      // how far from him, how high, how fast round (radians a second), how it leans (0 lies flat, 1.57 stands)
instance uniform vec4 Y = vec4(2.4,.34,3.4,.1);   // how long a sword is, half as wide as its guard, how long the band behind it, how much it rises and sinks
instance uniform vec4 Z = vec4(0.,.5,3.,0.);      // its own number; the beat (s): it shines a little at each blow; so far they fly out when it ends
varying float vX; varying float vI;
void vertex(){
	if(dead()) VERTEX=vec3(0.);
	else { vec4 a=CUSTOM0; float T=age(), c=coming(.6), g=1.-going(), all=Y.x+Y.z, own=a.y*PI2;
		float r=S.x*mix(.22,1.,c)*(1.+.10*(a.z-.5)+.05*sin(T*2.3+own))+Z.z*g*(1.6-.6*g), turned=S.z*(T-(1.-exp(-T*4.))/4.);
		vX=UV.x*all; float an=(a.x+.05*(a.y-.5))*PI2+Z.x*PI2+turned-vX/r*sign(S.z), lean=S.w+.75*(a.z-.5)+.22*sin(T*1.9+a.z*PI2), y=(UV.y-.5)*2.*Y.y/.60;
		float h=S.y+Y.w*(2.2*(a.y-.5)+sin(T*2.1+own))+.5*Y.w*sin(an*2.+T*3.); vec3 out_=vec3(sin(an),0.,cos(an));
		VERTEX=out_*(r+y*cos(lean))+vec3(0.,h+y*sin(lean),0.); vI=a.y; }
}
void fragment(){
	float T=age(), L=Y.x, x=vX, c=UV.y*2.-1., y=c/.60, ay=abs(y), px=fwidth(y)+.02, beat=.5*exp(-fract(T/Z.y)*4.);
	/* the sword: its point, a blade that is broadest near the guard, the guard, the grip, the knob; and light about it */
	float gx=L*.76, w=x<gx?mix(.42,.60,x/gx)*sqrt(clamp(x/(L*.30),0.,1.)):x<gx+.05*L?1.:x<L*.95?.12:.24; if(x>L) w=0.;
	float in_=smoothstep(w+px*.5,w-px*.5,ay)*step(.001,w), n=texture(noise,vec2(x*.13-T*1.1+vI*7.,UV.y*.35+vI)).g, tip=smoothstep(L*.75,0.,x);
	float edge=smoothstep(w-.17,w-.01,ay)*(x<gx?.55+.45*step(0.,y):.8), ridge=x<gx?exp(-sq(y/.10))*smoothstep(0.,L*.2,x):0., halo=exp(-max(ay-w,0.)*5.5)*smoothstep(1.,.75,abs(c))*smoothstep(-.02,L*.12,x)*(1.-smoothstep(L*.85,L*1.05,x));
	float vs=.08+.26*n+.22*tip+.95*edge+.34*ridge+beat*.35;
	/* the band behind it: threads that thin out, brightest along the edge that cuts */
	float b=clamp(x/(L+Y.z),0.,1.); vec2 s=texture(streak,vec2(x*.05+vI,UV.y*.8+.1+vI)).rg, s2=texture(streak,vec2(x*.031-vI,UV.y*1.7+vI*3.)).rg;
	float wide=mix(.95,.42,b), m=abs(c-.18*(1.-b)), band=smoothstep(wide,wide*.35,m)*smoothstep(L*.08,L*.6,x)*pow(1.-b,.95)*clamp(.22+1.25*s.g*s.g+.65*s2.r+.40*(n-.4),0.,1.15);
	float vb=.20+.55*band+.35*s2.r*(1.-b)+.25*beat;
	float d=max(max(in_*.98,halo*.60),band*(1.+beat)), v=mix(mix(vb,.34+.2*halo,step(band,halo*.55)),vs,in_);
	/* whoever stands in the middle must be seen, and whom she fights: what flies past before them is thin; and nothing fills the glass */
	float mid=(VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.)).z; d*=mix(1.06,.40,smoothstep(.05,.55,(VERTEX.z-mid)/S.x)); d*=1.-.72*way((INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz,.2,CAMERA_POSITION_WORLD); d*=smoothstep(2.0,5.0,-VERTEX.z);
	d=clamp(d*going()*coming(.3)*soft(SCREEN_UV,VERTEX.z,INV_PROJECTION_MATRIX,.10),0.,1.); PREMUL_ALPHA_FACTOR=1.; ALBEDO=ramp(clamp(v,0.,1.))*d*c2.a; ALPHA=d*c2.a*(1.-lit());
}
