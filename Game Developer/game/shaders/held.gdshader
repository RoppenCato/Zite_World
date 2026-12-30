shader_type spatial;
/* What is held or hung on somebody and comes out of game/shapes: colours in CUSTOM0; for the small things that fly (Bits) the colour of each one (INSTANCE_CUSTOM, where CUSTOM0.a is 0). What is grey is iron and gives the sun back. */
#include "res://shaders/light.gdshaderinc"
vec3 lin(vec3 c){ return mix(pow((c+.055)/1.055,vec3(2.4)),c/12.92,step(c,vec3(.04045))); }
varying vec3 vW; varying vec3 vC; varying vec3 vN;
instance uniform float melt = 0.; /* thins out before the eye with him who holds it (Fig.melt) */
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL); vC=CUSTOM0.a<.01&&CUSTOM0.r>.99?INSTANCE_CUSTOM.rgb:lin(CUSTOM0.rgb); }
void fragment(){ float d=distance(vW,CAMERA_POSITION_WORLD); float gone=max(melt,1.-clamp((d-.35)/.45,0.,1.)); if(!IN_SHADOW_PASS&&gone>.004&&dither(FRAGCOORD.xy)<gone) discard;
  vec3 wn=normalize(vN)*(FRONT_FACING?1.:-1.); ALBEDO=vC; ROUGHNESS=.5; SPECULAR=0.; IRRADIANCE=vec4(shade(wn),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL);
  float h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.), iron=1.-smoothstep(.04,.14,max(ALBEDO.r,max(ALBEDO.g,ALBEDO.b))-min(ALBEDO.r,min(ALBEDO.g,ALBEDO.b))); SPECULAR_LIGHT+=LIGHT_COLOR*a*(ALBEDO*1.7+.05)*iron*(smoothstep(.78,.94,h)*.35+smoothstep(.955,.985,h)*.9)/PI; }
