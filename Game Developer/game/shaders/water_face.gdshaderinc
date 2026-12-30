/* What the water's face is, seen from above (water.gdshader) and from below (water_below.gdshader): where it lies, how the sea breathes, its colours by zone. Needs light and land before it. */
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
/* a square of water reaches further than the water in it */
bool no_water(vec2 p){ if(!on_land(p)) return false; vec2 u=land_uv(p), k=vec2(1.6/w_land.z); return max(max(textureLod(w_water,u+k,0.).r,textureLod(w_water,u-k,0.).r),max(textureLod(w_water,u+vec2(k.x,-k.y),0.).r,textureLod(w_water,u+vec2(-k.x,k.y),0.).r))<-900.; }
