shader_type spatial;
render_mode unshaded, blend_mix, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
/* The second half of lens.gdshader: how far one sees under the water's edge. */
#include "res://shaders/light.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform vec3 tint=vec3(1.); uniform vec3 murk=vec3(0.); uniform float thick=.02; uniform float under=0.; uniform float face=0.;
vec3 at_(vec2 uv,float z,mat4 back){ vec4 p=back*vec4(uv*2.-1.,z,1.); return p.xyz/p.w; }
void vertex(){ POSITION=vec4(VERTEX.xy,1.,1.); }
void fragment(){ float y=(INV_VIEW_MATRIX*vec4(at_(SCREEN_UV,1.,INV_PROJECTION_MATRIX),1.)).y, in_=1.-smoothstep(-.002,.002,y-face); if(in_<.004) discard; float d=distance(at_(SCREEN_UV,textureLod(depth_tex,SCREEN_UV,0.).r,INV_PROJECTION_MATRIX),vec3(0.)), f=.93*(1.-exp(-pow(d*thick,1.35))), g=.93*(1.-exp(-pow(d*w_fog.a,1.35)))*under; ALBEDO=murk; ALPHA=in_*clamp(1.-(1.-f)/(1.-g),0.,1.); }
