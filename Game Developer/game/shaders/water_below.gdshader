shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
/* The water's face as a diver sees it: overhead a round window in which all the sky lies, moving with the ripples and bright at its rim; past it the face throws the deep back, with a net of light running over it. src/world/water.gd puts it in the place of water.gdshader while the eye is under. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/water_face.gdshaderinc"
void fragment(){
  vec3 p=vW, e=CAMERA_POSITION_WORLD; if(no_water(p.xz)) discard; float d=distance(p,e), t=w_time, L=max(0.,log2(max(d,1.)*.03)); vec3 v=normalize(p-e); vec2 q=p.xz;
  vec2 rip=slope(q*.055+vec2(t*.012,-t*.009),max(L,3.6))*.9+slope(q*.15-vec2(t*.021,t*.017),max(L,4.))*.6; rip*=.42*(.65+.35*w_wind.z)*mix(1.,.2,smoothstep(.35,.75,vOwn.z)); rip+=rings(q,w_wet.z,d).xy*.5;
  float up=v.y+dot(rip,v.xz)*.9, win=smoothstep(.625,.675,up);
  vec3 o=normalize(vec3(v.x*1.33+rip.x*.9,max(.04,sqrt(max(0.,1.-1.77*(1.-v.y*v.y)))),v.z*1.33+rip.y*.9)); vec3 sky=mix(mix(hor,mid,.55),top,smoothstep(.10,.95,o.y)); sky=mix(sky,cloud,smoothstep(.62-.22*clouds,1.,textureLod(w_noise,o.xz/(o.y+.3)*.12+t*.0009,2.).r)*.6);
  float s=max(dot(o,w_sun_dir),0.); sky+=w_sun.rgb*(pow(s,26.)*.8+pow(s,300.)*3.);
  float net=max(0.,min(textureLod(w_noise,q*.11+rip*.05+t*.022,max(L,1.)).a,textureLod(w_noise,q*.137+rip*.05-t*.028+.5,max(L,1.)).a)-.42)*1.8; net=net*net*net*(1.-smoothstep(18.,60.,d));
  vec3 back=mix(w_fog.rgb*.72,w_up*.55,.38+.8*rip.x)+net*(w_up*.55+w_sun.rgb*vS*.30);
  vec3 c=mix(back,sky*mix(vec3(1.),vS*1.6,.30),win)+(w_up*.5+w_sun.rgb*.25)*exp(-pow((up-.638)*26.,2.))*.55;
  float ice=smoothstep(.35,.75,vOwn.z); if(ice>.01) c=mix(c,mix(vS,vec3(.85,.95,1.),.4)*(w_up*.55+w_sun.rgb*.18)*(.7+.6*net),ice);
  vec4 a=air_from(p,e); ALBEDO=mix(c,a.rgb,a.a*mix(1.,.55,win)); }
