shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
/* What is held or hung on somebody, and the small things that fly (Bits): colours in the corners (CUSTOM0), or for the small things the colour of each one (INSTANCE_CUSTOM, where CUSTOM0.a is 0) */
#include "res://shaders/common.gdshaderinc"
varying vec3 vW; varying vec3 vC;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vC=CUSTOM0.a<.01&&CUSTOM0.r>.99?INSTANCE_CUSTOM.rgb:lin(CUSTOM0.rgb); }
void fragment(){ if(!IN_SHADOW_PASS&&uInHim<.5&&length(vW-uEye)<.5&&fract(52.9829189*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))))<1.-clamp((length(vW-uEye)-.25)/.25,0.,1.)) discard;
  vec3 wn=normalize((INV_VIEW_MATRIX*vec4(normalize(NORMAL),0.)).xyz); ALBEDO=vC; EMISSION=skyAt(vC,vW,wn)*1.06; ROUGHNESS=.5; FOG=fogAt(vW,CAMERA_POSITION_WORLD); }
void light(){ if(!LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT+=lampAt(LIGHT_COLOR,ATTENUATION,dot(NORMAL,LIGHT));
  else { vec3 so, s=sunIn(vW,ATTENUATION,so)/PI; DIFFUSE_LIGHT+=s*toon(dot(NORMAL,LIGHT))+so/PI; float nh=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.), grey=1.-smoothstep(.04,.14,max(ALBEDO.r,max(ALBEDO.g,ALBEDO.b))-min(ALBEDO.r,min(ALBEDO.g,ALBEDO.b))); /* what is grey is iron, and gives the sun back */ SPECULAR_LIGHT+=s*(ALBEDO*1.7+.05)*grey*(smoothstep(.78,.94,nh)*.35+smoothstep(.955,.985,nh)*.8); } }
