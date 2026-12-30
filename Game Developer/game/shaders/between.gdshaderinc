/* What is built and comes between the eye and the hero thins out as leaves do (plant.gdshaderinc), and is gone close before the eye: a roof, a beam, an awning. Not what he walks on, and not a wall that runs along
   beside them: walls stop the eye by themselves. Owner: Neil (view.gd). After light.gdshaderinc, in fragment():
       if(!IN_SHADOW_PASS&&between(vW,wn,distance(vW,CAMERA_POSITION_WORLD),CAMERA_POSITION_WORLD,FRAGCOORD.xy)) discard;      wn: the way the face looks, turned to the eye */
bool between(vec3 at,vec3 wn,float d,vec3 eye,vec2 frag){
  vec3 h=w_hero+vec3(0.,1.2,0.)-eye; float l=dot(h,h), over=at.y-w_hero.y;
  if(d*d>=l||l>=600.||over<.6||(wn.y>.92&&over<1.7)) return false;
  vec3 q=at-eye; float t=dot(q,h)/max(l,.01), stay=1., lies=smoothstep(.2,.4,abs(wn.y));
  if(t>0.&&t<.93){ float least=.06*smoothstep(3.,6.,d); stay=mix(1.,least+(1.-least)*smoothstep(.70,1.05,length((q-h*t)*vec3(1.,.55,1.))),max(smoothstep(.12,.35,abs(dot(wn,h))/sqrt(l)),lies)); }
  if(t>-.2&&lies>.2) stay=min(stay,smoothstep(1.9,2.3,d));
  return stay<1.&&dither(frag)>=stay; }
