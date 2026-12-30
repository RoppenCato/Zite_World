/* The land for every shader: how high it is, what lies on it, whose zone it is. Needs light.gdshaderinc before it. The same sums as src/world/land.gd, so that what is drawn is what one walks on. Set by src/world/land.gd. */
global uniform sampler2D w_height : filter_linear_mipmap, repeat_disable;      // metres
global uniform sampler2D w_water : filter_nearest, repeat_disable;             // the water's face, -1000 where there is none
global uniform sampler2D w_ground : filter_linear_mipmap, repeat_disable;      // grass, path, rock, sand
global uniform sampler2D w_ground2 : filter_linear_mipmap, repeat_disable;     // snow, mud, paving, special
global uniform sampler2D w_tint : filter_linear_mipmap, repeat_disable;        // the painted colour of the land; a: how thick grass grows
global uniform sampler2D w_grass : filter_linear_mipmap, repeat_disable;       // which grass, how high, which flowers, how many
global uniform sampler2DArray w_zones : filter_linear, repeat_disable;         // how much of each zone a place is: three layers of three
global uniform sampler2D w_beyond : filter_linear, repeat_disable;             // past the edge of the map: how high, how rough
global uniform sampler2D w_crown : filter_linear, repeat_disable;              // seen from above: r how much of the sky is left under trees and beside walls, g 1 less how much blossom hangs over a place (src/world/crown.gd)
global uniform vec4 w_land;                                                    // half the land's width, metres between points, points a side, half the width of what lies beyond
global uniform vec4 w_deep;                                                    // how far the eye is under the water, and how high its face stands there (src/world/deep.gd)
vec2 land_uv(vec2 p){ return ((p+w_land.x)/w_land.y+.5)/w_land.z; }
bool on_land(vec2 p){ return max(abs(p.x),abs(p.y))<=w_land.x; }
float land_at(vec2 p){ int n=int(w_land.z); vec2 t=clamp((p+w_land.x)/w_land.y,vec2(0.),vec2(w_land.z-1.)); ivec2 i=min(ivec2(t),ivec2(n-2)); vec2 f=t-vec2(i);
  float b=texelFetch(w_height,i+ivec2(1,0),0).r, c=texelFetch(w_height,i+ivec2(0,1),0).r;
  if(f.x+f.y<1.){ float a=texelFetch(w_height,i,0).r; return a+(b-a)*f.x+(c-a)*f.y; } float d=texelFetch(w_height,i+ivec2(1),0).r; return d+(c-d)*(1.-f.x)+(b-d)*(1.-f.y); }
float land_height(vec2 p){ float h=land_at(clamp(p,vec2(-w_land.x),vec2(w_land.x))); vec2 o=max(abs(p)-w_land.x,0.); float e=length(o); if(e<=0.) return h;
  vec2 q=textureLod(w_beyond,p/(2.*w_land.w)+.5,0.).rg; float r=1.-abs(textureLod(w_noise,p*.00031,3.).r*2.-1.), r2=1.-abs(textureLod(w_noise,p*.00093+.37,4.).r*2.-1.), g=textureLod(w_noise,p*.0019,5.).g;
  return mix(h,q.r+q.g*(r*r*.95+r2*r2*.35+g*.12-.25),smoothstep(0.,340.,e)); }
vec3 land_normal(vec2 p,float e){ float l=log2(max(e/w_land.y,1.)); vec2 u=land_uv(p), k=vec2(e/w_land.y/w_land.z,0.); return normalize(vec3(textureLod(w_height,u-k.xy,l).r-textureLod(w_height,u+k.xy,l).r,2.*e,textureLod(w_height,u-k.yx,l).r-textureLod(w_height,u+k.yx,l).r)); }
/* where two kinds of ground meet, their edge is ragged: what lies at p is what the maps say of ragged(p). The ground, and all that grows on it, or grass stands on the stones */
vec2 ragged(vec2 p){ return p+(textureLod(w_noise,p*.047,0.).rg-.5)*3.4+(textureLod(w_noise,p*.21,0.).rg-.5)*1.1; }
float grown(vec2 q){ vec2 u=land_uv(q); return textureLod(w_tint,u,0.).a*(1.-smoothstep(.25,.50,textureLod(w_ground2,u,0.).b)); }      // how thick grass grows at such a place, none on paving
vec3 paint(vec3 c){ return pow(max(c,0.),vec3(2.2)); }      // a colour as painted, as the light reckons with it
/* under a crown, at the foot of a wall: x how much of the sky's light is left, y how much blossom hangs over it. under(): what that does to the light that is not the sun's: less of it, and cooler. crown_sun(): past where real shadows are drawn, the crowns' shade stands for them */
vec2 crown_at(vec2 p){ if(!on_land(p)) return vec2(1.,0.); vec2 c=textureLod(w_crown,(p/w_land.x)*.5+.5,0.).rg; return vec2(c.r,1.-c.g); }
vec3 under(float c){ return mix(vec3(.40,.43,.54),vec3(1.),c); }
float crown_sun(vec2 p,float d,float reach){ float k=smoothstep(reach*.72,reach*.98,d); if(k<=0.) return 1.; return mix(1.,mix(.30,1.,crown_at(p+w_sun_dir.xz/max(w_sun_dir.y,.28)*3.5).x),k); }
/* the zones of a place: fills nine numbers that make one together */
void zones_at(vec2 p,out float z[9]){ vec2 u=(p/w_land.x)*.5+.5; vec3 a=textureLod(w_zones,vec3(u,0.),0.).rgb, b=textureLod(w_zones,vec3(u,1.),0.).rgb, c=textureLod(w_zones,vec3(u,2.),0.).rgb; float s=1./max(dot(a+b+c,vec3(1.)),.001);
  z[0]=a.r*s; z[1]=a.g*s; z[2]=a.b*s; z[3]=b.r*s; z[4]=b.g*s; z[5]=b.b*s; z[6]=c.r*s; z[7]=c.g*s; z[8]=c.b*s; }
/* large soft washes over all of it: what makes it a painting and not a carpet. The ground and the grass on it take the same */
vec3 washed(vec3 c,vec2 p){ float w=textureLod(w_noise,p*.0057,0.).r*.6+textureLod(w_noise,p*.0171+.4,0.).g*.4-.5; c*=1.+w*.30; c=mix(c,c*vec3(1.10,1.0,.84),clamp(w*1.6,0.,.8)); return mix(c,c*vec3(.88,.94,1.14),clamp(-w*1.6,0.,.8)); }
/* the painted colour of the land as grass takes it: a painter keeps his lightest colours for the sun on the tips, so what is pale in the map is drawn deeper and fuller */
vec3 turf(vec3 t){ vec3 c=paint(t); float l=grey(c), k=min(1.,.30/max(l,.01)); c=mix(vec3(l),c,1.10)*mix(1.,k,.72); c.g=mix(c.g,max(c.r,c.b)*1.55,.30*step(max(c.r,c.b)*1.55,c.g)); return max(c,0.)*vec3(.80,.70,.70); }
