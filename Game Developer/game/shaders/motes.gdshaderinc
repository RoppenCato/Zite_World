/* What floats in the air about the eye: always as many, in a box that goes with it; what leaves on one side comes in on the other, so none is ever seen to be put there. src/world/motes.gd says how many of which.
   CUSTOM0: where in the box (xyz, 0 to 1), its rank (w; those above `much` are not there). kind: 0 pollen, 1 petals and leaves, 2 fireflies, 3 snow, 4 sand, 5 embers, 6 will-o'-the-wisps, 7 spores, 8 mist, 9 rain, 10 its splashes. */
uniform float kind=0.; uniform vec3 box=vec3(26.,10.,26.); uniform float much=0.; uniform float trees=0.;   /* trees: these fall from the blossom, and are many only about it */
 uniform vec3 hue=vec3(1.); uniform vec3 hue2=vec3(1.);
#ifdef SOFT
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
#endif
varying vec2 vU; varying vec4 vC; varying float vA; varying float vZ;
float wrap(float s,float drift,float eye,float size){ return eye+(fract(s+(drift-eye)/size+.5)-.5)*size; }
void vertex(){
  vec4 s=CUSTOM0; int k=int(kind+.5); float t=w_time, own=fract(s.w*37.7+s.x*11.3); vec2 q=UV*2.-1.; vU=UV; vC=vec4(0.); vA=0.; vZ=0.; vec3 at=vec3(0.,-1e6,0.);
  if(s.w<much||trees>.5){
    vec2 w=normalize(w_wind.xy+vec2(1e-5)); float ws=w_wind.z; vec3 R=INV_VIEW_MATRIX[0].xyz, U=INV_VIEW_MATRIX[1].xyz; vec3 d=vec3(0.); float ph=own*6.2832;
    if(k==0) d=vec3(w.x*ws*.35*t,t*.06*(own-.3),w.y*ws*.35*t)+vec3(sin(t*.31+ph),sin(t*.23+ph*2.)*.7,cos(t*.27+ph))*.7;
    else if(k==1) d=vec3(w.x*ws*(.9+own)*t,-t*(.42+.35*own),w.y*ws*(.9+own)*t)+vec3(sin(t*.9+ph),sin(t*1.7+ph)*.18,cos(t*.7+ph*3.))*.55;
    else if(k==2||k==6){ float sl=k==6?.35:1.; d=vec3(sin(t*.29*sl+ph)*2.2+sin(t*.71*sl+ph*3.)*.9,0.,cos(t*.23*sl+ph*2.)*2.2+cos(t*.83*sl+ph)*.8); }
    else if(k==3) d=vec3(w.x*ws*(.8+own*.6)*t,-t*(.75+.6*own),w.y*ws*(.8+own*.6)*t)+vec3(sin(t*.8+ph),0.,cos(t*.6+ph*2.))*.6;
    else if(k==4) d=vec3(w.x*ws*(6.+4.*own)*t,0.,w.y*ws*(6.+4.*own)*t);
    else if(k==5) d=vec3(w.x*ws*.5*t+sin(t*1.1+ph)*.5,t*(.45+.6*own),w.y*ws*.5*t+cos(t*.9+ph*2.)*.5);
    else if(k==7) d=vec3(sin(t*.19+ph)*1.2+w.x*t*.12,t*(.10+.16*own),cos(t*.17+ph*2.)*1.2+w.y*t*.12);
    else if(k==8) d=vec3(w.x*t*.35,0.,w.y*t*.35);
    else if(k==9) d=vec3(w.x*ws*2.4*t,-t*(13.+4.*own),w.y*ws*2.4*t);
    float beat=0.; if(k==10){ beat=floor(t*2.4+own*9.); vec2 l=lots(vec2(floor(s.x*4096.),beat+floor(s.z*4096.))); d=vec3(l.x*box.x,0.,l.y*box.z); }
    vec3 p; p.x=wrap(s.x,d.x,w_eye.x,box.x); p.z=wrap(s.z,d.z,w_eye.z,box.z); float g=on_land(p.xz)?land_at(p.xz):-50.; float wl=on_land(p.xz)?texelFetch(w_water,ivec2(land_uv(p.xz)*w_land.z),0).r:0.; g=max(g,wl);
    if(k==2) p.y=g+.35+s.y*s.y*2.6+sin(t*.6+ph)*.25; else if(k==4) p.y=g+.05+pow(s.y,2.5)*mix(1.1,box.y,much*much)+sin(t*1.7+ph)*.1; else if(k==6) p.y=g+.9+s.y*1.7+sin(t*.5+ph)*.3; else if(k==8) p.y=g+.7+s.y*1.6; else if(k==10) p.y=g+.02; else p.y=wrap(s.y,d.y,w_eye.y+(k==7||k==5?1.5:0.),box.y);
    float far=distance(p.xz,w_eye.xz)/(box.x*.5), a=1.-smoothstep(.68,.98,far); if(trees>.5) a*=step(s.w,much*.26+.95*crown_at(p.xz).y); vec3 e=p-w_eye; float dist=length(e); a*=smoothstep(.35,1.4,dist)*smoothstep(-.02,.12,p.y-g); vec3 v=e/max(dist,.01); float sunny=pow(clamp(dot(v,w_sun_dir),0.,1.),5.);
    vec3 X=R, Y=U; float size=.02; vec3 c=mix(hue,hue2,step(.62,own)); vec3 light=shade(vec3(0.,1.,0.))+w_sun.rgb*.6; vec4 C=vec4(0.);      // C: colour, how far it covers what is behind it
    if(k==0){ size=mix(.010,.022,own)*(1.+dist*.035); C=vec4(c*(w_sun.rgb*(.35+2.6*sunny)+light*.12),.0)*.75; }
    else if(k==1){ size=mix(.030,.055,own); float b=t*(1.4+own*1.6)+ph, h=t*(.8+own)+ph*2.; vec3 z=normalize(vec3(sin(b)*cos(h),cos(b),sin(b)*sin(h))); X=normalize(cross(z,vec3(cos(ph),.2,sin(ph)))); Y=cross(z,X); float f=dot(z,w_sun_dir); C=vec4(c*(shade(z*sign(z.y+.01))+w_sun.rgb*(.30+.45*abs(f)+.6*sunny)),1.); }
    else if(k==2){ float bl=pow(max(sin(t*(.7+own*.8)+ph*5.)*.5+.5,0.),3.); size=.15; C=vec4(c*bl*2.6,0.); }
    else if(k==3){ size=mix(.012,.026,own)*(1.+dist*.02); C=vec4(vec3(.88,.93,1.)*(light*.85+w_sun.rgb*sunny),.9); }
    else if(k==4){ size=.012; X=normalize(vec3(w.x,sin(ph+t*2.)*.06,w.y))*(14.+22.*own); Y=normalize(cross(X,v)); C=vec4(c*light*.9,.5); a*=.6*(1.-s.y*.6); }
    else if(k==5){ size=mix(.012,.030,own); C=vec4(c*(1.4+1.4*sin(t*(3.+own*4.)+ph)),0.); a*=smoothstep(0.,.3,fract(s.y+t*.05)); }
    else if(k==6){ float br=.65+.35*sin(t*.7+ph*3.); size=.62*br; C=vec4(c*br*1.5,0.); }
    else if(k==7){ size=mix(.020,.050,own); C=vec4(c*(.5+.5*sin(t*.8+ph*4.))*1.3,0.); }
    else if(k==8){ size=mix(5.,9.,own); Y=U*.34; C=vec4(mix(w_fog.rgb,light*.62,.35),1.); a*=.17*smoothstep(w_clear*.6,w_clear+9.,dist); }
    else if(k==9){ vec3 fall=normalize(vec3(w.x*ws*2.4,-15.,w.y*ws*2.4)); Y=-fall*42.; X=normalize(cross(fall,v)); size=.0075; C=vec4(mix(w_fog.rgb,light,.5)*1.1,.55); a*=.62*smoothstep(1.6,4.5,dist); }
    else { float life=fract(t*2.4+own*9.); size=.02+.10*life; X=vec3(1.,0.,0.); Y=vec3(0.,0.,1.); C=vec4(light*.75,.4); a*=(1.-life)*.8; }
    vC=vec4(C.rgb,C.a); vA=a; if(a>.003){ at=p+(X*q.x-Y*q.y)*size; }
    vec4 air=air_from(p,w_eye); vC.rgb*=1.-air.a*(k==2||k==6||k==7?.55:.9); }
  VERTEX=at; vec4 P=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(at,1.)); POSITION=P; vZ=P.w; }
void fragment(){
  int k=int(kind+.5); vec2 q=vU*2.-1.; float r=length(q), m=0.; vec3 c=vC.rgb;
  if(k==1){ float y=q.y*.5+.5, w=sin(clamp(y,0.,1.)*3.1416)*(.42+.35*y); m=smoothstep(w,w-.12,abs(q.x))*step(.02,y); c*=.82+.3*y; }
  else if(k==2) m=exp(-r*r*7.)*.35*smoothstep(1.,.6,r)+smoothstep(.20,.06,r)*1.6;
  else if(k==6) m=(exp(-r*r*5.)*.32+exp(-r*r*60.)*1.6)*smoothstep(1.,.7,r);
  else if(k==4||k==9) m=(1.-q.x*q.x)*(1.-q.y*q.y);
  else if(k==10) m=smoothstep(.62,.8,r)*smoothstep(1.,.85,r);
  else if(k==8){ float n=textureLod(w_noise,vU*vec2(.32,.20)+vC.rg*3.+w_time*.004,0.).r; m=smoothstep(1.,.15,r)*smoothstep(.22,.75,n); }
  else m=smoothstep(1.,.15,r);
#ifdef SOFT
  float z=texture(depth_tex,SCREEN_UV).r; vec4 b=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.); m*=smoothstep(0.,2.6,-b.z/b.w-vZ);
#endif
  float a=m*vA; ALBEDO=c*a; ALPHA=vC.a*a; }
