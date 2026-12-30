uniform float glow = 1.7;
uniform vec4 feet[8];                       // who walks there: place, and how wide he pushes
uniform float near_fade = 1.6;              // what stands so near before the eye thins out
varying vec3 vW; varying vec3 vN; varying vec2 vL; varying float vOwn; varying vec3 vC;
void vertex(){
  vec3 root=MODEL_MATRIX[3].xyz, p=VERTEX; vN=normalize(NORMAL);
  float w=UV.x, own=UV.y, tall=max(p.y-root.y,0.), tree=dot(lots(floor(root.xz*4.)),vec2(1.)); vOwn=own;
  /* three movements: the whole leans slowly, limbs in their own time, leaves quickly */
  float g=gust(root.xz), s=w_wind.z; vec2 d=normalize(w_wind.xy+vec2(1e-5));
  float lean=(.35+.65*g)*s*(1.+.35*sin(w_time*.9+tree*6.3))*min(tall*tall*.0009,.55);
  p.xz+=d*lean;
  float ph=w_time*(1.7+own*.8)+own*31.+dot(root.xz,vec2(.13,.17)); float a=w*s*(.35+.65*g);
  p+=vec3(d.x,-.35,d.y)*sin(ph)*a*.11; p+=vN*sin(ph*2.7+dot(p,vec3(1.3,.9,1.7)))*a*.035;
  for(int i=0;i<8;i++){ if(feet[i].w<=0.) break; vec2 q=p.xz-feet[i].xz; float r=length(q), h=p.y-feet[i].y; if(h<1.7&&r<feet[i].w+.5){ float k=w*(1.-smoothstep(feet[i].w*.3,feet[i].w+.5,r))*(1.-smoothstep(1.,1.7,h)); p.xz+=q/max(r,.05)*k*.34; p.y-=k*.12; } }
  vW=p; vL=vec2(w,step(.02,w)); VERTEX=p; vC=COLOR.rgb; vC=mix(vC,vC*1.22+grey(vC)*.16,vL.y*g*smoothstep(1.25,2.2,s));      // a strong gust turns up the pale side of the leaves
#ifdef MANY
  /* each its own shade: a little lighter, darker, warmer */ float t=INSTANCE_CUSTOM.r; vC*=mix(vec3(.84,.90,1.),vec3(1.14,1.06,.90),t); float gone; VERTEX=many(p,root,t,gone); vGone=gone; float o=off(root); vOff=o<=0.?0.:mix(.12,.80,vL.y>.5?min(o*1.1,1.):max(o*1.1-.1,0.)); /* the dots go from .14 to .78: so all of the half second is seen */
#endif
}
void fragment(){
#ifdef MANY
  if(gone_by(FRAGCOORD.xy)||!IN_SHADOW_PASS&&off_by(FRAGCOORD.xy)) discard;
#endif
  /* what comes between the eye and the hero thins out, so that he is never lost behind a crown, in a cone that is wide round him, so that who strikes him is seen too; and what hangs before the eye itself in the first third of the way is gone: only what is nearer than he is, however far off the eye stands (20 m at the most) */
  float d=distance(vW,CAMERA_POSITION_WORLD); vec3 h=w_hero+vec3(0.,1.2,0.)-CAMERA_POSITION_WORLD; float l=dot(h,h); if(!IN_SHADOW_PASS&&(d<near_fade||d*d<l+1.6&&l<600.)){ float stay=smoothstep(near_fade*.35,near_fade,d); vec3 q=vW-CAMERA_POSITION_WORLD; float t=dot(q,h)/max(l,.01); if(t>0.&&t<.93){ float wide=mix(1.1,3.2,t); stay=min(stay,.08+.92*smoothstep(wide*.5,wide,length(q-h*t))); } if(t>-.2) stay=min(stay,smoothstep(.34,.52,d/sqrt(max(l,.01)))); if(stay<1.&&dither(FRAGCOORD.xy)>=stay) discard; }
  vec3 wn=normalize(vN); vec3 c=clamp(vC,0.,2.); float own=1.-clamp(COLOR.a,0.,1.);
  c*=1.+(vOwn-.5)*.24*vL.y; if(vL.y<.5){ float k=textureLod(w_noise,vW.xz*.11+vW.y*.17,0.).r-.5; c*=1.+k*.24; c=mix(c,c*vec3(1.06,.98,.92),clamp(k*1.5,0.,1.)); } weather_on(c,vW,wn,mix(1.,.7,vL.y));
  NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
  ALBEDO=c*(1.-own); EMISSION=c*own*glow; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(wn),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL?.55*vL.y:.25*vL.y)*vec3(1.05,1.1,.7); }
