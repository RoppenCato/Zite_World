shader_type spatial;
render_mode cull_disabled, world_vertex_coords, shadows_disabled;
/* Small leaves in the turf near the eye, three to a stalk, in patches: what makes a meadow of a lawn. In the mesh as flower.gdshader has its petals. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/grass.gdshaderinc"
varying vec3 vW; varying vec3 vN; varying vec3 vC; varying vec3 vUnder;
void vertex(){
  vec4 own=CUSTOM0; vec2 r=root_of(VERTEX.xz,UV2); float d=distance(r,w_eye.xz), k=stands(own.r,d); vec4 T=vec4(0.); if(k>0.&&on_land(r)) { T=textureLod(w_tint,land_uv(r),0.); T.a=grown(ragged(r)); }
  float here=0.; if(T.a>.03){ float z[9]; zones_at(r,z); here=smoothstep(.03,.2,T.a)*(z[0]+z[1]+z[3]+.7*z[2]+.6*z[7]+.6*z[5])*(.16+.84*smoothstep(.40,.60,textureLod(w_noise,r*.053+.77,0.).r)); }
  if(own.g>=here||k<=0.){ VERTEX=vec3(0.,-1e6,0.); vW=VERTEX; vN=vec3(0.,1.,0.); vC=vec3(0.); vUnder=vec3(1.); }
  else { float y=land_at(r); k*=smoothstep(.9,2.4,distance(vec3(r.x,y+.3,r.y),w_eye)); vec3 bend=bent(r,own,.25), foot=trodden(r,y); float s=(.030+.026*own.a)*k, h=(.030+.085*own.b*(.5+.5*T.a))*k*foot.y; vec3 head=vec3(r.x+bend.x*h+foot.x*.05,y+h,r.y+bend.y*h+foot.z*.05);
    float a=COLOR.g*6.2832+own.b*6.28; vec2 w=vec2(cos(a),sin(a)); float t=COLOR.b; vec3 p=head+vec3(w.x*t,.34*t*(1.-t*.7),w.y*t)*s+vec3(-w.y,0.,w.x)*(COLOR.a*2.-1.)*s; vec2 tilt=(own.ab-.5)*.8; p.y+=dot(p.xz-head.xz,tilt);
    vec3 g=washed(turf(T.rgb),r); vC=g*mix(vec3(1.25,1.30,1.05),vec3(.62,.86,.62),smoothstep(.0,.8,t))*(.85+.4*own.r); vN=normalize(vec3(w.x*.25-tilt.x,1.,w.y*.25-tilt.y)); vUnder=under(crown_at(r).x); vW=p; VERTEX=p; }
  NORMAL=vec3(0.,1.,0.); }
void fragment(){ vec3 n=normalize(vN); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=vC; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n)*vUnder,1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,a,.4)*vec3(1.05,1.08,.66); }
