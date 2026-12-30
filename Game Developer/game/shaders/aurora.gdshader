shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
/* Ribbons of light across the night, broad and slow, as if a brush had been drawn over the sky: turquoise at the hem, violet and rose above. UV.x along, UV.y up; COLOR.r which ribbon. heaven.gd */
#include "res://shaders/light.gdshaderinc"
uniform float much=0.;
varying vec3 vD; varying float vR;
void vertex(){ float r=COLOR.r*8.; vR=r; float u=(UV.x-.5)*2., t=w_time*.012; float way=r*2.4+.6;
  vec2 d=vec2(sin(way),cos(way)), q=vec2(d.y,-d.x); float off=mix(-.2,1.25,fract(r*.618+.3)); vec2 p=q*u*4.2+d*(off+sin(u*2.1+r*1.7+t)*.55+sin(u*4.7+r*3.1-t*1.7)*.20+sin(u*9.3+t*2.3+r)*.07);
  float y=.62+.10*sin(u*3.+r+t*1.3)+UV.y*(.75+.25*sin(u*2.7+r*2.+t)); p+=d*UV.y*.30; vec3 w=vec3(p.x,y,p.y); vD=w; vec4 P=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*w,1.); POSITION=vec4(P.xy,2e-7*P.w,P.w); }
void fragment(){ if(much<.005) discard; float u=clamp(UV.x,0.,1.), y=clamp(UV.y,0.,1.), t=w_time*.010; float ray=textureLod(w_noise,vec2(u*2.6+vR*.31+t*.35,.13+y*.04),0.).r*.6+textureLod(w_noise,vec2(u*8.5-t*.5,.61+y*.02+vR*.2),0.).g*.4; float big=textureLod(w_noise,vec2(u*.7+vR*.17-t*.3,.37),0.).r;
  float hem=smoothstep(0.,.05+.10*ray,y), up=pow(max(1.-y,0.),1.5+1.6*(1.-ray)); float al=hem*up*(.25+.95*smoothstep(.25,.85,ray))*smoothstep(.22,.62,big)*smoothstep(0.,.16,u)*smoothstep(1.,.84,u);
  vec3 a=vec3(.05,.95,.72), b=vec3(.10,.55,1.), c=vec3(.62,.22,1.), e=vec3(1.,.28,.72); float h=clamp(y*1.25+(ray-.5)*.30+.18*sin(vR*2.),0.,1.); vec3 col=mix(mix(a,b,smoothstep(0.,.32,h)),mix(c,e,smoothstep(.55,1.,h)),smoothstep(.22,.62,h));
  vec3 v=normalize(vD); ALBEDO=col*al*much*.62*smoothstep(.02,.22,v.y); ALPHA=1.; }
