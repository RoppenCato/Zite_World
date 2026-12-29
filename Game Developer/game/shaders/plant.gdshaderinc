uniform float glow = 1.7;
uniform vec4 feet[8];                       // who walks there: place, and how wide he pushes
uniform float near_fade = 1.6;              // what stands so near before the eye thins out
varying vec3 vW; varying vec3 vN; varying vec2 vL; varying float vOwn; varying vec3 vC;
void vertex(){
  vec3 root=(MODEL_MATRIX*vec4(0.,0.,0.,1.)).xyz; vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL);
  float w=UV.x, own=UV.y, tall=max(p.y-root.y,0.), tree=dot(lots(floor(root.xz*4.)),vec2(1.)); vOwn=own;
  /* three movements: the whole leans slowly, limbs in their own time, leaves quickly */
  float g=gust(root.xz), s=w_wind.z; vec2 d=normalize(w_wind.xy+vec2(1e-5));
  float lean=(.35+.65*g)*s*(1.+.35*sin(w_time*.9+tree*6.3))*min(tall*tall*.0009,.55);
  p.xz+=d*lean;
  float ph=w_time*(1.7+own*.8)+own*31.+dot(root.xz,vec2(.13,.17)); float a=w*s*(.35+.65*g);
  p+=vec3(d.x,-.35,d.y)*sin(ph)*a*.11; p+=vN*sin(ph*2.7+dot(p,vec3(1.3,.9,1.7)))*a*.035;
  for(int i=0;i<8;i++){ if(feet[i].w<=0.) break; vec2 q=p.xz-feet[i].xz; float r=length(q), h=p.y-feet[i].y; if(h<1.7&&r<feet[i].w+.5){ float k=w*(1.-smoothstep(feet[i].w*.3,feet[i].w+.5,r))*(1.-smoothstep(1.,1.7,h)); p.xz+=q/max(r,.05)*k*.34; p.y-=k*.12; } }
  vW=p; vL=vec2(w,step(.02,w)); VERTEX=(inverse(MODEL_MATRIX)*vec4(p,1.)).xyz; vC=COLOR.rgb;
#ifdef MANY
  /* each its own shade: a little lighter, darker, warmer */ float t=INSTANCE_CUSTOM.r; vC*=mix(vec3(.86,.90,.98),vec3(1.12,1.06,.92),t);
#endif
}
void fragment(){
  float d=distance(vW,CAMERA_POSITION_WORLD); if(!IN_SHADOW_PASS&&d<near_fade&&dither(FRAGCOORD.xy)>smoothstep(near_fade*.35,near_fade,d)) discard;
  vec3 wn=normalize(vN); if(!FRONT_FACING&&vL.x<.02) wn=-wn; vec3 c=vC; float own=1.-COLOR.a;
  c*=1.+(vOwn-.5)*.24*vL.y; weather_on(c,vW,wn,mix(1.,.7,vL.y));
  NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
  ALBEDO=c*(1.-own); EMISSION=c*own*glow; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(wn),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL?.55*vL.y:.25*vL.y)*vec3(1.05,1.1,.7); }
