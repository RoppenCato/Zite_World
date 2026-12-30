/* What floats in the air about the eye: always as many, in a box that goes with it; what leaves on one side comes in on the other, so none is ever seen to be put there. src/world/motes.gd says how many of which.
   CUSTOM0: where in the box (xyz, 0 to 1), its rank (w; those above `much` are not there). kind: 0 pollen, 1 petals and leaves, 2 fireflies, 3 snow, 4 sand, 5 embers, 6 will-o'-the-wisps, 7 spores, 8 mist, 9 rain, 10 its splashes;
   the lands' own weathers: 11 petals on the wind, 12 slow falling stars, 13 the ring of light where one comes down, 14 balls of spore light, 15 ice dust, 16 beams of the sun, 17 clouds on the mountains' sides, 18 the rain further off, a bundle of lines at a time.
   What goes with the wind goes by w_own.zw, how far it has blown, never by time times wind. */
uniform float kind=0.; uniform vec3 box=vec3(26.,10.,26.); uniform float much=0.; uniform float trees=0.; uniform float drop=.035;   /* trees: these fall from the blossom, and are many only about it */
 uniform vec3 hue=vec3(1.); uniform vec3 hue2=vec3(1.);
#ifdef SOFT
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
#endif
varying vec2 vU; varying vec4 vC; varying float vA; varying float vZ; varying float vB; varying float vR;
float wrap(float s,float drift,float eye,float size){ return eye+(fract(s+(drift-eye)/size+.5)-.5)*size; }
void vertex(){
  vec4 s=CUSTOM0; int k=int(kind+.5); float t=w_time, own=fract(s.w*37.7+s.x*11.3); vec2 q=UV*2.-1.; vU=UV; vC=vec4(0.); vA=0.; vZ=0.; vB=0.; vR=own; vec3 at=vec3(0.,-1e6,0.);
  if(s.w<much||trees>.5){
    vec2 w=normalize(w_wind.xy+vec2(1e-5)); float ws=w_wind.z; vec3 R=INV_VIEW_MATRIX[0].xyz, U=INV_VIEW_MATRIX[1].xyz; vec3 d=vec3(0.); float ph=own*6.2832; vec2 G=w_own.zw; float life=0.;
    if(k==0) d=vec3(G.x*.35,t*.06*(own-.3),G.y*.35)+vec3(sin(t*.31+ph),sin(t*.23+ph*2.)*.7,cos(t*.27+ph))*.7;
    else if(k==1) d=vec3(G.x*(.9+own),-t*(.42+.35*own),G.y*(.9+own))+vec3(sin(t*.9+ph),sin(t*1.7+ph)*.18,cos(t*.7+ph*3.))*.55;
    else if(k==2||k==6){ float sl=k==6?.35:1.; d=vec3(sin(t*.29*sl+ph)*2.2+sin(t*.71*sl+ph*3.)*.9,0.,cos(t*.23*sl+ph*2.)*2.2+cos(t*.83*sl+ph)*.8); }
    else if(k==3) d=vec3(G.x*(.8+own*.6),-t*(.75+.6*own),G.y*(.8+own*.6))+vec3(sin(t*.8+ph),0.,cos(t*.6+ph*2.))*.6;
    else if(k==4) d=vec3(G.x*(6.+4.*own),0.,G.y*(6.+4.*own));
    else if(k==5) d=vec3(G.x*.5+sin(t*1.1+ph)*.5,t*(.45+.6*own),G.y*.5+cos(t*.9+ph*2.)*.5);
    else if(k==7) d=vec3(sin(t*.19+ph)*1.2+G.x*.12,t*(.10+.16*own),cos(t*.17+ph*2.)*1.2+G.y*.12);
    else if(k==8) d=vec3(G.x*.35,0.,G.y*.35);
    else if(k==9) d=vec3(G.x*2.4,-t*(13.+4.*own),G.y*2.4);
    else if(k==11) d=vec3(G.x*(1.5+1.3*own)+sin(t*.8+ph)*1.2,0.,G.y*(1.5+1.3*own)+cos(t*.7+ph*2.)*1.2);
    else if(k==12||k==13) d=vec3(G.x*.12,0.,G.y*.12);
    else if(k==14) d=vec3(sin(t*.21+ph)*.9+G.x*.10,0.,cos(t*.18+ph*2.)*.9+G.y*.10);
    else if(k==15) d=vec3(G.x*.30+sin(t*.4+ph)*.3,-t*(.10+.08*own),G.y*.30+cos(t*.3+ph*2.)*.3);
    else if(k==17) d=vec3(G.x*.55,0.,G.y*.55);
    float beat=0.; if(k==10){ beat=floor(t*2.4+own*9.); vR=fract(beat*.618+own*7.); vec2 l=lots(vec2(floor(s.x*4096.),beat+floor(s.z*4096.))); d=vec3(l.x*box.x,0.,l.y*box.z); }
    vec3 p; p.x=wrap(s.x,d.x,w_eye.x,box.x); p.z=wrap(s.z,d.z,w_eye.z,box.z); float g=on_land(p.xz)?land_at(p.xz):-50.; float wl=on_land(p.xz)?texelFetch(w_water,ivec2(land_uv(p.xz)*w_land.z),0).r:0.; g=max(g,wl);
    if(k==2) p.y=g+.35+s.y*s.y*2.6+sin(t*.6+ph)*.25; else if(k==4) p.y=g+.05+pow(s.y,2.5)*mix(1.1,box.y,much*much)+sin(t*1.7+ph)*.1; else if(k==6) p.y=g+.9+s.y*1.7+sin(t*.5+ph)*.3; else if(k==8) p.y=g+.7+s.y*1.6; else if(k==10){ if(w_hero.y>land_at(w_hero.xz)+.35&&w_hero.y-g<7.&&distance(p.xz,w_hero.xz)<11.) g=max(g,w_hero.y); p.y=g+.12; }      // he stands on a bridge or a landing stage: there they burst on its planks
    else if(k==11) p.y=g+.15+pow(s.y,1.7)*box.y*(.75+.25*sin(p.x*.13+p.z*.09+t*.5))+sin(t*1.3+ph)*.25;
    else if(k==12||k==13){ life=fract(s.y+t*(.6+.6*own)*drop); p.y=k==12?g+.05+box.y*(1.-life):g+.10; }
    else if(k==14){ life=fract(s.y+t*(.022+.022*own)); p.y=g+.15+box.y*life*(.5+.5*s.x); }
    else if(k==16) p.y=g+.5; else if(k==18) p.y=max(g,w_eye.y-9.)+1.+5.*s.y; else if(k==17) p.y=g+5.+12.*s.y*s.y;
    else p.y=wrap(s.y,d.y,w_eye.y+(k==7||k==5?1.5:0.),box.y);
    float far=distance(p.xz,w_eye.xz)/(box.x*.5), a=1.-smoothstep(.68,.98,far); if(trees>.5) a*=step(s.w,much*.26+.95*crown_at(p.xz).y); vec3 e=p-w_eye; float dist=length(e); a*=smoothstep(.95,2.2,dist)*smoothstep(-.02,.12,p.y-g); vec3 v=e/max(dist,.01); float sunny=pow(clamp(dot(v,w_sun_dir),0.,1.),5.);
    vec3 X=R, Y=U; float size=.02; vec3 c=mix(hue,hue2,step(.62,own)); vec3 light=shade(vec3(0.,1.,0.))+w_sun.rgb*.6; vec4 C=vec4(0.);      // C: colour, how far it covers what is behind it
    if(k==0){ size=mix(.010,.022,own)*(1.+dist*.035); C=vec4(c*(w_sun.rgb*(.35+2.6*sunny)+light*.12),.0)*.75; }
    else if(k==1){ size=mix(.030,.055,own); float b=t*(1.4+own*1.6)+ph, h=t*(.8+own)+ph*2.; vec3 z=normalize(vec3(sin(b)*cos(h),cos(b),sin(b)*sin(h))); X=normalize(cross(z,vec3(cos(ph),.2,sin(ph)))); Y=cross(z,X); float f=dot(z,w_sun_dir); C=vec4(c*(shade(z*sign(z.y+.01))+w_sun.rgb*(.30+.45*abs(f)+.6*sunny)),1.); }
    else if(k==2){ float bl=pow(max(sin(t*(.7+own*.8)+ph*5.)*.5+.5,0.),3.); size=.15; C=vec4(c*bl*2.6,0.); }
    else if(k==3){ size=mix(.014,.040,own*own)*(1.+dist*.038); C=vec4(max(vec3(.92,.96,1.)*(light*1.18+w_sun.rgb*sunny),w_fog.rgb*1.45),.92); }
    else if(k==4){ size=.012; X=normalize(vec3(w.x,sin(ph+t*2.)*.06,w.y))*(14.+22.*own); Y=normalize(cross(X,v)); C=vec4(c*light*.9,.5); a*=.6*(1.-s.y*.6); }
    else if(k==5){ size=mix(.012,.030,own); C=vec4(c*(1.4+1.4*sin(t*(3.+own*4.)+ph)),0.); a*=smoothstep(0.,.3,fract(s.y+t*.05)); }
    else if(k==6){ float br=.65+.35*sin(t*.7+ph*3.); size=.62*br; C=vec4(c*br*1.5,0.); }
    else if(k==7){ size=mix(.020,.050,own); C=vec4(c*(.5+.5*sin(t*.8+ph*4.))*1.3,0.); }
    else if(k==8){ size=mix(5.,9.,own); Y=U*.34; C=vec4(mix(w_fog.rgb,light*.62,.35),1.); a*=.17*smoothstep(w_clear*.6,w_clear+9.,dist); }
    else if(k==9){ vec3 fall=normalize(vec3(w.x*ws*2.4,-15.,w.y*ws*2.4)); Y=-fall*42.; X=normalize(cross(fall,v)); size=.0075; C=vec4(mix(w_fog.rgb,light,.5)*1.1,.55); a*=.62*smoothstep(1.6,4.5,dist); }
    else if(k==10){ /* a drop bursts: a small crown on stone and paving, hardly one in the grass; on water there are its rings (water.gdshader) */
      life=fract(t*2.4+own*9.); vB=life; vec2 u=land_uv(p.xz); float stone=0.; if(on_land(p.xz)){ vec4 ga=textureLod(w_ground,u,0.); stone=clamp(ga.g*.7+ga.b+textureLod(w_ground2,u,0.).b*1.3,0.,1.); } if(wl>g-.01&&wl>-900.) stone=.8; if(g>=w_hero.y-.01) stone=1.;
      size=mix(.05,.12,vR*vR); p.y+=size*.9-.12; Y=vec3(0.,1.,0.); C=vec4(mix(w_fog.rgb,light,.6)*1.1,.30); a*=(1.-life*life)*mix(.10,.70,stone)*(1.-smoothstep(9.,11.,dist)*.5); }
    else if(k==11){ size=mix(.045,.088,own)*(1.+dist*.036); float b=t*(2.6+own*2.4)+ph, h=t*(1.4+own)+ph*2.; vec3 z=normalize(vec3(sin(b)*cos(h),cos(b),sin(b)*sin(h))); X=normalize(cross(z,vec3(cos(ph),.2,sin(ph)))); Y=cross(z,X); float f=dot(z,w_sun_dir);
      C=vec4(c*(shade(z*sign(z.y+.01))*1.1+w_sun.rgb*(.34+.45*abs(f)+.8*sunny)),1.); a*=smoothstep(.0,.40,gust(p.xz)+.30-.42*s.w); }
    else if(k==12){ size=mix(.050,.105,own*own)*(1.+dist*.024); X=normalize(cross(vec3(0.,1.,0.),v)); Y=vec3(0.,17.,0.); p.y+=size*14.6; C=vec4(c*(1.9+.5*sin(t*3.+ph*7.)),0.); a*=smoothstep(0.,.16,life)*(1.-smoothstep(.992,1.,life)); }
    else if(k==13){ float u=life/(1.3*(.6+.6*own)*drop); vB=u; size=.12+1.1*sqrt(clamp(u,0.,1.)); X=vec3(1.,0.,0.); Y=vec3(0.,0.,1.); C=vec4(c*1.5,0.); a*=u<1.?(1.-u)*(1.-u):0.; }
    else if(k==14){ float wv=pow(sin(dot(p.xz,vec2(.115,.071))-t*.85)*.5+.5,3.); size=mix(.11,.34,own*own)*(1.+dist*.018)*(.75+.5*wv); C=vec4(c*(.30+1.7*wv),0.); a*=smoothstep(0.,.14,life)*smoothstep(1.,.65,life); }
    else if(k==15){ float tw=pow(max(sin(t*(1.1+2.2*own)+ph*5.),0.),14.); size=mix(.035,.105,own*own)*(1.+dist*.040); vec3 hue3=clamp(abs(fract(own*5.+vec3(0.,.66,.33))*6.-3.)-1.,0.,1.); C=vec4(mix(vec3(1.),hue3,.42)*(w_sun.rgb*(1.9+5.*sunny)+light*.5)*tw,.30*tw); }
    else if(k==16){ /* they stand where the sun comes through between the shadows of the clouds, and go with it */
      vec3 l=normalize(vec3(w_sun_dir.x,max(w_sun_dir.y,.45),w_sun_dir.z)); float L=190.+90.*own, open=1.-(1.-cloud_shadow(p.xz))/max(w_mist.w,.05); X=normalize(cross(l,v))*mix(4.,17.,own*own); Y=l*L*.5; p+=l*(L*.5-4.); size=1.; vB=own;
      /* each covers a little of what is behind it, so that many behind one another come to gold, never to white */ C=vec4(c*min(grey(w_sun.rgb),2.6)*1.9,1.)*.38*(.35+.65*fract(own*7.3)); a*=smoothstep(.20,.75,open)*smoothstep(28.,75.,dist)*(.75+.25*pow(dot(v.xz,normalize(w_sun_dir.xz+1e-4))*.5+.5,1.5)); }
    else if(k==17){ float mean=on_land(p.xz)?textureLod(w_height,land_uv(p.xz),6.).r:g; size=mix(20.,58.,own); Y=U*.34; C=vec4(mix(w_fog.rgb,light*1.05,.70),1.); a*=.95*smoothstep(46.,105.,dist)*mix(.45,1.,smoothstep(-14.,12.,mean-g)); vB=own; }
    else if(k==18){ vec3 fall=normalize(vec3(w.x*ws*2.4,-15.,w.y*ws*2.4)); Y=-fall*5.; X=normalize(cross(fall,v))*1.5; size=1.; C=vec4(mix(w_fog.rgb,light,.45)*1.06,.5); a*=.34*smoothstep(9.,17.,dist); }
    if(k<8||k==11||k==12||k==14||k==15) a*=smoothstep(size*5.,size*11.,dist);      // the larger, the earlier it fades before the lens: nothing that floats is ever a sheet over the picture
    if(k<=1||k==3||k==4||k==5||k==7||k==11||k==14||k==15){      // nothing flies large through the picture: so much of its height at most (a petal 15 points of 1440); and between the eye and the hero, and where he fights, there is little of it
      float most=k==1||k==11?.0105:k==3?.0070:k==14?.045:k==15?.030:k==7?.0130:.0080; size=min(size,most*dist/PROJECTION_MATRIX[1][1]); a*=smoothstep(1.6,4.2,dist);
      vec3 h=w_hero+vec3(0.,1.,0.)-w_eye; float l=dot(h,h), u=dot(e,h)/max(l,.01); if(l<900.&&u>0.) a*=mix(1.,mix(k==3||k==4?.45:.25,1.,smoothstep(1.3,3.4,length(e-h*u)/max(u,.05))),1.-smoothstep(1.15,1.6,u)); }
    vC=vec4(C.rgb,C.a); vA=a; if(a>.003){ at=p+(X*q.x-Y*q.y)*size; }
    vec4 air=air_from(p,w_eye); vC.rgb*=1.-air.a*(k==2||k==6||k==7||k>=12&&k<=16?.55:.9); }
  VERTEX=at; vec4 P=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(at,1.)); POSITION=P; vZ=P.w; }
void fragment(){
  int k=int(kind+.5); vec2 q=vU*2.-1.; float r=length(q), m=0.; vec3 c=vC.rgb;
  if(k==1){ float y=q.y*.5+.5, w=sin(clamp(y,0.,1.)*3.1416)*(.42+.35*y); m=smoothstep(w,w-.12,abs(q.x))*step(.02,y); c*=.82+.3*y; }
  else if(k==2) m=exp(-r*r*7.)*.35*smoothstep(1.,.6,r)+smoothstep(.20,.06,r)*1.6;
  else if(k==6) m=(exp(-r*r*5.)*.32+exp(-r*r*60.)*1.6)*smoothstep(1.,.7,r);
  else if(k==4||k==9) m=(1.-q.x*q.x)*(1.-q.y*q.y);
  else if(k==10){ float u=vB, y=.5-q.y*.5; for(int i=0;i<4;i++){ vec2 l=lots(vec2(float(i),floor(vR*8191.))); float h=(l.x*2.-1.)*.95, late=u*(.8+.5*l.y); vec2 at=vec2(h*(.10+late),(.55+.45*l.y)*(1.-.4*abs(h))*3.8*late*(1.-late)); m=max(m,smoothstep(.13,.02,length((vec2(q.x,y)-at)*vec2(1.25,.85)))*(.5+.5*l.x)); } m=max(m,.55*smoothstep(.16,.02,abs(length(vec2(q.x,(y-.06)*3.2))-.15-.7*u))*(1.-u)); }
  else if(k==11){ float y=q.y*.5+.5, w=sin(clamp(y,0.,1.)*3.1416)*(.46+.35*y); m=smoothstep(w,w-.12,abs(q.x))*step(.02,y); c*=.84+.28*y; }
  else if(k==12){ float y=(q.y-.86)*14.; vec2 h=vec2(q.x,y); m=exp(-dot(h,h)*5.)*1.5+max(exp(-q.x*q.x*60.)*exp(-abs(y)*2.5),exp(-y*y*60.)*exp(-abs(q.x)*2.5))*.8; float up=clamp((.86-q.y)/1.86,0.,1.); m+=step(q.y,.86)*pow(1.-up,2.6)*exp(-q.x*q.x*22.*(1.+3.*up))*.42; m*=smoothstep(1.,.75,abs(q.x)); }
  else if(k==13) m=smoothstep(.22,.03,abs(r-.78))*.55+exp(-r*r*9.)*.8*(1.-vB);
  else if(k==14) m=(exp(-r*r*5.5)*.36+exp(-r*r*46.)*1.3)*smoothstep(1.,.7,r);
  else if(k==15) m=max(exp(-r*r*22.),max(exp(-abs(q.x)*22.)*exp(-abs(q.y)*3.2),exp(-abs(q.y)*22.)*exp(-abs(q.x)*3.2)))*smoothstep(1.,.6,r);
  else if(k==18){ float x=vU.x*11.; vec2 l=lots(vec2(floor(x),floor(vR*4093.))); float y=fract(vU.y*(1.1+.5*l.x)-w_time*(1.35+.5*l.y)+l.x*7.); m=smoothstep(0.,.22,y)*smoothstep(.30,.27,y)*smoothstep(.16,.02,abs(fract(x)-.3-.4*l.y))*(1.-q.x*q.x)*(1.-q.y*q.y)*1.5; }
  else if(k==16){ float y=.5-q.y*.5, x=1.-q.x*q.x; m=x*x*smoothstep(1.,.35,y)*smoothstep(-.01,.09,y)*(.55+.9*textureLod(w_noise,vec2(q.x*.13+vB*7.+w_time*.0015,y*.05+vB),0.).r); }
  else if(k==17){ float n=textureLod(w_noise,vU*vec2(.62,.24)+vB*7.+vec2(w_time*.0035,0.),0.).r*.65+textureLod(w_noise,vU*vec2(1.5,.6)-vB*3.-vec2(w_time*.006,0.),0.).g*.35; m=smoothstep(1.,.25,r)*smoothstep(.26,.50,n); c*=.80+.30*smoothstep(.7,-.5,q.y+(n-.5)*1.2); }
  else if(k==8){ float n=textureLod(w_noise,vU*vec2(.32,.20)+vC.rg*3.+w_time*.004,0.).r; m=smoothstep(1.,.15,r)*smoothstep(.22,.75,n); }
  else m=smoothstep(1.,.15,r);
#ifdef SOFT
  float z=texture(depth_tex,SCREEN_UV).r; vec4 b=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.); m*=smoothstep(0.,k==17?16.:k==16?12.:2.6,-b.z/b.w-vZ);
#endif
  float a=m*vA; ALBEDO=c*a; ALPHA=vC.a*a; }
