shader_type spatial;
render_mode cull_disabled;
/* Cloth that hangs: banners, awnings, washing, sails. UV.x: 0 where it is held, 1 at its free end. Lit as every thing. Owner: Chuck (places.gd). */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/between.gdshaderinc"
varying vec3 vW; varying vec3 vN;
void vertex(){
  vec3 o=(MODEL_MATRIX*vec4(0.,0.,0.,1.)).xyz; vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float own=fract(o.x*.37+o.z*.71)*6.28, f=UV.x*UV.x, s=.35+min(w_wind.z,2.4)*(.45+.9*gust(o.xz));
  vec2 d=normalize(w_wind.xy+vec2(1e-5)); float a=w_time*(2.3+s*.6)+own-UV.x*3.4+vW.x*.9+vW.z*.9;
  vec3 b=vec3(d.x,0.,d.y)*(.10+.10*sin(a*.61))*s+vec3(-d.y,0.,d.x)*.10*sin(a)*s; b.y=-dot(b.xz,b.xz)*.6+.03*sin(a*1.7); vW+=b*f*1.5;
  VERTEX=(inverse(MODEL_MATRIX)*vec4(vW,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL+vec3(.35*cos(a)*f*s,0.,.35*cos(a+1.)*f*s)); }
void fragment(){
  vec3 wn=normalize(vN)*(FRONT_FACING?1.:-1.), c=COLOR.rgb; if(!IN_SHADOW_PASS&&between(vW,wn,distance(vW,CAMERA_POSITION_WORLD),CAMERA_POSITION_WORLD,FRAGCOORD.xy)) discard;      /* an awning before the hero thins out (Neil) */
  c*=1.+(textureLod(w_noise,vW.xz*.11+vW.y*.17,0.).r-.5)*.18; NORMAL=normalize(mat3(VIEW_MATRIX)*wn);
  weather_on(c,vW,wn,1.);
  ALBEDO=c; EMISSION=c*(1.-COLOR.a)*1.7; ROUGHNESS=1.; SPECULAR=0.; BACKLIGHT=c*.35;
  IRRADIANCE=vec4(shade(wn),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+lit(-NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)*.35; }
