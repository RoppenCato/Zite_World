shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
/* The two arms of the lighthouse's light: strong at the lamp, gone at the end, softer at the rim; by night, and a little by day under the storm. UV.y: 0 at the lamp, 1 at the end. Owner: Chuck (places.gd). */
global uniform vec4 w_sun;
void fragment(){
  float rim=abs(dot(normalize(NORMAL),normalize(VIEW))), much=mix(.10,.55,w_sun.w);
  ALBEDO=vec3(1.,.93,.72)*much*pow(rim,1.6)*pow(max(0.,1.-UV.y),1.7)*smoothstep(0.,.02,UV.y)
    *smoothstep(4.,30.,-VERTEX.z); /* it fades before the eye: no flash when an arm goes over him */ }
