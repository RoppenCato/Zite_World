shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_back, shadows_disabled;
/* A coat of light over somebody's whole figure (material_overlay): ice, gold, stone, shadow. Its uniforms are the material's own: one material for each who wears one. */
global uniform float fxT; uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 k0 = vec4(1.); uniform vec4 k1 = vec4(1.,.8,.2,.8); uniform vec4 k2 = vec4(.5,.2,.0,1.); uniform float born = 0.; uniform float over = 1e9; uniform float grow = .025; uniform float flow = 1.; uniform float thick = .35; varying vec3 vW;
void vertex(){ VERTEX+=NORMAL*grow*smoothstep(0.,.3,fxT-born); vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ float f=pow(1.-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.,1.),1.7), n=texture(noise,vW.xy*.45+vW.zy*.3-vec2(0.,fxT*.28*flow)).b, m=texture(noise,vW.zy*.8+vW.x*.5-vec2(0.,fxT*.4*flow)).g; float on=smoothstep(0.,.3,fxT-born)*(1.-smoothstep(over,over+.4,fxT)); float d=clamp(f*.95+n*n*.45*thick*2.+thick*.35*m,0.,1.)*on, v=clamp(f*.75+n*n*.55,0.,1.); vec3 c=mix(k2.rgb,k1.rgb,smoothstep(.02,.5,v)); c=mix(c,k0.rgb,smoothstep(.5,.98,v))*(.7+v*k0.a); PREMUL_ALPHA_FACTOR=1.; ALBEDO=c*d*k2.a; ALPHA=d*k2.a*(1.-k1.a); }
