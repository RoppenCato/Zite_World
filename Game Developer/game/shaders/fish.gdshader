shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
/* A shoal of small fish: they go round their place together, each a little beside its way, turn as one, and scatter before whoever swims into them. src/world/deep.gd lays one shoal at a time.
   In the mesh: a fish of length 1 along +z, UV.x how far along it is (0 the mouth, 1 the tail), COLOR its paint: r back to belly, g fins. CUSTOM0: its place in the shoal (xyz, 0 to 1), its own number. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
instance uniform vec4 home=vec4(0.,0.,0.,6.);      // the middle of its round, how wide that is
instance uniform vec4 way=vec4(0.,.2,1.,.3);       // where in its round, how fast (the sign: which way), how wide the shoal, how long a fish
uniform vec3 back=vec3(.8,.4,.1); uniform vec3 belly=vec3(1.,.8,.5); uniform vec3 fins=vec3(1.,.5,.2); uniform float shines=0.;
varying vec3 vW; varying vec3 vN; varying vec3 vC;
vec3 place(float t,vec4 s){ float a=way.x+t*way.y, r=home.w*(.75+.25*sin(t*.23+way.x*3.)); vec3 c=home.xyz+vec3(cos(a)*r,sin(t*.31+way.x)*.5,sin(a)*r*.8); vec3 o=(s.xyz-.5)*vec3(1.,.55,1.)*way.z*(.8+.35*sin(t*.4+way.x)); float ph=s.w*6.28; o+=vec3(sin(t*(.7+s.w)+ph),sin(t*.9+ph*2.)*.5,cos(t*(.6+s.w)+ph*3.))*.16; return c+o; }
void vertex(){ vec4 s=CUSTOM0; vec3 p=place(w_time,s), p2=place(w_time+.12,s); vec3 h=w_hero+vec3(0.,.9,0.), d=p-h; float r=length(d), far=1.-smoothstep(1.2,4.2,r); p+=normalize(d+vec3(1e-4))*far*2.4; p2+=normalize(p2-h+vec3(1e-4))*(1.-smoothstep(1.2,4.2,distance(p2,h)))*2.4;
  float face=on_land(p.xz)?texelFetch(w_water,ivec2(land_uv(p.xz)*w_land.z),0).r:0., g=land_height(p.xz); p.y=clamp(p.y,g+.25,max(face-.2,g+.25)); p2.y=clamp(p2.y,g+.25,max(face-.2,g+.25));
  vec3 z=normalize(p2-p+vec3(1e-5)); z.y*=.6; z=normalize(z); vec3 x=normalize(cross(vec3(0.,1.,0.),z)), y=cross(z,x); float L=way.w*(.7+.6*s.w); vec3 v=VERTEX; float wig=sin(w_time*(9.+4.*s.w+10.*far)-UV.x*3.6+s.w*40.)*.13*UV.x*UV.x; v.x+=wig;
  bool dry=face-g<1.; vec3 at=dry?vec3(0.,-1e6,0.):p+(x*v.x+y*v.y+z*v.z)*L; vW=at; VERTEX=at; vN=normalize(x*NORMAL.x+y*NORMAL.y+z*NORMAL.z); NORMAL=vN; vC=mix(mix(back,belly,COLOR.r),fins,COLOR.g)*mix(.85,1.15,s.w); }
void fragment(){ vec3 n=normalize(vN)*(FRONT_FACING?1.:-1.); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=vC; EMISSION=vC*shines; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n)*1.15,1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,ATTENUATION,LIGHT_IS_DIRECTIONAL); float h=max(dot(NORMAL,normalize(VIEW+LIGHT)),0.); SPECULAR_LIGHT+=LIGHT_COLOR*ATTENUATION*smoothstep(.86,.98,h)*.5/PI; }
