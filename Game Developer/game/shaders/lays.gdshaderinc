/* Painted detail laid over the ground and the stones near the eye: one picture of seven sheets, one under the other (world/tex/sheets.webp: grass, earth, gravel, sand, litter, stone, wrack).
   r: darker or lighter (.5 as it is), g: toward the first or the second of two colours, b and a: which way it leans. shA hides the repeats: two throws of the same sheet melt into each other */
global uniform sampler2DArray uSh : repeat_enable, filter_linear_mipmap_anisotropic;
#ifdef LOW
vec4 shA(float l,vec2 u){ return texture(uSh,vec3(u,l)); }
#else
vec4 shA(float l,vec2 u){ vec2 a=dFdx(u), b=dFdy(u); float k=texture(uN,u*.083+l*.17).r*9., i=floor(k), f=k-i; vec2 o=fract(sin(vec2(i,i+.5)*vec2(3.17,7.31))*43758.5), q=fract(sin(vec2(i+1.,i+1.5)*vec2(3.17,7.31))*43758.5); vec4 A=textureGrad(uSh,vec3(u+(f>.68?q:o),l),a,b); if(f>.32&&f<.68){ vec4 B=textureGrad(uSh,vec3(u+q,l),a,b); A=mix(A,B,smoothstep(.36,.64,f-.18*(A.r-B.r)*(1.-abs(f*2.-1.)))); } return A; }
#endif
/* the sheet s laid on the colour c: w how much of it, A and B its two colours, k how much of its light and dark */
void lay(inout vec3 c,vec4 s,float w,vec3 A,vec3 B,float k){ float h=s.g*2.-1., v=mix(1.,s.r*2.,k); vec3 q=mix(c*v,A*v,clamp(-h,0.,1.)); q=mix(q,B*v,clamp(h,0.,1.)); c=mix(c,q,w); }
/* the sheet of stone, laid from three sides */
#ifdef ROCK
#define STONE_AT(u) texture(uSh,vec3(u,5.))
#else
#define STONE_AT(u) shA(5.,u)
#endif
void stoneLay(inout vec3 c,inout vec3 lean,vec3 p,vec3 n,float sc,float w,vec3 A,vec3 B){ vec3 a=pow(abs(n),vec3(5.)); a/=a.x+a.y+a.z; vec4 s=vec4(0.); vec3 l=vec3(0.); vec4 t;
  if(a.x>.06){ t=STONE_AT(vec2(p.z,-p.y)*sc); s+=t*a.x; l+=vec3(0.,-(t.a*2.-1.),t.b*2.-1.)*a.x; }
  if(a.y>.06){ t=STONE_AT(p.xz*sc); s+=t*a.y; l+=vec3(t.b*2.-1.,0.,t.a*2.-1.)*a.y; }
  if(a.z>.06){ t=STONE_AT(vec2(p.x,-p.y)*sc); s+=t*a.z; l+=vec3(t.b*2.-1.,-(t.a*2.-1.),0.)*a.z; }
  s/=max(.01,s.r>0.?dot(step(vec3(.06),a),a):1.); lay(c,s,w,A,B,.92); lean+=l*w; }
