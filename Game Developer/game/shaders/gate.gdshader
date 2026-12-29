shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
/* What hangs in the arch between two maps: a skin of slow light one walks through (src/world/town.gd). uC its colour. UV 0..1 */
#include "res://shaders/common.gdshaderinc"
uniform vec3 uC=vec3(.55,.80,1.); varying vec3 vW;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ vec2 q=UV-.5; float t=uTime, a=texture(uN,UV*vec2(.32,.24)+vec2(t*.011,-t*.023)).r, b=texture(uN,UV.yx*vec2(.40,.52)+vec2(-t*.017,t*.013)+a*.22).g; float v=smoothstep(.36,.72,a*.5+b*.5), rim=1.-smoothstep(.34,.50,max(abs(q.x),abs(q.y)*.96));
  float lum=mix(1.,.42,uNight); vec3 c=mix(uC*.62,mix(uC,vec3(1.),.62),v)*lum+uC*(1.-rim)*.45*lum; float near=smoothstep(.5,2.2,length(CAMERA_POSITION_WORLD-vW)); ALBEDO=c; ALPHA=clamp(.34+.50*v,0.,.92)*smoothstep(0.,.5,rim)*near*(1.-fogAt(vW,CAMERA_POSITION_WORLD).a); }
