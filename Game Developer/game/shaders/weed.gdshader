shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
/* Weed on the bed of lakes and sea: long bands that sway as one, slowly, each a little after the one before it, and give way to whoever swims through. src/world/deep.gd lays them.
   In the mesh: UV.x across (-1 to 1), UV.y along; UV2 where the band stands in its clump, COLOR.r its own number. INSTANCE_CUSTOM: how high, a number of its own, how much it glows. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
uniform vec3 foot=vec3(.03,.10,.08); uniform vec3 tip=vec3(.25,.55,.22); uniform vec3 tip2=vec3(.8,.4,.3);
varying vec3 vW; varying vec3 vC; varying vec3 vN; varying float vT; varying float vG; varying float vE;
void vertex(){ vec3 root=MODEL_MATRIX[3].xyz; float t=UV.y, own=COLOR.r, two=INSTANCE_CUSTOM.g, high=INSTANCE_CUSTOM.r*(.55+.75*own); vec2 o=(UV2-.5)*1.5; root.xz+=o; root.y=land_height(root.xz)-.12;
  float a=own*6.28+two*9., slow=w_time*.55+dot(root.xz,vec2(.21,.13)); vec2 lean=vec2(sin(slow-t*1.9),cos(slow*.83-t*1.6+1.))*.26+vec2(sin(w_time*1.3-t*4.+a),cos(w_time*1.1-t*3.6+a))*.07; lean+=vec2(cos(a),sin(a))*.10;
  vec3 p=root+vec3(lean.x*high*t*t,high*t*(1.-.10*t),lean.y*high*t*t); vec2 q=p.xz-w_hero.xz; float r=length(q); if(abs(p.y-w_hero.y-.8)<1.4&&r<1.3) p.xz+=q/max(r,.05)*(1.3-r)*.7*t;
  vec2 to=normalize(w_eye.xz-root.xz+vec2(1e-4)); vec2 side=normalize(mix(vec2(-to.y,to.x),vec2(cos(a),sin(a)),.45)); float wide=(.045+.05*own)*(1.+1.5*INSTANCE_CUSTOM.a)*(.30+1.25*pow(sin(clamp(mix(.06,1.,pow(t,.8)),0.,1.)*3.1416),.8))*(1.-smoothstep(.72,1.,t)*.94)*mix(.42,1.,smoothstep(.5,3.,high))*(1.+.10*sin(t*26.+a)); p.xz+=side*UV.x*wide; p.y+=UV.x*sin(t*17.+a+w_time)*.012;
  vW=p; vT=t; vG=INSTANCE_CUSTOM.b; VERTEX=p; vec3 n=normalize(vec3(-side.y,.35,side.x)); vN=n; NORMAL=n; vC=mix(foot,mix(tip,tip2,INSTANCE_CUSTOM.a),smoothstep(0.,1.,t))*mix(.75,1.3,own); vE=UV.x; }
void fragment(){ /* right before the lens it thins out */ if(!IN_SHADOW_PASS&&dither(FRAGCOORD.xy)<1.-smoothstep(.7,2.,distance(vW,CAMERA_POSITION_WORLD))) discard; vec3 n=normalize(vN)*(FRONT_FACING?1.:-1.); n=normalize(n+cross(n,vec3(0.,1.,0.))*vE*.6); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=vC*(.80+.34*smoothstep(.0,.75,abs(vE)))*(1.+.18*sin(vT*40.)*smoothstep(.15,.9,abs(vE))); EMISSION=vC*vG*vT*vT*1.1; ROUGHNESS=1.; SPECULAR=0.; IRRADIANCE=vec4(shade(n)*(.6+.5*vT),1.); FOG=air_from(vW,CAMERA_POSITION_WORLD); }
void light(){ DIFFUSE_LIGHT+=lit(NORMAL,LIGHT,LIGHT_COLOR,ATTENUATION,LIGHT_IS_DIRECTIONAL)*.7+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,ATTENUATION,.8*vT); }
