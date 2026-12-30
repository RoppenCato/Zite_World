shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled, world_vertex_coords, skip_vertex_transform;
/* Under the water, about the eye: 0 the sun's rays that come down through its face, 1 bubbles that rise in strings from the bed, 2 what floats in it. In a box that goes with the eye, as the motes (motes.gdshaderinc). src/world/deep.gd
   CUSTOM0: where in the box (xyz, 0 to 1), its rank. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
uniform float kind=0.; uniform vec3 box=vec3(44.,14.,44.); uniform float much=1.; uniform vec3 hue=vec3(.5,.9,.9);
varying vec2 vU; varying vec4 vC; varying float vA; varying float vB;
float wrap(float s,float drift,float eye,float size){ return eye+(fract(s+(drift-eye)/size+.5)-.5)*size; }
void vertex(){ vec4 s=CUSTOM0; int k=int(kind+.5); float t=w_time, own=fract(s.w*37.7+s.x*11.3), ph=own*6.2832; vec2 q=UV*2.-1.; vU=UV; vC=vec4(0.); vA=0.; vB=own; vec3 at=vec3(0.,-1e6,0.); vec3 R=INV_VIEW_MATRIX[0].xyz, U=INV_VIEW_MATRIX[1].xyz;
  if(k==1) s.xz=(floor(s.xz*vec2(7.,5.))+.5+.3*sin(floor(s.xz*vec2(7.,5.))*vec2(12.9,7.7)))/vec2(7.,5.);      // strings: many of them come from the same place
  vec3 p=vec3(wrap(s.x,0.,w_eye.x,box.x),0.,wrap(s.z,0.,w_eye.z,box.z)); float face=on_land(p.xz)?texelFetch(w_water,ivec2(land_uv(p.xz)*w_land.z),0).r:0., g=land_height(p.xz), deep=face-g;
  if(s.w<much&&deep>.9){ vec3 X=R, Y=U; float size=1., a=1.-smoothstep(.70,.98,distance(p.xz,w_eye.xz)/(box.x*.5)); vec3 sunlit=w_sun.rgb+w_up*.25;
    if(k==0){ vec3 l=normalize(vec3(w_sun_dir.x,max(w_sun_dir.y,.2)*1.0+1.1,w_sun_dir.z)); float L=min(deep*1.15,17.)*(.6+.4*own); p.y=face; vec3 v=normalize(p-l*L*.5-w_eye); X=normalize(cross(l,v)+vec3(1e-4))*mix(.20,1.15,own*own); Y=l*L*.5; p-=l*L*.5;
      float br=smoothstep(.42,.70,textureLod(w_noise,p.xz*.031+vec2(t*.013,-t*.009),0.).r)*(.55+.45*sin(t*(.5+.6*own)+ph)); a*=br*smoothstep(2.5,9.,distance(p,w_eye)); vC=vec4(hue*sunlit*.40,0.); }
    else if(k==1){ float life=fract(s.y+t*(.9+.5*own)/max(deep,1.)*.8); p.y=g+deep*life; p.xz+=vec2(sin(t*3.+life*20.+ph),cos(t*2.6+life*17.+ph))*.06*(1.+2.*life); size=mix(.012,.040,own*own)*(1.+.8*life); a*=smoothstep(.7,1.6,distance(p,w_eye))*smoothstep(0.,.04,life)*step(life,.985)*step(.45,fract(t*.07+s.x*13.7)); vC=vec4(mix(hue,vec3(1.),.55)*(w_up+w_sun.rgb*.35)*1.3,.25); }
    else { vec3 d=vec3(sin(t*.13+ph)*1.1,sin(t*.11+ph*2.)*.5+t*.02*(own-.6),cos(t*.12+ph*3.)*1.1); p=vec3(wrap(s.x,d.x,w_eye.x,box.x),wrap(s.y,d.y,w_eye.y,box.y),wrap(s.z,d.z,w_eye.z,box.z)); a*=step(p.y,face-.05)*step(g,p.y)*smoothstep(.5,1.4,distance(p,w_eye)); size=mix(.006,.017,own)*(1.+distance(p,w_eye)*.05); vC=vec4(mix(hue,vec3(1.),.4)*(w_up*.6+w_sun.rgb*.4)*.55,0.); }
    vec4 air=air_from(p-(k==0?vec3(0.):vec3(0.)),w_eye); vC.rgb*=1.-air.a*.8; vA=a; if(a>.003) at=p+(X*q.x-Y*q.y)*size; }
  VERTEX=at; POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(at,1.)); }
void fragment(){ int k=int(kind+.5); vec2 q=vU*2.-1.; float r=length(q), m;
  if(k==0){ float x=1.-q.x*q.x; m=x*x*smoothstep(1.,.05,vU.y)*smoothstep(0.,.04,vU.y)*(.6+.8*textureLod(w_noise,vec2(q.x*.21+vB*7.+w_time*.006,vB),0.).r); }
  else if(k==1){ float edge=smoothstep(.62,.90,r)*smoothstep(1.,.92,r); m=edge*.75+smoothstep(.34,.08,length(q-vec2(-.32,-.38)))*1.2+.14*smoothstep(1.,.9,r); }
  else m=smoothstep(1.,.15,r);
  float a=m*vA; ALBEDO=vC.rgb*a; ALPHA=vC.a*a; }
