shader_type spatial;
render_mode cull_disabled, unshaded;
/* A trinket, a bag, a mount as it lies there for him: its picture as a coin, the rim in the colour of its rarity (Drops._disc). Owner: Neil. */
#include "res://shaders/light.gdshaderinc"
uniform sampler2D pic : source_color, filter_linear_mipmap_anisotropic;
uniform float painted = 1.; uniform vec3 hue : source_color = vec3(1.); uniform vec3 ground : source_color = vec3(.5);
varying vec3 vW;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ vec2 p=UV*2.-1.; if(!FRONT_FACING) p.x=-p.x; float r=length(p); if(r>1.) discard;
  vec2 q=p/.86*.5*.94+.5; vec4 t=texture(pic,q); vec3 c=mix(mix(ground*.22,mix(ground,vec3(1.),.6),t.a),t.rgb,painted);
  float rim=smoothstep(.83,.86,r), high=.55+.45*dot(p/max(r,.01),normalize(vec2(-.5,-.8))); c=mix(c,mix(hue*.55,mix(hue,vec3(1.),.45)*1.5,high),rim); c*=1.-.45*smoothstep(.10,.0,abs(r-.84)-.0)*(1.-rim);
  ALBEDO=c; FOG=air_from(vW,CAMERA_POSITION_WORLD); }
