shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
/* A window with a fire behind it at night (src/world/lamps.gd): brightest low down, darker at the edges, thick and thin in it, a cross of lead over it; it comes with the dusk and goes with the morning. COLOR.r: its own number */
#include "res://shaders/light.gdshaderinc"
varying vec3 vW; varying flat float k;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; k=COLOR.r; }
void fragment(){ float on=smoothstep(.10+.25*k,.40+.25*k,w_sun.w); if(on<=0.||dither(FRAGCOORD.xy)>=on) discard;
  vec2 q=UV; float n=texture(w_noise,q*vec2(.31,.23)+k*7.).r*.6+texture(w_noise,q*vec2(.9,.7)+k*3.).g*.4, r=length((q-vec2(.5+.25*(k-.5),.72))*vec2(1.,.85));
  float beat=.95+.05*sin(w_time*7.1+k*40.)*sin(w_time*4.3+k*17.), bars=1.-.75*max(1.-smoothstep(.018,.034,abs(q.x-.5)),1.-smoothstep(.016,.030,abs(q.y-.5)));
  vec2 b=min(q,1.-q); float edge=smoothstep(0.,.11,min(b.x*1.2,b.y)+(n-.5)*.05), l=(1.-smoothstep(.05,.85,r)*.55)*(.76+.48*n)*mix(.55,1.,edge)*bars*beat;
  vec3 c=mix(vec3(.42,.105,.018),vec3(1.05,.52,.15),smoothstep(.22,.92,l)); ALBEDO=c*l*2.2; FOG=air_from(vW,CAMERA_POSITION_WORLD); }
