shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled, world_vertex_coords, skip_vertex_transform;
/* Light that falls through the crowns of a wood: long soft bands along the way of the sun or the moon, where trees stand thick (src/world/motes.gd puts them). MODEL_MATRIX: where one meets the ground; its size how strong it is.
   INSTANCE_CUSTOM: how wide, how long, a number of its own, -. */
#include "res://shaders/light.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest; uniform float much=0.; uniform vec3 hue=vec3(1.);
varying vec2 vU; varying float vA; varying float vZ; varying float vOwn;
void vertex(){ vec3 root=MODEL_MATRIX[3].xyz; vec3 l=normalize(w_sun_dir+vec3(0.,.25,0.)); float len=INSTANCE_CUSTOM.g; vec3 e=root+l*len*.4-w_eye; float d=length(e); vec3 v=e/max(d,.01); vec3 s=normalize(cross(l,v)+vec3(1e-4)); vec3 p=root+l*(UV.y*len-1.)+s*(UV.x-.5)*INSTANCE_CUSTOM.r*(1.-.25*UV.y);
  float look=pow(clamp(dot(v,normalize(vec3(w_sun_dir.x,.15,w_sun_dir.z)))*.5+.5,0.,1.),2.); vOwn=INSTANCE_CUSTOM.b; vA=much*(.18+.82*look)*length(MODEL_MATRIX[0].xyz)*smoothstep(5.,12.,d)*(1.-smoothstep(48.,66.,d))*(.65+.35*sin(w_time*(.12+vOwn*.1)+vOwn*40.)); vU=UV; if(vA<.004) p=vec3(0.,-1e6,0.);
  VERTEX=p; vec4 P=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.)); POSITION=P; vZ=P.w; }
void fragment(){ float x=abs(vU.x*2.-1.); float a=(1.-x*x)*(1.-x*x)*smoothstep(0.,.25,vU.y)*smoothstep(1.,.45,vU.y); a*=.45+.9*textureLod(w_noise,vec2(vU.x*.16+vOwn*7.+w_time*.002,vU.y*.012+vOwn),0.).r;
  float z=texture(depth_tex,SCREEN_UV).r; vec4 b=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.); a*=smoothstep(0.,2.,-b.z/b.w-vZ)*smoothstep(1.,5.,vZ); ALBEDO=hue*a*vA; }
