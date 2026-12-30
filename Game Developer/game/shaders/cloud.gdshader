shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
/* The great painted clouds: cards far out, each a picture that says which way its heaps face (world/tex/clouds.png), so that the sun of the hour lies on them. INSTANCE_CUSTOM: which picture, how much cloud there must be for it to come, how far it is (haze), its own phase. heaven.gd */
#include "res://shaders/light.gdshaderinc"
uniform sampler2D shapes : filter_linear_mipmap, repeat_disable; uniform vec3 lit_ : source_color; uniform vec3 cloud; uniform vec3 under; uniform vec3 hor; uniform vec4 glow; uniform vec3 disc; uniform float much=.5;
#include "res://shaders/bolt.gdshaderinc"
varying vec3 vD; varying vec4 vI; varying vec3 vL; varying flat vec2 vC;
void vertex(){ vI=INSTANCE_CUSTOM; vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float a=w_time*.0011*(1.6-vI.z); w.xz=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*w.xz; vD=w;
  vec3 r=normalize(MODEL_MATRIX[0].xyz); r.xz=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*r.xz; vec3 f=-normalize(vec3(w.x,0.,w.z)); vL=vec3(dot(disc,r),disc.y,dot(disc,f)); float k=vI.x; vC=vec2(mod(k,2.),floor(k*.5));
  vec4 p=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*w,1.); POSITION=vec4(p.xy,1e-7*p.w,p.w); }
void fragment(){ vec4 t=texture(shapes,(clamp(UV,vec2(.004),vec2(.996))+vC)*vec2(.5,.25)); float here=smoothstep(vI.y-.06,vI.y+.10,much); float al=t.a*here; if(al<.004) discard;
  vec2 n=t.rg*2.-1.; float z=sqrt(max(0.,1.-dot(n,n))); vec3 N=vec3(n,z); vec3 v=normalize(vD); float s=max(dot(v,disc),0.);
  float l=dot(N,normalize(vL+vec3(0.,.25,.12))); float k=smoothstep(-.35,.25,l)*.55+smoothstep(.15,.75,l)*.45; k*=.55+.45*t.b;
  vec3 warm=glow.rgb*glow.a; vec3 c=mix(under,cloud,k); c*=.86+.14*t.b; c=mix(c,cloud*vec3(1.02,.86,.84),smoothstep(.25,.5,k)*smoothstep(.8,.5,k)*.35);
  /* against the sun its edges burn */
  float edge=smoothstep(.95,.35,t.a)+pow(1.-z,2.)*.8; c+=warm*edge*pow(s,5.)*.9; c+=warm*pow(s,3.)*.12;
  if(flash.w>.002) c+=lit_within(v,.35+.65*smoothstep(.3,1.,t.a))+vec3(.75,.78,1.)*bolt(v)*.55;
  float haze=vI.z*(1.-smoothstep(.02,.34,v.y)*.75); c=mix(c,mix(hor,air_colour(v),.35),haze*.72); al*=smoothstep(-.005,.03,v.y);
  ALBEDO=c; ALPHA=al*mix(.97,.80,vI.z*.5); }
