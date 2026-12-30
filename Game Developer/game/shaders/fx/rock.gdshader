shader_type spatial;
render_mode cull_back, specular_disabled;
/* Stone and earth thrown about, or burning: lit as the world is, with fire in its cracks. c0 to c2 are the fire's; S.x how much of it, S.yzw the stone's own colour (linear). */
#include "res://shaders/fx/fx.gdshaderinc"
instance uniform vec4 S = vec4(0.,.12,.10,.09);
instance uniform vec4 R = vec4(0.,0.,0.,0.);         // turns about its own axis (radians a second, x and y); falls (m/s2); flies up at first (m/s)
instance uniform vec4 J = vec4(0.,0.,0.,0.);         // x over 0: each piece (CUSTOM0: its middle and a number) flies out by itself, so fast
varying vec3 vP;
void vertex(){
	vP=VERTEX; if(dead()) VERTEX=vec3(0.);
	else { float t=age(); vec3 p=VERTEX, n=NORMAL, m=CUSTOM0.xyz; float w=CUSTOM0.w;
		if(J.x>0.){ p-=m; float a=t*(3.+9.*w); mat2 q=rot(a*(w>.5?1.:-1.)); p.xy=q*p.xy; n.xy=q*n.xy; p.yz=rot(a*.7)*p.yz; n.yz=rot(a*.7)*n.yz; if(when.y>0.) p*=1.-smoothstep(.65,1.,part01()); vec3 d=normalize(m+vec3(0.,.001,0.)); vec3 at=m+d*vec3(1.,0.,1.)*J.x*(.5+w)*t*(1.-.25*min(t,1.)); at.y+=(R.w*(.5+h1(w*7.)))*t-.5*R.z*t*t; float g=land((MODEL_MATRIX*vec4(at,1.)).xz)-MODEL_MATRIX[3].y; if(abs(g)<6.) at.y=max(at.y,g+.05); p+=at; }
		else { mat2 a=rot(R.x*t), b=rot(R.y*t); p.yz=a*p.yz; n.yz=a*n.yz; p.xz=b*p.xz; n.xz=b*n.xz; }
		VERTEX=p; NORMAL=n; }
}
void fragment(){ float n=texture(noise,vP.xy*.42+vP.z*.31).b, g=texture(noise,vP.xz*.35+vP.y*.4).g; float hot=S.x*smoothstep(.45,1.05,n*1.1+(1.-g)*.35); ALBEDO=S.yzw*mix(.55+.8*g,.90+.16*g,smoothstep(.6,.9,S.y)); ROUGHNESS=1.; vec3 wn=(INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz; IRRADIANCE=vec4(mix(mix(w_down,w_side,smoothstep(-1.,.1,wn.y)),w_up,smoothstep(0.,1.,wn.y)),1.); EMISSION=ramp(clamp(hot,0.,1.))*hot*1.1; }
