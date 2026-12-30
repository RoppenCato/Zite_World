shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled, world_vertex_coords, skip_vertex_transform;
/* When ice dust hangs in the air at night, every lamp has a pillar of its own light standing over it (src/world/motes.gd). MODEL_MATRIX: the lamp; INSTANCE_CUSTOM: its colour, a number of its own. */
#include "res://shaders/light.gdshaderinc"
uniform float much=0.;
varying vec2 vU; varying vec4 vC;
void vertex(){ vec3 at=MODEL_MATRIX[3].xyz, e=at-w_eye; float d=length(e.xz); vec2 side=vec2(-e.z,e.x)/max(d,.1); vec2 q=UV*2.-1.; float high=7.+6.*INSTANCE_CUSTOM.a; vU=vec2(q.x,1.-UV.y); vC=vec4(INSTANCE_CUSTOM.rgb*(.85+.15*sin(w_time*.7+INSTANCE_CUSTOM.a*40.)),much*smoothstep(3.,9.,d)*(1.-smoothstep(110.,150.,d)));
  vec3 p=at+vec3(side.x*q.x*(.26+d*.004),vU.y*high-.6,side.y*q.x*(.26+d*.004)); if(vC.a<.004) p=vec3(0.,-1e6,0.); VERTEX=p; POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.)); vC.rgb*=1.-air_from(p,w_eye).a*.6; }
void fragment(){ float x=max(0.,1.-vU.x*vU.x), y=vU.y; ALBEDO=vC.rgb*vC.a*max(0.,x*x*.14+exp(-vU.x*vU.x*26.)*.34)*smoothstep(0.,.05,y)*pow(max(0.,1.-y),1.7)*(.75+.5*textureLod(w_noise,vec2(vU.x*.05+vC.r*3.,y*.6-w_time*.01),0.).g); }
