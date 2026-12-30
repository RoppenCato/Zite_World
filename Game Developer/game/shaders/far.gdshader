shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
/* Trees, rocks and ruins far off: a card each that turns to the eye, with a picture of the thing from the side one sees it from (eight round it, laid over one another), lit like the thing itself. src/world/plants.gd makes the pictures at the start.
   INSTANCE_CUSTOM: r its own shade, g which kind, b how it is turned (0..1), a its size. kinds: half the picture's width in metres, the height of its middle, from how far on it is drawn, how far at most. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
uniform sampler2D colours : source_color, filter_linear_mipmap, repeat_disable; uniform sampler2D faces : source_color, filter_linear_mipmap, repeat_disable;
uniform vec4 kinds[256]; uniform vec2 grid=vec2(32.,32.); uniform float glow=1.7;
varying vec3 vW; varying vec2 vU; varying flat vec3 vCell; varying flat vec4 vOwn; varying vec3 vRight; varying vec3 vTo;
void vertex(){
  vec3 root=MODEL_MATRIX[3].xyz; int k=int(INSTANCE_CUSTOM.g+.5); vec4 K=kinds[k]; float s=INSTANCE_CUSTOM.a; float own=INSTANCE_CUSTOM.r; float d=distance(root.xz,w_eye.xz), dn=d+(own-.5)*min(K.z*.08,8.);
  float come=smoothstep(K.z,K.z+K.z*.16+4.,dn), go=1.-smoothstep(K.w*.88,K.w,d); vOwn=vec4(own,come,go,s);
  vec3 to=IN_SHADOW_PASS?vec3(w_sun_dir.x,0.,w_sun_dir.z):vec3(w_eye.x-root.x,0.,w_eye.z-root.z); to=normalize(to+vec3(0.,0.,1e-4)); vec3 r=vec3(to.z,0.,-to.x);
  if(come<=0.||go<=0.){ VERTEX=vec3(0.,-1e6,0.); vW=VERTEX; }
  else { vec2 q=UV*2.-1.; float h=K.x*s; vec3 p=root+vec3(0.,K.y*s,0.)+r*q.x*h-vec3(0.,q.y*h,0.); p.y=mix(root.y,p.y,go); VERTEX=p; vW=p; }
  vRight=r; vTo=to; NORMAL=to; vU=UV; float a=fract((atan(to.x,to.z))/6.2831853-INSTANCE_CUSTOM.b+1.)*8.; vCell=vec3(float(k*8),floor(a),fract(a)); }
vec2 cell(float i,vec2 u){ return (vec2(mod(i,grid.x),floor(i/grid.x))+clamp(u,.008,.992))/grid; }
void fragment(){
  if(vOwn.y<1.&&dither(FRAGCOORD.xy)>=vOwn.y) discard;
  vec2 a=cell(vCell.x+vCell.y,vU), b=cell(vCell.x+mod(vCell.y+1.,8.),vU); float m=smoothstep(.25,.75,vCell.z); vec2 dx=dFdx(vU)/grid, dy=dFdy(vU)/grid;
  vec4 c=mix(textureGrad(colours,a,dx,dy),textureGrad(colours,b,dx,dy),m); if(c.a<.42) discard; vec4 f=mix(textureGrad(faces,a,dx,dy),textureGrad(faces,b,dx,dy),m);
  vec3 col=c.rgb/c.a, q=f.rgb/max(f.a,.01); vec2 n2=q.xy*2.-1.; vec3 wn=normalize(vRight*n2.x+vec3(0.,1.,0.)*n2.y+vTo*sqrt(max(.04,1.-dot(n2,n2)))); float own=clamp(q.z,0.,1.);
  col*=mix(vec3(.84,.90,1.),vec3(1.14,1.06,.90),vOwn.x); weather_on(col,vW,wn,.7);
  NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz); ALBEDO=col*(1.-own); EMISSION=col*own*glow; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(wn),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ float a=ATTENUATION; if(LIGHT_IS_DIRECTIONAL) a*=cloud_shadow(vW.xz); DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL)+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,a,LIGHT_IS_DIRECTIONAL?.45:.2)*vec3(1.05,1.1,.7); }
