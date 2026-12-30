shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled;
/* The ring under whoever is chosen, whom the pointer is on, or to whom E speaks (src/fx/fx_ring.gd). A thin whole ring, dark on both its sides, with four thicker strokes that go slowly round and an arrow where he looks.
   Nothing lies within it: a filled place is a warning (mark.gdshader), an empty ring is somebody. It lies on whatever is there, grass and slopes too, and on the water's face; what flies or dives has it in the air at its feet. Owner: Stan. */
#include "res://shaders/fx/fx.gdshaderinc"
#define KNEE .85
instance uniform vec4 R = vec4(1.,0.,1.,0.);        // how wide (m), how much of it is there (0 to 1), the arrow (0, 1), 1: it lies in the air at its own height
instance uniform vec4 L = vec4(0.,0.,-10000.,3.);   // x: 1 a floor that is not the land, at the height y; z: the water's face; w: half as high as the box
varying flat vec3 vO; varying flat vec3 vX; varying flat vec3 vZ; varying vec3 vP;
float reach(){ return R.x*1.12+.30+(.30+.15*R.x)*1.25; }
void vertex(){ VERTEX*=R.y<=.001?vec3(0.):vec3(reach(),R.w>.5?0.:L.w,reach()); vO=MODEL_MATRIX[3].xyz; vX=normalize(MODEL_MATRIX[0].xyz); vZ=normalize(MODEL_MATRIX[2].xyz); vP=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){
	vec4 v=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,textureLod(deep,SCREEN_UV,0.).r,1.); vec3 e=v.xyz/v.w, p=(INV_VIEW_MATRIX*vec4(e,1.)).xyz, eye=CAMERA_POSITION_WORLD; float k=1.;
	if(R.w>.5){ k=smoothstep(-.25,.05,VERTEX.z-e.z); p=vP; }
	else {
		if(p.y<L.z&&eye.y>L.z) p=mix(eye,p,(L.z-eye.y)/(p.y-eye.y));
		float g=L.x>.5?L.y:max(land(p.xz),L.z), h=p.y-g, knee=KNEE+max(distance(eye,p)-60.,0.)*.02; k=smoothstep(knee,knee*.55,h)*smoothstep(-1.6,-.8,h);
		k*=1.-smoothstep(.10,.20,h)*smoothstep(R.x*.94,R.x*.80,distance(p.xz,vO.xz));      // whoever stands in it is not painted
		vec3 to=normalize(p-eye); p+=to*min(clamp(h,0.,.30)/max(-to.y,.18),1.2);      // short grass does not break the line: it is drawn where it would lie on the ground under the blade
	}
	float far=distance(eye,p), px=far*.0011/sqrt(max(abs(eye.y-p.y)/max(far,.1),.12)); vec3 d3=p-vO; vec2 q=vec2(dot(d3.xz,normalize(vX.xz)),dot(d3.xz,normalize(vZ.xz)));
	float r=length(q), a=atan(q.x,q.y)/PI2+fxT*.045, s=abs(fract(a*4.)-.5)*2.;      // 0 in the middle of a stroke, 1 between two
	float w=max(.034+.014*R.x,px*1.25), wide=w+max(.060+.034*R.x,px*1.9)*pow(max(1.-s*1.18,0.),.6), d=abs(r-R.x);
	float line=smoothstep(wide+px*.7,wide-px*.7,d), dark=smoothstep(wide+max(.10,px*2.6),wide,d);
	float S=.30+.15*R.x; vec2 t=vec2(abs(q.x),q.y-R.x-w-.05-.03*R.x)/S; float tri=min(min(t.y,(1.-t.y)*.62-t.x*.75),1.)*S, notch=(t.y-.16*max(1.-t.x*1.6,0.))*S; tri=min(tri,notch);      // an arrow head, hollow behind
	float arrow=smoothstep(-px*.7,px*.7,tri)*R.z, arrow_dark=smoothstep(-max(.06,px*2.),0.,tri)*R.z;
	float on=max(line,arrow), rim=max(dark,arrow_dark), glow=exp(-max(d-wide,0.)*(5.5/(.6+.4*R.x)))*.55*(.8+.2*sin(fxT*2.4));
	float heart=max(smoothstep(wide*.75,0.,d)*(.35+.65*smoothstep(.9,.1,s)),arrow*.30);
	vec3 c=mix(c2.rgb,mix(c1.rgb,c0.rgb,heart*.45),on); float al=max(on*.97,rim*.72);
	PREMUL_ALPHA_FACTOR=1.; ALBEDO=(c*al+c1.rgb*glow*(1.-al))*k*R.y; ALPHA=(al+glow*.90*(1.-al))*k*R.y;
}
