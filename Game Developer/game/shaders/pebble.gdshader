shader_type spatial;
render_mode world_vertex_coords;
/* Small stones by the thousand near the eye, where the map has rock, path or thin soil (src/world/grass.gd lays them out like grass). NORMAL in the mesh: the corner of a round form; each stone presses and turns it its own way. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/grass.gdshaderinc"
uniform vec3 pal[81];
varying vec3 vW; varying vec3 vC; varying float vTop;
void vertex(){
  vec4 own=CUSTOM0; vec2 r=root_of(VERTEX.xz,UV2); float d=distance(r,w_eye.xz), k=stands(own.r,d); vec4 a=vec4(0.), b=vec4(0.); float thick=0.;
  if(k>0.&&on_land(r)){ a=textureLod(w_ground,land_uv(r),0.); b=textureLod(w_ground2,land_uv(r),0.); thick=textureLod(w_tint,land_uv(r),0.).a; }
  float herd=smoothstep(.42,.70,textureLod(w_noise,r*.037+.17,0.).r), many=(a.r*.10+a.b*.9+a.g*.30+a.a*.05+b.g*.2+b.a*.25)*(.25+1.5*herd)*(1.-b.b);
  float size=(.030+.17*pow(own.b,5.)*(.35+.65*herd))*mix(1.,1.35,a.b); if(k<=0.||own.g>many||size<thick*.11||texelFetch(w_water,ivec2(land_uv(r)*w_land.z),0).r>-900.){ VERTEX=vec3(0.,-1e6,0.); vW=VERTEX; vC=vec3(0.); vTop=0.; }
  else { vec3 q=NORMAL; float t=own.a*6.28; q=vec3(q.x*cos(t)+q.z*sin(t),q.y,-q.x*sin(t)+q.z*cos(t)); vec2 l=lots(vec2(own.b*4096.,own.a*4096.)); q=min(q,vec3(.84+.2*l.x,.74,.92)); q=max(q,-vec3(.92,.9,.82+.2*l.y)); q+=.10*sin(q.zxy*vec3(5.,4.,6.)+own.b*40.); q*=vec3(1.+.4*l.x,.62+.35*l.y,1.); 
    vec3 gn=land_normal(r,2.); vec3 p=vec3(r.x,land_at(r),r.y)+(q+vec3(0.,.12,0.))*size*k; vW=p; VERTEX=p; float z[9]; zones_at(r,z); vec3 c=vec3(0.); for(int i=0;i<9;i++) if(z[i]>.01) c+=mix(pal[i*9],pal[i*9+1],l.x)*z[i]; vC=mix(c,paint(textureLod(w_tint,land_uv(r),0.).rgb),.18)*(.72+.34*l.y); vTop=q.y; } }
void fragment(){ vec3 n=normalize(cross(dFdy(vW),dFdx(vW))); if(dot(n,CAMERA_POSITION_WORLD-vW)<0.) n=-n; n=normalize(n+vec3(0.,.25,0.)); vec3 c=vC*(.78+.34*smoothstep(-.3,.6,vTop)); weather_on(c,vW,n,1.); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=c; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n)*mix(.62,1.,smoothstep(-.4,.4,vTop)),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL); }
