/* What every shader of the world shares: the light and the air of the hour (set each frame by src/world/sky.gd), the weather, and how light falls on a thing.
   Every solid thing, a figure too, is lit by hand with these: render_mode ambient_light_disabled, specular_disabled; in fragment() EMISSION=skyAt(colour,place,normal) and FOG=fogAt(place,eye);
   in light() what the sun gives (sunIn) and what a lamp gives (lampAt). So all of it stands in one light. LOW: the picture for weak cards and phones (src/world/shade.gd puts it in). */
global uniform float uTime; global uniform vec2 uWind; global uniform float uSea; global uniform vec3 uHero; global uniform vec3 uEye;
global uniform sampler2D uN : repeat_enable, filter_linear_mipmap_anisotropic;
/* uSunD the way to what lights the land (sun, moon or stars), uSunI its light; uSunP where the sun himself is; uHemS, uHemG the light from the sky and from the ground; uBounce what sunlit ground throws up */
global uniform vec3 uSunD; global uniform vec3 uSunI; global uniform vec3 uSunC; global uniform vec3 uHemS; global uniform vec3 uHemG; global uniform vec3 uBounce;
/* the sky: overhead, at its foot, the air, the glow on the sun's side, the belt across from it (uGk how much of both), how much it is night */
global uniform vec3 uSunP; global uniform vec3 uTop; global uniform vec3 uHor; global uniform vec3 uFogC; global uniform float uFogD; global uniform vec3 uGlow; global uniform vec3 uBelt; global uniform float uGk; global uniform float uNight;
/* the clouds' shadows: how far they have come, how hard they are */
global uniform vec2 uCs; global uniform float uShade;
/* the weather. uWx: wet, snow lying, how hard the clouds' shadows are, rain. uMist: how much, how high it lies. uFlash: lightning, which way (x, z) and how bright. The seasons 0..1 (none: summer) */
global uniform vec4 uWx; global uniform vec2 uMist; global uniform vec4 uFlash; global uniform float uAutumn; global uniform float uWinter; global uniform float uInHim; /* 1: seen through his own eyes, nothing near the eye melts away */ global uniform float uSpring;
/* the land's map of shade: r how much leaf stands over a place, g bare of grass, b leaves on the ground; uLeafB where the map lies: x, z, wide, deep */
global uniform sampler2D uLeaf : filter_linear, repeat_disable; global uniform vec4 uLeafB;

/* the sun on a thing in two soft steps, not a ramp: that is what makes the look painted */
float toon(float l){ return smoothstep(-.02,.1,l)*.62+smoothstep(.38,.54,l)*.38; }
/* two numbers by lot, 0 to 1, for a square of a grid, always the same ones. In whole numbers: fract(sin(..)) gives a square some hundred metres out another number from each neighbour's side */
vec2 lots(vec2 i){ uvec2 u=uvec2(ivec2(i))*1664525u+1013904223u; u.x+=u.y*1664525u; u.y+=u.x*1664525u; u^=u>>uvec2(16u); u.x+=u.y*1664525u; u.y+=u.x*1664525u; u^=u>>uvec2(16u); return vec2(u&uvec2(65535u))/65535.; }
/* a pattern of points, for what thins out before the eye: discard where it is over how much shall stay */
float dither(vec2 frag){ return fract(52.9829189*fract(dot(frag,vec2(.06711056,.00583715)))); }
vec3 lin(vec3 c){ return mix(pow((c+.055)/1.055,vec3(2.4)),c/12.92,step(c,vec3(.04045))); }

/* the leaves with the seasons, each tree its own shade: p where it stands. autumn may also be a zone's own */
vec3 turned(vec3 c,vec2 p,float own){ float uAu=max(uAutumn,own); if(uAu+uWinter+uSpring<.001) return c; float gr=smoothstep(.012,.05,c.g-max(c.r,c.b)*1.02)*smoothstep(3.9,4.5,c.g/max(c.b,.001)), t=fract(sin(dot(floor(p*.16),vec2(12.99,78.23)))*43758.5); vec3 a=mix(vec3(.62,.36,.06),mix(vec3(.55,.20,.05),vec3(.66,.46,.10),step(.66,t)),step(.33,t))*(c.g*2.6+.10); c=mix(c,a,gr*uAu*.82); c=mix(c,mix(vec3(.40,.60,.085),vec3(.55,.66,.12),t)*(c.g*1.5+.40),gr*uSpring*.84); return mix(c,vec3(.36,.23,.14)*(c.g*1.6+.35),gr*uWinter*.80); }

/* ---- the air. It takes the sun's glow on his side of the sky and the blue across from it: that is what makes distance beautiful */
vec3 airCol(vec3 v,vec3 c){ float a=clamp(dot(normalize(v.xz+vec2(.00001)),normalize(uSunP.xz+vec2(.00001)))*.5+.5,0.,1.), l=1.-smoothstep(.05,.55,abs(v.y)); c=mix(c,uBelt,(1.-a)*(1.-a)*.55*uGk*l); return mix(c,uGlow,pow(a,5.)*.62*uGk*l); }
/* the mist lies low and in drifts, thick in the hollows: how much of it there is between the eye and a place */
float mistK(vec3 e,vec3 p){ if(uMist.x<.004) return 0.; const float H=3.4; float L=distance(e,p), a=max(e.y-uMist.y,0.), b=max(p.y-uMist.y,0.), d=b-a, m=abs(d)<.05?exp(-a/H):(exp(-a/H)-exp(-b/H))*H/d; m*=.62+.76*smoothstep(.36,.64,textureLod(uN,p.xz*.0091+uTime*vec2(.0021,.0008),0.).r); return (1.-exp(-uMist.x*.040*max(L-7.,0.)*m))*.93; }
vec4 fogAt(vec3 p,vec3 eye){ vec3 rd=p-eye; float d=length(rd); vec3 ac=airCol(rd/d,uFogC); float f=(1.-exp(-uFogD*uFogD*d*d))*.86+.14*(1.-exp(-d*.0009)), m=mistK(eye,p); return vec4(mix(ac,ac*1.05+.015,m),1.-(1.-f)*(1.-m)); }

/* ---- the sun */
/* the shadows of the clouds, going over the land */
float cloudSh(vec2 p){ vec2 q=p+uCs; float a=textureLod(uN,q*.0037,0.).r*.68+textureLod(uN,q*.0113+.3,0.).r*.32; return smoothstep(.50,.60,a); }
vec3 sunAt(vec2 p){ return uSunI*(1.-uShade*cloudSh(p)); }
float leafAt(vec2 p){ vec2 u=(p-uLeafB.xy)/uLeafB.zw; return u.x<.002||u.y<.002||u.x>.998||u.y>.998?0.:textureLod(uLeaf,u,0.).r; }
/* in the wood the crowns let the sun through in flecks. k: how far they slide along for each metre up; on a trunk no more than 1.1, or a low sun presses them into level stripes, a barcode on every tree */
float fleckAt(vec3 p,vec2 k){ vec2 q=p.xz-k*p.y; q+=sin(uTime*vec2(.83,.71)+q.yx*.45)*.09*clamp(length(uWind),0.,2.); return smoothstep(.555,.635,textureLod(uN,q*.21,0.).r*.60+textureLod(uN,q*.67+.4,0.).r*.40); }
float fleckOn(vec3 p){ vec2 k=uSunD.xz/max(uSunD.y,.14); return fleckAt(p,k*min(1.,1.1/max(length(k),.001))); }
/* by night one sees less of the ground the further off it lies: a very wide, soft falling off, no edge to it */
float nearNight(vec3 p){ if(uNight<.01) return 1.; vec3 d=p-uHero; return 1.-.42*uNight*(1.-.5*uWx.y)*(1.-exp(-dot(d,d)*.0075)); }
/* the sun at a place in the trees' shade or out of it (att: the engine's own shadow), and the green light under them (soft) */
vec3 sunIn(vec3 p,float att,out vec3 soft){ soft=vec3(0.); vec3 s=sunAt(p.xz)*nearNight(p); if(uNight>.6) return s*att; float lf=smoothstep(.05,.36,leafAt(p.xz)); if(lf<=0.) return s*att;
#ifdef LOW
  /* no shadows from the engine: the crowns' map darkens the ground under them */ att*=1.-.62*lf;
#endif
  soft=s*mix(vec3(.52,.68,.26),vec3(.44,.52,.62),uWinter)*.20*lf*(1.-att*.6)*(1.-uNight*1.6); float d=length(p-uEye); if(att<.96&&d<70.) att=max(att,fleckOn(p)*lf*.80*(1.-smoothstep(40.,70.,d))); return s*att; }
/* the sun on what stands clear of the leaves' shade: people */
vec3 sunOn(vec3 p){ return sunAt(p.xz); }

/* ---- the light that is not the sun's: the sky over a thing, the ground under it, the warmth the sunlit ground throws back up. a: the thing's colour */
/* by night the eye sees little colour: what is green by day is a dark blue-grey, until a light falls on it */
vec3 byNight(vec3 a){ return mix(a,dot(a,vec3(.25,.60,.15))*vec3(.66,.94,1.40),.55*uNight*(1.-.6*uWx.y)); }
/* while the sun is low the glow round him lights what leans his way, so that the ground has its forms under a bright evening sky and is not one flat dark green */
vec3 skyLight(vec3 a,vec3 n){ a=byNight(a); float up=n.y*.5+.5, lo=uGk*(1.-smoothstep(.10,.34,abs(uSunP.y))); vec3 l=mix(uHemG,uHemS,up)+uBounce*(1.-up); if(lo>.01){ vec2 s=normalize(uSunP.xz+vec2(.00001)); float w=clamp(.32+dot(n.xz,s)*1.9,0.,1.); l+=mix(vec3(dot(uGlow,vec3(.30,.50,.20))),uGlow,.45)*vec3(1.,.96,.80)*lo*w*w*.85; } return a*l/PI; }
vec3 skyAt(vec3 a,vec3 p,vec3 n){ return skyLight(a,n)*nearNight(p); }

/* ---- a fire, a torch, a lamp: soft, warm, round the corners a little. c, att, l: LIGHT_COLOR, ATTENUATION, dot(NORMAL,LIGHT) */
vec3 lampAt(vec3 c,float att,float l){ /* at the edge of what it reaches by night the eye sees that it is lighter, and hardly what colour it is: brown earth went blood red there */ c=mix(c,dot(c,vec3(.30,.55,.15))*vec3(1.14,.98,.80),.94*uNight*(1.-smoothstep(.06,.75,c.r*att/PI))); return c*att*smoothstep(-.35,.90,l)/PI; }

#ifdef LOW
/* ---- the low picture lights itself (src/world/shade.gd, _lower): the sun and three lamps. uLa, uLb, uLc: where a lamp is, and how far it reaches (0: none); uLaC and so on what it gives */
global uniform vec4 uLa; global uniform vec4 uLb; global uniform vec4 uLc; global uniform vec3 uLaC; global uniform vec3 uLbC; global uniform vec3 uLcC;
vec3 lowLamp(vec4 l,vec3 c,vec3 p,vec3 n){ if(l.w<=0.) return vec3(0.); vec3 d=l.xyz-p; float q=length(d), r=q/l.w; if(r>=1.) return vec3(0.); r*=r; r=1.-r*r; return lampAt(c,r*r*pow(max(q,.05),-1.35),dot(n,d/max(q,.001))); }
vec3 lowLit(vec3 a,vec3 e,vec3 n,vec3 p,vec4 fog){ vec3 so, s=sunIn(p,1.,so)/PI, l=s*toon(dot(n,uSunD))+so/PI; l+=lowLamp(uLa,uLaC,p,n)+lowLamp(uLb,uLbC,p,n)+lowLamp(uLc,uLcC,p,n); return mix(a*l+e,fog.rgb,fog.a); }
vec3 outc(vec3 c){ c=max(c,vec3(0.)); c=c/(1.+max(vec3(0.),c-.82)*.55); return mix(1.055*pow(c,vec3(1./2.4))-.055,c*12.92,step(c,vec3(.0031308))); }
#endif

/* ---- wind and weather */
/* a gust goes over the land with the wind: 0 between them, 1 in the middle of one. The grass lies down under it, then the bushes, then the trees */
float gustAt(vec2 p){ vec2 q=p+uCs*1.8; float a=.5+.5*sin(dot(q,vec2(.046,.020))+1.5*sin(dot(q,vec2(-.013,.037)))), b=.5+.5*sin(dot(q,vec2(.017,.009))+1.1*sin(dot(q,vec2(.007,-.019)))+.8); return a*a*(.30+.70*b); }
/* what the weather leaves on a thing: darker and richer when wet, white on what faces up in snow. wet, snow: how much of each this thing takes */
float weatherOn(inout vec3 c,vec3 p,vec3 n,float wet,float snow){ if(uWx.x+uWx.y<.002) return 0.; c*=1.-wet*uWx.x; if(uWx.y>.002){ float ns=texture(uN,p.xz*.23).r*.6+texture(uN,p.xz*.9+p.y*.3).g*.4, s=smoothstep(.95-uWx.y*.80,1.18-uWx.y*.80,n.y*.78+(ns-.5)*.55+.12); c=mix(c,mix(vec3(.74,.79,.88),vec3(.84,.865,.89),smoothstep(.3,.7,ns)),s*snow); } return 1.; }
/* the sky in the wet skin of what faces up */
vec3 wetShine(vec3 view,vec3 vn,float up,float k){ float fw=pow(1.-clamp(dot(view,vn),0.,1.),3.); return uHor*(fw*fw*.30+.018)*smoothstep(.15,.9,up)*uWx.x*k; }
