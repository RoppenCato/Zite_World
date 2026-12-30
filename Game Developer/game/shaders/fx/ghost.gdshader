shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_always, cull_back, shadows_disabled;
/* Somebody made of light: a called ancestor, a false image, a ghost crew (material_override, Fx.ghost). Thin at the feet, drifting, bright at the rim. */
global uniform float fxT; uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 k0 = vec4(.9,1.,1.,1.6); uniform vec4 k1 = vec4(.25,.65,1.,.7); uniform vec4 k2 = vec4(.04,.12,.5,.9); uniform float born = 0.; uniform float over = 1e9; uniform float foot = 0.; varying vec3 vW;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ float f=pow(1.-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.,1.),1.4), n=texture(noise,vW.xy*.35+vW.z*.2-vec2(0.,fxT*.22)).b, m=texture(noise,vW.zy*.6+vW.x*.3-vec2(0.,fxT*.35)).g; float t=fxT-born, on=smoothstep(0.,.8,t-(vW.y-foot)*.25)*(1.-smoothstep(over,over+.6,fxT)), low=mix(.25,1.,smoothstep(0.,.8,vW.y-foot+.3*(m-.5))); float v=clamp(.16+f*.78+n*n*.45,0.,1.), d=clamp(.42+f*.6+.25*m,0.,1.)*on*low; vec3 c=mix(k2.rgb,k1.rgb,smoothstep(.02,.5,v)); c=mix(c,k0.rgb,smoothstep(.5,.98,v))*(.7+v*k0.a); PREMUL_ALPHA_FACTOR=1.; ALBEDO=c*d*k2.a; ALPHA=d*k2.a*(1.-k1.a); }
