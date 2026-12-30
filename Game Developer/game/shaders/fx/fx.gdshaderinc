/* What every effect shares: one clock (fxT, set by src/fx/fx.gd: it stands when the game stands), the land's height, three colours from the rim to the heart, and how a thing comes and goes.
   Nothing is moved by hand each frame: each shader reckons where its thing is from its age. The picture is laid on premultiplied: c1.a says how much of it is light (1) and how much paint (0).
   Every one of them says fog_disabled: the engine's fog would be laid on the empty corners of a card too, as pale squares. */
global uniform float fxT;
global uniform sampler2D fxH : filter_linear, repeat_disable;     // the land's height, metres
global uniform vec4 fxHB;                                          // where that picture lies: x, z of its corner, 1/wide, 1/deep
global uniform vec3 w_side; global uniform vec4 w_sun; global uniform vec3 w_up; global uniform vec3 w_down;      // the light of the world (src/world/sky.gd)
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;     // R clouds, G cells, B veins, A fine
uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
instance uniform vec4 when = vec4(0.,1.,.25,1e9);                  // born; how long it lives (0 or less: until told); how long it takes to go; when it was told to
instance uniform vec4 c0 = vec4(1.,1.,1.,1.);                      // the heart, a: how bright
instance uniform vec4 c1 = vec4(1.,.5,.1,.6);                      // the body, a: light (1) or paint (0)
instance uniform vec4 c2 = vec4(.4,.05,.0,1.);                     // the rim, a: how thick
const float PI2 = 6.2831853;
global uniform vec3 w_hero;                                        // where she stands (src/world/sky.gd)
uniform vec4 foe = vec4(0.,-1e4,0.,.5);                            // whom she has chosen: his feet, and half as wide as he is (src/fx/fx.gd)

/* How much of a thing, so wide on each side, stands between the eye and somebody: 0..1. Seen from above, and the nearer the eye the more it hides. */
float before(vec3 p,vec3 who,float r,vec3 eye,float wide){ vec2 h=who.xz-eye.xz, q=p.xz-eye.xz; float l=max(dot(h,h),.01), t=dot(q,h)/l, s=abs(q.x*h.y-q.y*h.x)/sqrt(l); return smoothstep(-.10,.02,t)*(1.-smoothstep(.93,1.,t))*(1.-smoothstep(0.,.45,s-wide-r*clamp(t,0.,1.)))*step(abs(who.y-p.y),7.); }
/* what is so large and so near that it would fill the glass is thin: s half its size, d how far off */
float fills(float s,float d){ return smoothstep(.24,.65,s/max(d,.1)); }
/* ... her, or him whom she fights: both must be seen through every effect */
float way(vec3 p,float wide,vec3 eye){ return max(before(p,w_hero,.45,eye,wide),before(p,foe.xyz,foe.w,eye,wide)); }

float age(){ return fxT-when.x; }
float part01(){ return when.y>0.?age()/when.y:.30; }                                       // 0..1 of its life; what stays stands at 0.30
bool dead(){ float a=age(); return a<0.||(when.y>0.&&a>when.y)||fxT>when.w+when.z; }
float going(){ return 1.-smoothstep(when.w,when.w+when.z,fxT); }
float coming(float t){ return when.y>0.?1.:smoothstep(0.,t,age()); }
/* the light of the hour, for what is paint: smoke and dust are dark in the evening */
vec3 day(){ return min(w_side*1.1+w_sun.rgb*.7,vec3(1.1)); }
vec3 ramp(float v){ vec3 c=mix(c2.rgb,c1.rgb,smoothstep(.02,.52,v)); c=mix(c,c0.rgb,smoothstep(.56,1.04,v)); return c*(.74+v*.55*c0.a)*mix(day(),vec3(1.),smoothstep(0.,.30,c1.a)); }
/* how much of it is light: by day light alone is lost on a bright meadow, so there it covers more of what is behind it */
float lit(){ return c1.a*(1.-.55*smoothstep(.40,.95,dot(day(),vec3(.3333)))); }
float sq(float x){ return x*x; }                                                                  // a power of a number under nought is no number, and the glow spreads it over the picture: sq, or max(x,0.)
float h1(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
vec3 h3(float n){ return fract(sin(vec3(n,n+17.31,n+41.73)*vec3(127.1,311.7,74.7))*43758.5453); }
mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(vec2(c,s),vec2(-s,c)); }
float land(vec2 p){ return textureLod(fxH,(p-fxHB.xy)*fxHB.zw,0.).r; }
/* thins out where it meets what stands behind it: no straight line across smoke or light. z: VERTEX.z */
float soft(vec2 uv,float z,mat4 inv,float k){ vec4 v=inv*vec4(uv*2.-1.,textureLod(deep,uv,0.).r,1.); return clamp((z-v.z/v.w)/k,0.,1.); }
/* and before the eye, so that nothing fills the picture */
float near(float z){ return smoothstep(.5,2.2,-z); }
