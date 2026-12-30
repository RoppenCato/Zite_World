shader_type spatial;
/* What hangs in the sky and is seen from the whole land: as thing.gdshader, but the air takes less of it (hazy), its rim catches the sun, and its foot goes over into the haze. src/world/landmarks.gd */
#include "res://shaders/light.gdshaderinc"
uniform float hazy=.5; uniform float glow=1.6;
varying vec3 vW; varying vec3 vN; varying float vY;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL); vY=VERTEX.y; }
void fragment(){ vec3 n=normalize(vN), v=normalize(vW-CAMERA_POSITION_WORLD); float own=1.-clamp(COLOR.a,0.,1.), d=distance(vW,CAMERA_POSITION_WORLD); vec4 g=textureLod(w_noise,vW.xz*.021+vW.y*.017,0.); vec3 c=clamp(COLOR.rgb,0.,1.)*(.82+.36*g.r);
  ALBEDO=c*(1.-own); EMISSION=c*own*glow*(.5+.9*w_sun.w)+w_sun.rgb*c*.30*pow(1.-clamp(dot(-v,n),0.,1.),3.)*(.4+.6*smoothstep(-.3,.6,dot(n,w_sun_dir))); ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n),1.);
  vec4 a=air_from(vW,CAMERA_POSITION_WORLD); float far=smoothstep(250.,1500.,d); a.a=max(a.a*mix(1.,hazy,smoothstep(100.,900.,d)),far*smoothstep(6.,-52.,vY)*.85); FOG=a; }
void light(){ DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,ATTENUATION,LIGHT_IS_DIRECTIONAL); }
