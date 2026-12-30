/* what glows from within; crystal.gdshader one by one, crystal_many.gdshader by the thousand. Owner: Stan (src/fx/fx.gd tells it whom she fights).
   Its light is held: a face is never brighter than sunlit snow (`most`), only its thin pale edges are, or a big one near the eye burns white and the picture's glow carries that over its faces.
   What stands before the eye thins out as leaves do (plant.gdshaderinc), so the eye does not stop at it (places.gd, plants.gd). */
uniform float glow = 1.25; uniform float deep = 1.; uniform float hazy = 1.; uniform float most = .68;
uniform vec4 foe = vec4(0.,-1e4,0.,.5);                 // whom she has chosen: his feet, and half as wide as he is
varying vec3 vW; varying vec3 vN;
void vertex(){ vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vN=normalize(mat3(MODEL_MATRIX)*NORMAL);
#ifdef MANY
  float gone; vec3 w=many(vW,MODEL_MATRIX[3].xyz,INSTANCE_CUSTOM.r,gone); vGone=gone; VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;
#endif
}
/* how much of it stays: q from the eye to it, h from the eye to somebody; the way to him is a cone, wide round him */
float past(vec3 q,vec3 h,float wide){ float l=max(dot(h,h),.01), t=dot(q,h)/l; if(t<=0.||t>=.93||l>600.) return 1.; float w=mix(1.1,wide,t); return smoothstep(w*.5,w,length(q-h*t)); }
float stays(vec3 p,vec3 eye,float own){ vec3 q=p-eye, h=w_hero+vec3(0.,1.2,0.)-eye; float hd=length(h), d=length(q); if(hd>24.5||d>26.) return 1.;
  float s=min(smoothstep(1.2,3.2,d),past(q,h,3.2)); if(dot(q,h)>-.2*hd*hd) s=min(s,smoothstep(.32,.72,d/max(hd,.1))); s=min(s,past(q,foe.xyz+vec3(0.,1.1,0.)-eye,2.2+foe.w));
  return mix(1.,s,smoothstep(.2,.8,p.y-w_hero.y+own*2.)); }      // the snow at its foot stays
/* light over the knee is pressed together under m */
vec3 held(vec3 c,float m){ float l=max(grey(c),.66*max(c.r,max(c.g,c.b))), k=m*.55; return l<=k?c:c*(k+(m-k)*(1.-exp((k-l)/(m-k))))/l; }
void fragment(){
#ifdef MANY
  if(gone_by(FRAGCOORD.xy)) discard;
#endif
  float own=1.-clamp(COLOR.a,0.,1.); vec3 c=clamp(COLOR.rgb,0.,1.); float d=distance(vW,CAMERA_POSITION_WORLD), edge=smoothstep(.60,.72,own)*smoothstep(.55,.85,min(c.r,min(c.g,c.b)));
  if(!IN_SHADOW_PASS){ float s=stays(vW,CAMERA_POSITION_WORLD,own); if(s<1.&&dither(FRAGCOORD.xy)>=max(s,.22*edge)) discard; }
  vec3 v=normalize(vW-CAMERA_POSITION_WORLD), wn=normalize(vN); if(!FRONT_FACING) wn=-wn;
  float f=pow(1.-clamp(dot(-v,wn),0.,1.),2.5);
  /* the inside: two layers of light behind the face, seen through it */
  vec3 q=vW+refract(v,wn,.72)*deep*.9; float a=textureLod(w_noise,q.xy*.09+q.z*.07+vec2(0.,-w_time*.006),0.).r, b=textureLod(w_noise,(q.zy+q.x*.3)*.21/max(deep,.5)+vec2(0.,w_time*.011),0.).g;
  float in_=smoothstep(.38,.72,a*.6+b*.4);
  vec3 r=reflect(v,wn); vec3 sky=mix(w_side,w_up,smoothstep(-.1,.9,r.y)); float sp=pow(max(dot(r,w_sun_dir),0.),60.);
  ALBEDO=c*mix(.55,.25,own); ROUGHNESS=1.; SPECULAR=0.;
  /* what falls on it from outside has its share of `most` already; the rest is for its own light */
  float up=most*mix(1.,mix(1.15,2.3,smoothstep(3.,14.,d)),edge), out_=grey(ALBEDO*(shade(wn)+w_sun.rgb*steps(dot(wn,w_sun_dir))));
  vec3 full=mix(c,mix(c*c/max(max(c.r,max(c.g,c.b)),.01),c,edge),.4);      // clearer in its depth than on its edges
  EMISSION=held(full*glow*(own*.75+.10+in_*(.45+own*.9))+sky*f*.55+w_sun.rgb*sp*1.6+mix(c,vec3(1.),.35)*f*glow*.35,max(up-out_,up*.45));
  IRRADIANCE=vec4(shade(wn),1.); vec4 air=air_from(vW,CAMERA_POSITION_WORLD); air.a*=hazy; FOG=air; }
void light(){ DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,ATTENUATION,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,ATTENUATION,.25); }
