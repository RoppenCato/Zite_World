/* What grass and flowers share: where a blade stands, whether it stands at all, how wind and feet bend it. Needs light and land before it. src/world/grass.gd lays the squares out.
   In the meshes: VERTEX.xz the corner of its tile of 8 m in the square, UV2 its root in the tile (0 to 1), CUSTOM0 four numbers of its own (r: its rank; the higher, the sooner it goes with distance), UV: x across, y along. */
uniform vec4 ring = vec4(-2.,-1.,30.,34.);   // comes between x and y metres from the eye, goes between z and w
uniform float even = 10.;                    // up to there all of them stand; past it fewer and fewer, each wider
uniform float thin = 1.33;
uniform vec4 feet[8];
uniform vec3 tips[9]; uniform vec4 forms[9]; // of each zone (data/moods.json): the tip's colour; the root against the ground's colour, how much of the tip, how high, how it glows by night
vec2 root_of(vec2 corner,vec2 u){ vec2 t=floor(corner/8.+.01); return (t+fract(u+lots(t)))*8.; }
float left(float d){ return min(1.,pow(even/max(d,.01),thin)); }
float stands(float rank,float d){ return smoothstep(rank*.92,rank*1.18+.015,left(d))*smoothstep(ring.x,ring.y,d)*(1.-smoothstep(ring.z,ring.w,d+rank*2.)); }
/* what bends it at its tip, in metres for each metre of height; z: how hard the gust is here */
vec3 bent(vec2 root,vec4 own,float soft){ float g=gust(root); vec2 d=normalize(w_wind.xy+vec2(1e-5)); float s=min(w_wind.z,2.4); vec2 b=d*(.10+.62*g)*s*soft; b+=vec2(-d.y,d.x)*sin(w_time*(2.1+own.y*1.7)+own.z*6.28)*.07*s*soft+d*sin(w_time*(3.3+own.z*2.)+own.y*6.28)*.05*s*(.4+g)*soft; return vec3(b,g); }
/* feet lay it down: xz aside, y how much of its height is left */
vec3 trodden(vec2 root,float y){ vec3 o=vec3(0.,1.,0.); for(int i=0;i<8;i++){ if(feet[i].w<=0.) break; if(abs(feet[i].y-y)>1.2) continue; vec2 q=root-feet[i].xz; float r=length(q), w=feet[i].w; if(r<w*1.7){ float k=1.-smoothstep(w*.45,w*1.7,r); o.xz+=q/max(r,.03)*k*.85; o.y*=1.-.62*k; } } return o; }
