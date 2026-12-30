/* what glows from within; crystal.gdshader one by one, crystal_many.gdshader by the thousand */
uniform float glow = 1.25; uniform float deep = 1.; uniform float hazy = 1.;
varying vec3 vW; varying vec3 vN;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL);
#ifdef MANY
  float gone; vec3 w=many(vW,MODEL_MATRIX[3].xyz,INSTANCE_CUSTOM.r,gone); vGone=gone; VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;
#endif
}
void fragment(){
#ifdef MANY
  if(gone_by(FRAGCOORD.xy)) discard;
#endif
  vec3 v=normalize(vW-CAMERA_POSITION_WORLD), wn=normalize(vN); if(!FRONT_FACING) wn=-wn; float own=1.-COLOR.a; vec3 c=COLOR.rgb;
  float f=pow(1.-clamp(dot(-v,wn),0.,1.),2.5);
  /* the inside: two layers of light behind the face, seen through it */
  vec3 q=vW+refract(v,wn,.72)*deep*.9; float a=textureLod(w_noise,q.xy*.09+q.z*.07+vec2(0.,-w_time*.006),0.).r, b=textureLod(w_noise,(q.zy+q.x*.3)*.21/max(deep,.5)+vec2(0.,w_time*.011),0.).g;
  float in_=smoothstep(.38,.72,a*.6+b*.4);
  vec3 r=reflect(v,wn); vec3 sky=mix(w_side,w_up,smoothstep(-.1,.9,r.y)); float sp=pow(max(dot(r,w_sun_dir),0.),60.);
  ALBEDO=c*mix(.55,.25,own); ROUGHNESS=1.; SPECULAR=0.;
  EMISSION=c*glow*(own*.75+.10+in_*(.45+own*.9))+sky*f*.55+w_sun.rgb*sp*1.6+mix(c,vec3(1.),.35)*f*glow*.35;
  IRRADIANCE=vec4(shade(wn),1.); vec4 air=air_from(vW,CAMERA_POSITION_WORLD); air.a*=hazy; FOG=air; }
void light(){ DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,ATTENUATION,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,ATTENUATION,.7); }
