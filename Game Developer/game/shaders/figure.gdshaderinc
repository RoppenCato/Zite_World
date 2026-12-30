/* Whoever moves, in the same light as what is round him. For each one, as instance uniforms: tint (dyed), flash (the pale blink of one who is struck), fade (0..1, dissolves), rim (how strong the edge of light is; 1 the usual) and
   for the starter's own figures melt (thins out before the eye), fur, bristle, swell. */
instance uniform vec3 tint : source_color = vec3(1.); instance uniform float flash = 0.; instance uniform float fade = 0.; instance uniform vec4 rim : source_color = vec4(1.,1.,1.,1.);
instance uniform float melt = 0.; instance uniform float bristle = 0.; instance uniform float fur = 0.; instance uniform float swell = 0.;
uniform float glow = 1.9;
varying vec3 vW; varying vec3 vN; varying vec4 vC;
#ifdef CORNERS
vec3 lin(vec3 c){ return mix(pow((c+.055)/1.055,vec3(2.4)),c/12.92,step(c,vec3(.04045))); }
#endif
void vertex(){
#ifdef CORNERS
  VERTEX+=vec3(VERTEX.x*1.1,.125,.035)*bristle*(1.-CUSTOM0.a)+NORMAL*swell; vC=vec4(lin(CUSTOM0.rgb)*tint,mix(CUSTOM0.a,1.,fur));
#else
  VERTEX+=NORMAL*swell; vC=vec4(COLOR.rgb*tint,COLOR.a);
#endif
  vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
  float near=distance(vW,CAMERA_POSITION_WORLD), gone=max(melt,1.-clamp((near-.35)/.35,0.,1.));
  if(!IN_SHADOW_PASS&&gone>.004&&dither(FRAGCOORD.xy)<gone) discard;
  /* he dissolves into light from the feet up, with a bright edge */
  float edge=0.; if(fade>.002){ float k=textureLod(w_noise,vW.xy*.55+vW.z*.31,0.).g*.55+textureLod(w_noise,vW.zy*1.7,0.).b*.25+.2; float f=k-fade*1.12; if(f<0.) discard; edge=1.-smoothstep(0.,.09,f); }
  vec3 wn=normalize(vN)*(FRONT_FACING?1.:-1.); vec3 c=clamp(vC.rgb,0.,2.); float own=1.-clamp(vC.a,0.,1.);
  if(w_wet.x+w_wet.y>.01){ c*=1.-.20*w_wet.x; /* snow stays on shoulders, hats and backs, as long as it falls */ c=mix(c,vec3(.80,.86,.95),w_wet.y*smoothstep(.62,.92,wn.y)*.72*(1.-own)); }
  float r=rim_of(NORMAL,VIEW), up=clamp(wn.y*.6+.55,0.,1.);
  ALBEDO=mix(c*(1.-own),vec3(1.,.95,.88),flash*.75);
  EMISSION=c*own*glow+vec3(1.,.93,.82)*flash*.55+rim.rgb*rim.a*r*up*(w_up*.55+w_side*.35)*(c*.7+.10)+vec3(.65,.85,1.)*edge*2.2;
  ROUGHNESS=.8; SPECULAR=0.; /* where it is dark he still reads: a faint cool light from where the eye is */
  float dark=1.-smoothstep(.22,.95,grey(w_up)+grey(w_sun.rgb)*.8); vec3 fill=vec3(.52,.66,1.)*dark*(.16+.42*clamp(dot(NORMAL,VIEW),0.,1.)); EMISSION+=vec3(.55,.70,1.)*dark*(.012+r*.10)*(1.-own);
  IRRADIANCE=vec4(fill+shade(wn)*mix(.78,1.,smoothstep(.0,.6,vW.y-w_hero.y+step(1.2,distance(vW.xz,w_hero.xz)))),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL);
  float r=rim_of(NORMAL,VIEW), b=smoothstep(-.15,.75,dot(-VIEW,LIGHT)), h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.);
  SPECULAR_LIGHT+=LIGHT_COLOR*a*rim.a*(ALBEDO*.9+.06)*r*(.35+1.3*b)*.55/PI; 
  SPECULAR_LIGHT+=LIGHT_COLOR*a*(ALBEDO*.6+.03)*smoothstep(.88,.985,h)*mix(.30,.85,w_wet.x)/PI; }
