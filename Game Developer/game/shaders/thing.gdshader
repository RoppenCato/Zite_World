shader_type spatial;
render_mode cull_back;
/* Walls, rocks, props, weapons: colours in the corners (COLOR, linear); its alpha is 1 for what is lit and goes to 0 for what shines by itself. Look.mat("thing"). */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
uniform float glow = 1.7;
varying vec3 vW; varying vec3 vN;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
  vec3 wn=normalize(vN)*(FRONT_FACING?1.:-1.), c=COLOR.rgb; float own=1.-COLOR.a;
  /* a breath of paint: large soft patches lighter and darker, so that no wall is one colour */
  float d=distance(vW,CAMERA_POSITION_WORLD), k=textureLod(w_noise,vW.xz*.11+vW.y*.17,0.).r-.5; c*=1.+k*.22; c=mix(c,c*vec3(1.05,.98,.92),clamp(k*1.5,0.,1.));
  weather_on(c,vW,wn,1.);
  ALBEDO=c*(1.-own); EMISSION=COLOR.rgb*own*glow; ROUGHNESS=1.; SPECULAR=0.;
  IRRADIANCE=vec4(shade(wn),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL);
  if(LIGHT_IS_DIRECTIONAL){ float h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.); SPECULAR_LIGHT+=LIGHT_COLOR*a*(ALBEDO*.5+.02)*smoothstep(.90,.99,h)*.35/PI*mix(1.,3.,w_wet.x); } }
