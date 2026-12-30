shader_type spatial;
render_mode cull_disabled, world_vertex_coords, shadows_disabled;
/* Flowers in the grass, by the map: which (seventeen kinds) and how many. One form for all of them: a stalk and six petals round a heart, that open wide or close to a cup or hang as a bell. Further off only their colour is left, a spot of light in the meadow.
   In the mesh as grass; COLOR: r 1 for petals, .5 for the heart, 0 for the stalk; g the petal's way round (turns), b along the petal (0 heart, 1 its end), a across it (.5 its middle); UV.y 0 for the stalk's foot. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/grass.gdshaderinc"
uniform float turf_too = 0.;    // 1: short ones in the turf: daisies, buttercups, clover, each in its own patches. (Never `low`: air_from() in light.gdshaderinc has a number of its own by that name, and the engine then takes this one in its place: every daisy stood in thick fog)
uniform float simple = 0.;      // 1: far off, only a spot
varying vec3 vW; varying vec3 vN; varying vec3 vC; varying float vOwn; varying float vT;
/* petals' colour, heart's colour; how high it stands, how wide, how closed (0 flat, 1 a cup, 2 a bell that hangs), how it glows */
const vec3 PETAL[18]={vec3(0.),vec3(.95,.93,.88),vec3(.95,.10,.05),vec3(.16,.20,.90),vec3(1.,.66,.03),vec3(.95,.16,.36),vec3(.85,.42,.72),vec3(.50,.32,1.),vec3(.10,.70,1.),vec3(.50,.14,.62),vec3(.42,.20,.95),vec3(.95,.12,.24),vec3(.98,.24,.30),vec3(.45,1.,.25),vec3(.42,.80,1.),vec3(.95,.34,.60),vec3(.72,.10,.90),vec3(.35,.75,1.)};
const vec3 HEART[18]={vec3(0.),vec3(1.,.55,.02),vec3(.04,.01,.03),vec3(.55,.60,1.),vec3(1.,.40,.01),vec3(1.,.75,.2),vec3(1.,.85,.95),vec3(.6,1.,1.),vec3(.8,1.,1.),vec3(.9,.5,.9),vec3(1.,.9,.4),vec3(1.,.8,.3),vec3(1.,.7,.3),vec3(1.,1.,.6),vec3(1.),vec3(1.,.8,.9),vec3(1.,.6,1.),vec3(1.)};
const vec4 FORM[18]={vec4(0.),vec4(.42,.060,.05,0.),vec4(.50,.066,.35,0.),vec4(.36,.048,2.,0.),vec4(.34,.040,.45,0.),vec4(.46,.070,1.,0.),vec4(.24,.042,.7,0.),vec4(.52,.085,.2,.9),vec4(.22,.055,1.7,1.),vec4(.30,.036,.6,0.),vec4(.20,.045,.1,0.),vec4(.48,.075,.8,0.),vec4(.28,.080,.4,0.),vec4(.55,.050,1.8,1.),vec4(.22,.055,.15,.6),vec4(.26,.052,.5,0.),vec4(.54,.080,.7,.8),vec4(.36,.066,.0,1.)};
void vertex(){
  vec4 own=CUSTOM0; vec2 r=root_of(VERTEX.xz,UV2); float d=distance(r,w_eye.xz), k=stands(own.r,d); vec4 G=vec4(0.); float grass=0.; if(k>0.&&on_land(r)){ vec2 q=ragged(r); G=texelFetch(w_grass,ivec2(land_uv(q)*w_land.z),0); grass=grown(q); G.a*=smoothstep(.02,.10,grass); } int f=int(G.b*255./14.+.5);
  float here=G.a*smoothstep(.28,.62,textureLod(w_noise,r*.043+.3,0.).r)*1.5;
  if(turf_too>.5&&k>0.&&on_land(r)){ float z[9]; zones_at(r,z); float green=z[0]+z[3]+.7*z[2]+.7*z[7], u=textureLod(w_noise,r*.031+.6,0.).r, a=smoothstep(.04,.2,grass); vec2 l=lots(floor(r/2.6)); if(l.y<green){ f=u<.40?10:(l.x<.52?1:(l.x<.76?4:6)); here=a*(.10+.75*smoothstep(.40,.66,textureLod(w_noise,r*.067+.15,0.).r)); } else here*=.6; }
  if(k>0.) k*=smoothstep(.9,3.,distance(vec3(r.x,land_at(clamp(r,vec2(-w_land.x),vec2(w_land.x)))+.4,r.y),w_eye)); if(k>0.&&on_land(r)) here=max(here,.085*smoothstep(.05,.5,grass));
  if(k<=0.||f<=0||f>17||own.g>here){ VERTEX=vec3(0.,-1e6,0.); vW=VERTEX; vN=vec3(0.,1.,0.); vC=vec3(0.); vOwn=0.; vT=0.; }
  else { vec4 F=FORM[f]; if(turf_too>.5) F.xy=vec2(min(F.x,.34)*.42,F.y*.66); float y=land_at(r); vec3 bend=bent(r,own,.8), foot=trodden(r,y); float h=F.x*(.72+.5*own.b)*mix(.8,1.25,G.g)*k*foot.y*1.12; vec2 lean=bend.xy*.8+foot.xz; vec3 head=vec3(r.x,y,r.y)+vec3(lean.x*h,h*(1.-.25*min(dot(lean,lean),1.)),lean.y*h);
    float s=F.y*(.8+.5*own.a)*k*pow(left(d),-.55)*mix(1.,1.25,simple); vec3 p; vec3 n=vec3(0.,1.,0.); vec3 c; vec3 tint=paint(textureLod(w_tint,land_uv(r),0.).rgb);
    if(COLOR.r<.25){ p=mix(vec3(r.x,y-.02,r.y),head,UV.y); vec2 to=normalize(w_eye.xz-r+vec2(1e-4)); p.xz+=vec2(-to.y,to.x)*UV.x*.005*pow(left(d),-.5); c=mix(tint*.6,tint*1.3,UV.y); vT=.4; vOwn=0.; }
    else { float a=COLOR.g*6.2832+own.b*6.28; vec2 w=vec2(cos(a),sin(a)); float t=COLOR.b, cup=F.z; float ang=cup<=1.?mix(.25,1.35,cup):mix(1.35,-1.25,min(cup-1.,1.)); vec3 out_=normalize(vec3(w.x*cos(ang),sin(ang),w.y*cos(ang))); vec3 side=vec3(-w.y,0.,w.x);
      vec3 tilt=normalize(vec3(lean.x*.6+(own.a-.5)*.7,1.,lean.y*.6+(own.b-.5)*.7)); p=head+(out_*t+side*(COLOR.a*2.-1.)*.46*(cup>1.?.8:1.))*s; if(COLOR.r<.75) p=head+vec3(w.x*t*.34,.10+.06*(1.-t),w.y*t*.34)*s; p+=(tilt-vec3(0.,1.,0.))*dot(p-head,vec3(w.x,0.,w.y))*.6;
      n=normalize(vec3(w.x,1.1,w.y)*vec3(.35,1.,.35)); bool two=own.a>.72; c=COLOR.r>.75?PETAL[f]*(two?vec3(1.05,.82,.90):vec3(1.))*mix(.72,1.12,t):HEART[f]; if(simple>.5) c=PETAL[f]*(two?vec3(1.05,.82,.90):vec3(1.)); vT=1.; vOwn=F.w*(.30+.70*max(w_sun.w,w_wet.w))*(turf_too>.5?.55:1.); }
    vW=p; VERTEX=p; vN=n; vC=c; }
  NORMAL=vec3(0.,1.,0.); }
void fragment(){ vec3 n=normalize(vN); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=vC*(1.-vOwn*.5); EMISSION=vC*vOwn*1.3; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,a,.6*vT); }
