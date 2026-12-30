shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
/* The rainbow (heaven.gd): across from the sun, before the far land and behind the near. A real one sinks under the ground when the sun stands high; this one never sinks further than so that its whole arch stands in the picture. By night the moon's: pale. */
#include "res://shaders/light.gdshaderinc"
uniform float much=0.; const float AWAY=430.;
varying vec2 vU; varying float vUp;
void vertex(){ vec2 h=normalize(w_sun_dir.xz+vec2(1e-4)); float down=clamp(w_sun_dir.y,.36,.44); vec3 c=vec3(-h.x*sqrt(1.-down*down),-down,-h.y*sqrt(1.-down*down)), r=normalize(cross(vec3(0.,1.,0.),c)), u=cross(c,r); float a=UV.x*6.28318, g=radians(mix(35.,56.,UV.y)); vec3 d=c*cos(g)+(r*sin(a)+u*cos(a))*sin(g);
  vU=vec2(UV.x,mix(35.,56.,UV.y)); vUp=d.y; POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*d*AWAY,1.); }
vec3 hues(float t){ return vec3(smoothstep(.42,.80,t)+.42*smoothstep(.24,.02,t),smoothstep(.20,.46,t)*smoothstep(.96,.62,t)*.92,smoothstep(.52,.26,t))*smoothstep(0.,.16,t)*smoothstep(1.,.86,t); }
void fragment(){ float g=vU.y; vec3 c=hues((g-39.4)/3.9)+hues((54.6-g)/4.6)*.20+vec3(.10,.11,.12)*smoothstep(35.,39.6,g)*smoothstep(40.6,39.6,g);
  float patchy=.80+.45*textureLod(w_noise,vec2(vU.x*2.3,w_time*.004),0.).r; c=mix(c,vec3(grey(c))*vec3(.92,.96,1.15),.72*w_sun.w); ALBEDO=c*much*patchy*(.10+.46*min(grey(w_sun.rgb),1.1))*smoothstep(-.20,-.06,vUp); }
