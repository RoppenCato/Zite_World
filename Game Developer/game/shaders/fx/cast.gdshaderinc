/* Painted on whatever lies there, grass and stones too: a box is drawn, and for each point of the picture inside it the ground behind is found again by its depth. So it goes over hills without a mesh of its own.
   Its place, turned by yaw, is the box's; +z is ahead. Nothing higher than a knee over the ground is painted, so that people stand in it and not under it. */
#include "res://shaders/fx/fx.gdshaderinc"
#ifndef KNEE
#define KNEE .30      // so high over the ground it is painted
#endif
instance uniform vec4 H = vec4(1.,3.,1.,0.);        // half the box; w: how far ahead its middle lies
instance uniform vec4 L = vec4(0.,0.,-10000.,0.);   // x: 1 a floor that is not the land, at the height y, and what is over 1 is how wide a hole there is in its middle, metres; z: the water's face; w: its own number
varying flat vec3 vO; varying flat vec3 vX; varying flat vec3 vZ;
void vertex(){ if(dead()) VERTEX=vec3(0.); else VERTEX=VERTEX*H.xyz+vec3(0.,0.,H.w); vO=MODEL_MATRIX[3].xyz; vX=normalize(MODEL_MATRIX[0].xyz); vZ=normalize(MODEL_MATRIX[2].xyz); }
/* where on the ground: x to its right, y ahead, metres; k: how much of it may be painted */
vec2 found(vec2 uv,mat4 ip,mat4 iv,vec3 eye,out float k,out float far){
	vec4 v=ip*vec4(uv*2.-1.,textureLod(deep,uv,0.).r,1.); vec3 p=(iv*vec4(v.xyz/v.w,1.)).xyz;
	if(p.y<L.z&&eye.y>L.z) p=mix(eye,p,(L.z-eye.y)/(p.y-eye.y));
	float g=L.x>.5?L.y:max(land(p.xz),L.z), h=p.y-g; far=distance(eye,p); float knee=KNEE+max(far-60.,0.)*.02; k=smoothstep(knee,knee*.4,h)*smoothstep(-1.6,-.8,h+knee-KNEE);      // the land far off is drawn coarser than it is
	vec3 d=p-vO; if(L.x>1.) k*=smoothstep(L.x-1.,L.x-.7,length(d.xz)); return vec2(dot(d.xz,normalize(vX.xz)),dot(d.xz,normalize(vZ.xz)));
}
