shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled;
/* The warning on the ground: a clear bright rim, dark just outside it so that it stands out on snow and on sand, a wash within, and a filling that reaches the rim when it lands. Drawn after every other effect.
   M: 0 circle (r), 1 ring (r, r0), 2 cone (r, half its angle), 3 line (long, half as broad). */
#define KNEE .75
#include "res://shaders/fx/cast.gdshaderinc"
instance uniform vec4 M = vec4(0.,3.,0.,1.5);       // kind; r or long; r0, half the angle or half the breadth; seconds until it lands (0: it only stands)
void fragment(){
	float k, far; vec2 p=found(SCREEN_UV,INV_PROJECTION_MATRIX,INV_VIEW_MATRIX,CAMERA_POSITION_WORLD,k,far); int K=int(M.x+.5); float r=length(p), d, f;
	if(K==0){ d=M.y-r; f=r/M.y; }
	else if(K==1){ d=min(r-M.z,M.y-r); f=(r-M.z)/(M.y-M.z); }
	else if(K==2){ float a=abs(atan(p.x,p.y)); d=min(M.y-r,(M.z-a)*max(r,.3)); if(r<.25) d=min(d,p.y+.1); f=r/M.y; }
	else { d=min(min(p.y,M.y-p.y),M.z-abs(p.x)); f=p.y/M.y; }
	float T=age(), to=M.w>0.?clamp(T/M.w,0.,1.):0., n=texture(noise,p*.11+vec2(0.,T*.06)).r, fine=texture(noise,p*.45).a;
	float px=far*.0011, w=max(.085,px*2.4), rim=smoothstep(w+px,w,abs(d-w*.7))*smoothstep(-px,px,d+w*.35), in_=smoothstep(-px,px,d);
	float dark=smoothstep(-.34-px*3.,-.02,d)*(1.-in_);
	float glow=exp(-max(d,0.)*2.6)*in_;
	float fill=M.w>0.?smoothstep(to+.012,to-.012,f+(n-.5)*.03)*in_:0., lead=M.w>0.?smoothstep(.05,.0,abs(f-to))*in_*step(.02,to)*(1.-smoothstep(.97,1.,to)):0.;
	float last=M.w>0.?smoothstep(.82,1.,to)*(.6+.4*sin(T*34.)):0.;
	float al=in_*(.24+.10*n)+glow*.30+fill*(.30+.10*fine)+lead*.35+rim; float v=.30+.18*glow+fill*.16+lead*.35+last*.22; vec3 c=mix(c2.rgb,c1.rgb,clamp(v*1.7,0.,1.)); c=mix(c,c0.rgb,clamp(lead*.55+last*.35*fill,0.,1.)); c=mix(c,c0.rgb*1.25,rim);
	al=clamp(al,0.,.94); float on=k*going()*smoothstep(0.,.10,T)*(M.w>0.?1.-smoothstep(M.w,M.w+.14,T):1.);
	c=mix(c2.rgb*.12,c,clamp(in_+rim,0.,1.)); al=max(al,dark*.55);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=c*al*on; ALPHA=al*on*(1.-.25*c1.a);
}
