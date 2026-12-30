/* What the weather leaves on a thing: darker and richer when wet, white on what faces up when snow lies. Needs light.gdshaderinc before it. */
void weather_on(inout vec3 c,vec3 p,vec3 n,float much){ if(w_wet.x+w_wet.y<.002) return; c*=1.-.38*w_wet.x*much; if(w_wet.y>.002){ float ns=textureLod(w_noise,p.xz*.23,0.).r*.6+textureLod(w_noise,p.xz*.9+p.y*.3,0.).g*.4, s=smoothstep(.95-w_wet.y*.8,1.18-w_wet.y*.8,n.y*.78+(ns-.5)*.55+.12); c=mix(c,vec3(.80,.85,.93),s*much); } }
/* The rings that falling drops make on a face of water, near the eye: the slope they give it (xy) and their bright crest (z). */
vec3 rings(vec2 p,float much,float d){ vec3 o=vec3(0.); if(much<.01||d>42.) return o; float near=1.-smoothstep(14.,42.,d);
  for(int i=0;i<3;i++){ float size=i==0?.52:i==1?.83:1.37; vec2 q=p/size+float(i)*7.31, c=floor(q); vec2 l=lots(c+float(i)*41.); float t=w_time*(1.25-.25*float(i)+.4*l.x)+l.y*9., k=floor(t), f=t-k; vec2 m=lots(c*3.+vec2(mod(k,977.)*7.,float(i)*13.+mod(k,613.)));
    if(m.x>much*.9+.1) continue; vec2 at=.30+.40*lots(c+vec2(mod(k,797.),17.)); vec2 e=(fract(q)-at)*size; float r=length(e), R=.30*size*sqrt(f), w=.018+.022*f, h=(r-R)/w, on=exp(-h*h)*(1.-f)*(1.-f); o.xy+=e/max(r,.001)*h*on*1.5; o.z+=on; }
  return o*near; }
/* What lies wet and faces up throws back the sky, the flatter one looks at it the more, and a lamp as a long soft road. */
float wet_look(vec3 n,vec3 v){ return pow(1.-clamp(dot(-v,n),0.,1.),4.); }
vec3 wet_sky(vec3 v,vec3 n){ vec3 r=reflect(v,n); return mix(air_colour(r),w_up*1.15,smoothstep(.05,.75,abs(r.y))); }
float wet_lamp(vec3 n,vec3 l,vec3 v,float mirror){ float h=max(dot(n,normalize(l+v)),0.); return pow(h,mix(26.,260.,mirror))*mix(.55,5.5,mirror); }
