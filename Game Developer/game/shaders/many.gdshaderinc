/* For what stands in the land by the thousand (MultiMesh, src/world/plants.gd). span, for each block: x how far its real shape is drawn, y over how many metres it goes over into its far picture (0: it has none, and shrinks into the ground instead).
   INSTANCE_CUSTOM.r: a number of its own. many(..., gone) in vertex() moves the corner; gone_by(...) in fragment() says whether this point is left to the far picture. */
instance uniform vec2 span = vec2(1e6,0.);
varying flat float vGone;
vec3 many(vec3 p,vec3 root,float own,out float gone){ gone=0.; float d=distance(root.xz,w_eye.xz)+(own-.5)*min(span.x*.08,8.); if(span.y>0.){ gone=smoothstep(span.x,span.x+span.y,d); if(gone>=1.) return vec3(0.,-1e6,0.); return p; } float k=1.-smoothstep(span.x*.80,span.x,d); return k<=0.?vec3(0.,-1e6,0.):mix(root,p,k); }
/* What stands as a wall before the eye goes as a whole (src/world/aside.gd): foot x and z, how far it is gone. In vertex(): vOff=off(root); in fragment(): if(!IN_SHADOW_PASS&&off_by(FRAGCOORD.xy)) discard;      its shadow stays */
uniform vec4 aside[8];
varying flat float vOff;
float off(vec3 root){ if(aside[0].z<=0.||distance(root.xz,w_eye.xz)>40.) return 0.; for(int i=0;i<8;i++){ if(aside[i].z<=0.) break; if(abs(root.x-aside[i].x)+abs(root.z-aside[i].y)<.03) return aside[i].z; } return 0.; }
bool off_by(vec2 frag){ return vOff>.003&&dither(frag)<vOff; }
bool gone_by(vec2 frag){ return vGone>.003&&dither(frag)<vGone; }
