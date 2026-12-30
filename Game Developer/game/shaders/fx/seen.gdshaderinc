/* Who and what must be seen through every effect: her, him whom she fights, the ground under them and what is painted on it. For all that burns, drifts or lies in the air (swarm, mote, flare, shell, flame, ice).
   Whoever includes this has `land(vec2)`: the land's height. */
global uniform vec3 w_hero;                                        // where she stands (src/world/sky.gd)
uniform vec4 foe = vec4(0.,-1e4,0.,.5);                            // whom she has chosen: his feet, and half as wide as he is (src/fx/fx.gd)

/* How much of a thing, so wide on each side, stands between the eye and somebody: 0..1. Seen from above, and the nearer the eye the more it hides. edge: how softly that ends (m). */
float before(vec3 p,vec3 who,float r,vec3 eye,float wide,float edge){ vec2 h=who.xz-eye.xz, q=p.xz-eye.xz; float l=max(dot(h,h),.01), t=dot(q,h)/l, s=abs(q.x*h.y-q.y*h.x)/sqrt(l); return smoothstep(-.10,.02,t)*(1.-smoothstep(.93,1.,t))*(1.-smoothstep(0.,edge,s-wide-r*clamp(t,0.,1.)))*step(abs(who.y-p.y),7.); }
/* what is so large and so near that it would fill the glass is thin: s half its size, d how far off */
float fills(float s,float d){ return smoothstep(.24,.65,s/max(d,.1)); }
/* ... her, or him whom she fights: both must be seen through every effect */
float way(vec3 p,float wide,vec3 eye){ return max(before(p,w_hero,.45,eye,wide,.45),before(p,foe.xyz,foe.w,eye,wide,.45)); }
/* and the ground: what drifts is thin under a knee's height, so that one reads what is painted there. p: a point of it in the world */
float low(vec3 p){ return mix(.30,1.,smoothstep(.15,1.05,p.y-land(p.xz))); }
