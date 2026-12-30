shader_type spatial;
render_mode unshaded, blend_mul, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
/* The water's edge going over the picture, for the few frames in which it does: what lies under it has the water's light at once, though the light of the whole world comes after it softly (Deep.under). Where the near end of the eye's sight is under the water's face, there is water.
   This one tints, lens_murk.gdshader after it lays the distance over. src/world/deep.gd */
#include "res://shaders/light.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform vec3 tint=vec3(1.); uniform vec3 murk=vec3(0.); uniform float thick=.02; uniform float under=0.; uniform float face=0.;
vec3 at_(vec2 uv,float z,mat4 back){ vec4 p=back*vec4(uv*2.-1.,z,1.); return p.xyz/p.w; }
void vertex(){ POSITION=vec4(VERTEX.xy,1.,1.); }
void fragment(){ float y=(INV_VIEW_MATRIX*vec4(at_(SCREEN_UV,1.,INV_PROJECTION_MATRIX),1.)).y, in_=1.-smoothstep(-.002,.002,y-face); if(in_<.004) discard; ALBEDO=mix(vec3(1.),tint/mix(vec3(1.),tint,under),in_); }
