shader_type spatial;
render_mode cull_disabled, world_vertex_coords, shadows_disabled;
/* Grass: real blades near the eye, tufts further off, broad tufts to where it goes over into the ground's own brushwork. Each takes its colour from the land's painted colour under its foot, so the meadow and the ground are one. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/grass.gdshaderinc"
varying vec3 vW; varying vec3 vN; varying vec3 vC; varying vec3 vGlow; varying float vT; varying vec4 vUnder; uniform float shadows=190.; uniform float sward=0.; uniform float fine=1.;
/* the kinds of tools/worldgen: how high, how wide, how soft, how it leans out by itself */
const vec4 KINDS[11]={vec4(0.),vec4(.44,1.,1.,.34),vec4(.64,1.05,1.15,.40),vec4(.42,1.9,.6,.75),vec4(.25,.95,.7,.35),vec4(.62,.8,1.1,.55),vec4(.66,1.25,.6,.24),vec4(.20,1.,.4,.4),vec4(.62,.95,1.4,.40),vec4(.58,1.1,1.,.45),vec4(.50,1.5,.8,.6)};
void vertex(){
  vec4 own=CUSTOM0; vec2 r=root_of(VERTEX.xz,UV2); float d=distance(r,w_eye.xz), k=stands(own.r,d); vec4 T=vec4(0.); vec2 rq=r; if(k>0.){ rq=ragged(r); T=textureLod(w_tint,land_uv(r),0.); T.a=grown(rq); } int kind=0; vec4 G=vec4(0.);
  if(k>0.&&on_land(r)&&own.g<mix(T.a*1.15,smoothstep(.03,.22,T.a)*1.02,sward)){ G=texelFetch(w_grass,ivec2(land_uv(rq)*w_land.z),0); kind=int(G.r*255./24.+.5); }
  if(kind<=0||kind>10){ VERTEX=vec3(0.,-1e6,0.); vW=VERTEX; vN=vec3(0.,1.,0.); vC=vec3(0.); vGlow=vC; vT=0.; vUnder=vec4(1.); }
  else {
    vec4 K=KINDS[kind]; float y=land_at(r), t=UV.y; k*=smoothstep(.9,3.4,distance(vec3(r.x,y+.4,r.y),w_eye));   /* none before the eye */
    vec3 gn=land_normal(r,2.); float z[9]; zones_at(r,z); vec3 tip=vec3(0.); vec4 F=vec4(0.); for(int i=0;i<9;i++){ if(z[i]<.01) continue; tip+=tips[i]*z[i]; F+=forms[i]*z[i]; }
    float clump=textureLod(w_noise,r*.071,0.).r, h=K.x*F.z*mix(.55,1.35,G.g)*(.62+.45*own.b+.50*(clump-.3))*k*mix(smoothstep(-.1,.35,T.a-own.g+.12),.34+.42*own.b,sward); vec3 bend=bent(r,own,K.z), foot=trodden(r,y); h*=foot.y;
    float a=own.a*6.2832; vec2 way=vec2(cos(a),sin(a)); vec2 lean=way*K.w*(.55+.9*own.b)+bend.xy+foot.xz; float l=length(lean), q=t*t; lean*=min(1.,1.15/max(l,.01));
    vec2 off=lean*h*q; float up=h*(t-.30*min(l,1.15)*q*t);
    float wide=.0165*fine*K.y*pow(left(d),-.70)*(.8+.5*own.b)*(1.-.35*smoothstep(8.,2.,d)); vec2 side=vec2(-way.y,way.x); vec2 to=normalize(w_eye.xz-r+vec2(1e-4)); side=normalize(mix(side,vec2(-to.y,to.x)*sign(dot(side,vec2(-to.y,to.x))+1e-4),smoothstep(6.,26.,d)*.8));   /* never quite edge on, further off */
    vec3 p=vec3(r.x,y-.02,r.y)+vec3(off.x,up,off.y)+vec3(side.x,0.,side.y)*UV.x*wide*mix(1.,.0,smoothstep(.35,1.,t)*step(abs(UV.x),2.)); 
    p+=vec3(side.x,0.,side.y)*NORMAL.x*wide*(2.+3.*t); p.y*=1.;
    vW=p; VERTEX=p; vec3 face=normalize(vec3(lean.x*-.5,1.,lean.y*-.5)); vN=normalize(mix(gn,face,.35)+vec3(side.x,0.,side.y)*UV.x*.22);
    float far=smoothstep(12.,120.,d); vec3 g=washed(turf(T.rgb),r); vec3 c0=g*mix(F.x,.95,far), c1=mix(g*1.22,tip,F.y*(.55+.6*own.b)*(1.-.5*far)); c1=mix(c1,c1*vec3(1.16,1.04,.72),smoothstep(.45,.8,clump)*.7); { float cool=textureLod(w_noise,r*.019+.55,0.).r; c1=mix(c1,c1*vec3(.62,.88,.98),smoothstep(.50,.72,cool)*.65*(1.-.4*far)); } c1*=1.+.30*bend.z*min(w_wind.z,1.6)*(1.-.4*far); c1=mix(c1,grey(c1)*vec3(1.75,1.95,1.60),bend.z*.42*smoothstep(1.25,2.2,w_wind.z));      // a strong gust goes over the meadow as silver
   
    vC=mix(c0,c1,pow(t,1.15)); float gl=F.w; if(kind==10) gl=max(gl,.75); vGlow=tip*gl*t*t*(.25+.75*max(w_sun.w,w_wet.w*.8))*(.35+.65*smoothstep(.45,.75,textureLod(w_noise,r*.027+w_time*.004,0.).r))*.8; vT=t;
    vC=mix(vC,vec3(.80,.86,.97),w_wet.y*smoothstep(.25,.9,t)*.85); vC*=1.-.25*w_wet.x; vec2 cr=crown_at(r); vUnder=vec4(under(cr.x),crown_sun(r,d,shadows)); if(cr.y>.02&&own.a>1.-cr.y*.30) vC=mix(vC,mix(vec3(.80,.30,.47),vec3(.92,.62,.70),own.b),smoothstep(.55,.8,t)); }
  NORMAL=vec3(0.,1.,0.); }
void fragment(){ vec3 n=normalize(vN); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=vC; EMISSION=vGlow; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n)*vUnder.rgb*mix(.50,1.08,vT),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz)*vUnder.a; DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,a,(LIGHT_IS_DIRECTIONAL?.62:.25)*vT)*vec3(1.05,1.08,.66); }
