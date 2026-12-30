shader_type spatial;
render_mode cull_back;
/* The land: a square of 32 by 32 cells laid on the height map wherever src/world/terrain.gd puts one, large ones far off. Towards the end of its reach each slides over into the next larger one's form, so nothing tears and nothing pops.
   Its colour: the painted colour of the land (tint.png) under eight kinds of ground, each with its own brushwork (world/tex/ground.png), sharpened by how high each lies, so that sand fills the hollows and grass creeps over the path's edge. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
uniform sampler2DArray detail : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 pal[81];          // nine of each zone (data/moods.json, "ground"): rock in light, rock in its bands, sand, path, snow, mud, paving, special, how much special and crystal glow
uniform float shadows = 190.;  // how far real shadows are drawn
uniform float reach = 256.;    // how far the finest squares go
varying vec3 vW; varying vec3 vN;
varying vec3 pRa; varying vec3 pRb; varying vec3 pSa; varying vec3 pPa; varying vec3 pSn; varying vec3 pMu; varying vec3 pPv; varying vec3 pSp; varying vec3 pGl;
varying float vSun; varying float vCold; varying vec4 vKind; varying float vMirror;            // from fragment to light: glitter, what light passes, wet, snow; how much of a mirror it is (a puddle)

void vertex(){
  float s=length(MODEL_MATRIX[0].xyz); vec2 o=MODEL_MATRIX[3].xz, g=VERTEX.xz, p=o+g*s; float h=land_height(p), R=reach*s/w_land.y;
  float m=smoothstep(R*.70,R*.97,distance(vec3(p.x,h,p.y),w_eye)); if(m>0.){ g-=fract(g*.5)*2.*m; p=o+g*s; h=land_height(p); }
  vW=vec3(p.x,h,p.y); vN=vec3(0.,1.,0.); if(!on_land(p)){ float e=max(s,16.); vN=normalize(vec3(land_height(p-vec2(e,0.))-land_height(p+vec2(e,0.)),2.*e,land_height(p-vec2(0.,e))-land_height(p+vec2(0.,e)))); }
  VERTEX=vec3(g.x,h,g.y);
  float z[9]; zones_at(clamp(p,vec2(-w_land.x),vec2(w_land.x)),z); vCold=z[6]; pRa=vec3(0.); pRb=pRa; pSa=pRa; pPa=pRa; pSn=pRa; pMu=pRa; pPv=pRa; pSp=pRa; pGl=pRa;
  for(int i=0;i<9;i++){ if(z[i]<.004) continue; int k=i*9; pRa+=pal[k]*z[i]; pRb+=pal[k+1]*z[i]; pSa+=pal[k+2]*z[i]; pPa+=pal[k+3]*z[i]; pSn+=pal[k+4]*z[i]; pMu+=pal[k+5]*z[i]; pPv+=pal[k+6]*z[i]; pSp+=pal[k+7]*z[i]; pGl+=pal[k+8]*z[i]; }
}

/* a layer's brushwork at two sizes that do not divide each other, turned against each other, so that no square shows; far off only the large one is left. rgb: 1 leaves the colour as it is */
vec4 brush(float k,vec2 p,float size,float d){ vec2 q=mat2(vec2(.819,.574),vec2(-.574,.819))*p; vec4 b=texture(detail,vec3(q/(size*5.3)+.31,k)); float n=1.-smoothstep(size*9.,size*26.,d); vec4 a=b; if(n>0.) a=mix(b,texture(detail,vec3(p/size,k)),n*.72); return vec4(pow(a.rgb*2.,vec3(1.7)),a.a); }

/* a wall of rock in one direction: beds one on another, each broken into blocks; every block has its own tone, its lit upper edge, its dark foot and the crack beside it */
float blocks(float y,float u,float size){ float b=y/size, i=floor(b), f=b-i; vec2 l=lots(vec2(i,7.)); float w=u/(size*(1.5+1.6*l.x))+l.y*9., j=floor(w), g=w-j; vec2 k=lots(vec2(i,j)); f=clamp(f+(k.y-.5)*.12,0.,1.);
  float o=(k.x-.5)*.55; o+=smoothstep(.70,.93,f)*smoothstep(1.,.95,f)*.26-smoothstep(.20,.0,f)*.34; o-=smoothstep(.07,.0,min(g,1.-g))*.26*step(.3,k.y); return o+(g-.5)*.12*(k.y-.3); }
void fragment(){
  vec3 p=vW; float d=distance(p,CAMERA_POSITION_WORLD); bool here=on_land(p.xz);
  vec3 n=here?land_normal(p.xz,max(w_land.y,d*.0035)):normalize(vN);
  /* where two kinds meet, their edge is ragged: the same sum as ragged() in land.gdshaderinc, by which all that grows on it goes */
  vec4 ns=texture(w_noise,p.xz*.047); vec2 q=p.xz+(vec2(ns.r,ns.g)-.5)*3.4+(vec2(texture(w_noise,p.xz*.21).rg)-.5)*1.1;
  vec2 u=land_uv(clamp(q,vec2(-w_land.x),vec2(w_land.x))); vec4 a=texture(w_ground,u), b=texture(w_ground2,u), T=texture(w_tint,land_uv(clamp(p.xz,vec2(-w_land.x),vec2(w_land.x)))); vec3 tint=paint(T.rgb);
  float steep=1.-smoothstep(.66,.80,n.y+(ns.g-.5)*.12); if(!here){ float hi=smoothstep(70.,190.,p.y+(ns.r-.5)*60.); a=vec4(1.-steep,0.,steep,0.)*(1.-hi*(1.-steep)); b=vec4(hi*(1.-steep),0.,0.,0.); }
  /* in the north the bare ice is only in patches; between them lies snow */
  if(vCold>.02){ float bare=smoothstep(.50,.62,textureLod(w_noise,p.xz*.0105+.21,0.).r*.7+ns.r*.3), k=b.a*vCold*(1.-bare); b.r=min(1.,b.r+k); b.a-=k; }
  a.rgb*=1.-steep*vec3(.92,.7,0.); a.b=max(a.b,steep*(1.-b.r*.35)); b.r*=1.-steep*.75; a.a*=1.-steep*.8;
  float wt[8]; wt[0]=a.r; wt[1]=a.g; wt[2]=a.b; wt[3]=a.a; wt[4]=b.r; wt[5]=b.g; wt[6]=b.b; wt[7]=b.a;
  vec3 c=vec3(0.); float sum=0., top=0.; vec3 col[8]; float hi[8]; float shine=0.;
  for(int i=0;i<8;i++){ col[i]=vec3(0.); hi[i]=0.; if(wt[i]<.02) continue; vec4 t;
    if(i==0){ t=brush(0.,p.xz,5.,d); col[0]=turf(T.rgb)*mix(vec3(1.),t.rgb,.85); }
    else if(i==1){ t=brush(1.,p.xz,4.6,d); col[1]=mix(pPa,tint*1.25,.22)*t.rgb; }
    else if(i==2){ /* rock: from the side it is walked round (three ways laid together), bands that waver, warm where it faces up */
      vec3 w=pow(abs(n),vec3(4.)); w/=w.x+w.y+w.z; vec2 k=p.xz; t=vec4(0.); if(w.y>.05) t+=brush(2.,k,9.,d)*w.y; if(w.x>.05) t+=brush(2.,p.zy,9.,d)*w.x; if(w.z>.05) t+=brush(2.,p.xy,9.,d)*w.z; t/=(w.y>.05?w.y:0.)+(w.x>.05?w.x:0.)+(w.z>.05?w.z:0.);
      float w0=textureLod(w_noise,p.xz*.0060+.2,1.).r-.5, y=p.y+w0*16.+dot(p.xz,vec2(.05,-.035)); float s=textureLod(w_noise,vec2(y*.0115,.13),0.).r*.6+textureLod(w_noise,vec2(y*.047,.71),0.).g*.4;
      float near=1.-smoothstep(90.,300.,d), wall=1.-smoothstep(.55,.9,w.y), jag=(ns.g-.5)*.35+(texture(w_noise,vec2(p.x+p.z,p.y)*.23).r-.5)*.30; float bl=0.; if(wall>.02&&near>.01){ float yy=p.y+w0*4.+dot(p.xz,vec2(.05,-.035))+jag; float bx=blocks(yy,p.z+jag*2.,4.2)+blocks(yy+1.7,p.z+jag,1.35)*.55*(1.-smoothstep(25.,80.,d)), bz=blocks(yy,p.x+jag*2.,4.2)+blocks(yy+1.7,p.x+jag,1.35)*.55*(1.-smoothstep(25.,80.,d)); bl=mix(bx,bz,smoothstep(.35,.65,w.z/max(w.x+w.z,.001)))*near*wall; }
      vec3 r=mix(pRa,pRb,smoothstep(.36,.64,s)); r*=.92*max(.35,1.+bl*1.15)*mix(vec3(.80,.80,.98),vec3(1.14,1.05,.92),smoothstep(-.05,.75,n.y)); col[2]=mix(r,tint,.10)*t.rgb; }
    else if(i==3){ t=brush(3.,p.xz,7.,d); col[3]=mix(pSa,tint,.35)*t.rgb; }
    else if(i==4){ t=brush(4.,p.xz,9.,d); col[4]=mix(pSn,tint,.25)*mix(vec3(1.),t.rgb,.8); }
    else if(i==5){ t=brush(5.,p.xz,5.5,d); col[5]=mix(pMu,tint,.45)*t.rgb; }
    else if(i==6){ t=brush(6.,p.xz,6.,d); col[6]=mix(pPv*.50,tint*.5,.08)*t.rgb; }
    else { t=brush(7.,p.xz,6.,d); col[7]=mix(pSp,tint,.45)*mix(vec3(1.),t.rgb,.8); }
    hi[i]=wt[i]*(1.+.9*(t.a-.5)*(1.-smoothstep(40.,160.,d)))+(t.a-.5)*.16*step(.05,wt[i]); top=max(top,hi[i]); }
  float vein=0.; for(int i=0;i<8;i++){ float k=max(hi[i]-top+.22,0.)*step(.02,wt[i]); hi[i]=k; sum+=k; c+=col[i]*k; } c/=max(sum,.001); for(int i=0;i<8;i++) hi[i]/=max(sum,.001);
  { float l=grey(c), most=mix(.36,.74,hi[4]); if(l>most) c*=(most+(l-most)*.35)/l; }
  c=washed(c,p.xz);
  /* wet by the water */
  float lv=here?texelFetch(w_water,ivec2(land_uv(p.xz)*w_land.z),0).r:0.; float wet=lv>-900.?1.-smoothstep(.02,.45,p.y-lv+(ns.g-.5)*.3):0.; c*=1.-wet*.42;
  vec2 cr=crown_at(p.xz); vSun=crown_sun(p.xz,d,shadows);
  if(cr.y>.02&&d<70.){ vec2 pq=p.xz*7.; vec2 pk=lots(floor(pq)); vec2 pf=(fract(pq)-.3-.4*pk.yx)*mat2(vec2(cos(pk.x*6.3),sin(pk.x*6.3)),vec2(-sin(pk.x*6.3),cos(pk.x*6.3))); float pt=smoothstep(.20,.12,length(pf*vec2(1.,1.7)))*step(pk.y,cr.y*.75)*(1.-smoothstep(14.,40.,d)); c=mix(c,mix(vec3(.80,.30,.47),vec3(.92,.62,.70),pk.x),max(pt,cr.y*.16*smoothstep(.45,.62,ns.g))); }   /* fallen petals */
  weather_on(c,p,n,1.);
  /* it stands in puddles on paths, mud and paving, and what is flat and wet throws back the sky */
  vMirror=0.; vec3 thrown=vec3(0.); vec3 look=(p-CAMERA_POSITION_WORLD)/max(d,.01); vec3 tilt=vec3(0.); if(w_wet.x>.02&&here&&d<160.){ float hard=hi[1]*.85+hi[5]+hi[6]+hi[2]*.35, flat_=smoothstep(.955,.992,n.y); float hollow=textureLod(w_noise,p.xz*.083,0.).r*.62+textureLod(w_noise,p.xz*.31+.4,0.).g*.38;
    vMirror=smoothstep(.60-.16*w_wet.x,.66-.12*w_wet.x,hollow)*flat_*hard*smoothstep(.15,.7,w_wet.x); float sheen=flat_*(hard*.55+hi[0]*.06)*w_wet.x; tilt=rings(p.xz,w_wet.z,d)*vMirror; vec3 wn=normalize(vec3(-tilt.x*.5,1.,-tilt.y*.5));
    c*=1.-.45*vMirror; thrown=wet_sky(look,wn)*(vMirror*(.10+.75*wet_look(wn,look))+(1.-vMirror)*sheen*.55*wet_look(n,look)*(.6+.8*ns.g))+(w_up*.35+w_sun.rgb*.10)*tilt.z*vMirror*.5; }
  /* near by, the brushwork has a relief */
  vec3 vn=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
  float glit=0.; float own=hi[3]*.8+hi[4]*1.; if(own>.05&&d<34.){ vec2 gq=p.xz*17.; vec2 k=lots(floor(gq)); float grain=smoothstep(.34,.06,length(fract(gq)-.3-.4*k.yx)); vec3 r=normalize(vec3(k.x*2.-1.,1.3,k.y*2.-1.)); vec3 v=normalize(CAMERA_POSITION_WORLD-p); glit=grain*own*smoothstep(.980,.998,dot(r,normalize(v+w_sun_dir)))*(1.-smoothstep(12.,34.,d))*mix(1.,.45,hi[3]); }
  vKind=vec4(glit,hi[0]*.45+hi[4]*.35,max(wet,w_wet.x*.6),hi[4]); if(vMirror>.01) vn=normalize(mix(vn,normalize((VIEW_MATRIX*vec4(normalize(vec3(-tilt.x*.35,1.,-tilt.y*.35)),0.)).xyz),vMirror));
  NORMAL=vn; ALBEDO=c; EMISSION=thrown; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n)*under(cr.x),1.);
  float gl=hi[7]*pGl.x; if(gl>.01){ float cr=smoothstep(.70,.96,texture(w_noise,p.xz*.043+(ns.rg-.5)*.05).a)*smoothstep(.50,.74,textureLod(w_noise,p.xz*.0137+w_time*.0015,0.).r)*(.45+.55*smoothstep(.3,.7,ns.g)); EMISSION+=pSp*cr*gl*2.4; }
  /* the desert's mirage: far off, where one looks along the sand, the sky lies on it as water, and trembles */
  if(w_own.x>.01&&hi[3]>.05&&d>40.){ float low_=smoothstep(.150,.055,-look.y)*smoothstep(40.,80.,d)*(1.-smoothstep(600.,1000.,d)), lie=smoothstep(.36,.47,textureLod(w_noise,p.xz*vec2(.0052,.0052)+.3,0.).r+(textureLod(w_noise,vec2(p.x*.05+p.z*.05,w_time*.35),0.).g-.5)*.10);
    float k=low_*lie*hi[3]*w_own.x*smoothstep(.96,.995,n.y); ALBEDO*=1.-k; EMISSION=mix(EMISSION,mix(air_colour(vec3(look.x,.1,look.z)),w_up,.45)*1.15,k); }
  /* under the water its light dances on the bed */
  if(w_deep.x>.01&&p.y<w_deep.y&&d<70.){ vec2 q=p.xz*.105; float t=w_time*.026, net=max(0.,min(textureLod(w_noise,q+t,1.).a,textureLod(w_noise,q*1.23-t*1.3+.5,1.).a)-.42)*1.8; ALBEDO*=1.+w_deep.x*(4.2*net*net*net-.20)*exp(-(w_deep.y-p.y)*.07)*smoothstep(.1,.8,n.y)*(1.-smoothstep(40.,70.,d)); }
  FOG=air_from(p,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz)*vSun; DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL);
  if(LIGHT_IS_DIRECTIONAL){ SPECULAR_LIGHT+=LIGHT_COLOR*a*vKind.x*2.6/PI; float h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.); SPECULAR_LIGHT+=LIGHT_COLOR*a*(smoothstep(.93,.995,h)*vKind.z*.35+smoothstep(.7,1.,h)*vKind.w*.05)/PI; }
  else if(w_wet.x>.02) SPECULAR_LIGHT+=LIGHT_COLOR*ATTENUATION*w_wet.x*wet_lamp(NORMAL,LIGHT,VIEW,vMirror)*(.60+.40*vMirror)*max(0.,1.-vKind.y*1.6)/PI; }
