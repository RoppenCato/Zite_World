/* For what stands in the land by the thousand (MultiMesh, src/world/plants.gd). span, for each block: x how far its real shape is drawn, y over how many metres it goes over into its far picture (0: it has none, and shrinks into the ground instead).
   INSTANCE_CUSTOM.r: a number of its own. many(..., gone) in vertex() moves the corner; gone_by(...) in fragment() says whether this point is left to the far picture. */
instance uniform vec2 span = vec2(1e6,0.);
varying flat float vGone;
vec3 many(vec3 p,vec3 root,float own,out float gone){ gone=0.; float d=distance(root.xz,w_eye.xz)+(own-.5)*min(span.x*.08,8.); if(span.y>0.){ gone=smoothstep(span.x,span.x+span.y,d); if(gone>=1.) return vec3(0.,-1e6,0.); return p; } float k=1.-smoothstep(span.x*.80,span.x,d); return k<=0.?vec3(0.,-1e6,0.):mix(root,p,k); }
bool gone_by(vec2 frag){ return vGone>.003&&dither(frag)<vGone; }
