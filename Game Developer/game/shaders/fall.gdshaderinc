/* What falls: RAIN thin silver lines, FLAKE slow snow (DUST: sand in the air), LEAF leaves in an autumn wind, CROWN where a drop lands, DRIP the drops that gather in the leaves and let go. All of it wraps round the eye in a box. */
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/seed.gdshaderinc"
#if defined(CROWN) || defined(DRIP)
global uniform sampler2D uH : filter_linear, repeat_disable; global uniform vec4 NB; global uniform vec3 NS;
vec2 bedC(vec2 p){ return texelFetch(uH,ivec2(clamp((p-NB.xy)/NS.x+.5,vec2(0.),NS.yz-1.)),0).rg; }
#endif
uniform float uK; uniform vec3 uFall; uniform vec3 uBox=vec3(30.); uniform vec2 uSw; uniform vec3 uDir; uniform vec4 uL; uniform float uS=.02; uniform vec3 uC=vec3(1.);
varying float a; varying vec2 q; varying float sd; varying vec3 vC;
vec3 place(vec4 seed,out float d){ vec3 F=uFall*(.85+.3*seed.w); vec3 c=mod(seed.xyz*uBox+F-uEye+uBox*.5,uBox)-uBox*.5+uEye; c.xz+=uSw*vec2(sin(uTime*(.7+seed.w)+seed.x*40.),cos(uTime*(.6+seed.y)+seed.z*40.)); d=length(c-uEye); return c; }
float h1(float n){ return fract(sin(n)*43758.5453); }
void vertex(){ vec4 seed=seedOf(INSTANCE_ID,SEED); vec2 pos=VERTEX.xy; q=pos; sd=seed.w; a=0.; vC=vec3(0.); POSITION=vec4(2.,2.,2.,1.); mat4 vp=PROJECTION_MATRIX*VIEW_MATRIX;
#if defined(RAIN)
  float d; vec3 c=place(seed,d); if(d>0.){ vec3 side=normalize(cross(uDir,uEye-c)); a=smoothstep(uL.z*.25,uL.z,d)*(1.-smoothstep(uL.w*.6,uL.w,d));
#ifdef VEIL
    /* the rain comes in curtains, one after the other */ a*=.35+1.25*smoothstep(.38,.62,textureLod(uN,c.xz*.011+uCs*.020,0.).r);
#else
    a*=1.-.72*smoothstep(.15,.6,leafAt(c.xz));
#endif
    POSITION=vp*vec4(c+uDir*pos.y*uL.x*(.7+.6*seed.w)+side*pos.x*(uL.y+d*.00055),1.); }
#elif defined(FLAKE)
  float d; vec3 c=place(seed,d); if(d>0.){ a=smoothstep(.25,1.1,d)*(1.-smoothstep(uBox.x*.32,uBox.x*.49,d)); vec4 v=VIEW_MATRIX*vec4(c,1.); vec2 st=(VIEW_MATRIX*vec4(uDir,0.)).xy; float r=uS*(.55+.9*seed.w)*(1.+d*.012); v.xy+=pos*r+st*pos.y*r; POSITION=PROJECTION_MATRIX*v; }
#elif defined(LEAF)
  float d; vec3 c=place(seed,d); if(d>0.){ a=smoothstep(.8,2.,d)*(1.-smoothstep(16.,21.,d)); float t=uTime*(2.+3.*seed.x)+seed.y*20.; vec3 u=vec3(cos(t),sin(t*.7),sin(t)), w=normalize(cross(u,vec3(.3,1.,.2))); vC=mix(vec3(.55,.20,.05),mix(vec3(.70,.46,.10),vec3(.66,.30,.06),step(.6,seed.y)),seed.x)*(.75+.5*abs(u.y))*(uSunI*.30+uHemS*.45); POSITION=vp*vec4(c+(u*pos.x*.6+w*pos.y)*(.040+.035*seed.w),1.); if(a<.3) POSITION=vec4(2.,2.,2.,1.); }
#elif defined(CROWN)
  { float T=uTime/(.30+.16*seed.w)+seed.z*9., i=floor(T), f=T-i, z=i*1.37+seed.x*811.; vec2 o=vec2(h1(z),h1(z+4.1))*2.-1.; const float SP=13.; vec2 p=uEye.xz+o*SP, u=(p-NB.xy)/NB.zw, g=bedC(p); sd=f; if(g.y>.6&&u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.){ a=(1.-smoothstep(SP*.55,SP,length(o)*SP))*(1.-f)*(1.-.7*smoothstep(.15,.6,leafAt(p))); vec4 v=VIEW_MATRIX*vec4(p.x,g.r+.012,p.y,1.); a*=smoothstep(1.6,3.4,length(v.xyz)); v.xy+=vec2(pos.x,pos.y+.75)*(.014+.030*f); POSITION=PROJECTION_MATRIX*v; } }
#elif defined(DRIP)
  /* one drop after another from the same leaf, faster and faster until it lands */
  { float P=1.1+2.6*seed.w, T=uTime/P+seed.z*9., i=floor(T), s=(T-i)*P, z=i*1.93+seed.x*517.; vec2 o=vec2(h1(z),h1(z+2.7))*2.-1.; const float SP=11.; vec2 p=uEye.xz+o*SP; float lf=leafAt(p); vec2 g=bedC(p); float H=2.6+2.2*seed.y, y=H-4.9*s*s; if(lf>.22&&y>0.&&h1(z+7.)<uK*1.4){ vec3 c=vec3(p.x,g.r+y,p.y), side=normalize(cross(vec3(0.,1.,0.),uEye-c)); float sp=min(1.,s*1.6); a=(1.-smoothstep(SP*.55,SP,length(o)*SP))*smoothstep(1.2,2.4,length(c-uEye)); POSITION=vp*vec4(c+vec3(0.,pos.y*(.012+.085*sp),0.)+side*pos.x*(.0075-.0030*sp),1.); } }
#endif
}
void fragment(){
#if defined(RAIN)
  float e=max(0.,1.-abs(q.x))*max(0.,1.-q.y*q.y*.8); ALBEDO=mix(uHor*.70+vec3(.34,.37,.40),uHor*1.1+.05,uNight*.8); ALPHA=clamp(a*e*uK*(.6+.6*sd),0.,1.);
#elif defined(FLAKE)
#ifdef DUST
  ALBEDO=mix(uC*uHemS,uHor,.5); ALPHA=a*uK*(1.-smoothstep(.1,1.,length(q)))*.7;
#else
  ALBEDO=mix(vec3(.93,.96,1.),uHor*1.2+.08,.30+.55*uNight); ALPHA=a*uK*(1.-smoothstep(.45,1.,length(q)));
#endif
#elif defined(LEAF)
  if(abs(q.x)+q.y*q.y>1.) discard; ALBEDO=vC;
#elif defined(CROWN)
  float x=abs(q.x), y=q.y*.5+.5, cup=1.-smoothstep(.10,.30,abs(y-pow(x,1.6)*(1.1-.35*sd)-.06)); cup*=step(x,.96); ALBEDO=uHor*.7+.36; ALPHA=clamp(cup*a*uK,0.,1.);
#elif defined(DRIP)
  ALBEDO=uHor*.65+vec3(.30,.33,.36); ALPHA=a*(1.-smoothstep(.5,1.,length(q)))*.85;
#endif
}
