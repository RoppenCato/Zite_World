shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled, world_vertex_coords, skip_vertex_transform;
/* Heat over the dunes: a wall of air goes round the eye at some distance (motes.gd), and what stands behind it trembles, the more the farther off. Never what is nearer, so a foe one fights stands still. */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
uniform sampler2D screen_tex : hint_screen_texture, repeat_disable, filter_linear; uniform sampler2D depth_tex : hint_depth_texture, filter_nearest; uniform float much=0.; const float AWAY=30.;
varying vec2 vU; varying float vZ;
void vertex(){ float a=UV.x*6.28318; vec2 p=w_eye.xz+vec2(sin(a),cos(a))*AWAY; float g=min(land_height(p),w_eye.y-1.); vec3 at=vec3(p.x,g-1.5+UV.y*15.,p.y); vU=UV; VERTEX=at; vec4 P=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(at,1.)); POSITION=P; vZ=P.w; }
float away(vec2 uv,mat4 inv){ float z=textureLod(depth_tex,uv,0.).r; vec4 b=inv*vec4(uv*2.-1.,z,1.); return z<=0.?1e5:-b.z/b.w; }
void fragment(){ float d=away(SCREEN_UV,INV_PROJECTION_MATRIX); float k=much*smoothstep(0.,.10,vU.y)*smoothstep(1.,.35,vU.y)*smoothstep(31.,95.,d); if(k<.01) discard;
  vec2 n=textureLod(w_noise,vec2(vU.x*17.,vU.y*1.1-w_time*.11),0.).rg-.5+.6*(textureLod(w_noise,vec2(vU.x*41.,vU.y*2.7-w_time*.23),0.).rg-.5); vec2 to=SCREEN_UV+n*vec2(.0075,.0140)*k; float d2=away(to,INV_PROJECTION_MATRIX); if(d2<vZ) discard; vec2 px=1.6/VIEWPORT_SIZE; for(int i=0;i<4;i++) if(away(to+px*vec2(float(i&1)*2.-1.,float(i>>1)*2.-1.),INV_PROJECTION_MATRIX)>9e4) discard;      /* the sky is not in the picture it takes from, nor is its edge */
  /* over even sand nothing is seen to tremble: there tongues of light rise in it */ float lick=smoothstep(.52,.80,textureLod(w_noise,vec2(vU.x*38.+n.x*.12,vU.y*1.3-w_time*.13),1.).r*.7+textureLod(w_noise,vec2(vU.x*61.,vU.y*2.1-w_time*.21)+.4,1.).g*.3);
  ALBEDO=textureLod(screen_tex,to,0.).rgb*(1.+k*(.16*n.y-.05))+(w_fog_sun.rgb*.6+w_fog.rgb*.4)*lick*k*.16; ALPHA=min(1.,k*4.); }
