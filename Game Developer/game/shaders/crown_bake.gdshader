shader_type spatial;
render_mode unshaded, blend_mul, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
/* Paints the map of shade from straight above (src/world/crown.gd): each crown a soft disc, each house a soft square about its walls, one laid over the other. r: how much of the sky's light is left, g: 1 less how much blossom hangs over the place. */
instance uniform vec4 what = vec4(.5,0.,1.,0.);     // how dark in its middle, how much blossom, how much wider than the thing itself; 1 a box
varying vec2 vQ; varying vec2 vS;
void vertex(){ vS=vec2(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[2].xyz)); if(what.w<.5) VERTEX.xz*=what.z; vQ=UV*2.-1.; }
void fragment(){ float k; if(what.w<.5){ float r=length(vQ); k=.62*(1.-smoothstep(.30,1.,r))+.38*(1.-smoothstep(.0,.34,r)); } else { const float m=1.8; vec2 q=max(abs(vQ)*vS-(vS-m),0.); float r=length(q)/m; k=(1.-r)*(1.-r)*step(r,1.); }
  ALBEDO=vec3(1.-what.x*k,1.-what.y*clamp(k*1.8,0.,1.),1.); }
