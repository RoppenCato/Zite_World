/* Walls, rocks, props, weapons: colours in the corners (COLOR, linear); its alpha is 1 for what is lit and goes to 0 for what shines by itself. thing.gdshader for whatever may be carried about, built.gdshader (BUILT) for what stands for good:
   drawn from both sides, for a leaf or a pane has only one; pale stone and plaster keep under white in the noon sun, and have their drawing: here and there the courses of the wall, streaks of the rain, a darker foot. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#ifdef BUILT
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/between.gdshaderinc"
#endif
#ifdef CARRIED
instance uniform float melt = 0.;
#endif
uniform float glow = 1.7;
varying vec3 vW; varying vec3 vN;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; if(!(dot(NORMAL,NORMAL)>1e-6)) NORMAL=vec3(0.,1.,0.); vN=normalize(mat3(MODEL_MATRIX)*NORMAL); }      // a sliver without a way it looks would be a black dot
#ifdef BUILT
vec3 built(vec3 c,vec3 p,vec3 n,vec3 face,float d,out float foot){
  float l=grey(c), hi=max(c.r,max(c.g,c.b)), sat=(hi-min(c.r,min(c.g,c.b)))/max(hi,.01), pale=smoothstep(.26,.50,l)*(1.-smoothstep(.45,.75,sat)); foot=0.;
  float up=smoothstep(.75,.95,n.y), wall=1.-smoothstep(.25,.5,abs(face.y));
  if(on_land(p.xz)){ foot=(1.-smoothstep(.0,2.4,p.y-land_at(p.xz)))*(1.-up); c*=mix(vec3(1.),vec3(.70,.72,.74),foot*foot*.75); }
  if(pale>.01&&d<140.){ vec2 t=normalize(vec2(-face.z,face.x)+vec2(1e-5)); float u=dot(p.xz,t), near=1.-smoothstep(45.,140.,d); float smear=textureLod(w_noise,wall>.5?vec2(u*.62,p.y*.055):p.xz*.21,0.).g-.5, soft=textureLod(w_noise,wall>.5?vec2(u*.10,p.y*.13):p.xz*.06+.3,0.).r-.5; c*=1.+(smear*.26+soft*.34)*pale*near; c=mix(c,c*vec3(.90,.93,1.06),clamp(-soft*3.,0.,1.)*pale*near);
    float flat_=smoothstep(.960,.992,abs(dot(face,n)))*wall*pale*(1.-smoothstep(22.,60.,d)); if(flat_>.01){ float y=p.y/.52, i=floor(y), f=y-i; vec2 a=lots(vec2(i,3.)); float w=u/(1.05+.5*a.x)+a.y*5., j=floor(w), g=w-j; vec2 k=lots(vec2(i,j)); float px=max(fwidth(p.y),.004); float e=min(min(f,1.-f)*.52,min(g,1.-g)*(1.05+.5*a.x)); float joint=1.-smoothstep(.012,.022+px*1.5,e); float here=smoothstep(.50,.60,textureLod(w_noise,vec2(u*.083,p.y*.12)+.17,0.).r+(k.x-.5)*.16);
      c*=1.+here*flat_*((k.y-.5)*.16-joint*.34+smoothstep(.0,.10,e)*smoothstep(.16,.10,e)*step(.5,f)*.10); } }
  l=grey(c); float most=mix(.44,.33,up); if(l>most) c*=(most+(l-most)*.28)/l; return c; }
#endif
varying float vWet;
void fragment(){
  vec3 wn=normalize(vN)*(FRONT_FACING?1.:-1.), c=clamp(COLOR.rgb,0.,1.); float own=1.-clamp(COLOR.a,0.,1.); vec3 sky=vec3(1.);
  /* a breath of paint: large soft patches lighter and darker, so that no wall is one colour */
  float d=distance(vW,CAMERA_POSITION_WORLD), k=textureLod(w_noise,vW.xz*.11+vW.y*.17,0.).r-.5; c*=1.+k*.22; c=mix(c,c*vec3(1.05,.98,.92),clamp(k*1.5,0.,1.));
#ifdef CARRIED
  float gone=max(melt,1.-clamp((d-.35)/.45,0.,1.)); if(!IN_SHADOW_PASS&&gone>.004&&dither(FRAGCOORD.xy)<gone) discard;
#endif
#ifdef BUILT
  if(!IN_SHADOW_PASS&&between(vW,wn,d,CAMERA_POSITION_WORLD,FRAGCOORD.xy)) discard;
  float foot; vec3 face=cross(dFdx(vW),dFdy(vW)); float fl=dot(face,face); face=fl>1e-18&&fl<1e12?face/sqrt(fl):wn; c=built(c,vW,wn,face,d,foot); sky=mix(vec3(1.),under(crown_at(vW.xz).x),foot*.6);
#endif
  weather_on(c,vW,wn,1.); vWet=0.; vec3 thrown=vec3(0.);
#ifndef CARRIED
  if(w_wet.x>.02&&d<140.){ vWet=smoothstep(.55,.98,wn.y)*w_wet.x*(1.-own); if(vWet>.01){ vec3 look=(vW-CAMERA_POSITION_WORLD)/max(d,.01); float film=smoothstep(.36,.60,textureLod(w_noise,vW.xz*.13,1.).r*.75+textureLod(w_noise,vW.xz*.31,2.).r*.25)*smoothstep(.90,.99,wn.y); vWet*=.35+.65*film; thrown=wet_sky(look,wn)*vWet*(.10+.75*wet_look(wn,look)); vec3 drops=rings(vW.xz,w_wet.z*film,d); thrown+=(w_up*.35+w_sun.rgb*.10)*drops.z*.45; c*=1.-.38*film*w_wet.x; } }
#endif
  ALBEDO=c*(1.-own); EMISSION=clamp(COLOR.rgb,0.,1.)*own*glow+thrown; ROUGHNESS=1.; SPECULAR=0.;
  vec3 fill=vec3(0.);
#ifdef CARRIED
  /* where it is dark what he holds reads as he does: the same faint cool light from where the eye is (figure.gdshaderinc) */
  float dark=1.-smoothstep(.22,.95,grey(w_up)+grey(w_sun.rgb)*.8); fill=vec3(.52,.66,1.)*dark*(.16+.42*clamp(dot(NORMAL,VIEW),0.,1.)); EMISSION+=vec3(.55,.70,1.)*dark*(.012+rim_of(NORMAL,VIEW)*.10)*(1.-own);
#endif
  IRRADIANCE=vec4(fill+shade(wn)*sky,1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL);
  if(LIGHT_IS_DIRECTIONAL){ float h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.); SPECULAR_LIGHT+=LIGHT_COLOR*a*(ALBEDO*.5+.02)*smoothstep(.90,.99,h)*.35/PI*mix(1.,3.,w_wet.x); }
  else if(vWet>.02) SPECULAR_LIGHT+=LIGHT_COLOR*ATTENUATION*vWet*wet_lamp(NORMAL,LIGHT,VIEW,.35)*.5/PI; }
