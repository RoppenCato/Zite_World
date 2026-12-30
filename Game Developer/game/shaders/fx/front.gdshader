shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled;
/* A wave of light that goes over the land from one place, out or home. It is no paint: what stands there is itself lit by it, sand, stone, trees and he too, brightest near the ground. For the scene on the Dawn Stair (book_dawn.gd). Owner: Stan. */
#include "res://shaders/fx/fx.gdshaderinc"
uniform sampler2D scr : hint_screen_texture, repeat_disable, filter_nearest;
instance uniform vec4 H = vec4(1.,1.,1.,0.);        // half the box it is looked for in
instance uniform vec4 F = vec4(0.,10.,1.,1.);       // x: so far from its middle its front is; y: so long the light behind it (under nought: it goes home, and the light is outside); z: how soft its edge; w: how strong
varying flat vec3 vO;
void vertex(){ if(dead()) VERTEX=vec3(0.); else VERTEX*=H.xyz; vO=MODEL_MATRIX[3].xyz; }
void fragment(){
	float z=textureLod(deep,SCREEN_UV,0.).r; if(z<=.000001) discard;
	vec4 v=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.); vec3 e=v.xyz/v.w; if(-e.z>2100.) discard;      // the dome of the sky
	vec3 p=(INV_VIEW_MATRIX*vec4(e,1.)).xyz; float x=(F.x-distance(p.xz,vO.xz))*sign(F.y);
	if(x<-F.z*2.5||x>abs(F.y)*5.) discard;
	float n=texture(noise,p.xz*.011).g, f=texture(noise,p.xz*.09).b; x+=(n-.5)*F.z*1.6;
	float behind=smoothstep(-F.z,F.z*.4,x)*exp(-max(x,0.)/abs(F.y)), crest=exp(-sq(x/F.z));
	float low=mix(.40,1.,exp(-max(p.y-land(p.xz),0.)*.16));
	vec3 light=c1.rgb*behind*(.75+.5*f)*1.1+mix(c1.rgb,c0.rgb,.6)*crest*1.5;
	ALBEDO=(textureLod(scr,SCREEN_UV,0.).rgb*light+c1.rgb*(crest*.05+behind*.02))*low*F.w*going(); ALPHA=0.; PREMUL_ALPHA_FACTOR=1.;
}
