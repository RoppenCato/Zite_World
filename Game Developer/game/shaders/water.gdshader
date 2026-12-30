shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_opaque, shadows_disabled;
/* All water: the sea, lakes, rivers, the marsh, the pools of the wood, the ice of the north. The same squares as the ground (src/world/water.gd), laid on the water's face. How deep it is comes from the land's own height, so shallows are
   turquoise and clear and the shore has its lace of foam. Rivers run by flow.png. The sky lies in it. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
global uniform sampler2D w_face : filter_linear_mipmap, repeat_disable;      // the face as a net that goes on under the land (Land._face)
global uniform sampler2D w_flow : filter_linear_mipmap, repeat_disable;
uniform vec3 pal[27]; uniform float reach=256.;
uniform vec3 top; uniform vec3 mid; uniform vec3 hor; uniform vec4 glow; uniform vec3 cloud; uniform float clouds=.5;
varying vec3 vW; varying vec3 vS; varying vec3 vDeep; varying vec3 vOwn; varying float vSea;
float face(vec2 p){ vec2 u=(p+w_land.x)/(2.*w_land.x); if(!on_land(p)) return 0.; for(int l=0;l<9;l++){ vec2 q=textureLod(w_face,u,float(l)).rg; if(q.g>.02) return q.r/q.g; } return 0.; }
void vertex(){
  float s=length(MODEL_MATRIX[0].xyz); vec2 o=MODEL_MATRIX[3].xz, g=VERTEX.xz, p=o+g*s; float h=land_height(p), R=reach*s/w_land.y;
  float m=smoothstep(R*.70,R*.97,distance(vec3(p.x,h,p.y),w_eye)); if(m>0.){ g-=fract(g*.5)*2.*m; p=o+g*s; h=land_height(p); }
  float y=face(p); float sea=1.-smoothstep(.02,.5,abs(y)); vSea=sea; float deep=max(y-h,0.);
  /* the sea breathes: long low swells, that die on the shore */
  if(sea>.01&&s<17.){ float far=1.-smoothstep(160.,420.,distance(p,w_eye.xz)); float a=sin(dot(p,vec2(.071,.043))+w_time*.72)*.5+sin(dot(p,vec2(-.038,.092))+w_time*.93+1.7)*.32+sin(dot(p,vec2(.15,-.11))+w_time*1.5)*.18; y+=a*.28*sqrt(w_wind.z)*sea*far*smoothstep(.1,3.5,deep); }
  vW=vec3(p.x,y,p.y); VERTEX=vec3(g.x,y,g.y); NORMAL=vec3(0.,1.,0.);
  float z[9]; zones_at(clamp(p,vec2(-w_land.x),vec2(w_land.x)),z); vS=vec3(0.); vDeep=vS; vOwn=vS; for(int i=0;i<9;i++){ if(z[i]<.004) continue; vS+=pal[i*3]*z[i]; vDeep+=pal[i*3+1]*z[i]; vOwn+=pal[i*3+2]*z[i]; } }
vec2 slope(vec2 u,float l){ vec4 a=textureLod(w_noise,u,l); return a.gr-.5; }
void fragment(){
  vec3 p=vW; vec3 e=CAMERA_POSITION_WORLD; float d=distance(p,e); bool here=on_land(p.xz); if(here){ vec2 u=land_uv(p.xz), k=vec2(1.6/w_land.z); if(max(max(textureLod(w_water,u+k,0.).r,textureLod(w_water,u-k,0.).r),max(textureLod(w_water,u+vec2(k.x,-k.y),0.).r,textureLod(w_water,u+vec2(-k.x,k.y),0.).r))<-900.) discard; }
  float bottom=land_height(p.xz), deep=max(p.y-bottom,0.); vec3 v=normalize(p-e); float ice=smoothstep(.35,.75,vOwn.z);
  /* the way it runs: two pictures of the ripples carried along it, each let go before it is torn */
  vec2 way=vec2(0.); if(here) way=(texture(w_flow,land_uv(p.xz)).rg-.5)*2.; way*=smoothstep(.02,.10,length(way)); float run=length(way);
  float L=max(0.,log2(max(d,1.)*.018)); vec2 rip; float froth=0.;
  if(run>.02){ float t=w_time*.55, a=fract(t), b=fract(t+.5); vec2 w=way*2.6; vec2 s1=slope(p.xz*.13-w*a*.13+floor(t)*.37,L)+slope(p.xz*.31-w*a*.31,L+1.)*.6, s2=slope(p.xz*.13-w*b*.13+floor(t+.5)*.61,L)+slope(p.xz*.31-w*b*.31,L+1.)*.6; float k=abs(a*2.-1.); rip=mix(s1,s2,k)*(.7+run);
    float c1=textureLod(w_noise,p.xz*.09-w*a*.09+.5,L*.5).a, c2=textureLod(w_noise,p.xz*.09-w*b*.09+.2,L*.5).a; froth=smoothstep(.70,.92,mix(c1,c2,k))*smoothstep(.62,1.2,run); }
  else { vec2 q=p.xz; float t=w_time; rip=slope(q*.041-w_own.zw*.010,L-1.)*.35+slope(q*.11-w_wind.yx*t*.017,L)*.75+slope(q*.27+vec2(t*.021,-t*.016),L+1.)*.65; if(d<60.) rip+=slope(q*.71-vec2(t*.031,t*.024),L+1.)*.45*(1.-smoothstep(20.,60.,d)); }
  if(w_wind.z>1.05&&d<260.) rip*=1.+1.5*(gust(p.xz)-.35)*smoothstep(1.05,1.9,w_wind.z)*(1.-smoothstep(150.,260.,d));      // a gust goes over it as a dark breath
  vec3 drops=rings(p.xz,w_wet.z*step(ice,.5),d); rip+=drops.xy*1.5; rip*=1.+.9*w_wet.z*(1.-ice)*smoothstep(12.,60.,d);
  rip*=.42*mix(1.,.35,smoothstep(60.,700.,d))*(.55+.45*w_wind.z)*mix(1.,.16,ice)*mix(1.,.34,smoothstep(1.2,2.4,vOwn.x)); vec3 n=normalize(vec3(-rip.x,1.,-rip.y));
  vec3 calm=normalize(vec3(-rip.x*.38,1.,-rip.y*.38)); float nv=max(dot(-v,calm),0.), fr=.03+.60*pow(1.-nv,3.4); fr*=mix(1.,.82,smoothstep(300.,1500.,d));
  /* the sky in it, its clouds and the sun's or moon's road */
  vec3 r=reflect(v,normalize(vec3(-rip.x*.7,1.,-rip.y*.7))); r.y=abs(r.y); vec3 sky=mix(mix(hor,mid,.45),mid,smoothstep(0.,.22,r.y)); sky=mix(sky,top,smoothstep(.2,.9,r.y)); float a=dot(normalize(r.xz+vec2(1e-5)),normalize(w_sun_dir.xz+vec2(1e-5)))*.5+.5; sky=mix(sky,glow.rgb,pow(a,4.)*glow.a*(1.-smoothstep(0.,.5,r.y))*.7);
  float cl=textureLod(w_noise,r.xz/(r.y+.25)*.10+w_time*.0009,2.).r; sky=mix(sky,cloud,smoothstep(.60-.22*clouds,1.,cl)*mix(.20,.75,smoothstep(1.2,2.4,vOwn.x))*smoothstep(.02,.2,r.y)); sky*=mix(vec3(1.),min(vS/max(grey(vS),.05),vec3(1.8)),.30*(1.-.6*smoothstep(1.2,2.4,vOwn.x)));   /* the water dyes what lies in it */
  /* into it; black water keeps the sky as a dark mirror */
  float murk=vOwn.x, black=smoothstep(1.2,2.4,vOwn.x); fr=mix(fr,.08+.80*pow(1.-nv,3.),black); if(black>.01){ float wood=smoothstep(.20,.03,r.y-(textureLod(w_noise,normalize(r.xz+vec2(1e-5))*.55+p.xz*.0013,1.).r-.5)*.30); sky=mix(sky*.92,vec3(.030,.075,.045)*(.35+1.3*grey(w_up)+.5*grey(w_sun.rgb)),wood*.80*black); } float k=1.-exp(-deep*murk*1.25), k2=1.-exp(-deep*murk*.32); vec3 body=mix(vS,vDeep,k2); float al=mix(.10,.96,k); al=mix(al,1.,smoothstep(1.2,2.4,murk)*smoothstep(0.,.35,deep));
  float wash=textureLod(w_noise,p.xz*.011,1.).r-.5; body*=1.+wash*.28;
  /* light plays on the ground of the shallows */
  float ca=0.; if(d<90.&&ice<.5&&black<.5){ vec2 q=p.xz*.17; float t=w_time*.03; ca=min(textureLod(w_noise,q+t,0.).a,textureLod(w_noise,q*1.23-t*1.3+.5,0.).a); ca=smoothstep(.40,.62,ca)*smoothstep(0.,.25,deep)*exp(-deep*murk*1.1)*(1.-smoothstep(40.,90.,d)); }
  /* foam: lace along the shore, and on the sea lines of surf that run up it */
  float lace=textureLod(w_noise,p.xz*.115+rip*.10+w_time*vec2(.006,.004),max(0.,L-1.)).a, lace2=textureLod(w_noise,p.xz*.31-w_time*vec2(.011,.007),max(0.,L-.5)).a, big=textureLod(w_noise,p.xz*.021,0.).r; float foam=0.;
  if(ice<.6){ float lip=1.-smoothstep(0.,mix(.13,.38,vSea)+big*.12,deep); foam=max(foam,smoothstep(.98,.30,1.-lip+(1.-lace)*.55)*.95);
    if(vSea>.3){ vec2 gr=vec2(land_at(p.xz+vec2(3.,0.))-land_at(p.xz-vec2(3.,0.)),land_at(p.xz+vec2(0.,3.))-land_at(p.xz-vec2(0.,3.)))/6.; float beach=smoothstep(.018,.06,length(gr)); float ph=deep*1.15+big*2.6+w_time*.34, w=fract(ph), wave=smoothstep(0.,.10,w)*smoothstep(.62,.10,w); float on=smoothstep(1.25+big*.9,.25,deep); foam=max(foam,wave*on*beach*smoothstep(.30,.72,lace*.7+lace2*.45)*1.1); foam=max(foam,on*beach*.30*smoothstep(.72,.92,lace)); float cap=smoothstep(.80,.95,textureLod(w_noise,p.xz*vec2(.022,.051)-w_own.zw*.014,1.).r*.75+lace2*.3)*smoothstep(1.,1.9,w_wind.z)*smoothstep(3.,8.,deep); foam=max(foam,cap*.8); }
    foam=max(foam,froth*.85); foam*=mix(1.,.05,black); }
  foam=clamp(foam*(1.-smoothstep(500.,1400.,d)*.6),0.,1.);
  /* ice: milky, with cracks that go down into it, snow blown over it */
  vec3 glowc=vec3(0.); if(ice>.01){ float c1=textureLod(w_noise,p.xz*.037,0.).a, c2=textureLod(w_noise,p.xz*.037+v.xz/max(-v.y,.2)*.012,1.).a; float some=smoothstep(.40,.66,textureLod(w_noise,p.xz*.0093+.7,0.).r); float crack=(smoothstep(.80,.97,c1)+.45*smoothstep(.76,.95,c2))*some; float sn=smoothstep(.50,.66,big*.6+textureLod(w_noise,p.xz*.06,0.).g*.45); vec3 ic=mix(vDeep*1.1,vS,.35+.5*textureLod(w_noise,p.xz*.013,0.).r); ic=mix(ic,vec3(.85,.95,1.),clamp(crack,0.,1.)*.45); ic=mix(ic,vec3(.90,.94,1.),sn*.85); body=mix(body,ic,ice); al=mix(al,1.,ice); fr*=mix(1.,.75*(1.-sn),ice); }
  /* what shines in it by itself */
  if(vOwn.y>.02){ vec2 q=p.xz*.045+rip*.15; float s1=textureLod(w_noise,q+w_time*.006,0.).r, s2=textureLod(w_noise,q*2.1-w_time*.009,0.).g; float sw=smoothstep(.42,.72,s1*.6+s2*.5); glowc=vS*(sw*1.1+.22)*vOwn.y*(.35+.65*w_sun.w+.3*w_wet.w)*(.5+.5*smoothstep(0.,1.2,deep)); }
  vec3 light=shade(n)+w_sun.rgb*(.25+.55*max(w_sun_dir.y,0.)); vec3 c=body*light+ca*w_sun.rgb*.30*vS;
  float A=al+(1.-al)*fr; c=(c*al*(1.-fr)+sky*fr)/max(A,.001); c=mix(c,mix(vec3(.92,.97,1.),hor,.12)*(shade(vec3(0.,1.,0.))*1.15+w_sun.rgb*.42),foam); A=max(A,foam*.95);
  /* sparkle: small suns on the ripples */
  vec3 h=normalize(w_sun_dir-v); float sh=max(dot(n,h),0.); vec3 sun=w_sun.rgb*(smoothstep(.9965,.9995,sh)*3.2+pow(sh,160.)*.45)*(1.-foam)*mix(1.,.5,ice); { vec2 q=p.xz*mix(5.,1.2,smoothstep(20.,160.,d)); vec2 lo=lots(floor(q)); vec2 at=abs(fract(q)-.3-.4*lo.yx); float star=max(smoothstep(.16,.0,length(at)),smoothstep(.30,.0,at.x+at.y*7.)*.8+smoothstep(.30,.0,at.y+at.x*7.)*.8); float tw=star*pow(max(sin(w_time*(1.4+lo.x*2.4)+lo.y*40.),0.),14.); sun+=w_sun.rgb*tw*smoothstep(.93,.995,sh+.012*lo.x)*2.6*step(.55,lo.x)*(1.-smoothstep(260.,500.,d)); }
  c+=glowc; A=max(A,clamp(grey(glowc),0.,1.)); A=max(A,clamp(grey(sun),0.,1.));
  c+=(w_up*.55+w_sun.rgb*.14)*drops.z*.55; A=max(A,drops.z*.35);
  ALBEDO=vec3(0.); EMISSION=c+sun; ALPHA=A*smoothstep(0.,.05,deep+foam*.05); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(0.,0.,0.,1.); FOG=air_from(p,e); }
/* lamps and spells lie on it as a broken road of light */
void light(){ if(!LIGHT_IS_DIRECTIONAL){ float h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.); SPECULAR_LIGHT+=LIGHT_COLOR*ATTENUATION*(pow(h,60.)*1.6+pow(h,9.)*.16)/PI; } }
