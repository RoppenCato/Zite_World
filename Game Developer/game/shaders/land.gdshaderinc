/* The ground's height, what lies on it and its colour at a place: one sum for the ground itself, the grass that takes its colour, and the foot of every stone.
   OWN_LAND: a land with maps of its own (the far land); else the one he walks on. The maps are made by src/world/land.gd:
   uH height, metres to the nearest water. uS earth, gravel, sand, the wood's floor. uT snow, heath, cobbles, flagstones; what neither has is grass. uZ each zone's own tint (128 grey: none) and its autumn.
   uPal: the colours of the kind of world (data/worlds.json, "colours"; the order is in src/world/shade.gd). */
#ifdef OWN_LAND
uniform sampler2D uH : filter_linear, repeat_disable; uniform sampler2D uS : filter_linear, repeat_disable; uniform sampler2D uT : filter_linear, repeat_disable; uniform sampler2D uZ : filter_linear, repeat_disable; uniform vec4 NB; uniform vec3 NS;
#else
global uniform sampler2D uH : filter_linear, repeat_disable; global uniform sampler2D uS : filter_linear, repeat_disable; global uniform sampler2D uT : filter_linear, repeat_disable; global uniform sampler2D uZ : filter_linear, repeat_disable; global uniform vec4 NB; global uniform vec3 NS;
#endif
uniform vec3 uPal[32]; /* the last ones are no colours: 28 flowers, height of the grass; 30 moss on stones; 31 how far stones take this land's colour, beaches, how little rock shows through steep sand */
/* NB: where the land lies: x, z, wide, deep. NS: metres between the points of the height, and how many */
#ifdef LOW
/* a phone's card cannot smooth a map of whole numbers by itself */
vec2 hAt(vec2 p){ vec2 q=clamp((p-NB.xy)/NS.x,vec2(0.),NS.yz-1.001), i=floor(q), f=q-i; ivec2 k=ivec2(i); return mix(mix(texelFetch(uH,k,0).rg,texelFetch(uH,k+ivec2(1,0),0).rg,f.x),mix(texelFetch(uH,k+ivec2(0,1),0).rg,texelFetch(uH,k+ivec2(1,1),0).rg,f.x),f.y); }
#else
vec2 hAt(vec2 p){ return textureLod(uH,((p-NB.xy)/NS.x+.5)/NS.yz,0.).rg; }
#endif
vec2 onLand(vec2 p){ return ((p-NB.xy)/NS.x+.5)/NS.yz; }
vec4 paintAt(vec2 p){ return textureLod(uS,onLand(p),0.); }
vec4 layAt(vec2 p){ return textureLod(uT,onLand(p),0.); }
vec4 zoneAt(vec2 p){ return textureLod(uZ,onLand(p),0.); }
#ifdef FAR_LAND
vec4 aoAt(vec2 p){ return vec4(0.); }
#else
vec4 aoAt(vec2 p){ return textureLod(uLeaf,(p-uLeafB.xy)/uLeafB.zw,0.); }
#endif
float nz(vec2 p){ return texture(uN,p).r; }
/* how much of each there is: earth, gravel, sand, stone, litter, cobbles, flagstones, snow; grass: how well grass grows there; J three noises; C the grass's own colour */
struct Ground { float E; float G; float R; float S; float L; float K; float F; float W; float grass; vec3 J; vec3 C; };
vec3 groundCol(vec2 p,float h,float coast,float up,out Ground o){
  float a=nz(p*.011), b=nz(p*.043+.3), c=nz(p*.17+.7), d=nz(vec2(p.x*.9+p.y*.25,p.y*.33-p.x*.1)*.35);
  /* j: the noise every border is torn with, so that no two kinds of ground ever meet along a straight line */
  vec4 s=paintAt(p), t=layAt(p), a4=aoAt(p), z=zoneAt(p); float ao=a4.r, j=(b-.5)*.55+(c-.5)*.5+(nz(p*.71+.21)-.5)*.34;
  /* grass in three greens, laid in strokes; the wood's floor */
  vec3 g=mix(uPal[0],uPal[1],smoothstep(.34,.62,a*.6+b*.4)); g=mix(g,uPal[2],smoothstep(.56,.74,b*.5+d*.5)*.65); g*=.88+.24*step(.52,d*.6+c*.4); g=mix(g,uPal[3],smoothstep(.25,.62,s.a+j*.4)*.80); g*=z.rgb*2.;
  float au=max(uAutumn,z.a); g=mix(g,mix(vec3(.330,.270,.095),mix(vec3(.420,.300,.100),vec3(.330,.150,.050),smoothstep(.5,.75,s.a+j*.6)),smoothstep(.35,.7,b*.55+d*.45))*(.78+1.0*dot(g,vec3(.33))),au*.72);
  if(uWinter+uSpring>.001){ vec3 st=mix(vec3(.330,.265,.120),vec3(.450,.375,.180),smoothstep(.35,.7,b*.55+d*.45))*(.80+.9*dot(g,vec3(.33))); g=mix(g,mix(st,mix(vec3(.225,.375,.060),vec3(.330,.470,.095),smoothstep(.35,.65,b*.5+d*.5))*(.84+.7*dot(g,vec3(.33))),uSpring*smoothstep(.30,.60,a*.18+b*.34+c*.30+d*.22)),clamp(uWinter*.88+uSpring*.86,0.,1.)); }
  float heath=smoothstep(.30,.62,t.g+j*.40); if(heath>.001) g=mix(g,mix(mix(uPal[15],uPal[16],smoothstep(.4,.6,b*.5+d*.5)),uPal[17],smoothstep(.54,.68,c*.7+a*.3)*.7)*(.82+.34*d),heath*(1.-.6*au));
  float snow=smoothstep(.36,.60,t.r+j*.50)*smoothstep(.40,.60,up);
  /* what is trodden and laid */
  vec3 earth=mix(uPal[4],uPal[5],smoothstep(.4,.65,c*.5+d*.5)), grav=mix(uPal[7],uPal[8],step(.55,nz(p*.62)));
  float we=smoothstep(.42,.56,s.r+j*.42), wg=smoothstep(.42,.56,s.g+j*.42);
  float tr=max(smoothstep(.10,.42,s.r+j*.30),smoothstep(.10,.42,s.g+j*.30)); g=mix(g,uPal[2]*vec3(.96,.84,1.08)*(.86+.3*c),tr*.62);
  float wl=max(smoothstep(.40,.48,a4.b*.50+s.a*.26*step(.02,a4.b)+j*.62),we*smoothstep(.35,.60,a4.b+j*.3))*(1.-snow); vec3 lit=mix(uPal[20],uPal[21],smoothstep(.4,.62,c*.5+d*.5)); lit=mix(lit,vec3(.390,.200,.066),au*.55);
  earth=mix(earth,uPal[6],smoothstep(.72,1.,s.r+j*.25)*.45*(.6+.8*d)); earth*=1.-.20*(1.-smoothstep(.42,.80,s.r+j*.42));
  float p1=nz(p*.83+.5), p2=nz(p.yx*1.37+.13); grav*=.84+.34*smoothstep(.35,.65,p1*.5+p2*.5); grav*=1.-.18*(1.-smoothstep(.45,.85,s.g+j*.42));
  float wk=smoothstep(.40,.54,t.b+j*.16), wf=smoothstep(.40,.54,t.a+j*.10); vec3 laidc=mix(uPal[18],uPal[19],.45);
  /* sand: a beach by the sea, a narrow rim by a lake, or a whole land of it */
  float sandE=coast/1.5+(b-.5)*3.2+(c-.5)*1.6, beach=(1.-smoothstep(3.7,4.25,sandE))*uPal[31].y, sand=max(beach,smoothstep(.36,.62,s.b+j*.50)*(1.-snow));
  vec3 sc=mix(uPal[9],uPal[10],smoothstep(.35,.65,d*.5+c*.5)); sc*=mix(1.,.90+.2*smoothstep(.35,.65,a*.6+b*.4),1.-beach); sc=mix(sc,uPal[11],1.-smoothstep(-.3,.45,coast+(c-.5)*.8));
  vec3 col=mix(g,sc,sand); col=mix(col,mix(uPal[22],uPal[23],smoothstep(.35,.62,d)),snow); /* snow on a road is trodden thin */ float ro=1.-.35*snow;
  col=mix(col,earth,we*ro); col=mix(col,grav,wg*ro); wl*=(1.-wg)*(1.-wk)*(1.-wf); col=mix(col,lit,wl); col=mix(col,laidc*(.88+.24*c),max(wk,wf));
  /* bare stone where it is steep */
  float pathk=max(max(we*smoothstep(.60,.95,s.r),wg*smoothstep(.60,.95,s.g))*.92,max(wk,wf)), rock=smoothstep(.30,.42,(1.-up)+(c-.5)*.16)*(1.-sand*uPal[31].z); vec3 rc=mix(uPal[12],uPal[13],smoothstep(.38,.62,nz(vec2(p.x*.12,h*.22+p.y*.05)))); rc=mix(rc,uPal[14],smoothstep(.55,.7,b)*.6); col=mix(col,rc,rock);
  /* the shade under the crowns is cool, never grey */
  col*=mix(vec3(1.),vec3(.44,.50,.66),ao*.8);
  float un=(1.-we)*(1.-wg)*(1.-wk)*(1.-wf); o.grass=un*(1.-.55*tr)*(1.-sand)*(1.-rock)*(1.-wl*.92)*(1.-.45*heath)*(1.-snow);
  float open=1.-rock; o.S=rock; o.W=snow*un*open; o.R=sand*(1.-snow)*un*open; o.E=we*(1.-wg)*(1.-wl)*(1.-wk)*(1.-wf)*open; o.G=wg*(1.-wk)*(1.-wf)*open; o.L=wl*open; o.K=wk*open; o.F=wf*open; o.J=vec3(b,c,d); o.C=g*mix(vec3(1.),vec3(.44,.50,.66),ao*.8); return col; }
